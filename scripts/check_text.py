"""Audit bilingual layout, shaping and outline regressions for the Roman candidate."""

import json
import string
from collections import Counter
from hashlib import sha256
from itertools import pairwise
from unicodedata import normalize

import pathops
import uharfbuzz as hb
from build_ligatures import LIGS
from build_spanish import ACCENTED, ROOT, coordinate
from build_spanish import TARGET as INPUT
from build_weight import BUILD, EXTENDED
from check_ligatures import shape
from check_roman import GRADES, GRID, SAMPLES
from check_spanish import TEXTS
from fontTools.ttLib import TTFont
from opsz_sources import UPM

OUT = BUILD / "text"
TARGET = OUT / "ComputerPostmodern-Test.ttf"
TEXT = json.loads((ROOT / "specimens/text.json").read_text())


def outlines(font):
    paths = {}
    for gid in range(1, font.face.glyph_count):
        p = pathops.Path()
        font.draw_glyph_with_pen(gid, p.getPen())
        if len(p):
            paths[gid] = p
    return paths


def contacts(paths, run):
    for (a, advance, _, x, y), (b, _, _, x2, y2) in pairwise(run):
        if a not in paths or b not in paths:
            continue
        one, two = paths[a], paths[b]
        dx = advance + x2 - x
        if one.bounds[2] <= dx + two.bounds[0]:
            continue
        area = pathops.op(
            one, two.transform(1, 0, 0, 1, dx, y2 - y), pathops.PathOp.INTERSECTION
        ).area
        if area > 0:
            yield a, b, area


LETTERS = string.ascii_letters + ACCENTED
PUNCT = ".,:;¡!¿?()[]«»‘’“”'-"


def corpus():
    plain = [
        a + b
        for a in LETTERS + PUNCT
        for b in LETTERS + PUNCT
        if a in LETTERS or b in LETTERS
    ]
    ligated = [a + b for a in LIGS for b in LETTERS + PUNCT if a + b not in LIGS]
    ligated.extend(a + b for a in LETTERS + PUNCT if a != "f" for b in LIGS)
    return [(" ".join(plain), False), (" ".join(ligated), True)]


PAIRS = corpus()


def lines(font, text, width, liga):
    result = []
    current = ""
    for word in text.split(" "):
        candidate = (current + " " + word).strip()
        if sum(r[1] for r in shape(font, candidate, liga)) > width:
            if not current:
                raise ValueError(word)
            result.append(current)
            current = word
        else:
            current = candidate
    return result + [current]


def main():
    vf = TTFont(TARGET, checkChecksums=2)
    vf.ensureDecompiled()
    assert vf.getBestCmap() == TTFont(INPUT).getBestCmap()
    assert len(vf.getBestCmap()) == 129
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    assert all(font.get_nominal_glyph(c) for c in vf.getBestCmap())
    assert (vf["OS/2"].sCapHeight, vf["OS/2"].sxHeight) == (2733, 1723)
    assert {"cpht", "xhgt"} <= {r.ValueTag for r in vf["MVAR"].table.ValueRecord}
    for size in (coordinate(5), 5, 5.01, coordinate(6), coordinate(10)):
        font.set_variations({"opsz": size})
        for seq in LIGS:
            assert len(shape(font, seq, True)) == (len(seq) if size <= 5 else 1)
            assert len(shape(font, seq, False)) == len(seq)
    for tag in ("HVAR", "GDEF", "MVAR"):
        idx = [a.axisTag for a in vf["fvar"].axes].index("GRAD")
        assert not any(
            r.VarRegionAxis[idx].PeakCoord
            for r in vf[tag].table.VarStore.VarRegionList.Region
        )
    if EXTENDED:
        # The upper bold endpoint must retain the 12 pt advances and kerning.
        for g in GRADES:
            for liga in (False, True):
                for size in (12, 17.28):
                    font.set_variations(dict(opsz=coordinate(size), wght=700, GRAD=g))
                    run = shape(font, "Bibliografía ff fi fl ffi ffl ¡Oficio!", liga)
                    if size == 12:
                        reference = run
                    else:
                        assert run == reference, (g, liga)
    issues = []
    counts = Counter()
    topology = {}
    gaps = {}
    sample = [*TEXT.values(), *SAMPLES, *TEXTS]
    for s in GRID:
        for w in (400, 475, 550, 625, 700):
            for g in GRADES:
                loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
                font.set_variations(loc)
                for seq in LIGS:
                    assert len(shape(font, seq, True)) == (len(seq) if s == 5 else 1)
                if s == 10 and w in (400, 700):
                    advance = sum(r[1] for r in shape(font, "Bibliografía", True))
                    bold = 23312 if EXTENDED else 20611
                    assert advance == {400: 20288, 700: bold}[w], loc
                if EXTENDED:
                    pair = shape(font, "fí", False)
                    assert pair == shape(font, "fí", True), loc
                    left, right = pair
                    assert left[1] == font.get_glyph_h_advance(left[0]), loc
                paths = outlines(font)
                assert len(paths) == 132
                for gid, p in paths.items():
                    n = font.glyph_to_string(gid)
                    simplified = pathops.simplify(p)
                    sig = len(list(simplified.contours))
                    if (
                        sig != topology.setdefault(n, sig)
                        or not p.area
                        or (
                            n not in ("Euro", "sterling", "yen", "cent")
                            and sig != len(list(p.contours))
                        )
                    ):
                        issues.append((s, w, g, n, "topology"))
                    if (
                        p.bounds[1] < vf["hhea"].descent
                        or p.bounds[3] > vf["hhea"].ascent
                    ):
                        issues.append((s, w, g, n, "clipped"))
                counts["locations"] += 1
                data = []
                for liga in (False, True):
                    runs = [shape(font, t, liga) for t in sample]
                    assert all(p[0] for run in runs for p in run)
                    assert runs[1] == shape(font, normalize("NFD", TEXT["es"]), liga)
                    data.append(runs)
                    for text in (TEXT["en"], TEXT["es"]):
                        for width in (18, 26, 38):
                            wrapped = lines(font, text, width * UPM, liga)
                            data.append(wrapped)
                            counts["paragraphs"] += 1
                    for run in runs[:3]:
                        for a, b, area in contacts(paths, run):
                            issues.append(
                                (
                                    s,
                                    w,
                                    g,
                                    font.glyph_to_string(a),
                                    font.glyph_to_string(b),
                                    "text",
                                )
                            )
                for text, liga in PAIRS:
                    run = shape(font, text, liga)
                    if EXTENDED:
                        assert run == shape(font, normalize("NFD", text), liga), loc
                    data.append(run)
                    for a, b, area in contacts(paths, run):
                        issues.append(
                            (
                                s,
                                w,
                                g,
                                font.glyph_to_string(a),
                                font.glyph_to_string(b),
                                "pair",
                            )
                        )
                if not g:
                    baseline = data
                assert baseline == data, loc
                if s in (5, 10, 17.28) and w == 400 and g in (0, 175):
                    row = {}
                    for pair in (
                        "AV",
                        "WA",
                        "To",
                        "Tó",
                        "Tu",
                        "ax",
                        "fb",
                        "fi",
                        "fl",
                        "¿Q",
                        "«E",
                        "a»",
                    ):
                        left, right = shape(font, pair, False)
                        row[pair] = [
                            left[1] - font.get_glyph_h_advance(left[0]),
                            round(
                                left[1]
                                + paths[right[0]].bounds[0]
                                - paths[left[0]].bounds[2]
                            ),
                        ]
                    gaps[f"{s}/{g}"] = row
        print(s, len(issues), issues[-2:], flush=True)
    report = {
        "sha256": sha256(TARGET.read_bytes()).hexdigest(),
        "counts": dict(counts),
        "pair_cases_per_location": sum(len(t.split()) for t, l in PAIRS),
        "kern_and_horizontal_gap": gaps,
        "issues": issues,
    }
    (OUT / "audit.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    )
    if issues:
        raise ValueError("Check audit.json")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
