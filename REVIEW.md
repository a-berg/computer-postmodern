# Computer Postmodern · private development review

**Status** · Unapproved development build. Keep separate from installed test revisions. The text files cover the Latin test repertoire. The Greek and Cyrillic PDFs are pilot studies. Their shapes are absent from the combined text fonts. See [release gates](docs/validation.md#release-gates) and [development history](CHANGELOG.md).

## Start here

Check the [format, feature and language matrix](experiments/validation/README.md) against the intended use before testing.

1. Compare the same [Typst page at grade 0](experiments/mixed/typst-0.pdf) and [grade 140](experiments/mixed/typst-140.pdf). Check the title, italic, fraction rules, scripts and parentheses.
2. Open the [web sample](specimens/validation.html) after extracting the archive. Within each group, the red rule should stand still as ink increases. Weight should move the rule across groups. Check the paragraph status below the rows for the result of 1,620 wrapping comparisons.
3. Review [Latin text](experiments/latin/latin.pdf), [the three script studies](experiments/scripts/README.md) and [math alphabets](experiments/math-core/alphabets.pdf). Record page, word, style, grade and any reading difficulty in the [reader log format](docs/languages.md#review-record).

## Files in the review archive

| Folder | Intended use |
| --- | --- |
| build/hint | Regular and Italic variable TTFs with natural hinting and their WOFF2 versions |
| build/hint/G0 or build/hint/G140 | Four static text styles at 10 TeX pt. Choose one directory per document. |
| build/math/core | CPM Math Static at grade 0, CPM Math Book at 140 and the experimental CPM Math Axis |
| scripts, sources, experiments | Editable generators, original source material, reviewed spacing data and proofs |
| experiments/validation | Binary fingerprints, language gaps and browser evidence |

Choose a single set of text fonts. Static directories share internal names with one another and the variable fonts. Use local font paths for document tests. On Linux, run these commands from the extracted directory.

```sh
sha256sum --quiet -c SHA256SUMS
typst compile --ignore-system-fonts --font-path build/hint/G140 --font-path build/math/core --input 'math=CPM Math Book' experiments/mixed/review.typ book.pdf
typst compile --ignore-system-fonts --font-path build/hint/G0 --font-path build/math/core --input 'math=CPM Math Static' experiments/mixed/review.typ regular.pdf
```

For LuaLaTeX, copy the four selected text TTFs, the matching static math TTF and experiments/mixed/review.tex into an empty folder. For Book, run the following command there.

```sh
lualatex -halt-on-error -jobname=book '\def\mathfile{CPMMathBook}\input{review.tex}'
```

For an optional LuaLaTeX comparison with identical page positioning instructions across both grades, see the [grade-stable example](experiments/mixed/README.md#optional-grade-stable-lualatex-example).

For the web, serve the two WOFF2 files from the same origin. Use the actual URLs relative to the stylesheet.

```css
@font-face {
  font-family: CPM;
  src: url("build/hint/Regular.woff2") format("woff2");
  font-weight: 400 700;
}
@font-face {
  font-family: CPM;
  src: url("build/hint/Italic.woff2") format("woff2");
  font-weight: 400 700;
  font-style: italic;
}
article {
  font-family: CPM, serif;
  font-optical-sizing: auto;
  font-variation-settings: "GRAD" 140;
  font-synthesis: none;
}
```

The text grade range is 0–175. Start with 0–140 for reading. At a fixed optical size and weight, grade preserves advances and kerning. Weight 400–700 changes spacing. The optical axis spans 5–17.28 TeX pt, about 4.98132–17.21544 OpenType points. Numeric selection of the math grade depends on the application.

## Sources and attribution

Use the [build instructions](docs/validation.md) in a separate clean copy to regenerate editable UFOs and designspaces. The original source programs and Python generators are authoritative. Rebuilding inside the review folder changes checksummed files. The archive records its Git revision in REVISION. The packaging script requires a Git checkout.

Adrián Berges designed the original contributions under the [SIL OFL 1.1](OFL.txt). Preserve the [Computer Modern notices](sources/upstream/computer-modern/PROVENANCE.md) for Donald E. Knuth's designs, the [MetaPost notice](sources/upstream/metapost/PROVENANCE.md) and the [American Mathematical Society notices](sources/upstream/amsfonts/PROVENANCE.md) and [AMSFonts license](sources/upstream/amsfonts/OFL.txt). Review all reserved names before distribution.

## Decisions still needed

Record native reader findings, rerun the mixed corpus and rendering checks after completing the scripts, check Windows, macOS and physical print, then request author review against the exact artifact hashes. No approval or publication is implied by this archive.
