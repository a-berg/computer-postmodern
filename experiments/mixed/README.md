# Mixed text and mathematics · 0.6 review

[Issue #20](https://github.com/a-berg/computer-postmodern/issues/20) · [Measurements](audit.json) · [Math features and limits](../math-core/README.md)

| Engine | Reference | Grade 0 | Grade 140 |
| --- | --- | --- | --- |
| pdfLaTeX | [Computer Modern](cm.pdf) | | |
| LuaLaTeX | | [Regular](lua-0.pdf) | [Book](lua-140.pdf) |
| Typst | | [Regular](typst-0.pdf) | [Book](typst-140.pdf) |

The public regression document combines Spanish, English, French, German and Galician. It uses four text styles, inline variables, fractions, root signs, a summation and stretchy parentheses. The CM reference uses pdfLaTeX with the default CM family. Compare the same TeX source under LuaLaTeX. The Typst document uses its own paragraph layout and the same mathematical examples. Final script acceptance and reader review remain open under #17.

[Multilingual proofs](../multilingual/README.md) extend the comparison to all nine Latin passages and the separate Greek and Cyrillic studies.

## Baselines and spacing

The table gives 10 pt box measurements from the two TeX engines. In the JSON each triple records width, height above baseline and depth below baseline, in TeX points.

| Measurement | CM | CPM |
| --- | ---: | ---: |
| Axis height | 2.50000 | 2.50000 |
| Fraction rule | 0.39998 | 0.40000 |
| Width of a + b | 21.79968 | 21.79933 |
| Width of x with a subscript and superscript | 10.20140 | 10.20149 |
| Width of displayed integral and limits | 14.48615 | 14.48650 |
| Total height of displayed sum and limits | 29.54175 | 25.73898 |

CPM uses 70% and 50% script sizes with dedicated CM designs for digits and math italic Latin. The sum takes less vertical space than classical CM. Keep that difference visible for review. Assembly shapes and operator limits are also exercised in the [core study](../math-core/README.md).

The same grade-independent control-point extrema are retained through interpolation. The math audit checks advances and vertical bounds for every glyph at all 176 integer grades. Otherwise an engine can cross a delimiter-size threshold and change equation width despite constant individual advances. The two Typst proofs have identical extracted word origins. The LuaLaTeX proofs retain the measured formula boxes. Across the mixed paragraph, word origins differ by up to 0.03 PDF points horizontally and 0.529 vertically. Both engines embed only the expected families. These are sample results, with no universal guarantee of identical layout.

## Local use

After the [core build](../math-core/README.md#reproduction), run `python3 scripts/review_mixed.py` from the project root. Requirements include pdfLaTeX with CM and amsmath, LuaLaTeX with unicode-math, Typst and Poppler.

Use either `build/mixed/G0` or `build/mixed/G140` as a project-local font directory. The two sets share text family names. Keep them separate. The script generates the four static faces of Computer Postmodern Test at 10 TeX pt and pairs them with CPM Math Static or CPM Math Book. In Typst pass the selected directory with `--font-path` and explicitly style math.equation as in [review.typ](review.typ). For LuaLaTeX use the local paths and filenames in [review.tex](review.tex) with mathfile set to CPMMathStatic or CPMMathBook. These are development builds. A separate complete math family may still be necessary for symbols outside the coverage map.

The project accepts these self-contained examples for regression testing. They contain no private documents. Native Greek and Cyrillic review and broader platform testing remain pending.

## Optional grade-stable LuaLaTeX example

[Grade 0](stable-0.pdf) · [Grade 140](stable-140.pdf) · [Page content comparison](stable.json)

Ordinary prose and mixed documents exercise different spacing decisions. In the 10 pt example the italic phrase “media cuadrática” advances 73.72754 TeX pt at either grade. At its right edge the automatic italic correction adds 0.30 pt at grade 0 and 0.33 pt at grade 140. The title height and the depth of the last line before a display can also influence the next baseline.

The optional mode in [review.tex](review.tex) uses a zero-width title rule, struts next to the displays and a fixed 0.03 em correction after this phrase. That value is specific to the ending and size in this proof. Avoid applying it indiscriminately to other italic endings. Use the same files and local directories as above and define stablegrade before loading the sample.

```sh
lualatex -halt-on-error -jobname=stable '\def\stablegrade{1}\def\mathfile{CPMMathBook}\input{review.tex}'
```

Run `python3 scripts/check_grade_layout.py` after the hinting trial with qpdf installed. All 165 words remain in reading order. Both pages have the same decoded content stream, including all 80 text matrices and the drawing commands for rules. Embedded font programs still differ. Poppler reports up to 0.086077 PDF points of vertical difference in its word boxes despite identical positioning commands. Bounding boxes alone cannot establish baseline movement. The default example remains unchanged for comparison.
