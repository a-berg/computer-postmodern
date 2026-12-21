# Screen and print trial

View [Roman](Regular.png) and [italic](Italic.png) at one image pixel per screen pixel. The 7 ppem rows are stress tests. Fine counters are hard to distinguish at that size even with grid fitting. The default profile makes the Roman noticeably darker around 13 ppem. With natural fitting the light end stays closer to the original and the grade range remains useful.

Use natural instructions for text TTFs, both variable and static, and preserve those instructions in variable WOFF2. Apply after interpolation for static builds. Keep math unhinted pending an assembly-specific trial. The trial uses ttfautohint 1.8.4.16-eb64 with `-a nnn -x 0 -G 36 -r 36`. Keep source masters unhinted.

After [mixed review](../mixed/README.md), install freetype-py 2.5.1, ttfautohint-py 0.6.1 and brotli 1.2.1 into build/hint/tools and add that directory to PYTHONPATH. Run from the repository root with the text dependencies.

```sh
python3 scripts/hint_trial.py
python3 scripts/check_hint.py
python3 scripts/proof_hint.py
```

[Measured coverage](audit.json) sums grayscale ink in equivalent black pixels. Columns below follow GRAD 0, 70, 140 and 175 at 10 TeX pt, 13 ppem and weight 400.

| Roman | 0 | 70 | 140 | 175 |
|---|---:|---:|---:|---:|
| Unhinted |423|502|580|619|
| Default |466|536|601|635|
| Natural |437|512|583|619|

FreeType 2.13.2 uses grayscale and disables its automatic hinter for all rows. HarfBuzz supplies positions. The check compares shaping across grades and policies, tests rounded advances within each policy and requires increasing line ink across grades at 12 size combinations and three weights per face. A FontTools 4.62.1 WOFF2 round trip must reproduce the natural measurements. Bitmap visibility covers all encoded ink-bearing Latin glyphs at 27 locations per face.

Typst 0.15.0 embeds the four static styles with unhinted math. At 600 dpi Ghostscript 10.06.0 changed 25 pixels at grade 0 and 17 at 140 across a whole page after hinting. No word moved. This simulates print. Physical paper, native Windows and macOS renderers, browser-selected hinting, full Greek and Cyrillic and final math need separate review before release.

## Consistent static grades

Static text builds now pass the unhinted grade-zero font of the same style and weight as ttfautohint's reference (`-R`). This shares vertical alignment zones across grades while allowing the outlines to thicken. Variable builds already share instructions. Their policy is unchanged.

Run `python3 scripts/check_static_hint.py` after check_hint. For each of the nine Latin passages and all integer sizes from 7 to 40 ppem, compare the ratio of grade 140 ink to grade 0. [Measurements](static.json) list minimum, median and maximum. Shared zones reduced the spread in all four styles. For Roman the observed range fell from 1.2885–1.6073 to 1.3096–1.3969. Both policies preserved shaping and rounded advances in the sampled grades.

### Script pilots

After [building both studies](../scripts/README.md), run `python3 scripts/check_script_hint.py`. Compare [Greek](pilots/el.png), [Russian](pilots/ru.png) and [Ukrainian](pilots/uk.png) at native resolution. Rows show unhinted outlines, independent natural instructions and natural instructions with shared zones. The 10 TeX pt drawings are fixed throughout this trial.

[Results](pilots/audit.json) include 3,672 rendered lines. Independently fitted Ukrainian upright bold at 23 and 24 ppem lost a small amount of ink from grade 140 to 175. Shared zones restored strictly increasing line ink throughout the sampled range. Every sample preserved shaped positions, normalization and grade-independent rounded advances within each policy.

The 4,788 accent and letter comparisons at 7, 9, 11, 13, 16, 24 and 40 ppem measure absolute pixel differences. All test pairs produced distinct bitmaps. The smallest Greek differences at 7 ppem are below one equivalent black pixel. Only readers can establish whether these differences are legible. Retest once the remaining letters and variable masters exist.
