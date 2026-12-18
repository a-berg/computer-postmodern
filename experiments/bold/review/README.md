# Roman 0.2.1 · Typst review

[Issue #26](https://github.com/a-berg/computer-postmodern/issues/26) · [Three-page A4 proof](review.pdf) · [Optical sizes and interpolation](../display/display.pdf)

![English and Spanish at GRAD 140](screen.png)

## Reading the comparison

Each page pairs 0.2 above 0.2.1 at one grade (0, 140 or 175). Compare headings and the bold phrases within each paragraph. The type size changes from 11 pt in the body to 18 pt in headings. Both use the 10 TeX pt optical design. The footer sample uses 14.4 pt. The labels use Libertinus Serif and the samples disable fallback.

At this column width, the English lines stay intact. The wider bold phrase in Spanish moves “aún” to line two and changes the next two breaks. Both versions use four lines. Changing only grade preserves every measured word box in the sample area. The wider heading and the more open counters in Bold Extended support keeping the approved cmbx design at weight 700. The author requested tighter spacing in fí and approved the corrected sample. Physical printing has not been tested.

## Spanish kerning

[Accented pairs at grades 0, 140 and 175](accents.pdf) shows the 133 pairs with a nonzero adjustment at any optical or weight anchor, each at weights 400 and 700. The header includes fí as a zero-kerning control. The original 0.2 build remains available for comparison.

The old fí inherited the clearance needed between f and the dot on an unligated i. The dotless base under the acute does not require that adjustment. Removing it takes 280 units off the bold 10 pt advance of Bibliografía. The unaccented fi ligature and the unligated f/i pair retain their own spacing.

The other 119 inherited pairs keep the underlying Roman spacing. Fourteen additional pairs receive clearance during the text build. In particular, keep the adjustments before V, W and Y after í to protect the acute. The audit covers 2,212 plain pairs involving accented letters plus 140 cases involving ligature sequences per location. It checks both Unicode normalization forms, outline contacts and fixed placement across grades. These checks cover the project's Spanish repertoire and sampled axis grid.

## Reproduction

Use the [Roman build environment](../../text/README.md#reproduction), Typst 0.15.0 and Poppler. From the repository root run

```sh
CPM_BOLD=cmb sh scripts/roman_02.sh
CPM_BOLD=cmbx sh scripts/roman_02.sh
python3 scripts/review_bold.py
```

With both fonts already built, only the last step is needed for the Typst comparison. It creates 12 static instances with distinct family names in build/review/fonts, compiles the project samples, verifies the embedded faces, compares word text and coordinates below the page header and renders page two. The outputs are build/review/review.pdf and build/review/screen.png. The PNG is a screen preview of the PDF.

The [0.2 audit](../../text/audit.json) and [0.2.1 audit](../display/audit.json) exercise the variable fonts directly. Each covers 560 axis locations and 6,720 paragraph layouts, including separate checks with ligatures enabled and disabled. A version change may reflow text. At each fixed weight and optical size the grade axis must preserve placement and line breaks.
