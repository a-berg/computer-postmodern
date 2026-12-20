# Latin proof set · 0.5 development

[Issue #16](https://github.com/a-berg/computer-postmodern/issues/16) · [Six proof pages](latin.pdf) · [Review plan](../../docs/languages.md) · [Language samples](../../docs/data/languages.json)

These tests cover the nine Latin targets in the approved language manifest. Each 0.490 face has 182 encoded characters and 333 glyphs. Native-reader review is pending. The development build remains separate from the 0.4 test family.

## Sources and choices

* Use the original CM Roman and text italic programs for ß, æ and œ. The CM uppercase and small-cap programs provide Æ and Œ at the corresponding heights. Match the two counters of æ by horizontal position across masters. Their area order changes in Bold Extended.
* The CM accent program provides the cedilla. Reuse its existing grave and circumflex drawings as zero-advance marks. The bottom anchor joins ç and Ç. Above the baseline, capitals and small caps move their accents along the italic slope. None of the selected Latin letters needs two stacked accents. Greek tests will cover that additional case.
* The capital ẞ is a new provisional drawing with an angular shoulder and open lower terminal. Both sharp S inputs use two small S forms in small caps, following the original CM convention. A client can uppercase ß to SS or supply ẞ explicitly.
* Use pair spacing for Catalan l·l and L·L, including small caps. Keep the middle dot available in untagged text. French narrow no-break space has 55% of the normal space width. The ordinal indicators use raised reduced letters. Low quotes use lowered CM quotes.
* Correct high-grade ink collisions by varying kerning with optical size and weight only. Check both endpoints and intermediate coordinates. Keep the same corrections at every grade.

## Reproduction

Complete the [family build](../family/README.md) first. Run the scripts from the repository root in order. The spacing pass applies the reviewed tables in this directory to the UFOs. Each row alternates 400 and 700 for each ascending optical master. For a fresh measurement, run the spacing pass with `--remeasure` immediately after the unspaced build and review the resulting tables under `build/latin/`.

```sh
python3 scripts/build_latin.py
python3 scripts/space_latin.py
python3 scripts/check_latin.py
python3 scripts/check_latin_pairs.py
python3 scripts/proof_latin.py
```

The two variable files and reports are under `build/latin/`. The text tests run the passages with their language tags, in upper and lower case, all four small-cap modes and canonical compositions. A separate font copy removes new precomposed letters from the character map to exercise mark attachment directly. Each face has 560 text coordinates. The stress set adds 10,633 character pairs in four modes at 80 maximum-grade coordinates per face.

## Reader log

Use the [review record](../../docs/languages.md#review-record) for each language. Priorities include the German capital sharp S and quotes, Catalan middle dot, Portuguese and French cedilla, French ligature letters, Italian accent direction, and spacing next to f. No reader sign-offs have been collected.
