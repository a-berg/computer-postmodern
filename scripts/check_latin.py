"""Audit the Latin language targets in both variable styles."""

import json
from collections import Counter
from hashlib import sha256
from io import BytesIO
from itertools import product
from unicodedata import normalize

import pathops
import uharfbuzz as hb
from build_latin import CHARS, LATIN, NEW, OUT, TAGS, coordinate, glyphname, sc
from check_text import GRADES, GRID, contacts, outlines
from fontTools.ttLib import TTFont
from proof_caps import MODES, shape

WORDS = "l·l L·L col·lecció œuf œuvre Æsir ß ẞ Straße STRAẞE Ça garçon français Île Noël naïf lingüística ÀÈÌÒÙ ÄÖÜ Ÿ 1ª 2º ‚Haus‘ „Straße“"


def target(tag):
    return OUT / f"ComputerPostmodernTest-{tag}.ttf"


def corpus():
    samples = []
    for tag, row in LATIN.items():
        text = row["passage"] + " " + row["letters"]
        samples.extend((tag, t) for t in (text, text.upper(), text.lower()))
    samples.append(("de", WORDS))
    return samples


def shape_lang(font, text, mode, lang):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = lang
    hb.shape(font, buf, mode)
    return [
        (g.codepoint, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
        for g, p in zip(buf.glyph_infos, buf.glyph_positions, strict=True)
    ]


def check(tag, grid=GRID, weights=(400, 475, 550, 625, 700), grades=GRADES):
    vf = TTFont(target(tag))
    assert set(CHARS) <= set(vf.getBestCmap())
    font = hb.Font(hb.Face(target(tag).read_bytes()))
    for subtable in vf["cmap"].tables:
        for c in NEW + NEW.upper():
            if len(normalize("NFD", c)) == 2:
                subtable.cmap.pop(ord(c), None)
    buf = BytesIO()
    vf.save(buf)
    forced = hb.Font(hb.Face(buf.getvalue()))
    issues = Counter()
    topology = {}
    samples = corpus()
    for s, w in product(grid, weights):
        baseline = {}
        for g in grades:
            loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
            font.set_variations(loc)
            forced.set_variations(loc)
            paths = outlines(font)
            for c in NEW + NEW.upper():
                decomposed = normalize("NFD", c)
                if len(decomposed) != 2:
                    continue
                for mode in ({}, {"smcp": True, "c2sc": True}):
                    base, mark = shape(forced, decomposed, mode)
                    assert not mark[1] and font.glyph_to_string(mark[0]) == glyphname(
                        decomposed[1]
                    )
                    assert font.glyph_to_string(base[0]) == (
                        sc(decomposed[0])
                        if mode
                        else glyphname("ı" if decomposed[0] == "i" else decomposed[0])
                    )
                    reference = paths[shape(font, c, mode)[0][0]].bounds
                    a = paths[base[0]].bounds
                    b = (
                        paths[mark[0]]
                        .transform(1, 0, 0, 1, base[1] + mark[3], mark[4])
                        .bounds
                    )
                    joined = (
                        min(a[0], b[0]),
                        min(a[1], b[1]),
                        max(a[2], b[2]),
                        max(a[3], b[3]),
                    )
                    assert all(
                        abs(x - y) <= 3 for x, y in zip(reference, joined, strict=True)
                    ), (loc, c, reference, joined)
                    if c in "çÇ":
                        assert b[3] >= a[1], (loc, c, a, b)
                    else:
                        assert b[1] > a[3], (loc, c, a, b)
            for gid, p in paths.items():
                n = font.glyph_to_string(gid)
                if p.bounds[1] < -1100 or p.bounds[3] > 4100:
                    issues["bounds " + n] += 1
                if n in ("ccedilla", "Ccedilla", "ccedilla.sc"):
                    assert len(list(pathops.simplify(p).contours)) == 1, (loc, n)
                if n in (
                    "Euro",
                    "yen",
                    "sterling",
                    "cent",
                    "ccedilla",
                    "Ccedilla",
                    "ccedilla.sc",
                ):
                    continue
                count = len(list(p.contours))
                if (
                    topology.setdefault(n, count) != count
                    or len(list(pathops.simplify(p).contours)) != count
                ):
                    issues["outline " + n] += 1
            if tag == "Italic":
                paths = {i: p.transform(1, 0, -0.25, 1, 0, 0) for i, p in paths.items()}
            for i, mode in enumerate(MODES):
                for lang, text in samples:
                    run = shape_lang(font, text, mode, lang)
                    assert run == shape_lang(
                        font, normalize("NFD", text), mode, lang
                    ), (lang, text, i, loc)
                    assert all(r[0] for r in run)
                    assert run == baseline.setdefault((text, i), run), (loc, i, text)
                    for a, b, _ in contacts(paths, run):
                        issues[
                            font.glyph_to_string(a) + " " + font.glyph_to_string(b)
                        ] += 1
                for c in NEW:
                    for ch in [c, "ẞ" if c == "ß" else c.upper()]:
                        expected = (
                            sc(c)
                            if mode.get("smcp" if ch == c else "c2sc")
                            else glyphname(ch)
                        )
                        assert (
                            font.glyph_to_string(shape(font, ch, mode)[0][0])
                            == expected
                        ), (ch, i, expected)
        if w == weights[-1]:
            print(tag, s, issues.most_common(14), flush=True)
    (OUT / f"{tag}-audit.json").write_text(
        json.dumps(
            {
                "sha256": sha256(target(tag).read_bytes()).hexdigest(),
                "languages": list(LATIN),
                "locations": len(grid) * len(weights) * len(grades),
                "issues": dict(issues),
            },
            indent=2,
        )
        + "\n"
    )
    return issues


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    for tag in TAGS:
        assert not check(tag)
