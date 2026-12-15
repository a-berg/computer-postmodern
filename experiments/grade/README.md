# Screen grade · +140 trial

[Issue #6](https://github.com/a-berg/computer-postmodern/issues/6) · [Measurements and test text](comparison.json)

![Comparison at 10 pt](grade-10.png)

Optical designs in TeX points · [5](grade-5.png) · [6](grade-6.png) · [7](grade-7.png) · [8](grade-8.png) · [9](grade-9.png) · [10](grade-10.png) · [12](grade-12.png) · [17.28](grade-17.28.png)

Review of 0.100 called for more density than +25. At weight 400 and 10 pt, ink area increased by 7.62% at the original +25, 36.65% in the +140 trial and 35.98% in MLModern relative to CPM 0. The trial differs from MLModern by less than 0.9% across all eight designs. The last two rows have similar color. CPM serifs become rounder. Inspect the H crossbar and m joins at high magnification. Total area cannot capture local ink distribution or establish perceptual equality.

All rows use CPM 0 advances and kerning with ligatures disabled. Rasterize at 500 px/em and reduce to 64 and 24 px/em to isolate shape. Measurements sum vector areas for every occurrence in the recorded string using 1000 units per em. Original CM uses METAFONT pixel counts at 500 px/em. The comparison excludes hinting and MLModern’s own spacing.

The trial starts from grade-zero UFOs. The displacement chord has a half-length of 320 at 4000 UPM, limited to 130 for H, I and T to preserve straight strokes. Intermediate grade interpolation changes. The +25 row represents 0.100. All 16 sizes × five weights × five grades (0, 25, 70, 105, 140) passed check_weight, including layout equality. Visual calibration covers regular only.

## Historical reproduction

Use revision `970bb54` for this experiment. The [current version](../grade175/README.md) integrates extended grade. After [building 0.100](../../docs/prototype.md) at that revision, run from the root in the same environment.

```sh
python scripts/grade_trial.py
python scripts/compare_grade.py
```

The archived revision labels the trial row and JSON key `Prueba +140`. The English snapshots use `Trial +140` with identical measurements and glyphs.

The first step builds and validates the experimental variable font in build/grade. It shares internal names with 0.100. Test locally without installing it. The second reads ~/Downloads/mlmodern.zip (MLModern 2.0a, Daniel Benjamin Miller and contributors, see the archive README) in memory to produce comparison sheets. CPM incorporates no MLModern files or outlines. The archive SHA-256 appears in comparison.json.
