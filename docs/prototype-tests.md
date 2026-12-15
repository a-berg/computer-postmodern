# Prototype repertoire and test plan

[Issue #2](https://github.com/a-berg/computer-postmodern/issues/2) builds on the [CM inventory](cm-inventory.md). The [optical size report](../experiments/opsz/README.md) includes tests and reading-size specimens.

## Initial repertoire

[specimens/prototype.json](../specimens/prototype.json) defines the repeatable test strings and **46 Unicode characters**. These include uppercase `HIOAVWTY`, lowercase `abefgilmnoprstuvxy`, ten digits, space and `.,:;!?()-`. The font also needs a `.notdef` glyph.

| Selection | Purpose |
| --- | --- |
| H, I, l, i, n, m | Stems, serifs, dots and spacing rhythm |
| O, o, e, a | Curves, overshoot, apertures and thickness-dependent advances |
| b, g, p, y | Ascenders, descenders, counters, links and vertical balance |
| A, V, W, T, Y, v, x | Diagonals, vertices, crossings and kerning pairs |
| f, r, s, t, u | Terminals, bars, shoulders and local thickness |
| 0–9 and punctuation | Figures, dots, commas, tall marks and parentheses |

Map characters explicitly. TeX slot numbers do not establish Unicode values. Construct space from the driver's space advance rather than assuming slot 32. Defer accents, ligature glyphs, mathematical symbols and the remaining alphabet. Use `ff`, `fi`, `fl`, `ffi` and `ffl` as collision checks with ligatures disabled. cmr5 has a different f-ligature repertoire from the other designs.

## Equal-size specimen

[optical-sizes-32pt.pdf](../specimens/reference/optical-sizes-32pt.pdf) sets “Hamburgerfontsiv” in cmr5, cmr6, cmr7, cmr8, cmr9, cmr10, cmr12 and cmr17 at **32 TeX pt**. The word motivated including b. This sheet isolates optical design. Separate tests compare the variable font and assess reading sizes.

The [plain TeX template](../specimens/optical-sizes.tex) uses `\nopagenumbers` and `\bye` without LaTeX document wrappers. Run the script to supply its configuration and auxiliary fonts.

```sh
python3 scripts/build_optical_specimen.py
python3 scripts/build_optical_specimen.py --text 'HHOOnnoo 0123456789' --size 24
```

The default output is `build/specimens/optical-sizes.pdf` with a JSON record. Use `--output` to change the path. The A4 sheet accepts up to 48 pt and rejects overlong lines. Shorten the sample or reduce the size. Input accepts unaccented Latin letters, digits, spaces and the punctuation listed by `--help`. TeX commands are excluded. Alternative samples may exceed the prototype’s coverage.

Use Python 3, `mf`, `gftopk` and `pdftex`. No additional Python packages are needed. Compile the eight originals at 1200 dpi with `blacker=0`, `fillin=0` and `o_correction=1`. Convert GF to PK for embedding as Type 3 under distinct names. Headings and labels may use system TeX fonts. The script checks source and PK loading to detect silent Type 1 substitution.

The [reference JSON](../specimens/reference/optical-sizes-32pt.json) records text, output size, original design sizes, hashes, resolution and versions. These high-resolution reference bitmaps preserve each CM design’s kerning and ligatures. Account for those differences in alternative strings. The original MF files remain unchanged.

## Specimens

1. **Equal scale.** Align original and prototype glyphs on a common baseline at normalized design size. Document scale and transforms for overlays or adjacent samples. Inspect proportions, serifs and curves.
2. **Reading size.** Set rows and blocks at the declared sizes of cmr5, cmr10 and cmr17, then add 6, 7, 8, 9 and 12. Document the TeX-to-application point conversion.
3. **Weight at 10 pt.** Compare regular and B. Use BX as an independent width reference without compressing it.
4. **Fixed layout.** Repeat identical text in equal-width boxes across grades at fixed optical size and weight. Positions and line breaks must remain unchanged.

For shape comparisons use neutral device corrections and state the resolution. Review reading samples on screen and in print when suitable outlines exist. Record the engine, resolution or scale, units, size, axes and shaping options.

## Axis sampling

For each axis sample both limits, the default and the midpoint of each nonempty interval between the default and an endpoint. Determine ranges experimentally. Use regular weight 400 and a neutral grade of 0 following the Google Fonts registry.

- Vary each axis separately with the others at default.
- Check metrics and outlines across the Cartesian product of sample positions.
- Review all corners, the center and transition rows visually. Increase sampling around defects.
- Include every mapped CM optical reference even when it falls outside the regular sampling grid.

## Acceptance criteria

| Area | Check |
| --- | --- |
| Coverage | All declared characters resolve without .notdef. Disable ligatures for initial comparisons. |
| Build | Rebuild from a clean checkout with documented commands and versions. |
| Structure | Require compatible masters, closed outlines and successful compilation and validation. Inspect winding changes, degenerate curves and unintended intersections. Allow intentional overlaps where appropriate. |
| Metrics | Normalize each anchor and its original by design size. Target an advance difference of at most 1 per 1000. Document intentional adjustments. Revisit this tolerance only if reference quantization requires greater precision. |
| Shape | Preserve proportions, contrast and character at anchors. Different rasterizers can produce different pixels. Show and assess reconstruction errors before expanding coverage. |
| opsz | Match original sizes and interpolate continuously without visible jumps or closed counters. |
| wght | Maintain coherent progression, counters and serifs. Check each weight’s own advances and spacing against CM. |
| GRAD advances | At each fixed optical size and weight require exact equality for every glyph under identical rounding. Allow only computational error up to `1e-6 em` in unrounded data. The CM fidelity tolerance does not apply here. |
| GRAD layout | Use identical engines and settings with kerning on and ligatures off. Compare glyph IDs, advances and offsets. Total advance including kerning must be identical at fixed size, weight and optical size. Check line and page breaks, collisions and visual sidebearings. |
| Combinations | Apply checks throughout the sample grid. Correct defects or limit the range before acceptance. |

Integration requires visual review with the project author. Defining criteria alone does not establish acceptance.

## Evidence

The inventory covers original metrics. The equal-size sheet was generated and reviewed for all eight designs. The [outline experiment](contour-experiment.md) examined five glyphs across four designs and reconstructed a compatible o. The optical prototype covered the repertoire before the [weight and grade study](../experiments/weight/README.md) extended testing to three axes. See the [integration report](prototype.md) for results and limitations.

## Axis references

- [OpenType optical size](https://learn.microsoft.com/en-us/typography/opentype/spec/dvaraxistag_opsz)
- [OpenType weight](https://learn.microsoft.com/en-us/typography/opentype/spec/dvaraxistag_wght)
- [Google Fonts Axis Registry grade](https://github.com/google/fonts/blob/main/axisregistry/Lib/axisregistry/data/grade.textproto)
