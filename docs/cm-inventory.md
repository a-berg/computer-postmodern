# Initial Computer Modern inventory

[Issue #1](https://github.com/a-berg/computer-postmodern/issues/1) examines the unmodified files in `sources/upstream/computer-modern/mf/`. Their [original terms](../sources/upstream/computer-modern/PROVENANCE.md) still apply.

## Selected designs

| Group | Drivers | Purpose |
| --- | --- | --- |
| Regular Roman | `cmr5`, `cmr6`, `cmr7`, `cmr8`, `cmr9`, `cmr10`, `cmr12`, `cmr17` | Eight optical references at the sizes declared in the files. |
| Unextended bold | `cmb10` | Primary weight reference against the 10 pt regular. Its metrics change with weight. |
| Extended bold | `cmbx5`, `cmbx6`, `cmbx7`, `cmbx8`, `cmbx9`, `cmbx10`, `cmbx12` | Study optical changes in bold and separate weight from expansion. These are comparison designs. |

Start with cmr5, cmr10, cmr17, cmb10 and cmbx10. Use the other sizes to check interpolation. Extrapolating cmb10 or horizontally compressing BX to approximate B needs independent validation. **cmr17 declares 17.28 TeX pt** despite the rounded filename.

## Units and normalization

Most dimensions use multiples of `1/36pt#`, some use `pt#` directly. The `#` suffix marks resolution-independent dimensions before rasterization. The inventory preserves the source expression, line, exact fraction in TeX points and `1000 × dimension / font_size`. This common scale leaves the final UPM open. The TFM quad (`font_quad`) is a spacing parameter that can vary by design.

In `plain.mf`, a point is 1/72.27 inch. OpenType optical size uses 1/72 inch. The JSON records the physical conversion `pt_OT = pt_TeX × 72/72.27`. At this stage the choice between physical coordinates and documented nominal labels was still open.

## Parameter map

All 16 files share **48 dimensions** and the `roman.mf` driver. The extractor records scalar and Boolean expressions literally without running METAFONT.

| Group | Parameters | What to inspect |
| --- | --- | --- |
| Width and fitting | `u#`, `width_adj#`, `serif_fit#`, `cap_serif_fit#`, `letter_fit#` | Horizontal construction, sidebearings, advances and paragraph color. |
| Heights and depths | `body_height#`, `asc_height#`, `cap_height#`, `fig_height#`, `x_height#`, `math_axis#`, `bar_height#`, `comma_depth#`, `desc_depth#` | Vertical proportions, the crossbar of e and the relationship between figures and letters. |
| Strokes, curves and terminals | `crisp#`, `tiny#`, `fine#`, `thin_join#`, `hair#`, `stem#`, `curve#`, `ess#`, `flare#`, `dot_size#`, `cap_hair#`, `cap_stem#`, `cap_curve#`, `cap_ess#`, `rule_thickness#` | Contrast, stem and curve thickness, dots, terminals and fine details. |
| Serifs and corrections | `dish#`, `bracket#`, `jut#`, `cap_jut#`, `beak_jut#`, `beak#`, `vair#`, `notch_cut#`, `bar#`, `slab#`, `cap_bar#`, `cap_band#`, `cap_notch_cut#`, `serif_drop#`, `stem_corr#`, `vair_corr#`, `apex_corr#` | Serifs, transitions, bars, joins and local adjustments independent of overall weight. |
| Overshoot | `o#`, `apex_o#` | Curves and vertices in combination with output mode corrections. |

Unitless parameters include `superness`, `superpull` and `beak_darkness` for curves and serifs, `fudge` for selected strokes, `hefty` for construction branches and `ligs` for ligature coverage. Style and spacing depend on `slant`, `serifs`, `monospace`, `variant_g` and `math_fitting`. Some choices are discrete.

## Findings

See the [generated table](data/cm-summary.md) and [full inventory](data/cm-parameters.json).

- For cmr5, cmr10 and cmr17, normalized stem/hair values are 88.889/41.667, 69.444/25 and 53.048/17.683. Small designs are relatively heavier, especially in the hairlines. Scaling cmr10 uniformly loses this effect.
- Across those designs, `u#` falls from 69.444 to 55.556 to 52.244. `letter_fit#` goes from 27.778 to 0 to −5.787. Width and fitting vary alongside contrast.
- Regular x-height stays at 430.556 through cmr12 and reaches about 430.491 in cmr17. The source offers little support for varying x-height to simulate optical size.
- cmb10 and cmbx10 share `stem#=41/36pt#`, `hair#=17/36pt#` and `curve#=46/36pt#`. They differ in `u#`, `width_adj#`, `cap_serif_fit#` and `cap_jut#`.
- Relative to cmr10, cmb10 also changes x-height, bar position, serifs, overshoot and curve parameters. Weight requires design compensation beyond stem thickening.

## Why grade needs independent metrics

Several source expressions affect advances even at constant `u#`.

- `romanl.mf:142` constructs e from `7.25u# + max(.75u#, .5curve#)`. Increasing curve thickness can change the advance.
- `romanl.mf:16` changes the fit of a when `hair# + .5stem# > 1.5u#`. Interpolation can cross this threshold and abruptly change spacing and construction.
- `romanu.mf:218–220` combines `13u# + width_adj#` with `cap_serif_fit#` on both sides of H.
- `cmbase.mf:468–476` uses `normal_adjust_fit` to modify `charwd` through `2letter_fit#` and side adjustments.
- `roman.mf` derives space, quad and kerning from `u#` and `letter_fit#`. `romlig.mf` adds ligatures and f kerning. cmr5 uses `ligs=1`, while the other regulars use `ligs=2`. Substitution behavior changes discretely.

At fixed optical size and weight, grade must preserve positioning and total advance. Inspect counters, collisions and sidebearings separately. Each weight gets its own spacing.

The device correction `blacker` operates in pixels when converting some dimensions. Output also depends on `fillin` and `o_correction`. These settings neither define a resolution-independent grade axis nor establish a single historical appearance for printed CM.

## METAFONT verification

All 16 original drivers ran at 2601.72 dpi (36 pixels per TeX point) with `blacker=0`, `fillin=0`, `o_correction=1`, `proofing=0` and `fontmaking=1`. Logs confirmed that the repository sources loaded. FontTools read the TFMs. Advances below include METAFONT/TFM quantization and are rounded to three decimals per 1000 design units.

| Reference | H | O | a | e | n |
| --- | ---: | ---: | ---: | ---: | ---: |
| cmr5 | 980.573 | 1027.796 | 680.567 | 611.120 | 750.012 |
| cmr10 | 750.002 | 777.781 | 500.002 | 444.446 | 555.557 |
| cmr17 | 693.315 | 719.837 | 458.618 | 406.375 | 510.862 |
| cmb10 | 783.336 | 750.003 | 486.113 | 466.667 | 555.557 |
| cmbx10 | 899.996 | 863.884 | 559.024 | 527.081 | 638.885 |

At 10 pt the bold retains the advance of n but changes e, a and H. The [full measurements and environment](data/cm-reference-metrics.json) cover source metrics only.

## Reproduction

The inventory needs only Python 3 and the standard library.

```sh
python3 scripts/inventory_cm.py
python3 scripts/inventory_cm.py --check
```

Measurements also require METAFONT with `plain.mf` and FontTools. The reference environment used METAFONT 2.71828182 (TeX Live 2026) and FontTools 4.62.1.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-research.txt
.venv/bin/python scripts/measure_cm.py
```

Binaries go into a temporary directory. `MFINPUTS` puts the repository originals first. The script leaves the MF files untouched. METAFONT and `plain.mf` are external dependencies.

## Questions for subsequent experiments

Use the [reduced repertoire and test plan](prototype-tests.md) to investigate compatible reconstruction across METAFONT branches, independent grade metrics, counter limits, B versus BX width, rounding and pixel constants at higher resolutions. Determine optical mapping, ranges, masters, defaults and ligature policy experimentally. Preserve upstream notices and the project OFL when preparing derivatives.

## Sources

- `sources/upstream/computer-modern/mf/README` on units, optical sizes and families.
- The 16 drivers, `roman.mf`, `romanl.mf`, `romanu.mf`, `romlig.mf` and `cmbase.mf`. The JSON includes driver line numbers and hashes.
- TeX Live’s `plain.mf` definitions of `fix_units`, `define_blacker_pixels` and `proof`, and device correction comments in `modes.mf`.
- [OpenType optical size](https://learn.microsoft.com/en-us/typography/opentype/spec/dvaraxistag_opsz) and [weight](https://learn.microsoft.com/en-us/typography/opentype/spec/dvaraxistag_wght).
- [Google Fonts Axis Registry grade](https://github.com/google/fonts/blob/main/axisregistry/Lib/axisregistry/data/grade.textproto). GRAD is a custom Google Fonts axis outside the OpenType registered axis set.
