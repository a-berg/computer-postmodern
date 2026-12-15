# Computer Postmodern Test 0.110

[Issue #6](https://github.com/a-berg/computer-postmodern/issues/6) · [Repertoire](../specimens/prototype.json) · [Specimens and measurements](../experiments/grade175/README.md)

## Build from a clean checkout

The reference Linux environment used Python 3.14.7, METAFONT 2.71828182 (TeX Live 2026 with the mf base), Potrace 1.16, Cairo 1.18.4 and FreeType 2.14.3. Building pycairo requires Cairo and Python headers, a C compiler and pkg-config. Direct Python dependencies are pinned in [requirements-contours.txt](../requirements-contours.txt) and [requirements-research.txt](../requirements-research.txt).

Run from the repository root.

```sh
set -e
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-contours.txt
(cd sources/upstream/computer-modern && sha256sum -c SHA256SUMS)
export PYTHONPATH="$PWD/scripts"
python -m unittest discover -s tests
python scripts/build_weight.py
python scripts/check_prototype.py
python scripts/check_weight.py
python scripts/proof_weight.py
cp specimens/review.html OFL.txt sources/upstream/computer-modern/PROVENANCE.md build/weight/
```

Open `build/weight/review.html` in Firefox with `ComputerPostmodern-Test.ttf` beside it. The page loads the font locally without installation. The first two rows stay at grades 0 and +140. The adjustable third row starts at +175. A vertical rule marks the end of the word, set at twice the paragraph size. The optical control converts TeX points to OpenType points using 72/72.27 with automatic optical sizing disabled.

The file `build/weight/CPM.designspace` lists 48 editable UFO 3 masters. Back them up before editing. Run `python scripts/build_weight.py --from-ufo` to preserve edits and repeat the validation steps. Without that flag the script regenerates the masters from METAFONT. The scripts and parameters in Git define the reference sources. Build products stay local.

## Verification

The full METAFONT build and recompilation from UFOs yielded the same SHA-256 using the installed dependencies in the reference environment. Installation on a second system remains untested.

```
54f23df704b4cd80962deb3c22736b8d089e26af7767471da8553110bceb37b1
```

- Variable TrueType, 4000 UPM, 46 characters plus .notdef. Optical size spans 4.98132–17.21544 with default 9.96264. Weight spans 400–700 and grade spans 0–175, both defaulting to their minimum.
- `check_prototype.py` checks tables, names, coverage, ranges and checksums. FreeType rendered all 45 visible characters in variable and static instances at 27 positions. This detects empty glyphs without requiring pixel equality.
- `check_weight.py` verified 48 masters and [560 positions](../experiments/grade175/results.json). At each optical size and weight, seven grades preserved advances, kerned positions and wrapping in 12, 24 and 36 em boxes. In Firefox 157.0 at a 10 TeX pt design, weight 400 and enlarged 36 pt size, the word measured 375.20 px at grades 0, +140 and +175.
- Overlays of [cmr10](../experiments/weight/cmr10.png) and [cmb10](../experiments/weight/cmb10.png) retain H serifs and g counters with small edge differences. Minimum glyph ink overlap at 10 pt was 97.80% and 98.40% respectively.
- Inspect the aperture of e in [small bold](../experiments/grade175/weight-grade-5.png) and hairlines at [17.28 pt](../experiments/grade175/grade-17.28.png). Only the 10 pt bold comes directly from cmb10. The other seven extrapolate that weight change. Grade is experimental. Hinting, ligatures and physical print checks remain outstanding. See [layout limitations](../experiments/grade175/README.md).

For comparison, the earlier weight study includes [5 pt](../experiments/weight/weight-grade-5.png) and [17.28 pt](../experiments/weight/weight-grade-17.28.png) specimens with the original grade range.

## Attribution and scope

[Donald E. Knuth’s originals](../sources/upstream/computer-modern/PROVENANCE.md) retain their notices and conditions. Experimental drivers use `cpmheavy*.mf`. The UFOs and generated family have distinct names under the [renaming condition](https://ctan.org/license/knuth). Preserve notices when sharing editable files. No LM, NCM or MLModern files are incorporated.

Original contributions, including UFO and TTF files, use [OFL 1.1](../OFL.txt) with Computer Postmodern as the Reserved Font Name. Include OFL.txt and PROVENANCE.md with copies. The TTF name table identifies the author, source and license. This is a local review build.
