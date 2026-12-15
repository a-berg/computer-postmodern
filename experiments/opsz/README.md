# Computer Postmodern variable Roman · optical size

![Hamburgerfontsiv at equal size across eight instances](optical-word.png)

The [issue #4](https://github.com/a-berg/computer-postmodern/issues/4) prototype includes the [46 selected characters](../../specimens/prototype.json) and .notdef. Labels indicate the TeX design. Each row uses 105 pixels per em.

## Design choices

Keep all eight originals as anchors for piecewise linear interpolation. The [three-master pilot](../optical-o/README.md) added about 41 per 1000 to the advance of o at 8 pt. The default cmr10 also anchors the weight study. The endpoints match available designs to avoid extrapolation. Roman instance names include the TeX size. To preserve physical size in applications using 72 points per inch, use `opsz = TeX size × 72 / 72.27`. The cmr17 design size is 17.28 TeX pt.

| Instance | opsz | Median IoU | Minimum | Proofs |
|---|---:|---:|---:|---|
| Roman 5 | 4.98132 | 99.09% | 97.29% | [Shape](compare-5.png) · [Reading](reading-5.png) |
| Roman 6 | 5.97758 | 99.09% | 98.25% | [Shape](compare-6.png) · [Reading](reading-6.png) |
| Roman 7 | 6.97385 | 98.84% | 96.73% | [Shape](compare-7.png) · [Reading](reading-7.png) |
| Roman 8 | 7.97011 | 99.16% | 97.50% | [Shape](compare-8.png) · [Reading](reading-8.png) |
| Roman 9 | 8.96638 | 98.95% | 97.25% | [Shape](compare-9.png) · [Reading](reading-9.png) |
| **Roman 10** | **9.96264** | 99.00% | 97.80% | [Shape](compare-10.png) · [Reading](reading-10.png) |
| Roman 12 | 11.95517 | 99.01% | 97.62% | [Shape](compare-12.png) · [Reading](reading-12.png) |
| Roman 17.28 | 17.21544 | 98.74% | 97.74% | [Shape](compare-17.28.png) · [Reading](reading-17.28.png) |

## Reproduction

Tested on Linux with Python 3.14, METAFONT 2.71828182 (TeX Live 2026), Potrace 1.16 and Cairo. Building pycairo also requires Cairo development headers and pkg-config. Run from the repository root in an isolated Python environment.

```sh
(cd sources/upstream/computer-modern && sha256sum -c SHA256SUMS)
python3 -m pip install -r requirements-contours.txt
python3 scripts/build_opsz.py
python3 scripts/check_opsz.py
PYTHONPATH=scripts python3 -m unittest discover -s tests -v
```

The output in `build/opsz/` includes eight editable UFO 3 masters, CPM.designspace, ComputerPostmodern-Optical.ttf and specimens in proofs/. Copy masters before editing because the build regenerates them. This experimental single-axis binary has no hinting. Git tracks proofs and measurements. The original designs are by D. E. Knuth. Derivatives have distinct names and retain the [source notices](../../sources/upstream/computer-modern/PROVENANCE.md) and [experimental attribution](../contours/NOTICE.md).

## Method and review

1. Neutral METAFONT produces GF bitmaps at 2048 ppem and TFM metrics. The sheets confirm matching CM slots for the 45 visible characters in this subset. Space uses SPACE. Potrace extracts contours. Discard fragments of at most two square units on a 1000-unit scale, observed in y.
2. Sort rings by area and the dots of the colon by height. Circular correlation aligns positions and tangents. Match sharp turns cyclically to cmr10 and subdivide curves jointly according to the worst fit across eight masters. Fit TrueType quadratics directly, retaining straight lines where sufficient. The fitting target of 0.55 per 1000 does not bound error against MF.
3. Enlarged inspection initially revealed pointed serifs between masters in H and n. Cyclic correspondence replaced local corner searches. H dropped from 190 to 154 points and n from 105 to 96. Regression checks count 20 and 12 sharp turns respectively. The [first 15 glyphs](transition-0.png), [second group](transition-1.png) and [last group](transition-2.png) show all anchors and seven midpoints at fixed scale. Flat ends, m and n shoulders, the eye of e, the g link and the opening of a survive interpolation. Diagonals and narrow counters in A and 4 stay continuous. Minor tracing irregularities remain at high magnification.
4. FontTools checks UFO compatibility. Reopen the TTF and inspect 58 positions including midpoints from default to each limit. Closure, winding, minimum area, coincident segment endpoints and ring counts after simplification all passed. Finite sampling cannot exclude every defect.
5. [Measurements](audit.json) use 4000 UPM. HarfBuzz 15.0.0 with kern enabled and liga/clig disabled compared 368 advances and 16,200 visible pairs with TFM. Maximum errors per 1000 rounded upward were 0.165 for advance and 0.123 for kerning. FreeType via Pillow also checked named instances. Prefer `set_variation_by_name` because `set_variation_by_axes` truncated fractional coordinates in the tested version.
6. The 360 overlays use fresh MF output at 1536 ppem and unantialiased Cairo with a common origin. Black shows shared ink, red MF only and blue prototype only. The 7 pt comma has the lowest intersection over union. Its terminal and descent survive with visible edge discrepancies under magnification. Small designs are wider, sturdier and lower in contrast. Larger designs have finer serifs and crossbars.
7. The A4 sheets were reviewed on screen at 300 dpi. Print at actual size. Each pair shows CM with TFM positioning above the prototype with HarfBuzz advances, using high-resolution masks reduced with Lanczos. The original rhythm holds in minimum, AVA, To and Hamburgerfontsiv. Tight f combinations without ligatures remain integration checks. Physical printing, weight and grade were outside this experiment.
