# Roman 0.3 · Small capitals

[Issue #11](https://github.com/a-berg/computer-postmodern/issues/11) · [Five-page proof](smallcaps.pdf) · [Grid audit](audit.json) · [Approved pilot](../caps/README.md)

![Roman with small capitals at grade 140](grade.png)

## Design

The 26 Latin letters and seven Spanish accented forms use dedicated small-cap glyphs. Enable `smcp` to replace lowercase letters, `c2sc` for uppercase, or both for a uniform line. The first three pages compare these modes at reading size and in headings. The last two show the eight optical anchors in regular and bold at maximum grade.

Knuth’s cmcsc10 supplies the 10 pt regular. Other masters are CPM designs. Renamed drivers transfer each lower parameter relative to cmr10 onto the corresponding Roman or Bold Extended design. Spacing uses the cmcsc10 sidebearing allowance plus 80% of the parent letter fitting. A minimum hairline clears the METAFONT nib in J. The bold endpoint uses the 12 pt design through 17.28 pt. The original source files stay unchanged.

The METAFONT programs redraw the letters and supply TFM advances and kerns for small-cap pairs and full initials. Marks are raised by the difference between small H height and x-height. A longer smoothing radius protects B and M at high grades. The Q tail needs extra space before a lowercase j when only c2sc is active. This adjustment is constant across grades.

## Validation

Test all four settings at 560 locations. For the three active small-cap settings compare 6,996 letter and punctuation pairs per setting across grades and test for outline intersections. Test canonical decomposition and force mark attachment by temporarily omitting the precomposed Spanish characters from the test cmap. Check the five f sequences, contour counts and ink growth. The grid samples the design space and does not guarantee every possible intermediate position.

At the approved 10 pt regular design and grade zero, the 21 pilot forms retain their advances. The smallest measured intersection over union of filled outlines was 99.63%. The 48 masters also passed the FontTools interpolatability check for the 33 new glyphs.

## Reproduction

Use the [Roman build environment](../text/README.md#reproduction). Skip the first step if the corrected 0.2.1 text masters are available.

```sh
CPM_BOLD=cmbx sh scripts/roman_02.sh
python3 scripts/build_caps.py
python3 scripts/check_caps.py
python3 scripts/proof_smallcaps.py
pdftoppm -scale-to 1100 -png -singlefile -f 2 build/smallcaps/smallcaps.pdf build/smallcaps/grade
```

The test font, generated drivers, masters, designspace, report and proof are in build/smallcaps. The intermediate version is 0.290. It shares the test family name with earlier experiments. See [source notices](../../sources/upstream/computer-modern/PROVENANCE.md) and [OFL](../../OFL.txt).
