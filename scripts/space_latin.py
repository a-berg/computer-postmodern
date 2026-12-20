"""Measure collisions involving new Latin forms at maximum grade."""

import json
from argparse import ArgumentParser
from itertools import pairwise, product
from string import ascii_letters

import pathops
import uharfbuzz as hb
from build_latin import caps, compile_face
from build_spanish import ACCENTED
from check_latin import MODES, NEW, OUT, TAGS, coordinate, outlines, shape, target
from opsz_sources import ROOT


def runs():
    new = NEW + NEW.upper() + "ẞ·‚„ªº‐"
    chars = ascii_letters + ACCENTED + ".:;’‘“”¡!¿?()[]«»'-" + new
    return " ".join(
        a + b
        for a, b in product(dict.fromkeys(chars), repeat=2)
        if a in new or b in new
    )


def adjustments(font, tag, s, w, text):
    font.set_variations({"opsz": coordinate(s), "wght": w, "GRAD": 175})
    paths = outlines(font)
    if tag == "Italic":
        paths = {i: p.transform(1, 0, -0.25, 1, 0, 0) for i, p in paths.items()}
    result = {}
    seen = set()
    bounds = {gid: p.bounds for gid, p in paths.items()}
    for mode in MODES:
        run = shape(font, text, mode)
        for (a, advance, _, x, y), (b, _, _, dx, dy) in pairwise(run):
            if a not in paths or b not in paths or (a, b) in seen:
                continue
            seen.add((a, b))
            assert not y and not dy
            d = advance + dx - x
            hi = int(bounds[a][2] - bounds[b][0] - d) + 1
            if hi <= 0:
                continue

            def crosses(delta, a=a, b=b, d=d):
                return (
                    pathops.op(
                        paths[a],
                        paths[b].transform(1, 0, 0, 1, d + delta, 0),
                        pathops.PathOp.INTERSECTION,
                    ).area
                    > 0
                )

            if not crosses(0):
                continue
            lo = 0
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if crosses(mid):
                    lo = mid
                else:
                    hi = mid
            result[font.glyph_to_string(a), font.glyph_to_string(b)] = hi + 55
    return result


def measure(tag):
    font = hb.Font(hb.Face(target(tag).read_bytes()))
    text = runs()
    table = {
        (s, w): adjustments(font, tag, s, w, text)
        for s, w in product(caps.SIZES, (400, 700))
    }
    # Check residuals in the interiors, especially near oblique ascenders.
    for left, right in pairwise(caps.SIZES):
        for t in (0, 0.5, 1):
            for w in (400, 475, 550, 625, 700):
                if t in (0, 1) and w in (400, 700):
                    continue
                q = (w - 400) / 300
                anchors = {
                    (left, 400): (1 - t) * (1 - q),
                    (left, 700): (1 - t) * q,
                    (right, 400): t * (1 - q),
                    (right, 700): t * q,
                }
                for pair, needed in adjustments(
                    font, tag, left + (right - left) * t, w, text
                ).items():
                    have = sum(
                        table[key].get(pair, 0) * v for key, v in anchors.items()
                    )
                    if have < needed - 28:
                        for key, v in anchors.items():
                            if v:
                                table[key][pair] = table[key].get(pair, 0) + round(
                                    needed - have
                                )
    pairs = sorted(set().union(*table.values()))
    print(
        tag,
        len(pairs),
        sorted(
            ((max(t.get(pair, 0) for t in table.values()), pair) for pair in pairs),
            reverse=True,
        )[:10],
        flush=True,
    )
    data = {" ".join(pair): [t.get(pair, 0) for t in table.values()] for pair in pairs}
    (OUT / tag / "spacing.json").write_text(json.dumps(data, indent=2))

    return data


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument(
        "--remeasure",
        action="store_true",
        help="Measure new corrections from the unspaced build",
    )
    args = parser.parse_args()
    for tag in TAGS:
        path = ROOT / "experiments/latin" / f"{tag}-spacing.json"
        data = measure(tag) if args.remeasure else json.loads(path.read_text())
        compile_face(tag, data)
