# Script studies at 10 TeX pt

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
