# Extensible symbols · engine regression

[LuaLaTeX](lua-Book-100.pdf) · [Typst](typst-Book-100.pdf) · [Measurements](audit.json)

Read the samples from left to right in this order.

```
( ) [ ] ⌈ ⌉ ⌊ ⌋ { } ∣ ∥ ↕ ⇕ ↑ ↓ ⇑ ⇓ √
```

The CM recipes for U+2223 and U+2225 consist entirely of repeated segments. LuaHBTeX 1.24.0 aborted with “Extensible recipe has no fixed parts” when forced past the largest fixed variant. The first segment now serves as the fixed base of each assembly. The same original outline repeats above it. This change only affects the MATH table and font checksums. The Latin binaries are unchanged.

Run `python3 scripts/check_assemblies.py` after the [math core](../math-core/README.md) build. Typst 0.15.0 applies the test family explicitly to math.equation. A surrounding text setting alone selected New CM Math during development. Check embedded names before examining any output.

The test compares Static and Book with the variable default. It forces all 19 assemblies at two nominal extents (76 and 100 PDF points) in both engines. It checks all 12 one-page PDFs at 144 and 576 dpi for cropping, empty rows and discontinuities between adjacent scanlines. The two parallel strokes in U+2225 are tested separately, with one pixel of endpoint rounding allowed. The 456 raster checks passed. These checks detect broken stems. Inspect terminal shapes and stroke smoothness visually as well.

The requested extents have different meanings in each engine. LuaLaTeX chooses a delimiter for an invisible rule using its default delimiter factor and shortfall. Typst requests an explicit stretch size. At a nominal 100 points, rendered heights span 95–99.5 points in LuaLaTeX and 100.125–104 in Typst. Each engine kept the measured heights identical across all three files at 576 dpi. The radical here tests the extensible glyph alone. Real radical rules and indices appear in the [equation proofs](../math-core/README.md).
