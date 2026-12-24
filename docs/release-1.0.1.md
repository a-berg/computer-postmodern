# Computer Postmodern 1.0.1

## Math grade correction · #41

Math Book and Math Axis now darken relations, operators, arrows and extensible symbols consistently with the surrounding mathematics. If you have 1.0 installed, replace only these two TTF files and restart your applications. Their internal revision is 1.001. The other 13 files retain revision 1.000 and are byte-identical to 1.0.

All 1,333 inked glyphs gained outline area across seven grade samples. Advances were unchanged at all 176 integer grades. Typst and LuaLaTeX passed the 19 assembly checks. Engine-drawn rules such as fraction bars and radical overbars retain their original thickness.

The family supports English, Spanish, Galician, Catalan, Basque, Portuguese, French, Italian and German. Roman and Italic include true small caps, ligatures, kerning and editorial figures. The separate OpenType math family includes Greek symbols, double-struck and Fraktur. Greek and Cyrillic prose are outside 1.0.

## Choosing fonts

| Family | Files | Use |
| --- | --- | --- |
| Computer Postmodern | Fonts/Variable | Install Regular and Italic together for optical size, weight and grade. |
| Computer Postmodern G0 | Fonts/G0 | Four static styles with the original light color. |
| Computer Postmodern G140 | Fonts/G140 | Four static styles for darker reading text. |
| Computer Postmodern Math Static or Book | Fonts/Math | Pair Static with G0 and Book with G140. |
| Computer Postmodern Math Axis | Fonts/Math | Experimental variable math grade. Check application support before use. |
| Computer Postmodern | Fonts/Web | The two WOFF2 files are for web use. |

All 13 TTF files have unique PostScript names. Install only the families needed. The grade-zero and darker static sets use the same 10 TeX point design. Their family names are distinct so they can coexist.

Weight spans 400–700 and changes character advances. Grade spans 0–175 with fixed advances at each weight and optical size. Start with grades 0 and 140. The optical axis spans 4.98132–17.21544 OpenType points, corresponding to 5–17.28 TeX points. Standard f ligatures are suppressed through optical size 5.

## Using the package

Extract the ZIP before installing the TTF files. Select the new family names in existing RC1 documents. Open Latin.pdf for a nine-language proof or Web.html for offline grade comparisons. From Examples/G0 or Examples/G140 run the following to reproduce the mixed samples.

```sh
typst compile --ignore-system-fonts --font-path ../../Fonts sample.typ typst.pdf
lualatex -jobname=lua sample.tex
```

Linux rendering and rasterized print proofs were tested. Native-reader feedback, Windows and macOS testing and physical print review remain pending. Prefer the static math pairs for consistent layout across applications.

## Verification and source

Run `sha256sum -c SHA256SUMS` in the extracted folder before rebuilding examples. REVISION identifies the source commit for tag v1.0.1. In that checkout follow docs/validation.md through rendering, then run `python3 scripts/check_math_core.py` and `python3 scripts/release.py` in the validation environment. The build compares all 15 files with the pinned 1.0.1 manifest and checks installation and mixed samples.

Adrián Berges's original contributions are under the SIL Open Font License 1.1 with the Reserved Font Name Computer Postmodern. Retain OFL.txt and all notices under sources/upstream for Donald E. Knuth's Computer Modern, the MetaPost macro and the American Mathematical Society fonts. See CHANGELOG.md for the design history.
