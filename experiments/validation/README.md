# Private review matrix

[Checksums and names](candidate.json) · [Test grid](matrix.json) · [Character gaps](delivery.json) · [Rebuild guide](../../docs/validation.md)

The 15 binaries are development samples. The checks verify behavior in these files. The project still needs feedback on language conventions, the full Greek and Cyrillic designs and release approval.

## Formats and functions

| Output | Files | Locations per file | Evidence |
| --- | ---: | ---: | --- |
| Text variable TTF | 2 | 630 | Regular and Italic, 18 optical coordinates × five weights × seven grades |
| Text variable WOFF2 | 2 | 630 | Decode and compare shaped glyph IDs, advances and offsets with TTF |
| Text static TTF | 8 | 1 | Four styles at each of grades 0 and 140, compared with the corresponding variable coordinates |
| Math variable TTF | 1 | 176 | Every integer grade, double-struck and both Fraktur alphabets |
| Math static TTF | 2 | 1 | Static and Book, compared with variable math |

The [shaping check](../../scripts/check_matrix.py) runs before local packaging against the pinned binary hashes. All 2,528 text locations exercise substitutions for 30 small capitals through both smcp and c2sc. It checks distinct glyph IDs and a shorter small A, kerning toggles, all five f ligatures with and without liga, lining and old-style figures, proportional and tabular digits, fractions, superiors, inferiors and case punctuation. At optical sizes up to 5 OpenType points the standard ligatures remain off. They activate at 5.01. The kerning sample grows from weight 400 to 700 at every tested size. At a fixed weight and optical size the shaped runs agree across grades.

The math inventory matches the [939-character map](../math-core/coverage.json). The 178 math locations each shape 62 double-struck characters, 52 Fraktur letters and 52 bold Fraktur letters. All 166 are distinct, with stable advances across grades. See [assemblies](../assemblies/README.md) for engine tests and [multilingual documents](../multilingual/README.md) for adjacent text.

## Language status

The counts include common punctuation, spaces, digits and combining marks. A positive count for a pilot language in the combined text fonts does not imply alphabet coverage. All twelve reader reviews are pending.

| Language | In every text file | Current scope |
| --- | ---: | --- |
| English | 86/86 | Latin |
| Spanish | 105/105 | Latin |
| Galician | 105/105 | Latin |
| Catalan | 111/111 | Latin |
| Basque | 94/94 | Latin |
| Portuguese | 122/122 | Latin |
| French | 124/124 | Latin |
| Italian | 109/109 | Latin |
| German | 97/97 | Latin |
| Modern Greek | 37/108 | Separate pilot |
| Russian | 36/104 | Separate pilot |
| Ukrainian | 36/105 | Separate pilot |

Use the [offline reader studies](../../docs/languages.md#offline-studies) to record observations. Do not mark the language complete from the character counts alone. Native Windows and macOS checks and physical print remain pending. The [Linux browser trial](firefox.png) covers Firefox.
