# Computer Postmodern 1.0 RC1

**Private review candidate · 22 December 2026**
Open [the nine-page Latin proof](Latin-RC1.pdf) first. Use [the font inventory](fonts.json) to identify an exact file. This candidate has no release tag. Keep the files private.

## Choosing fonts

| Family | Files | Use |
| --- | --- | --- |
| Computer Postmodern RC1 | Fonts/Variable | Install Regular and Italic together for optical size, weight and grade. |
| Computer Postmodern RC1 G0 | Fonts/G0 | Four static styles with the original light color. |
| Computer Postmodern RC1 G140 | Fonts/G140 | Four static styles for darker reading text. |
| CPM Math RC1 Static or Book | Fonts/Math | Pair Static with G0 and Book with G140. |
| CPM Math RC1 Axis | Fonts/Math | Experimental variable math grade. Check application support before use. |
| Computer Postmodern RC1 | Fonts/Web | The two WOFF2 files are for web use. |

All 13 TTF files have unique PostScript names. Install only the families needed. Remove any older build of this same candidate before replacing it. The release string is 1.0 RC1. The numeric font revision is 0.991 so the final 1.000 can supersede it. The grade-zero and darker static sets use the same 10 TeX point design. Their family names are distinct so they can coexist.

Weight spans 400–700 and changes character advances. Grade spans 0–175 with fixed advances at each weight and optical size. Start with grades 0 and 140. The optical axis spans 4.98132–17.21544 OpenType points, corresponding to 5–17.28 TeX points. Standard f ligatures are suppressed through optical size 5.

## How to review the extracted package

1. Open Readers/index.html. Each of the nine pages uses the exact RC1 variable fonts and works offline. Save observations locally. Share feedback only with consent. A clean reading is useful too. Specify the grade, style, language variety and application.
2. Open Web.html. Compare the three grades in each group and read the paragraph test below the rows. The red rule should stay in place within a group.
3. Print Latin-RC1.pdf at actual size. The numbers at left are grades, and SC marks true small caps. The last three lines compare optical designs at a common display size.
4. Compare the PDFs under Examples/G0 and Examples/G140. To recreate them, run the following in either example directory. LuaLaTeX uses the optional stable-spacing sample, including the fixed correction after the italic phrase.

```sh
typst compile --ignore-system-fonts --font-path ../../Fonts sample.typ typst.pdf
lualatex -halt-on-error -jobname=lua sample.tex
```

The Latin proof covers English, Spanish, Galician, Catalan, Basque, Portuguese, French, Italian and German. Greek and Cyrillic prose are out of scope. Mathematical Greek, double-struck and regular and bold Fraktur remain included.

## Evidence and outstanding decisions

The RC1 conversion preserves every font table byte for byte except names, numeric revision and checksum adjustment. Each entry in fonts.json includes its audited input and output hashes. The technical Latin audit covers 560 coordinates in each style and 10,633 ordered pairs per style at 80 maximum-grade locations. The release still needs native reading feedback, Windows and macOS application results, a physical print check and explicit author approval. No automated test counts as reader approval.

## Reproduction and notices

In the archive, Source.zip contains the committed generators, upstream material and reference proofs. REVISION identifies the commit. The historical proofs and development files inside Source.zip use pre-candidate family names. Use the top-level Fonts folder for RC1 testing. Verify the extracted payload with `sha256sum -c SHA256SUMS` before recompiling any samples.

From a checkout of the recorded revision, follow docs/validation.md through the rendering phase. Then run the following with the same environment. Packaging uses Git and requires a clean tracked tree.

```sh
python3 scripts/rc1.py
python3 scripts/rc1_readers.py
python3 scripts/check_rc1.py
python3 scripts/package_rc1.py
```

Adrián Berges's original contributions are under the SIL Open Font License 1.1 with the Reserved Font Name Computer Postmodern. Retain OFL.txt and all notices under sources/upstream for Donald E. Knuth's Computer Modern, the MetaPost macro and the American Mathematical Society fonts. See CHANGELOG.md for the design history.
