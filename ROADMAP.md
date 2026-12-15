# Computer Postmodern roadmap

## Milestone 1 · Variable Roman prototype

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

## Acceptance criteria

- Optical size recovers CM’s size-specific design changes with coherent transitions.
- Weight progresses in the style of CM, with advances and spacing tailored to each weight.
- Grade preserves the exact length of any given sequence at fixed optical size, weight and type size, including kerning and all advance adjustments. Equal boxes must retain the same line breaks.
- Tests cover intermediate positions, extremes and combinations across all axes.
- Editable sources, build instructions and specimens support independent reproduction and review.
- Document attribution and applicable terms before distribution.

## Workflow and scope

GitHub issues track progress and link to technical decisions in the repository. This roadmap records scope and dependencies. Experiments inform ranges, master selection, tools and tolerances. Automatic METAFONT conversion needs explicit compatibility checks. Work can be split into smaller issues as needed. Closing the milestone requires specimen review with the project author.

Plan broader character and language support, italics, OpenType math, sans serif and monospaced designs after validating the prototype. The original CM remains the primary source. Any reuse of LM, NCM or MLModern beyond visual reference requires checking the specific licenses first.
