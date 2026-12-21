# Language review plan · 0.5 to 1.0

The author selected nine Latin languages, monotonic Modern Greek, Russian and Ukrainian for 1.0. The [manifest](data/languages.json) specifies a minimum editorial repertoire for each, with explicit Unicode scalars, canonical decompositions, original test passages and reader prompts. Every entry starts pending. An entry here records a target. A language claim requires the reader and technical checks below.

| Phase | Languages | Focus |
| --- | --- | --- |
| #16 · Extended Latin | English, Spanish, Galician, Catalan, Basque, Portuguese, French, Italian, German | Reuse the CM alphabet and mark model. Add independent letters, punctuation and localized spacing. |
| #17 · Greek | Modern Greek | Develop a continuous text alphabet including both sigmas, upright and cursive forms, accents and two-mark stacks. The uppercase math repertoire alone cannot typeset Greek prose. Polytonic text is outside this target. |
| #17 · Cyrillic | Russian, Ukrainian | Review conventional italic shapes and the shared alphabet. Give Ukrainian its own review including Ґ Є І Ї and apostrophes. Other Cyrillic conventions require separate review. |

## Reference and scope

Use the [Unicode CLDR 48 alphabetic data](https://www.unicode.org/cldr/charts/48/by_type/core_data.alphabetic_information.html) and [locale files](https://github.com/unicode-org/cldr/tree/release-48/common/main) as alphabet references. The project adds editorial characters, case pairs and decompositions with Python Unicode data. The lists are deliberately scoped. They make no promise of full Unicode blocks, historical spelling or every borrowed name.

Use the archived CM programs and the project's derived masters for proportions and original marks. Draw missing forms for this project. Record author, source, version, license and modifications before importing any further material. No external font outlines are approved by this plan. Reference specimens must identify edition, page and permitted use. Readers should supply examples they are free to share.

## Shaping decisions

- Test each passage with its BCP 47 tag and default language, in NFC and NFD, including uppercase, lowercase, small caps and mixed styles. Retain U+2010 alongside ASCII hyphen. Test nonbreaking spaces in line layout.
- For Catalan test l·l, L·L and their small caps. Prefer contextual spacing that also works with untagged text. Preserve an isolated middle dot. For French preserve œ, æ and a narrow no-break space. For German test both explicit ẞ and SS. Keep casing decisions with the client.
- For Greek check ΐ and ΰ as full decompositions and as a base with dialytika followed by tonos. Check language-aware capital conversion in the client. Never turn medial sigma into final sigma through kerning or glyph substitution.
- For Ukrainian test U+02BC and U+2019. Compare Russian and Ukrainian italics with their own readers. Introduce a language-specific [locl](https://learn.microsoft.com/en-us/typography/opentype/spec/features_ko#tag-locl) rule only for a documented shape difference. No unconditional language-specific substitutions have been approved.
- Require zero missing glyphs, mark clearance, stable advances across grade, consistent shapes under canonical equivalence and unclipped lines. Exercise the family grid, punctuation, figures, ligatures and all four linked styles.

## Review record

For each language, seek a fluent native reader before claiming support. Start with a short proof of representative letters and a paragraph at text size before expanding a new script. Include grades 0, 140 and 175, display and small optical sizes, and a print sample where available. Ask readers to flag misread letters, unusual joins, uneven color and unnatural text. Record the language, regional variety, reader consent or anonymous identifier, date, font hash, application, coordinates, sample, feedback, changes and retest outcome in the relevant issue. Track unresolved observations. Automatic tests cannot supply reader approval.

## Baseline

After the [family build](../experiments/family/README.md), run `python3 scripts/languages.py` from the project root. It regenerates the manifest and reports missing scalars separately for the two variable faces. Both 0.4 faces lack U+2010, even for the English and Spanish targets. This stricter check includes dedicated typographic punctuation.

## Offline studies

Run the rendering and pilots phases of [validation](validation.md) first. Then generate a local study for each target language and exercise the controls in a disposable Firefox profile.

```sh
python3 scripts/reader_study.py
python3 scripts/check_readers.py
```

Open `build/readers/index.html`. Each language page works independently and contains its own fonts and notices. The optional local ComputerPostmodern-readers.zip contains only those 12 pages and the index. It excludes observations. Keep the studies private until distribution is approved.

Read the middle size first, then compare the same passage in Regular, Bold, Italic and Bold Italic. The three rows vary only grade. Latin pages use the hinted variable builds and let you change optical design independently of display size. Greek, Russian and Ukrainian pages use the original unhinted static reader pilots at 10 TeX pt. Enlarging those samples does not change their design. Their repertoire is deliberately limited.

Record one observation per downloaded JSON file. Enter an anonymous reader ID, language variety, browser and OS, the observed grade, screen or paper, the word and what you read. Print comparison hides the form. The page has no submission server or automatic storage. Share feedback only with consent. A reviewer can identify the exact font from the recorded SHA-256 and compare all three hashes to the page. Store reader records outside the repository. Record subsequent changes and retest outcomes separately.

The automated test verifies the embedded file hashes and runs 144 synthetic observations across 12 languages, two styles, two weights and three grades. It intercepts the serialized record before the browser download and checks its contents. This does not test the OS download dialog or establish native reader acceptance.
