# From METAFONT to outlines

[Issue #3](https://github.com/a-berg/computer-postmodern/issues/3) · 2026-12-10

This proof of concept selects a workflow and tests interpolation on a limited sample before converting the full repertoire or releasing a font.

## Decision

Use **UFO 3, cubic curves and a designspace** for editable research sources. Trace high-resolution neutral METAFONT output and **reconstruct curves using shared landmarks**. Potrace supplies a reference outline. Its automatic nodes need further work before they can serve as masters.

The reconstructed o shares extrema and topology across four designs. Serifs, joins and conditional construction branches will need glyph-specific correspondence and possibly manual editing. Direct extraction through mfplain remains useful for diagnostics, with significant fidelity and compatibility limitations.

## Scope

- cmr5, cmr10, cmr17 (17.28 TeX pt) and cmb10.
- H, n, o, e and a give 20 design/glyph combinations.
- Unmodified repository MF sources with `blacker=0`, `fillin=0` and `o_correction=1`.
- At 1024 and 2048 pixels per em, each method has 40 comparisons.
- Working coordinates use 1000 units per design size. Final UPM remains open.

The UFO advances come from the original TFM inventory. This test excludes LM, NCM, MLModern, weight variation and grade variation.

## Methods

### A. Vector extraction with mfplain and mplib

LuaTeX provides MetaPost’s mplib engine. The official `mfplain.mp` macro processes the original programs. Export curves and drawing operations for the five selected glyphs, expand circular pens and apply black unions and white subtractions in source order using Skia PathOps.

The script rejects unsupported operations such as elliptical pens. Its scope is limited to this selection. Normalization reverses mfplain’s 0.99626 bp per TeX point conversion. The working scale is 2048 ppem with no individual fitting to improve agreement.

Even without bitmap tracing, mfplain replaces rounding and fitting functions. Pen expansion and Boolean operations introduce further differences. Shoulders and terminals differ visibly. Topology changes and small fragments need investigation.

### B. METAFONT, GF and Potrace

Compile the same originals with an output filter that retains only selected glyphs without editing the sources. The GF decoder preserves coordinates and baseline, adding eight pixels of margin to catch edge differences outside the original ink.

Trace with Potrace 1.16 using `--turdsize 0 --alphamax 1 --opttolerance 0.2`. Its SVG uses tenths of a pixel and a group transform. Apply that transform explicitly before normalization, without per-glyph realignment.

### C. Reconstructing a compatible o

Separate the outer and inner contours of the 2048 ppem trace, preserve their orientation and identify four extrema per contour. Fit eight cubics per quadrant, **32 segments per contour**, using the same order and starting points in all four designs. Least squares determines control points with shared tangents at extrema.

This deliberately conservative curve count should fall where fidelity allows. The method assumes two smooth rings. Corners, serifs and other glyphs need separate treatment.

## Fidelity

Ink intersection over union (IoU) compares a Cairo raster of the outline against METAFONT with antialiasing disabled and common normalization.

| Resolution | Direct extraction range | Potrace range |
| --- | ---: | ---: |
| 1024 ppem | 92.21–99.34% | 98.67–99.92% |
| 2048 ppem | 92.45–99.74% | 99.27–99.93% |

Potrace matches the bitmap it traced more closely. This measure cannot establish fidelity to a resolution-independent ideal curve, typographic quality or interpolation safety.

| Reconstructed o | IoU against MF at 2048 ppem | Maximum sampled fit error per 1000 |
| --- | ---: | ---: |
| cmr5 | 99.757% | 0.187 |
| cmr10 | 99.701% | 0.177 |
| cmr17 | 99.542% | 0.256 |
| cmb10 | 99.816% | 0.140 |

Fit error uses algorithm samples against Potrace. It provides neither a formal Hausdorff bound nor a direct error measure against the original design.

[Full numerical report](../experiments/contours/report.json)

![MF and direct extraction. Black shows agreement, red MF only and blue vector only.](../experiments/contours/comparison.png)

Each panel enlarges one glyph independently for overlay inspection. Widths across panels use different physical scales.

## Compatibility and interpolation

FontTools found node, segment type or contour order incompatibilities in every automatically traced glyph. Only o passed across all four directly extracted designs, despite its visible differences from MF.

The reconstructed o passed FontTools compatibility checks in all four masters. Interpolating cmr5–cmr10 and cmr10–cmr17 at 0.25, 0.5 and 0.75 yielded six intermediate drawings. All retained two contours after simplification. Visual review found no crossings or closed counters in those samples.

![Reconstructed anchors and intermediate o shapes](../experiments/contours/compatible-o.png)

The top row enlarges overlays against MF. The lower rows use a common output scale. These finite samples and diagnostics cannot establish quality everywhere.

The [research designspace](../experiments/contours/cpmprobe-compatible-o.designspace) references three single-letter regular UFOs at nominal sizes 5, 10 and 17.28. Optical mapping remains provisional. cmb10 serves as an independent fourth reference. Issue #4 must compare intermediate designs with originals and adjust mapping or add masters where needed.

## Editable sources and terms

The [experiment files](../experiments/contours/) include four reconstructed `cpmprobe-*-compatible-o.ufo` files and four direct-extraction diagnostics. The latter have known incompatibilities and are unsuitable as masters. This experiment produces no installable font.

The derivatives and research family have new names. UFOs credit D. E. Knuth. [NOTICE.md](../experiments/contours/NOTICE.md) records inherited terms. Original MF files remain unchanged. The project OFL covers original contributions only. Retain and review inherited notices before distribution.

The unmodified public-domain tool macro `sources/upstream/metapost/mfplain.mp` has its own [provenance and checksum](../sources/upstream/metapost/PROVENANCE.md).

## Reproduction

Use Python 3, METAFONT, LuaTeX and Potrace. Python dependencies are pinned in `requirements-contours.txt`, including `requirements-research.txt`. The JSON report records versions. The experiment required no new system-wide tools.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-contours.txt
.venv/bin/python scripts/experiment_contours.py
PYTHONPATH=scripts .venv/bin/python -m unittest discover -s tests -v
```

The default output in `build/issue3/results/` includes JSON, drawings, GF, logs, SVG, UFOs and the designspace. Use `--output` to change directories. Regeneration leaves reviewed snapshots in `experiments/contours/` untouched.

Separate tests cover GF opcodes with known negative coordinates, a rectangle round trip through rasterization and Potrace preserving origin and scale, and reconstruction of a known ring preserving topology and area. Regenerate the inventory and reconstruction and verify original checksums.

## Next steps

Extend shared landmarks to H, n, e and a. Inspect serifs, terminals and conditional branches, reducing nodes where possible. Verify intermediate original optical sizes, reading samples and metrics before adding axes. This pilot establishes controlled reconstruction and initial interpolation. A universal converter and the weight and grade axes remain outside its scope.

## References

- [MetaPost manual](https://tug.ctan.org/systems/doc/metapost/mpman.pdf), appendix on mfplain and METAFONT differences
- [TeX FAQ on tracing METAFONT](https://texfaq.org/FAQ-textrace)
- [UFO 3 specification](https://unifiedfontobject.org/versions/ufo3/)
- [Knuth License on CTAN](https://ctan.org/license/knuth) and notices preserved with the original sources
