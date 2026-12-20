"""Audit figure combinations, contextual fractions and tabular metrics."""

import json
from collections import Counter
from hashlib import sha256
from itertools import product
from string import digits

import pathops
import uharfbuzz as hb
from build_figures import CASE, OUT, TARGET, coordinate, glyphname
from check_text import GRADES, GRID, contacts, outlines
from proof_caps import shape

STYLES = {
    "": "",
    "lnum tnum": "",
    "onum": ".tosf",
    "onum tnum": ".tosf",
    "pnum": ".pnum",
    "lnum pnum": ".pnum",
    "onum pnum": ".posf",
    "sups": ".sups",
    "subs": ".subs",
    "numr": ".numr",
    "dnom": ".dnom",
}


def shaped(font, text, tags):
    return shape(font, text, dict.fromkeys(tags.split(), True))


def names(font, run):
    return [font.glyph_to_string(p[0]) for p in run]


def check(font, loc):
    data = []
    for tags, suffix in STYLES.items():
        run = shaped(font, digits, tags)
        assert names(font, run) == [glyphname(c) + suffix for c in digits], (loc, tags)
        assert (len({r[1] for r in run}) > 1) == ("pnum" in tags), (loc, tags)
        data.append(run)
    for tags in ("tnum", "tnum onum"):
        rows = [shaped(font, t, tags) for t in ("1.111,11", "8.888,88", "2.026,35")]
        assert len({tuple(r[1] for r in row) for row in rows}) == 1, loc
        data.extend(rows)
    for tags in ("frac", "frac onum pnum"):
        for slash in "/⁄":
            run = shaped(font, "12" + slash + "345", tags)
            assert names(font, run) == [
                "one.numr",
                "two.numr",
                "fraction",
                "three.dnom",
                "four.dnom",
                "five.dnom",
            ], loc
            data.append(run)
    assert shaped(font, "a/b x/1 1/x", "frac") == shaped(font, "a/b x/1 1/x", "")
    for tag in ("subs", "sups"):
        run = shaped(font, "(-12+3)", tag)
        assert all(n.endswith("." + tag) for n in names(font, run))
        data.append(run)
    data.append(shaped(font, CASE, "case"))
    assert names(font, data[-1]) == [glyphname(c) + ".case" for c in CASE]
    data.append(shaped(font, "Año 2026", "smcp c2sc onum pnum"))
    assert names(font, data[-1]) == [
        "a.sc",
        "ntilde.sc",
        "o.sc",
        "space",
        "two.posf",
        "zero.posf",
        "two.posf",
        "six.posf",
    ]
    return data


def main(target=TARGET, report_path=OUT / "audit.json"):
    font = hb.Font(hb.Face(target.read_bytes()))
    issues = Counter()
    topology = {}
    combos = " ".join(a + b for a, b in product(digits, repeat=2))
    fractions = " ".join(a + "/" + b for a, b in product(digits, repeat=2))
    amounts = " ".join(
        a + b
        for a, b in product(digits + ".,%€", repeat=2)
        if a in digits or b in digits
    )
    capitals = " ".join(
        a + b
        for a, b in product(CASE + "AWHYÍ", repeat=2)
        if (a in CASE) != (b in CASE)
    )
    for s in GRID:
        for w in (400, 475, 550, 625, 700):
            for g in GRADES:
                loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
                font.set_variations(loc)
                data = check(font, loc)
                paths = outlines(font)
                for gid, p in paths.items():
                    n = font.glyph_to_string(gid)
                    if "." not in n and n != "fraction" or n.endswith(".sc"):
                        continue
                    count = len(list(p.contours))
                    if (
                        count != topology.setdefault(n, count)
                        or len(list(pathops.simplify(p).contours)) != count
                    ):
                        issues["outline " + n] += 1
                    if p.bounds[1] < -1100 or p.bounds[3] > 4100:
                        issues["bounds " + n] += 1
                for tags in (
                    "",
                    "onum",
                    "pnum",
                    "onum pnum",
                    "sups",
                    "subs",
                    "frac",
                    "case",
                ):
                    text = {
                        "frac": fractions,
                        "case": capitals,
                        "sups": combos,
                        "subs": combos,
                    }.get(tags, amounts)
                    run = shaped(font, text, tags)
                    data.append(run)
                    for a, b, _ in contacts(paths, run):
                        issues[
                            font.glyph_to_string(a) + " " + font.glyph_to_string(b)
                        ] += 1
                if g == 0:
                    baseline = data
                assert data == baseline, loc
        print(s, issues.most_common(12), flush=True)
    report = {
        "sha256": sha256(target.read_bytes()).hexdigest(),
        "locations": len(GRID) * 5 * len(GRADES),
        "issues": dict(issues),
    }
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    if issues:
        raise ValueError(issues)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
