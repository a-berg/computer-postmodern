# Roman 0.120 · Standard f ligatures

[Issue #7](https://github.com/a-berg/computer-postmodern/issues/7) · [Grid audit](audit.json) · [Source](../../scripts/build_ligatures.py)

![Original spacing, adjusted spacing and standard ligatures at four locations](proof.png)

The three rows in each group show the accepted 0.110 baseline, the new spacing with liga disabled and the new ligatures. At 17.28 TeX pt, weight 700 and grade 175 the two f forms now separate when unligated. With liga enabled the shared stroke follows CM. The 5 pt design retains its wide spacing and lower contrast.

## Sources and spacing

The build extends all 48 Roman UFOs with five unencoded glyphs. It traces Knuth’s romlig.mf slots 11–15 at 2048 ppem and uses TFM advances. The two counters of ffl are matched left to right because their areas can exchange order. Longer substitutions precede shorter ones in the liga feature.

Original cmr5 selects ligs=1 and omits these glyphs. The renamed cpmligfive drivers enable ligs=2 for the regular and derived bold at 5 pt to keep substitutions available throughout interpolation. These are experimental extensions. The [upstream files](../../sources/upstream/computer-modern/PROVENANCE.md) remain unchanged.

With kerning enabled, positive pair adjustments give unligated ff, fi and fl clearance at maximum grade. The CLEARANCE table records all changes per 1000 em units at 5, 6, 7, 8, 9, 10, 12 and 17.28 TeX pt. At 10 pt the regular adds 0, 0 and 42 respectively and bold adds 24, 70 and 92. These corrections vary by size and weight only. The ff ligature inherits the f adjustments before !, ? and ). Disabling both kern and liga can restore the original collisions.

## Verification

The 560 positions combine 16 optical sizes, five weights and seven grades. With liga off, the 0.110 baseline had 27 overlapping ff pairs, 261 fi and 474 fl. The new build had zero in that grid. The audit checks the five substitutions alone and in words, master compatibility, contour counts after simplification and increasing ink. HarfBuzz compares glyph IDs, advances, offsets and 12 em line wrapping across grades independently for each liga setting. Switching liga can change total advance. This finite sample covers the targeted pairs and words only.

## Reproduction

First [build the 0.110 sources](../../docs/prototype.md). In the same environment run

```sh
python scripts/build_ligatures.py
python scripts/check_ligatures.py
cp specimens/ligatures.html build/ligatures/
```

Open build/ligatures/ligatures.html beside ComputerPostmodern-Test.ttf. The development font shares internal names with 0.110. Preview locally without installing both. The build regenerates the UFOs in build/ligatures from build/weight. Back up manual edits first.

## Fidelity to the original designs

Run `python scripts/compare_ligatures.py` after building. The [measurements](cm-audit.json) compare the five shaped ligatures at grade zero against a fresh neutral METAFONT run at 1536 ppem. Reconstruction used 2048 ppem. The comparison preserves origins and scale. The [overlay](cm-overlay.png) shows shared ink in black, CM alone in red and CPM alone in blue.

The seven regular originals with f ligatures and cmb10 give 40 direct comparisons. Ink intersection over union ranges from 97.85% (cmr17 ffl) to 99.30%. The 97.5% regression floor leaves a small margin below the observed minimum. It does not imply pixel identity. Original cmr5 has no such ligatures. Other bold anchors and positive grades are experimental designs.

All 40 shaped advances match the nearest whole font unit to the original TFM value (4000 UPM). The largest absolute rounding error is 0.409 units or less. At 6 TeX pt the compiled fi and fl advances originally exceeded the rounded TFM by one unit because the optical variation deltas accumulate rounding error. The compiler compensates in memory at both weights and all grades while retaining the source metrics in the UFOs.
