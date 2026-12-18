# Roman 0.3 · Small-cap pilot

[Issue #11](https://github.com/a-berg/computer-postmodern/issues/11) · [Three-page proof](pilot.pdf)

![Mixed case and grade](grade.png)

## Design review

Compare the flat heights on page 1, the colour of the mixed-case headings on page 2 and the inline passages on page 3. The pilot fixes weight at 400 and optical size at the 10 TeX pt design. Only GRAD varies. The test family is separate from the Roman builds.

The original cmcsc10 driver runs romanu twice with different settings. The small-cap height is 185/246 of the full capital height, while the stem is 26/32 of the full stem. The pilot traces the second set at 2048 ppem and uses its TFM advances and pair adjustments, including full-cap to small-cap pairs. Full capitals retain CPM widths, so mixed spacing remains subject to review. At grade zero the flat heights of x, small H and H measure 1723, 2055 and 2733 units per 4000. Spanish composites use CPM marks raised by 332 units.

The pilot covers A C E H I L M N O R S T U V and Á É Í Ó Ú Ü Ñ. Other letters retain their normal forms. The proof checks smcp and c2sc separately, together and off. It checks case mapping, punctuation, precomposed and decomposed accents, and grade-stable positioning for 1764 letter pairs per mode across seven grades. It also checks outline contacts and contour counts. Arbitrary combining sequences, other weights and optical designs remain outside this pilot.

## Reproduction

Use the [Roman environment](../text/README.md#reproduction). The first command is needed only if the 0.2.1 text masters are missing.

```sh
CPM_BOLD=cmbx sh scripts/roman_02.sh
python3 scripts/pilot_caps.py
python3 scripts/proof_caps.py
pdftoppm -scale-to 860 -png build/caps/pilot.pdf build/caps/p
```

The test font and PDF are in build/caps. See the [original notices](../../sources/upstream/computer-modern/PROVENANCE.md) and [OFL](../../OFL.txt).
