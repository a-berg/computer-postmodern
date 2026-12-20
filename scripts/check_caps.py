"""Audit Roman small capitals independently of the text-only tests."""

import json
from collections import Counter
from hashlib import sha256
from io import BytesIO
from itertools import product
from unicodedata import normalize

import pathops
import uharfbuzz as hb
from build_caps import LETTERS, OUT, TARGET, glyphname, sc
from build_weight import coordinate
from check_text import GRADES, GRID, PUNCT, contacts, outlines
from fontTools.ttLib import TTFont
from proof_caps import MODES, shape


def force_marks(vf):
    for table in vf["cmap"].tables:
        for c in LETTERS[26:] + LETTERS[26:].upper():
            table.cmap.pop(ord(c), None)
    buf = BytesIO()
    vf.save(buf)
    return hb.Font(hb.Face(buf.getvalue()))


def check_marks(font, paths, loc, slope=0):
    font.set_variations(loc)
    for c in LETTERS[26:] + LETTERS[26:].upper():
        text = normalize("NFD", c)
        mode = MODES[1 if c.islower() else 2]
        base, mark = shape(font, text, mode)
        assert font.glyph_to_string(base[0]) == sc(text[0]), (loc, c, base)
        assert font.glyph_to_string(mark[0]) == glyphname(text[1])
        assert mark[1] == 0 and abs(base[1] / 2 + mark[3] - slope * mark[4]) <= 2, (
            loc,
            c,
            mark,
        )
        assert paths[mark[0]].bounds[1] + mark[4] > paths[base[0]].bounds[3], (loc, c)


def main(target=TARGET, report_path=OUT / "audit.json", slope=0):
    font = hb.Font(hb.Face(target.read_bytes()))
    forced = force_marks(TTFont(target))
    alphabet = LETTERS + LETTERS.upper()
    sample = alphabet + PUNCT
    pairs = " ".join(
        a + b for a, b in product(sample, repeat=2) if a in alphabet or b in alphabet
    )
    nfd = normalize("NFD", sample)
    topology = {}
    issues = Counter()
    for s in GRID:
        for w in (400, 475, 550, 625, 700):
            baseline = {}
            areas = {}
            for g in GRADES:
                loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
                font.set_variations(loc)
                paths = outlines(font)
                check_marks(forced, paths, loc, slope)
                if slope:
                    paths = {
                        gid: p.transform(1, 0, -slope, 1, 0, 0)
                        for gid, p in paths.items()
                    }
                for c in LETTERS:
                    p = paths[font.get_glyph_from_name(sc(c))]
                    count = len(list(p.contours))
                    if (
                        len(list(pathops.simplify(p).contours)) != count
                        or topology.setdefault(c, count) != count
                        or p.area <= areas.get(c, 0)
                    ):
                        issues["outline " + c] += 1
                    areas[c] = p.area
                for i, mode in enumerate(MODES):
                    run = shape(font, sample, mode)
                    expected = [
                        sc(c)
                        if c in alphabet and mode.get("smcp" if c.islower() else "c2sc")
                        else glyphname(c)
                        for c in sample
                    ]
                    assert [font.glyph_to_string(r[0]) for r in run] == expected, (
                        loc,
                        i,
                    )
                    assert run == shape(font, nfd, mode)
                    if mode.get("smcp"):
                        assert len(shape(font, "ff fi fl ffi ffl", mode)) == 16
                    if i == 0:
                        continue
                    data = shape(font, pairs, mode)
                    assert data == baseline.setdefault(i, data), (loc, i)
                    for a, b, _ in contacts(paths, data):
                        issues[
                            font.glyph_to_string(a) + " " + font.glyph_to_string(b)
                        ] += 1
        print(s, issues.most_common(10), flush=True)
    report = {
        "sha256": sha256(target.read_bytes()).hexdigest(),
        "locations": len(GRID) * 5 * len(GRADES),
        "pairs": len(pairs.split()),
        "issues": dict(issues),
    }
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    if issues:
        raise ValueError(issues)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
