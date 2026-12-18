"""Generate grade-independent spacing corrections for the bilingual text build."""

import json
from itertools import pairwise
from math import ceil

import pathops
import uharfbuzz as hb
from build_ligatures import compensate_rounding
from build_spanish import OUT as BASE
from build_spanish import TARGET as INPUT
from build_weight import EXTENDED, SIZES, WEIGHTS, compile_designspace, coordinate
from check_text import OUT, PAIRS, TARGET, outlines, shape
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.varLib.featureVars import (
    buildConditionTable,
    buildFeatureTableSubstitutionRecord,
    buildFeatureVariationRecord,
    buildFeatureVariations,
)
from fontTools.varLib.models import normalizeValue
from ufoLib2 import Font


def clearance(font):
    paths = outlines(font)
    result = {}
    for text, liga in PAIRS:
        for (a, advance, _, x, y), (b, _, _, x2, y2) in pairwise(
            shape(font, text, liga)
        ):
            if a not in paths or b not in paths:
                continue
            one, two = paths[a], paths[b]
            dx = advance + x2 - x
            right = one.bounds[2] - two.bounds[0] - dx
            if right <= 0:
                continue

            def crosses(offset, one=one, two=two, dx=dx, dy=y2 - y):
                return (
                    pathops.op(
                        one,
                        two.transform(1, 0, 0, 1, dx + offset, dy),
                        pathops.PathOp.INTERSECTION,
                    ).area
                    > 0
                )

            if not crosses(0):
                continue
            low, high = 0, int(right) + 1
            while high - low > 1:
                mid = (low + high) // 2
                if crosses(mid):
                    low = mid
                else:
                    high = mid
            result[font.glyph_to_string(a), font.glyph_to_string(b)] = high + 44
    return result


def adjustments():
    base = hb.Font(hb.Face(INPUT.read_bytes()))
    table = {}
    for s in SIZES:
        for w in WEIGHTS:
            base.set_variations({"opsz": coordinate(s), "wght": w, "GRAD": 175})
            corrections = clearance(base)
            # T overhangs its neighbor most at intermediate weights.
            # Allow for the measured 32-unit peak and 16 units of clearance.
            if 7 <= s <= 10:
                for right in ("r", "u", "uacute", "udieresis"):
                    pair = ("T", right)
                    corrections[pair] = corrections.get(pair, 0) + 48
            table[s, w] = corrections
    pairs = sorted(set().union(*table.values()))
    return {f"{a} {b}": [t.get((a, b), 0) for t in table.values()] for a, b in pairs}


def small_size_ligatures(vf):
    # Cover both the 5 TeX pt master and a literal opsz of 5 PostScript pt.
    axes = vf["fvar"].axes
    i = next(i for i, a in enumerate(axes) if a.axisTag == "opsz")
    a = axes[i]
    end = normalizeValue(5, (a.minValue, a.defaultValue, a.maxValue))
    # Round outward to include HarfBuzz’s 2.14 coordinate at the boundary.
    end = ceil(end * 16384) / 16384
    table = vf["GSUB"].table
    liga = next(j for j, r in enumerate(table.FeatureList.FeatureRecord)
                if r.FeatureTag == "liga")
    record = buildFeatureVariationRecord(
        [buildConditionTable(i, -1, end)],
        [buildFeatureTableSubstitutionRecord(liga, [])],
    )
    table.Version = 0x00010001
    table.FeatureVariations = buildFeatureVariations([record])


def build(data):
    ds = DesignSpaceDocument.fromfile(BASE / "CPM.designspace")
    # Measure ungraded outlines once so grade cannot change line spacing.
    heights = {}
    for item in ds.sources:
        loc = item.location
        if loc["Grade"] == 0:
            source = Font.open(item.path)
            heights[loc["OpticalSize"], loc["Weight"]] = tuple(
                round(source[c].getBounds(source).yMax) for c in "Hx"
            )
    for item in ds.sources:
        loc = item.location
        index = 2 * min(
            range(len(SIZES)),
            key=lambda i: abs(coordinate(SIZES[i]) - loc["OpticalSize"]),
        ) + WEIGHTS.index(loc["Weight"])
        master = Font.open(item.path)
        master.info.capHeight, master.info.xHeight = heights[
            loc["OpticalSize"], loc["Weight"]
        ]
        for key, deltas in data.items():
            pair = tuple(key.split())
            master.kerning[pair] = master.kerning.get(pair, 0) + deltas[index]
        item.path = str(OUT / (item.name.replace(" ", "-") + ".ufo"))
        master.save(item.path, overwrite=True)
    ds.write(OUT / "CPM.designspace")
    compile_designspace(OUT, TARGET, "0.201" if EXTENDED else "0.200", compensate_rounding, small_size_ligatures)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    data = adjustments()
    print(len(data), flush=True)
    (OUT / "spacing.json").write_text(json.dumps(data, indent=2) + "\n")
    build(data)
