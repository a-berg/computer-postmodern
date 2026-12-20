"""Measure italic ink at maximum grade and apply common pair adjustments."""

from itertools import pairwise

import uharfbuzz as hb
from build_italic import OUT, TARGET, finish
from build_text import clearance
from build_weight import compile_designspace, coordinate
from fontTools.designspaceLib import DesignSpaceDocument
from ufoLib2 import Font

SIZES = (7, 8, 9, 10, 12)
WEIGHTS = (400, 700)
FINAL = OUT / "spaced"


def measure(font):
    # Measure anchor corrections, then cover positive interpolation residuals.
    table = {}
    for s in SIZES:
        for w in WEIGHTS:
            font.set_variations({"opsz": coordinate(s), "wght": w, "GRAD": 175})
            table[s, w] = clearance(font)
    for left, right in pairwise(SIZES):
        for t in (0, 0.5, 1):
            s = left + t * (right - left)
            for w in (400, 475, 550, 625, 700):
                q = (w - 400) / 300
                anchors = {
                    (left, 400): (1 - t) * (1 - q),
                    (left, 700): (1 - t) * q,
                    (right, 400): t * (1 - q),
                    (right, 700): t * q,
                }
                font.set_variations({"opsz": coordinate(s), "wght": w, "GRAD": 175})
                for pair, needed in clearance(font).items():
                    have = sum(
                        table[key].get(pair, 0) * v for key, v in anchors.items()
                    )
                    if have < needed - 20:
                        for key, v in anchors.items():
                            if v:
                                table[key][pair] = table[key].get(pair, 0) + round(
                                    needed - have
                                )
    return table


def main():
    FINAL.mkdir(exist_ok=True)
    table = measure(hb.Font(hb.Face(TARGET.read_bytes())))
    pairs = sorted(set().union(*table.values()))
    ds = DesignSpaceDocument.fromfile(OUT / "CPM.designspace")
    for item in ds.sources:
        loc = item.location
        size = min(SIZES, key=lambda s: abs(coordinate(s) - loc["OpticalSize"]))
        data = table[size, loc["Weight"]]
        m = Font.open(item.path)
        for pair in pairs:
            m.kerning[pair] = m.kerning.get(pair, 0) + data.get(pair, 0)
        item.path = str(FINAL / (item.name.replace(" ", "-") + ".ufo"))
        m.save(item.path, overwrite=True)
    ds.write(FINAL / "CPM.designspace")
    compile_designspace(FINAL, FINAL / TARGET.name, "0.390", finalize=finish)


if __name__ == "__main__":
    main()
