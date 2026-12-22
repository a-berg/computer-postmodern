# Mixed-script development proofs

The 1.0 review uses only the Latin row. Greek and Cyrillic are archived post-1.0 experiments.

Each row combines a text sample with an inline expression. The four styles in order are upright, italic, bold and bold italic. Compare the same row across grades. Compare spacing within each engine. Different layout engines choose different operator spacing.

| Corpus | Typst 0 | Typst 140 | LuaLaTeX 0 | LuaLaTeX 140 |
| --- | --- | --- | --- | --- |
| Nine Latin languages | [Regular](Latin-typst-0.pdf) | [Book](Latin-typst-140.pdf) | [Regular](Latin-lua-0.pdf) | [Book](Latin-lua-140.pdf) |
| Modern Greek pilot | [Regular](Greek-typst-0.pdf) | [Book](Greek-typst-140.pdf) | [Regular](Greek-lua-0.pdf) | [Book](Greek-lua-140.pdf) |
| Russian and Ukrainian pilot | [Regular](Cyrillic-typst-0.pdf) | [Book](Cyrillic-typst-140.pdf) | [Regular](Cyrillic-lua-0.pdf) | [Book](Cyrillic-lua-140.pdf) |

All text faces use the 10 TeX pt design displayed at 11 PDF points. The Latin set uses the hinted static delivery files. The two other studies use separate unhinted pilot files for the forms awaiting [native review](../../docs/languages.md#offline-studies). Each folder isolates one set with its matching static math companion. The same test names are used across sets. These pages cannot establish support for switching scripts within one font.

[Results](audit.json) cover 336 rows across 12 pages. Each PDF embeds the four expected text faces and one math face. The checks cover input characters, page margins, row separation, font selection and text positions. Typst retained the same extracted positions in both grades. LuaLaTeX emitted byte-identical page instructions across grades for each group. Its extracted vertical word bounds differed by up to 0.077 PDF points.

After the [validation build](../../docs/validation.md), run `python3 scripts/check_multilingual_math.py` to recreate the comparison under build/multilingual. The rendering phase runs the Latin check. To reproduce the historical comparison, build both pilots first and pass `--pilots`. Replace pilot samples with the complete language passages after reader approval and integration. Preserve these proofs as controls.
