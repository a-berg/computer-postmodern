# CM math companion · feasibility study

[Issue #18](https://github.com/a-berg/computer-postmodern/issues/18) · [Source inventory](inventory.json) · [Engine measurements](audit.json)

| Engine | Static grade 0 | Static grade 140 | Variable default | Variable named Book |
| --- | --- | --- | --- | --- |
| LuaLaTeX | [Regular](lua-regular.pdf) | [Book](lua-book.pdf) | [Default](lua-default.pdf) | [Book](lua-named.pdf) |
| Typst | [Regular](typst-regular.pdf) | [Book](typst-book.pdf) | [Default](typst-default.pdf) | Use the static Book file |

## Delivery decision

Keep math in a companion family. Start with static Regular and Book for predictable engine selection. Keep the GRAD variable build experimental. This isolates math-specific glyphs, metrics, style substitutions and extension assemblies from text shaping. Files in this study use distinct test names so each embedded font can be checked unambiguously.

The 10 TeX pt pilot uses 70% script and 50% scriptscript scaling. Use 10, 7 and 5 pt designs as references for later optical substitutions. Keep upright math letters and explicitly encoded bold alphabets distinct. A bold math alphabet expresses mathematical meaning even in regular text. Use CMMIB and CMBSY for dedicated bold designs. Weight and optical-size axes are outside this first companion. Keep GRAD independent of advances and italic corrections. Large delimiter pieces, symbol strokes and rules retain their original grade in this experiment. Full vertical layout still depends on ink bounds.

## Sources and intended 1.0 core

The archived Computer Modern METAFONT tree is the source. Regenerate 18 math TFMs and their GF bitmaps locally, checking the loaded source paths. The inventory stores original driver hashes, design sizes, slot counts and dimensions normalized to 4,000 units. SLANT is the dimensionless slope multiplied by 4,000. CMEX is rasterized at 960 ppem to keep large coordinates inside METAFONT limits. Other programs use 1,536 ppem. No fallback font drawings enter the build.

* Map the classical CM text and math repertoire to Unicode by role. Include upright, italic, bold and bold italic Latin, Greek variables and variants, uppercase calligraphic, digits, common binary and large operators, relations, arrows, accents, radicals and fences. Include script-position adjustments and extensible forms. Further alphabets require their own provenance and review.
* The pilot covers Latin math italic including the special Planck h encoding, alpha and beta, basic arithmetic, summation, a radical and parentheses. The MATH constants mix CM symbol and extension parameters with explicit derived gap values. Read variant chains and bottom, extender and top parts from CMEX metrics, then use measured outline heights. See the [OpenType MATH specification](https://learn.microsoft.com/en-us/typography/opentype/spec/math).
* Test inline and displayed scripts, nested fractions, roots of fractions, sums with limits, matrices, accents and stretched delimiters in #19. The present display corpus exercises fractions, indices, powers, radicals, summation and parentheses beyond the largest fixed variant. The tall final example deliberately forces an assembly.

## Observations

In the recorded LuaHBTeX 1.24.0 run the default variable and Regular rasters match. Selecting the variable instance via `RawFeature={instance=Book}` yields the same page ink bounds as static Book and approximately 0.32% less total ink at a 1,600-pixel long edge. The [numeric axis attempt](lua-numeric.pdf) stays close to Regular. Use the named instance or the static file. Typst 0.15.0 accepted the variable default. The summed absolute pixel difference was 0.79% of static Regular ink. The Typst comparison uses a fixed page height and an explicit equation font. These results concern the tested builds and versions.

Both engines initially substituted other math fonts. LuaLaTeX needed a math script declaration and Typst needed an explicit equation style. The audit now rejects PDFs containing any other font. Missing coverage must be reported. For production documents outside this prototype, select a complete external math family explicitly. LuaLaTeX PDF extraction can lose the identity of unencoded variant pieces even when they render correctly. Accessible extraction remains a release concern.

## Reproduction

After the [Latin UFO build](../latin/README.md), use the same Python environment with Pillow, LuaLaTeX with unicode-math, Typst and Poppler.

```sh
python3 scripts/math_sources.py
python3 scripts/build_math.py
python3 scripts/check_math.py
```

Local fonts, TFMs, generated proofs and raster measurements are in `build/math/`. The audit checks Unicode mappings, all advances at seven grades, MATH constants, variant ordering, connector lengths, embedded fonts, lowercase variables and static versus variable output. The raster hashes depend on renderer versions.
