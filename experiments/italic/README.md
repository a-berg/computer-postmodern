# Text italic · 0.4 development

[Issue #13](https://github.com/a-berg/computer-postmodern/issues/13) · [CM reference](reference.pdf) · [Roman and italic proofs](italic.pdf) · [Audit](audit.json)

![Roman and true italic at grade 140](compare.png)

## Family decision

Ship Roman and Text Italic as separate variable faces in one family. Use the same optical size, weight and grade tags. The test family is Computer Postmodern Test. The italic default is named Italic, with a Bold Italic instance at 700. Match by family, italic style flag and weight. In the Typst smoke test, emphasis embedded the Italic face alongside Regular.

The CM references show a single-storey italic a, descending f, a different g and a more cursive z. The upright and italic outlines fail direct FontTools interpolation for all six sampled letters a g f j y z. Seven common glyphs even have different contour counts. A continuous slant would miss these structural changes. A discrete ital-axis design would need alternate glyph sets and feature switching. Separate faces preserve the drawings and let applications request italic directly.

Use the original text italic slope 0.25 (about 14.04 degrees to the right) with a 4:1 caret. The CM Slanted Roman reference uses 1/6 and retains upright construction. Defer the optional oblique beyond 1.0 to avoid a second competing emphasis style.

## Prototype scope

CM provides cmti7 through cmti10 and cmti12 plus cmbxti10. Transfer the normalized 10 pt weight differences to renamed drivers for the other bold sizes. Reuse 7 pt below 7 and 12 pt above 12. The 5 pt ligature cutoff is shared with Roman. The 48 masters include both weights and three grade anchors. Existing test family names are temporary.

The italic accents follow the original sloped mark drawings. Capital anchors move right with the rise. The f ligatures need extra protection near the top join as grade increases. Measure maximum-grade collisions at anchors and intermediate positions, then apply common corrections across grades. Check actual ink intersections using a shared inverse shear. The prototype covers the 0.2.1 text repertoire. Family-wide feature integration follows in #14.

## Reproduction

After the [Roman figures build](../figures/README.md#reproduction), run these commands from the repository root with the same Python environment and pdfLaTeX.

```sh
python3 scripts/build_italic.py
python3 scripts/space_italic.py
python3 scripts/check_italic.py
python3 scripts/proof_italic.py
pdflatex -halt-on-error -output-directory build/italic experiments/italic/reference.tex
pdftoppm -scale-to 860 -png build/italic/italic.pdf build/italic/p
```

Use the spaced font under build/italic/spaced. The file one level above is an intermediate build. See [source notices](../../sources/upstream/computer-modern/PROVENANCE.md) and [OFL](../../OFL.txt).
