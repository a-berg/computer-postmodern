# Computer Postmodern roadmap

[Version 1.0](https://github.com/a-berg/computer-postmodern/releases/tag/v1.0) is the original stable baseline. [Patch 1.0.1](https://github.com/a-berg/computer-postmodern/releases/tag/v1.0.1) delivers math grade coverage (#41) ahead of 1.1. The author accepted RC1 on 22 December 2026. Native-reader feedback, Windows and macOS checks and physical print review carry over into 1.1.

## Next milestones

Start with everyday use of 1.0. Record observations in [#29](https://github.com/a-berg/computer-postmodern/issues/29) as they arise. Include the application, font settings and a short example that can be shared. Keep personal documents local. There are no fixed deadlines.

| Milestone | Work in order |
| --- | --- |
| [1.1 · Field testing and fixes](https://github.com/a-berg/computer-postmodern/milestone/9) | [Field reports](https://github.com/a-berg/computer-postmodern/issues/29) → [Platform and print checks](https://github.com/a-berg/computer-postmodern/issues/30) → [Fixes and regression tests](https://github.com/a-berg/computer-postmodern/issues/31) |
| [1.2 · Text and math repertoire](https://github.com/a-berg/computer-postmodern/milestone/10) | [Coverage inventory](https://github.com/a-berg/computer-postmodern/issues/32) → [Latin typography](https://github.com/a-berg/computer-postmodern/issues/33) → [Math symbols](https://github.com/a-berg/computer-postmodern/issues/34) |
| [1.3 · Variable mathematics](https://github.com/a-berg/computer-postmodern/milestone/11) | [Optical sizes and scripts](https://github.com/a-berg/computer-postmodern/issues/35) → [Weight](https://github.com/a-berg/computer-postmodern/issues/36) → [Axis interactions](https://github.com/a-berg/computer-postmodern/issues/37) |
| [2.0 · Experimental text and math integration](https://github.com/a-berg/computer-postmodern/milestone/12) | [Unified prototype](https://github.com/a-berg/computer-postmodern/issues/38) → [Engine comparison](https://github.com/a-berg/computer-postmodern/issues/39) → [Packaging decision](https://github.com/a-berg/computer-postmodern/issues/40) |

For 1.3, compare optical designs with original CM and test script styles separately from scaling. Weight can change advances. Grade must preserve them at fixed weight and optical size.

For 2.0, test whether one family can serve both text and equations in Typst and LuaLaTeX while preserving distinct text and mathematical italics. Keep separate builds available regardless of the outcome.

## Release history

The author accepted the [Roman prototype](docs/prototype.md) in [#6](https://github.com/a-berg/computer-postmodern/issues/6). The sections below preserve the original development plan and review record.

## Version 1.0 scope

Roman and Italic retain optical size, weight and constant-advance grade. Deliver true small caps, ligatures, editorial figures, kerning, hinting and the separate OpenType math companion including Greek symbols, double-struck and Fraktur. The text repertoire covers English, Spanish, Galician, Catalan, Basque, Portuguese, French, Italian and German.

## Math companion · 0.6

[Mixed document checks](experiments/mixed/README.md) compare classic CM, LuaLaTeX and Typst. The nine Latin passages pass in both engines.

[CM math core and alphabet sheets](experiments/math-core/README.md) include double-struck capitals, small letters and digits plus regular and bold Fraktur.

[CM source inventory and engine proofs](experiments/math/README.md) compare static and variable delivery in LuaLaTeX and Typst.

## Extended Latin text · 0.5

[Language targets and review criteria](docs/languages.md) cover the nine Latin languages.

## Italic and family integration · 0.4

[Text italic and oblique comparison](experiments/italic/README.md) records the decision to use separate Roman and Italic variable faces. [Family proofs](experiments/family/README.md) compare linked styles, small caps and figures in Firefox and Typst.

## Roman features · 0.3

[Variable small capitals](experiments/smallcaps/README.md) extend the approved pilot to the Roman repertoire. [Editorial features and figures](experiments/figures/README.md) complete the Roman 0.3 development build.

## Completed review · 0.2.1

[Bold Extended and Spanish kerning](experiments/bold/review/README.md) use the original cmbx designs through 12 pt and the LaTeX display fallback at 17.28 pt. The 0.2 build remains available for comparison.

## Completed review · 0.2

[Roman text and bilingual proofs](experiments/text/README.md) passed the author review in [#10](https://github.com/a-berg/computer-postmodern/issues/10). The build covers core Roman and Spanish text with grade-independent spacing, optical ligatures and variable cap and x-heights. Physical print quality remains unverified.

## Milestones toward 1.0

| Target | Review goal | Issues |
| --- | --- | --- |
| [0.2 · Roman text](https://github.com/a-berg/computer-postmodern/milestone/2) | Set real English and Spanish paragraphs. Resolve f collisions, complete the core Roman repertoire and validate layout across the three axes. | [#7](https://github.com/a-berg/computer-postmodern/issues/7) · [#8](https://github.com/a-berg/computer-postmodern/issues/8) · [#9](https://github.com/a-berg/computer-postmodern/issues/9) · [#10](https://github.com/a-berg/computer-postmodern/issues/10) |
| [0.2.1 · Roman bold](https://github.com/a-berg/computer-postmodern/milestone/8) | [Compare CM bold designs](experiments/bold/README.md), prototype Bold Extended at weight 700 and verify grade-independent layout. | [#24](https://github.com/a-berg/computer-postmodern/issues/24) · [#25](https://github.com/a-berg/computer-postmodern/issues/25) · [#26](https://github.com/a-berg/computer-postmodern/issues/26) |
| [0.3 · True small caps and text features](https://github.com/a-berg/computer-postmodern/milestone/3) | Draw dedicated small caps, extend figure and punctuation features and review mixed-case typography. | [#11](https://github.com/a-berg/computer-postmodern/issues/11) · [#12](https://github.com/a-berg/computer-postmodern/issues/12) |
| [0.4 · Italic and family integration](https://github.com/a-berg/computer-postmodern/milestone/4) | Build a true italic, evaluate a separate oblique and verify matching text features across styles. | [#13](https://github.com/a-berg/computer-postmodern/issues/13) · [#14](https://github.com/a-berg/computer-postmodern/issues/14) |
| [0.5 · Extended Latin text](https://github.com/a-berg/computer-postmodern/milestone/5) | Verify the extended Latin family across styles and axes with native readers. | [#15](https://github.com/a-berg/computer-postmodern/issues/15) · [#16](https://github.com/a-berg/computer-postmodern/issues/16) |
| [0.6 · OpenType mathematics](https://github.com/a-berg/computer-postmodern/milestone/6) | Deliver a companion math font and validate mathematical layout alongside the text family. Start feasibility work during 0.2. | [#18](https://github.com/a-berg/computer-postmodern/issues/18) · [#19](https://github.com/a-berg/computer-postmodern/issues/19) · [#20](https://github.com/a-berg/computer-postmodern/issues/20) |
| [1.0 · Rendering and release](https://github.com/a-berg/computer-postmodern/milestone/7) | Validate hinting, portability, text and mathematics, prepare documentation and review release candidates before publication. | [#21](https://github.com/a-berg/computer-postmodern/issues/21) · [#22](https://github.com/a-berg/computer-postmodern/issues/22) · [#23](https://github.com/a-berg/computer-postmodern/issues/23) |

## Work that can start early

- During 0.2, define the language matrix in [#15](https://github.com/a-berg/computer-postmodern/issues/15) once the first accents work. The 1.0 text target is extended Latin. Obtain native review before claiming support. Greek math symbols alone do not establish Greek text support.
- Run the small math experiment in [#18](https://github.com/a-berg/computer-postmodern/issues/18) alongside Roman development. Decide on font packaging, supported engines, symbol scope and axis behavior from working formulas. The full math build can proceed independently of italic and multilingual text until joint review.
- After the first Roman text build, trial hinting and automate regression checks in [#21](https://github.com/a-berg/computer-postmodern/issues/21) and [#22](https://github.com/a-berg/computer-postmodern/issues/22). Repeat on the finished family. The 1.0 milestone owns final verification.
- True italic is in scope. Decide whether an additional oblique adds value in [#13](https://github.com/a-berg/computer-postmodern/issues/13). Sans serif and monospaced families remain outside the 1.0 plan.

## Review policy

Keep original CM as the primary reference. Document any spacing departures and check attribution before incorporating outside materials. For each supported text style and fixed shaping configuration, grade must preserve advances, kerning, offsets and line breaks across the full supported range. Weight may change spacing. Test axis interactions at anchors and intermediate points.

Record reproducible proofs and known limitations in each issue. Use English for project documentation and new issues. Review major design choices with the author. Release candidate acceptance and public distribution are separate decisions.

## Completed milestone · Variable Roman prototype

[GitHub milestone](https://github.com/a-berg/computer-postmodern/milestone/1) · [Accepted prototype](docs/prototype.md)

The first milestone tests how optical size, weight and grade work individually and together in a small Roman character set based on the original Computer Modern. There is no fixed deadline.

| Issue | Deliverable | Dependencies |
| --- | --- | --- |
| [#1 · Inventory CM designs](https://github.com/a-berg/computer-postmodern/issues/1) | Map parameters to optical sizes, weight and grade. | Starting point |
| [#2 · Define the repertoire and tests](https://github.com/a-berg/computer-postmodern/issues/2) | Glyphs, texts, specimens and acceptance criteria. | Can begin alongside #1 |
| [#3 · Test outline reconstruction](https://github.com/a-berg/computer-postmodern/issues/3) | Choose a method and demonstrate interpolation on a small sample. | #1 and initial selection from #2 |
| [#4 · Build opsz](https://github.com/a-berg/computer-postmodern/issues/4) | Check optical variation against original sizes. | #3 and criteria from #2 |
| [#5 · Build wght and GRAD](https://github.com/a-berg/computer-postmodern/issues/5) | Distinguish weight from grade and preserve advances across grades. | #2 and #3, coordinated with #4 |
| [#6 · Integrate and validate](https://github.com/a-berg/computer-postmodern/issues/6) | Three-axis prototype, reproducible build and visual review. | #1–5 |

### Prototype acceptance criteria

- Optical size recovers CM’s size-specific design changes with coherent transitions.
- Weight progresses in the style of CM, with advances and spacing tailored to each weight.
- Grade preserves the exact length of any given sequence at fixed optical size, weight and type size, including kerning and all advance adjustments. Equal boxes must retain the same line breaks.
- Tests cover intermediate positions, extremes and combinations across all axes.
- Editable sources, build instructions and specimens support independent reproduction and review.
- Document attribution and applicable terms before distribution.

## Unscheduled design work

The [Greek and Cyrillic studies](experiments/scripts/README.md) are deferred under #17, #27 and #28. Preserve the existing drawings for later design review. The author found the Russian forms weaker than New Computer Modern and the Greek forms more convincing. Reassess Russian first when work resumes. NCM remains a visual reference only.

Revisit a width axis (`wdth`) and the compact `cmb10` bold reference. No release target has been set for width.
