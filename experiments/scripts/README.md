# Script studies at 10 TeX pt

These studies are deferred beyond 1.0. See the [archived targets](../../docs/data/deferred-languages.json). The Russian drawings need a fresh comparison with NCM when work resumes. No changes were made to the pilot outlines.

## Modern Greek · [#27](https://github.com/a-berg/computer-postmodern/issues/27)

[Four-page reader proof](greek.pdf) · [Language plan](../../docs/languages.md)

The pilot runs the original CM greeku and greekl programs with cmr10, cmbx10, cmti10 and cmbxti10 parameters. The lowercase drawings originated in math. This experiment asks whether their proportions, terminals and whitespace work in a line of prose. The Latin O and o supply omicron. Capitals with common skeletons reuse the corresponding text designs.

For each style compare GRAD 0, 140 and 175. Read the small line first, then inspect the enlarged samples. Are σ and ς readily distinguished in κόσμος? Does the shape of the lambda or the weight of the gamma distract in γλώσσα? Check the stack over the iota in Μαΐου and the separation between tonos and dialytika in ΐ and ΰ. Record style, grade and any ambiguous word in the [reader log format](../../docs/languages.md#review-record).

The test builds 12 static samples. Each covers 35 pilot characters and all 1,225 ordered pairs. The tests check contact, NFC and NFD shaping, grade-independent positioning and mark-to-mark attachment after removing the precomposed vowels from a test copy. High-grade corrections are shared by all three grades. Only the 10 pt designs are under review. Native feedback, the remaining alphabet, Greek-aware uppercase behavior and full variable interpolation are pending.

After the [Latin build](../latin/README.md), use the same Python environment from the repository root.

```sh
python3 scripts/pilot_scripts.py
python3 scripts/proof_greek.py
```

All test fonts are local under `build/scripts/`. Keep the script studies separate from installed fonts.

## Cyrillic · [#28](https://github.com/a-berg/computer-postmodern/issues/28)

[Russian study](ru.pdf) · [Ukrainian study](uk.pdf)

The static studies test 40 Cyrillic letters and two apostrophes at 10 TeX pt. The same 1,764 ordered pairs are shaped with Russian and Ukrainian language tags in each of 12 samples. Tests cover NFC, NFD, forced mark positioning, line bounds, contacts and constant shaping across grades. Compare the enlarged words with the smaller last line.

CM supplies common text shapes and the breve. The pilot adapts small capitals at x-height, tests a reflected diagonal for И and a provisional mirrored R construction for я, and uses original drawings for the legs of л and д, the soft sign, and the Г and Ґ terminals. The Ukrainian є and Є add a crossbar to the corresponding open bowl. Italic д, и, п and т use cursive constructions. These are review proposals. The static samples retain overlapping components in some drawings and require another contour pass before interpolation.

* Russian readers should check the distinctive rhythm of дом, мир and текст in italic, the shape of г, the breve over й and the dots over ё.
* Ukrainian readers should check ґрати versus грати, the spacing between the two pairs of dots in її, and пʼять and сім’я with each apostrophe. Record feedback separately from the Russian study.

Run after the Latin build, independently of the Greek proof.

```sh
python3 scripts/pilot_cyrillic.py
python3 scripts/proof_cyrillic.py
```

Native reviews for both languages are pending. Full alphabet and axis work follows the initial review.
