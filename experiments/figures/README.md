# Roman 0.3 · Editorial features

[Issue #12](https://github.com/a-berg/computer-postmodern/issues/12) · [Five-page A4 specimen](figures.pdf) · [Audit](audit.json) · [Typst example](../../specimens/figures.typ)

![Regular editorial settings at grade 140](figures.png)

## Figure choices

The original 0.2.1 text font uses the lining figures from romand.mf. The ten advances match at every master. The default remains lining and tabular for tables, prices and TeX compatibility. The 0.3 test build has 130 encoded characters and 260 glyphs, including the small capitals. Choose one height and one width. The choices apply independently of the case features.

| Height and width | OpenType tags | Use |
| --- | --- | --- |
| Lining tabular | lnum, tnum | Default, aligned columns |
| Lining proportional | lnum, pnum | Headings |
| Oldstyle tabular | onum, tnum | Columns in running text |
| Oldstyle proportional | onum, pnum | Prose and small capitals |

The original olddig.mf draws oldstyle figures with the current Roman parameters. Small 0, 1 and 2 sit at x-height, 6 and 8 rise, and 3, 4, 5, 7 and 9 descend. Proportional settings centre the outlines in individual widths. At the 10 pt regular, 1 advances 1,740 units and 4 advances 2,080 against the tabular 2,000. The reduced forms use a smaller optical design selected at each anchor.

## Other features

- Use `frac` on an isolated integer fraction such as 17/32. Both the ordinary slash between digits and the fraction slash U+2044 are supported. Select only the fraction in a mixed number, date or expression. Chained divisions, decimals and automatic parsing of signed fractions are outside scope.
- `numr` and `dnom` select numerator and denominator digits separately. `sups` and `subs` cover digits, plus, hyphen-minus and parentheses. Use one vertical position per run. These are editorial forms. Mathematical layout and script alphabets belong to the math milestone.
- `case` raises parentheses, square brackets, braces, hyphens, en and em dashes, guillemets and inverted Spanish punctuation for full capitals. It does not change the case of letters. Leave it off for mixed-case paragraphs.
- `smcp` and `c2sc` retain the [small-cap behavior](../smallcaps/README.md). Select oldstyle separately. Avoid enabling opposing height, width or position settings together.

## Reproduction

Use the [Roman environment](../text/README.md#reproduction), Poppler and Typst. Skip the first two commands when the complete small-cap masters are available.

```sh
CPM_BOLD=cmbx sh scripts/roman_02.sh
python3 scripts/build_caps.py
python3 scripts/build_figures.py
python3 scripts/check_figures.py
python3 scripts/proof_figures.py
typst compile --font-path build/figures specimens/figures.typ build/figures/sample.pdf
pdftoppm -scale-to 1100 -png -singlefile -f 2 build/figures/figures.pdf build/figures/figures
```

The audit exercises 560 locations. It compares advances and offsets across grades, tests tabular columns and feature combinations, and checks contacts among digit pairs, fractions, selected numeric punctuation and capitals. Pages 1–3 compare grade 0, 140 and 175. Pages 4–5 test fractions, vertical positions and punctuation at both weights. The test family remains unhinted. Keep other builds of the same family outside the Typst search path.
