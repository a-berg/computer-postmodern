# Roman 0.2 · Bilingual reading proofs

[Issue #10](https://github.com/a-berg/computer-postmodern/issues/10) · [A4 proof](reading.pdf) · [Layout audit](audit.json) · [Pair adjustments](spacing.json)

![Firefox reading proof at grades zero and 140](screen.png)

## Review

Compare the rhythm of the two languages at grades 0, 140 and 175. In the interactive proof the first row stays at 0. The second reports whether the first words of the browser lines match. Try automatic line height alongside the default 135%. Optical size is independent of the display size. Use the ligature toggle to check both settings. The Firefox screenshot uses the initial settings.

Print the four A4 pages at actual size. The paragraphs use vector outlines shaped by HarfBuzz at 7, 10 and 17.28 TeX points converted to physical PostScript points. Page 3 shows bold. Page 4 uses shorter excerpts. Each page ends with an enlarged spacing line at maximum grade. The proof uses fixed 135% line height. We reviewed the rendered PDF on screen. The project author approved the screen review. Physical printing remains unverified.

The 7 pt design takes more horizontal space and its counters look tighter at +175. At 10 pt the added density is easier to compare across adjacent lines. The 17.28 pt design has finer crossbars and more contrast. The ascender and descender still clear accented capitals. The OS/2 cap height and x-height come from the tops of H and x at grade zero (2733 and 1723 units at the default location). MVAR follows optical size and weight while keeping these heights fixed across grades. This lets Typst use cap height for the top edge of text.

At optical sizes up to 5 PostScript points, including the 5 TeX pt master, GSUB FeatureVariations replaces liga with an empty lookup list. The five f sequences stay separate even with liga enabled. Above that boundary the usual liga control applies. The audit checks both sides of the cutoff.

The bold reference is Knuth’s unextended cmb10. At the 10 TeX pt design, “Bibliografía” advances 20,288 units at weight 400 and 20,611 at 700 across all tested grades. The difference is intentionally modest.

## Spacing decisions

Keep the existing advances and sidebearings. The corrections target specific pairs where a projecting stroke meets its neighbor. Negative horizontal gaps can be intentional, as with AV. Test actual outline intersections before changing kerning. In the 10 pt regular, AV retains −444 units, To and Tó retain −333, and Tu changes from −333 to −285. The f overhang requires another 187 units before b. Units are 1/4000 em.

The table contains 106 pairs. Each row lists added kern values in increasing order of optical design (5, 6, 7, 8, 9, 10, 12, 17.28), regular then bold within each size. Measure the 0.140 source at maximum grade, search for clearance and add 44 units where a contact occurs. The first pass left 85 contacts at intermediate locations, all involving T followed by r, u, ú or ü. Add another 48 units at the 7–10 pt anchors for those four pairs. Repeat each correction unchanged at all grade masters. This can leave extra white space at low grade, particularly after f. Kerning must be enabled.

## Regression scope

- 129 Unicode entries, 135 glyphs and 48 source masters. Across 560 locations the audit checks all 132 visible glyphs for ink, vertical bounds and stable contour counts after simplification. Four currency signs use intentional overlapping strokes.
- At each location, test 6,996 unligated letter and punctuation pairs plus 853 sequences involving ligatures. The English and Spanish paragraphs and spacing samples run with liga both on and off. No positive-area intersections were found in the final sampled runs.
- Compare glyph IDs, advances and offsets exactly across grades at each optical size, weight and ligature setting. Shape both Spanish normalization forms. Compare complete lines after greedy space-based wrapping at 18, 26 and 38 em, giving 6,720 paragraph layouts. All comparisons passed. Switching ligatures, weight or optical size may reflow text.
- The audit records kern and signed horizontal bounding-box gap for selected pairs, with ligatures off, at regular weight. Sampling cannot exclude every intermediate defect. The prototype is unhinted. Browser hyphenation, justification, arbitrary mark stacks and printer behavior are outside the automated tests.

## Reproduction

Use the [prototype system dependencies](../../docs/prototype.md) and run from the repository root in an isolated Python environment. Back up hand edits under build/ first. The script regenerates every stage from CM to the text candidate.

```sh
python3 -m pip install -r requirements-text.txt
sh scripts/roman_02.sh
```

With a built 0.140 tree the last stage alone uses

```sh
python3 scripts/build_text.py
python3 scripts/check_text.py
python3 scripts/proof_text.py
```

Open build/text/text.html adjacent to ComputerPostmodern-Test.ttf. The HTML embeds [the sample texts](../../specimens/text.json) during generation. The PDF, audit, spacing data, designspace and UFOs are in the same folder. Capture the HTML separately in Firefox for the screen snapshot. Two builds from the same 0.140 sources reproduced the TTF SHA-256 in audit.json. The candidate retains the internal test family name. Avoid installing multiple test revisions simultaneously. See the [original notices](../../sources/upstream/computer-modern/PROVENANCE.md) and [OFL](../../OFL.txt).
