# Family selection · 0.4 development

[Issue #14](https://github.com/a-berg/computer-postmodern/issues/14) · [Typst PDF](styles.pdf) · [Browser specimen](styles.html)

![Firefox with synthesis disabled, grade 0 and 140](browser.png)

## Two ways to test the family

Use one directory at a time. Both builds share the family name Computer Postmodern Test.

* **Variable** contains Regular and Italic. Each face covers weights 400–700 and grades 0–175 with the same optical size coordinates. Firefox selects the bold designs via CSS weight. The specimen disables synthetic styling and automatic optical sizing to isolate the grade change.
* **Static** contains Regular, Bold, Italic and Bold Italic at 10 TeX pt and grade 0. These files let applications select all four designs without variable weight support. Typst embedded all four PostScript names in the PDF, including nested bold emphasis.

## Italic design

The [text italic](../italic/README.md) supplies the dimensions, original slope and lining digits. Run the Computer Modern small-cap and old-style numeral programs with those parameters, retaining the cmcsc10 small-cap ratios. The optical endpoints follow the italic text policy of 7 and 12 TeX pt. The acute corners of old-style 2 and 7 need a single clean join where the traced path doubles back. Move the anchor of a raised small-cap mark along the slope. Reserve clearance before the euro in figure runs and after accented small-cap I before a straight apostrophe at every grade.

Both faces cover 130 Unicode characters and 260 glyphs. Use smcp for lowercase, c2sc for capitals and both for all small caps. The five f ligatures follow the text policy and stay off at 5 TeX pt. Lining tabular digits are the default. Old-style and proportional figures combine independently, including with small caps. Fractions, superiors, inferiors and case punctuation follow the [Roman policy](../figures/README.md).

## Reproduction

Complete the [italic build](../italic/README.md#reproduction), then run from the project root.

```sh
python3 scripts/build_family.py
python3 scripts/check_family.py
typst compile --ignore-system-fonts --font-path build/family/static experiments/family/styles.typ build/family/styles.pdf
pdffonts build/family/styles.pdf
mkdir -p build/family/firefox
firefox --headless --no-remote --profile "$PWD/build/family/firefox" --window-size 1100,850 --screenshot "$PWD/build/family/browser.png" "file://$PWD/experiments/family/styles.html"
```

The six reports cover text, small caps and figures separately for each face. Each run samples 16 optical positions, five weights and seven grades. Checks include glyph substitution, decomposition, ink intersections, contour counts and grade-invariant shaping. The test corpus is finite. Visual review remains necessary for new combinations and new languages.
