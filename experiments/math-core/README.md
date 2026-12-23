# CM math core · 0.6 development

[Issue #19](https://github.com/a-berg/computer-postmodern/issues/19) · [Alphabet proofs](alphabets.pdf) · [Unicode map](coverage.json) · [Audit](audit.json)

| Engine | Regular | Book | Experimental variable default |
| --- | --- | --- | --- |
| LuaLaTeX | [Static](lua-Static.pdf) | [Book](lua-Book.pdf) | [Axis](lua-Axis.pdf) |
| Typst | [Static](typst-Static.pdf) | [Book](typst-Book.pdf) | [Axis](typst-Axis.pdf) |

The companion contains 939 codepoints and 1,337 glyphs including text forms. The Unicode map is authoritative for this build. The engine corpus exercises inline and display math, two script levels, indexed roots, fractions, large operators, limits, matrices, stretched delimiters, accents, relations, arrows and alphabet selection. Test names are provisional.

## Alphabet design

The source map in [math_repertoire.py](../../scripts/math_repertoire.py) separates TeX slots from Unicode assignments. CM Roman, Bold Extended and math italic supply upright, bold, italic and bold italic Latin forms. Script capitals come from CMSY and CMBSY. CM Greek programs run with text and math parameters. The Planck h and legacy Letterlike Symbols use their canonical codepoints. Greek symbol forms follow CM availability. The alternate capital theta symbol and kappa symbol outside the CM set remain unassigned.

The author requested double-struck and Fraktur for 1.0. All 52 Latin letters and ten digits have double-struck forms. [AMSFonts](../../sources/upstream/amsfonts/PROVENANCE.md) provides the capitals. For the other 36 forms, each internal stroke follows a path drawn in the 10 pt CM Bold Extended outline. Its width is limited by the surrounding stroke. Euler Fraktur provides 52 letters each for regular and bold, including the canonical ℜ and ℑ. Both new alphabets use a reduced grade response to protect fine counters. Inspect GRAD 0, 140 and 175 in the alphabet proof. The six formula proofs exercise set notation, an indicator function and a Lie algebra.

## Layout

[Extensible symbol proofs](../assemblies/README.md) verify all 19 assemblies, including fixed bases for both forms of the vertical bar.

* The companion uses the [pilot constants](../math/README.md) with 37 vertical and two horizontal constructions. Nineteen have assemblies. TeX chains supply the order of variants. Braces repeat the extender on both sides of the middle. Integrals include their upper overhang in the OpenType advance.
* The ssty alternates use the original 7 and 5 pt designs for math italic Latin letters and upright digits. The engine controls script scaling. The dtls substitutions remove dots below accents. CM skew kerning contributes to top accent placement. Bottom-right math kerning is an experimental correction for italic overhang.
* The grade axis keeps advances fixed across 0–175. Extension parts follow grade. Engine-drawn rules retain their original MATH constants. Symbol coverage and corrections are deliberately bounded by the linked map. Wider accents stop at the largest CM variant. The math Greek shapes are independent of ongoing native review of Greek text. Bold math symbols encode meaning independently of the text weight axis.

## Reproduction and limits

Run the [pilot build](../math/README.md#reproduction) first. Use the same environment and the tracked AMS sources.

```sh
python3 scripts/math_repertoire.py
python3 scripts/math_alphabets.py
python3 scripts/math_core.py
python3 scripts/check_math_core.py
python3 scripts/proof_alphabets.py
```

Files are generated in `build/math/core/`. The checker verifies grade-independent advances, script substitutions, contour stability except for deliberate overlaps, 27,556 ordered pairs across the three new alphabets at seven grades, MATH assembly connectors, edge clearance and single-family embedding in both engines. In LuaLaTeX, upright operator words in this proof use symup to prevent automatic text-font substitution. The visual proof and PDF text extraction are distinct checks. Some unencoded extension pieces yield replacement characters in LuaLaTeX extraction. Production accessibility and review in running multilingual text remain open.

## Grade coverage · #41

[Compare the four samples](grade.pdf) in order of appearance. The second row uses the original 1.0 Book face. Rows three and four use the development build at 140 and 175. To regenerate after building the core, pass the extracted 1.0 Book file to the proof script.

```sh
python3 scripts/proof_math_grade.py path/to/Fonts/Math/ComputerPostmodernMathBook.ttf
python3 scripts/check_assemblies.py
python3 scripts/review_mixed.py
python3 scripts/check_grade_layout.py
```

The core audit compares absolute signed outline area at grades 0, 25, 70, 100, 140, 160 and 175 for 1,333 inked glyphs including components and variants. Only .notdef and three spaces are blank. All advances are checked at every integer grade. Seven horizontal strokes including the minus and macron grow symmetrically about their centerline. Other vertical bounds stay fixed to preserve script and delimiter selection. The two inner tips of the double dagger retain their original separation.

Fraction bars, radical overbars and other rules drawn by the engine retain the original thickness to preserve formula layout. A thicker radical glyph can therefore meet a thinner rule. The 1.0 release and its reference hashes remain available at tag v1.0.
