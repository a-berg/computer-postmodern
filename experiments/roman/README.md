# Roman 0.130 · Core character set

[Issue #8](https://github.com/a-berg/computer-postmodern/issues/8) · [Unicode manifest](../../specimens/roman.json) · [Fidelity results](fidelity.json) · [Grid audit](audit.json)

![Roman letters, punctuation and currency across four designs](roman.png)

This development build covers all 95 printable ASCII characters plus nonbreaking space, single and double typographic quotes, en and em dashes, ellipsis, cent, sterling, yen and euro. Its 107 Unicode entries, five unencoded ligatures and .notdef give 113 glyphs. Accented Spanish, combining marks and inverted punctuation are scheduled for [issue #9](https://github.com/a-berg/computer-postmodern/issues/9).

## Build and preview

Follow the [environment and 0.110 build instructions](../../docs/prototype.md) first. Then run from the project root.

```sh
python scripts/build_ligatures.py
python scripts/build_roman.py
python scripts/check_roman.py
python scripts/proof_roman.py
cp specimens/roman.html build/roman/
```

Open build/roman/roman.html in Firefox alongside ComputerPostmodern-Test.ttf. The font has the same internal family name as earlier test builds. Use the local preview to avoid installation conflicts. The build regenerates the 48 masters listed in build/roman/CPM.designspace. Files prefixed extra- are intermediate sources. Preserve edits before rebuilding.

## Mapping and design

The manifest records decimal CM slots separately from Unicode. Slot 34 supplies the closing double quote and 92 the opening double quote. The grave accent comes from slot 18. Slots 123 and 124 yield dashes. Straight quotes, braces and the vertical bar have separate drawings. The compiler builds cmap from the UFO Unicode assignments, leaving ligatures unencoded.

The added 46 CM characters use 2048 ppem outlines, TFM advances and pair positioning. The two halves of percent and paired quotation marks are ordered horizontally, and equal bars vertically. A longer smoothing chord keeps B and M joins open at high grade. The vertical dash construction follows comlig.mf using 0.61803 times x-height and the original vair thickness, avoiding rounding drift in thin display strokes.

The project supplies 14 additional visible characters and nonbreaking space. The ellipsis repeats the period, the reverse slash mirrors the slash and nonbreaking space inherits the space advance. The remaining marks use geometric constructions or Roman letterforms. The euro, cent and yen build on C, c and Y. Sterling uses a dedicated curve. The currency bars intentionally overlap other strokes. These experimental signs have no direct CM Roman counterparts in the comparison.

## Checks and limitations

The [independent comparison](fidelity.json) uses neutral MF at 1536 ppem, all eight original regular sizes and the unexpanded 10 pt bold at grade zero. Across 414 comparisons, median ink intersection over union is 98.92%. The minimum is 95.64% for the 7 pt closing double quote. The lowest new letter score is 97.31% for M at 12 pt. Maximum advance error is below 0.308 per 1000. Newly mapped nonzero kern pairs match the rounded TFM values at those anchors.

The grid samples 16 optical positions, five weights and seven grades. Tests check the manifest, UFO compatibility, space metrics, increasing ink, contour counts after simplification and HarfBuzz shaping with ligatures on and off. The four currency designs with overlapping strokes are excluded from the simplified contour count check. Original regression strings must retain the advances and offsets of 0.120. Full paragraph spacing review and print proofs remain part of [issue #10](https://github.com/a-berg/computer-postmodern/issues/10).
