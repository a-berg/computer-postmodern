# Roman 0.110 · GRAD from 0 to +175

![Comparison with CM and MLModern](grade-10.png)

Optical sizes · [5](grade-5.png) · [6](grade-6.png) · [7](grade-7.png) · [8](grade-8.png) · [9](grade-9.png) · [10](grade-10.png) · [12](grade-12.png) · [17.28](grade-17.28.png) · [Small bold](weight-grade-5.png)

The usual range is 0 to +140. The font defaults to 0. The extension to +175 offers extra density. The 16 masters at +140 preserve the [approved trial](../grade/README.md). Another 16 masters define the upper endpoint. At +175 a chord half-length of 375 smooths the shoulder of r to avoid a crossing in the 12 pt bold. H, I and T retain 130 to preserve serifs.

At 10 pt and weight 400, the [comparison string](comparison.json) gains 36.65% ink at +140 and 45.62% at +175 relative to 0. MLModern gains 35.98%. The method measures area at fixed layout as in the previous trial. To regenerate the sheets, run `python scripts/compare_grade.py` after [building](../../docs/prototype.md) with `~/Downloads/mlmodern.zip` available. Only the comparison needs this ZIP.

The [results](results.json) cover 16 optical positions, five weights and seven grades. Outline checks inspect individual glyphs. Separate checks of adjacent letters with ligatures disabled show contact in fl even at grade zero and in ff, fi and fl in some bold designs. At 17.28 pt and weight 700, ff overlaps at +175. CM metrics are preserved. Ligature support remains open.
