# Roman 0.140 · Spanish text

[Issue #9](https://github.com/a-berg/computer-postmodern/issues/9) · [Repertoire and samples](../../specimens/spanish.json) · [Audit](audit.json) · [Grade 0](spanish-0.png) · [Grade +175](spanish-175.png)

![Spanish at the optical and weight extremes with maximum grade](spanish-175.png)

## Build and preview

Complete the [core Roman build](../roman/README.md) first. Use the same environment from the repository root.

```sh
python scripts/build_spanish.py
python scripts/check_spanish.py
python scripts/proof_spanish.py
cp specimens/spanish.html build/spanish/
```

Open build/spanish/spanish.html next to ComputerPostmodern-Test.ttf. The 48 masters listed in CPM.designspace are regenerated on each build. Copy them before editing. The marks-* UFOs hold intermediate drawings. Use the local preview to avoid conflicts with earlier test fonts sharing the family name.

## Design

The 129 Unicode entries include 14 accented letters, inverted punctuation, guillemets, dotless i and three combining marks in addition to the 107 core characters. The five ligatures and .notdef bring the total to 135 glyphs.

The build traces [original CM sources](../../sources/upstream/computer-modern/PROVENANCE.md) at 2048 ppem. Dotless i, acute, dieresis and tilde come from decimal slots 16, 19, 127 and 126. Inverted exclamation and question marks use slots 14 and 15 at 5 TeX pt and 60 and 62 elsewhere. The guillemets are new paired chevrons based on the width of zero.

Zero-advance combining marks retain their original height above the baseline. UFO top anchors center them over the advance and raise them by 1060 units for capitals at 4000 UPM. Precomposed letters use TrueType components and inherit base kerning. The mark feature supports single marks on Spanish bases. The ccmp feature switches i to dotless i before these marks. Stacking several combining marks is outside this milestone.

The vertical metrics change from 3400/−1000 to 4100/−1100 for accent clearance. Applications using automatic line height may space lines farther apart. Compare versions at fixed leading when judging text color.

## Validation

At 560 locations the audit checks Spanish text with liga on and off, compares NFC and NFD glyphs and positions, rejects missing glyphs, verifies grade invariance and compares the earlier Roman samples with 0.130. A separate in-memory font without precomposed mappings forces mark attachment. Its centers deviate by at most one unit from half the advance. The smallest measured vertical gap in this test exceeds 105 units. All new glyphs fit the vertical metrics.

The two sheets render static instances of the variable font at both optical endpoints and weights 400 and 700, with grade 0 and +175. Each line is checked for clipping and identical NFC and NFD masks. Firefox was also used for visual review. Paragraph spacing and print validation continue in [issue #10](https://github.com/a-berg/computer-postmodern/issues/10).
