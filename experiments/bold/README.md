# Roman, Bold and Bold Extended

[Issue #24](https://github.com/a-berg/computer-postmodern/issues/24) · [Three-page A4 proof](bold.pdf) · [Measurements](metrics.csv)

![Original CM designs at 10 TeX pt](comparison.png)

See the [17.28 pt LaTeX comparison and CPM prototype](display/README.md) for the subsequent decision.

## Initial recommendation for review

Use the seven original Bold Extended designs as references for weight 700. At 10 TeX pt both bold designs specify a lowercase stem of 41/36 pt. The wider o and e of cmbx10 leave more room inside the letters. The advance of Hamburgefontsiv increases by 15.82% over cmr10 in cmbx10 and by 1.07% in cmb10. In the bilingual line the increases are 15.03% and 0.38%.

The word gains 12.03% at 5 pt and 16.13% at 8 pt with Bold Extended. A uniform horizontal stretch would also widen the stems. Preserve the individual designs and their kerning. For 17.28 pt, test transferring the normalized cmbx12 minus cmr12 parameter differences to cmr17 in a renamed driver. Compare the result with cmbx12 at the same display size and inspect interpolation. This would be a new CPM design. There is no original cmbx17.

## Reproduction

Use the [Roman build environment](../text/README.md#reproduction) with Poppler and Potrace. From the repository root run `python3 scripts/compare_bold.py`. Outputs go to `build/bold/`. The comparison leaves the 0.2 font unchanged.

Page 1 compares the 10 pt designs. Page 2 scales each optical design to 32 PostScript points. Page 3 uses the original TeX sizes on A4. Print at actual size. The proof traces METAFONT bitmaps at 1024 pixels per em. Measurements use the generated TFM advances, natural spaces and pair kerning before tracing. Percentages use the matching Roman size as denominator. The samples contain no f ligature sequences. The stem column uses the original design parameters in thousandths of the type size.
