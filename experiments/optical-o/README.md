# Optical size pilot · lowercase o

Run `python3 scripts/optical_o.py` from the repository root with the
[contour dependencies](../../requirements-contours.txt), MF and Potrace.
The two variable TTFs, editable cubic UFOs, overlay and measurements go
to `build/optical-o/`. These are research files derived from Knuth's
Computer Modern. See the [upstream notice](../contours/NOTICE.md).

![Three and eight optical masters](comparison.png)

Use all eight Roman designs as provisional anchors. The default is cmr10.
The pilot uses nominal TeX sizes 5 through 17.28 directly as opsz coordinates.
This preserves the original design labels while testing interpolation.
The final mapping to application point sizes remains open.

The three-master control uses 5, 10 and 17.28 with linear interpolation.
Only this control holds out 6, 7, 8, 9 and 12. At 8 the right stem extends
well beyond the original, with advance error +40.9924 per 1000 and ink
intersection over union 60.51%. At 12 the same model reaches 96.69%.
This rules out this particular linear model. Fewer masters with nonlinear
mapping remain untested.

With eight masters the mismatched stems largely disappear. Ink overlap
ranges from 98.80% to 99.37% and absolute advance error stays within
0.119 per 1000, consistent with rounding at 4000 UPM. This measures
reconstruction at known designs. It cannot establish fidelity between them.

Each ring uses 12 cubic segments (previously 32) fitted at 2048 ppem.
Convert masters jointly to quadratics, compile, reopen and instantiate
before measuring against fresh 1536 ppem MF rasters at the same origin
and TFM widths. The script checks clipping, master overlap (98.5% pilot
regression floor), rounding and two contours after simplification at
65 evenly spaced locations per font plus all reference sizes.
See [measurements](results.json). Review other glyphs and reading sizes
before generalizing this choice.
