# Original design brief

## Starting point

Computer Postmodern began with a conversation about designing OpenType fonts and exploring Computer Modern as a variable family. The original discussion was titled “Diseño fuentes OpenType” (`chatgpt-conversation://6b0eb825-6438-83ed-a427-6dd1d9614972`).

The priority is to develop optical size, grade and weight from the original CM designs. Explore a slightly darker text texture through the original parameters and forms. Latin Modern, New Computer Modern and MLModern are optional visual references. Their files, code and outlines are outside the current scope. Review the relevant licenses if reuse becomes necessary.

## Design goals

- **Optical size** (`opsz`) should recover the original proportions, contrast and spacing. Compare reference instances with their CM counterparts and inspect intermediate transitions.
- **Weight** (`wght`) should follow CM. Adjust advances and spacing together with stroke thickness and counters. Each weight can have its own metrics.
- **Grade** (`GRAD`) should vary density at fixed advances. Check that spacing adjustments preserve text layout.
- Evaluate Roman and italic masters separately before deciding how to package them.

At the start of the project, axis ranges and defaults were open questions. Test each axis alone and in combination, especially at the extremes, and check interpolation compatibility.

## Grade and text layout

For the same character sequence, optical size, weight, type size and shaping options, **the total advance must be identical at every grade**, including kerning and other advance adjustments.

`L(text, opsz, wght, GRAD_1) = L(text, opsz, wght, GRAD_2)`

Numerical tolerances cover computational error only. They never authorize a designed change in length. Equal-width boxes must retain the same line breaks. These constraints apply across grades within each weight.

## First experiment

Start with a small selection of Roman letters, figures and punctuation. Compare small, text and display designs. Examine contrast, serifs, curves, counters, spacing and paragraph color. Establish outline compatibility before building the variable font. Validate the conversion method explicitly because automatic conversion can lose the parametric relationships in METAFONT.

## Questions at the outset

- How should we extract or reconstruct outlines and store editable sources?
- Which masters and ranges best express the relationship between weight and grade?
- Which characters and languages should the first version cover?
- When should the project consider OpenType math, small caps, monospaced and sans serif designs?
- Which third-party conditions, filenames and credits apply to future derivatives? Original contributions already use OFL 1.1.

The first phase focuses on text. See the [current prototype](prototype.md) for subsequent decisions.
