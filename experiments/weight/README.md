# Weight and grade in Computer Postmodern Roman

[Issue #5](https://github.com/a-berg/computer-postmodern/issues/5) · [Measurements](results.json) · [METAFONT and TFM comparisons](references.json)

![Weight and grade at 10 TeX pt](weight-grade-10.png)

Each group shows grades 0, 12.5 and 25 at a fixed weight. Five weights span 400–700. The [5 pt](weight-grade-5.png), [10 pt](weight-grade-10.png) and [17.28 pt](weight-grade-17.28.png) sheets enlarge all three designs at the same scale within each column. Titles give the optical design in TeX points. The columns use 77.5 and 56 pixels per em respectively, rounded to whole image pixels.

## Masters

![Original regular, bold and extended bold CM](originals.png)

Regular defaults to 400 and unextended bold uses 700. Both source designs exist at 10 pt. BX illustrates expansion. The [cmr10](cmr10.png) and [cmb10](cmb10.png) overlays show original-only ink in red, prototype-only ink in blue and shared ink in black.

In units of 1/36 TeX point, cmr10 to cmb10 increases the lowercase stem from 25 to 41, uppercase stem from 32 to 51, hairline from 9 to 17 and width adjustment from 0 to 10. The width unit stays at 20. Each master receives metrics and pairs from its own TFM. At 10 pt H advances from 3000 to 3133 units at 4000 UPM while o stays at 2000.

Keep the [eight optical designs](../opsz/README.md). At 10 pt use both originals directly. For the other seven bold designs, transfer the em-normalized dimensional differences between cmb10 and cmr10 to each regular design. Clamp at zero and preserve the optical design switches. The cpmheavy files represent experimental designs. Their measurements verify reconstruction of those derivatives. Only the 10 pt bold has a direct unextended original for comparison.

Joint tracing of the 16 base fonts uses monotonic alignment of positions and tangents against cmr10. This addresses mismatched serif corner counts, particularly in H, m, n and T. Fragments in y up to 40 square units on a 1000-unit scale are omitted. Preserve [Knuth’s original notices and terms](../../sources/upstream/computer-modern/PROVENANCE.md).

## Grade and layout

Grade 0 preserves the reconstructed drawing. The second master displaces points along an outward normal estimated from a control polygon chord, up to 8 units per side at 4000 UPM. This adds about 4 per 1000 to straight stem thickness. Positive grades darken text. An initial +50 trial produced crossings near joins in m, 6 and 9, so this experiment stopped at +25. Grade has no direct CM counterpart.

| Weight at 10 pt | Hamburgerfontsiv advance at 0 | +12.5 | +25 | Repertoire ink increase at +25 |
|---|---:|---:|---:|---:|
| 400 | 31267 | 31267 | 31267 | 7.43% |
| 550 | 31498 | 31498 | 31498 | 5.77% |
| 700 | 31726 | 31726 | 31726 | 4.74% |

Advances include kerning in font units (4000 UPM). Ink sums the area of each of the 45 visible glyphs once. Space completes the 46 characters. The font also includes .notdef.

## Validation and limits

- All 32 UFOs were compatible. Across 16 optical positions, five weights and three grades, checks covered winding, ring counts after simplification, H and n serifs and increasing ink per glyph with grade. Total area increased with weight. The openings of e and a, shoulders and figure counters survived visual review. Small bold has lower contrast. Display bold retains finer hairlines.
- HarfBuzz with kern enabled and liga/clig disabled compared positions, glyph IDs and advances exactly across prototype texts and all 2,025 visible pairs. Word wrapping in 12, 24 and 36 em boxes preserved every line across grades for all 80 size/weight combinations. The report retains line counts. HVAR and the GDEF variation store used by GPOS have no active grade regions. Horizontal gvar phantom points receive no grade displacements.
- A second MF raster at 1536 ppem checked tracing at 2048 ppem. Across all 16 bases, maximum absolute errors stayed below 0.168 per 1000 for advance and 0.123 for kerning. Minimum ink intersection over union for cmb10 was 98.40%.
- The tests sample a finite design space. Joint milestone review, physical printing and application testing were pending at this stage. The prototype has no hinting.

## Historical reproduction

Use revision `970bb54` for this study. The [current version](../grade175/README.md) includes extended grade. Follow the [optical size environment instructions](../opsz/README.md#reproduction) with requirements-contours.txt and run from the repository root.

```sh
python3 scripts/build_weight.py
python3 scripts/check_weight.py
python3 scripts/proof_weight.py
PYTHONPATH=scripts python3 -m unittest discover -s tests -v
```

The build regenerates ComputerPostmodern-Test.ttf, CPM.designspace, the UFOs listed in the designspace and proofs/ under build/weight. Copy masters before editing. Git tracks code and evidence. The binary is built locally.
