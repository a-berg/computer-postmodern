# Roman 0.2.1 prototype · Bold Extended

[Issue #25](https://github.com/a-berg/computer-postmodern/issues/25) · [LaTeX selection](selection.pdf) · [CPM interpolation and optical proofs](display.pdf) · [Layout audit](audit.json)

![LaTeX font selection at 17.28 TeX points](selection.png)

## Display sizes

At 17.28 TeX pt the standard LaTeX article class with OT1 Computer Modern selects cmr17 for regular and scales cmbx12 for default bold. An explicit request for series b selects cmb10. The labels above come from the actual font names reported by pdfLaTeX. See the [LaTeX font definitions](https://github.com/latex3/latex2e/blob/main/base/cmfonts.fdd).

The prototype uses the original cmbx5 through cmbx10 and cmbx12 for weight 700. It reuses cmbx12 at the final optical anchor, preserving the design and spacing through 17.28 TeX pt. The regular keeps cmr17. Intermediate weights interpolate between these endpoints. CPM varies continuously between optical anchors while LaTeX selects discrete designs. The 5 pt master still suppresses f ligatures. Its bold source has the standard OT1 slots for inverted punctuation, unlike cmr5.

## Verification

The full grid covers 560 locations and 6,720 paragraph layouts. At the 10 pt design, Bibliografía advances 20,288 units in regular and 23,312 in bold at all grades tested. At 12 and 17.28 pt the bold word advances 22,788 units. The test also compares shaped runs with all five ligatures enabled and disabled across the two upper anchors.

At weight 400 the project text samples produced identical glyph IDs, advances and offsets to 0.2 at each optical anchor at grade zero. The build refits contours jointly across masters, so this check does not imply byte-identical outlines. Across the bold anchors the largest measured advance difference against the source TFM for ASCII letters and digits was 1.40 units or less per 4,000. The five ligatures differed by less than half a unit.

## Reproduction

Use the [Roman build environment](../../text/README.md#reproduction) plus pdfLaTeX and Poppler. From the repository root run

```sh
CPM_BOLD=cmbx sh scripts/roman_02.sh
CPM_BOLD=cmbx python3 scripts/proof_display.py
pdflatex -halt-on-error -output-directory build/bx experiments/bold/display/selection.tex
pdftoppm -r 128 -png -singlefile build/bx/selection.pdf build/bx/selection
```

The prototype font and proofs are in build/bx/text. The default build still generates Roman 0.2 in build/text. Both use the same test family name. Compare them in separate viewers to avoid font selection conflicts.
