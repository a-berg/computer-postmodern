"""Compare shaped runs with explicit ligature settings."""

import json

import numpy as np
import pathops
import uharfbuzz as hb
from build_ligatures import LIGS
from build_weight import TARGET as BASE
from build_weight import coordinate
from check_opsz import line
from check_weight import GRID
from cm_contours import render
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import TTFont
from fontTools.varLib import interpolatable
from opsz_sources import ROOT
from PIL import Image, ImageDraw, ImageFont
from ufoLib2 import Font

OUT = ROOT / "build/ligatures"
TARGET = OUT / BASE.name
WORDS = "ff fi fl ffi ffl   offer film flat"


def shape(font, text, liga):
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, {"kern": True, "liga": liga, "clig": False})
    return [
        (g.codepoint, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
        for g, p in zip(b.glyph_infos, b.glyph_positions)
    ]


def proof(files, name):
    sheet = Image.new("L", (1580, 1000), 255)
    d = ImageDraw.Draw(sheet)
    label = ImageFont.load_default(size=20)
    for i, (s, w, g) in enumerate(
        [(5, 400, 0), (10, 400, 140), (12, 700, 175), (17.28, 700, 175)]
    ):
        y = i * 250
        d.text(
            (24, y + 4),
            f"{s:g} TeX pt   /   wght {w}   /   GRAD {g}",
            font=label,
            fill=0,
        )
        for j, (path, liga, title) in enumerate(files):
            vf = TTFont(path)
            font = hb.Font(hb.Face(path.read_bytes()))
            loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
            font.set_variations(loc)
            gs = vf.getGlyphSet(location=loc)
            run = shape(font, WORDS, liga)
            frames = {}
            for gid, *_ in run:
                p = pathops.Path()
                gs[vf.getGlyphName(gid)].draw(p.getPen())
                frame = {
                    "xmin": -80,
                    "ymax": 410,
                    "image": np.zeros((560, 880), np.uint8),
                }
                frames[chr(gid + 100)] = dict(
                    frame, image=render(p.transform(0.25, 0, 0, 0.25, 0, 0), frame, 500)
                )
            im = line(
                "".join(chr(a[0] + 100) for a in run), frames, [a[1] for a in run], 500
            )
            d.text((24, y + 54 + j * 71), title, font=label, fill=0)
            sheet.paste(
                im.resize(
                    (round(im.width * 0.12), round(im.height * 0.12)),
                    Image.Resampling.LANCZOS,
                ),
                (210, y + 34 + j * 71),
            )
    sheet.save(OUT / name)


def outline(gs, n):
    p = pathops.Path()
    gs[n].draw(p.getPen())
    return p


def wrap(font, liga):
    rows = []
    line = ""
    for word in (WORDS + " affine raffle ").split():
        candidate = (line + " " + word).strip()
        if sum(x[1] for x in shape(font, candidate, liga)) > 48000:
            rows.append(line)
            candidate = word
        line = candidate
    return rows + [line]


def main():
    proof(
        [
            (BASE, False, "0.110"),
            (TARGET, False, "0.120 liga off"),
            (TARGET, True, "0.120 liga on"),
        ],
        "proof.png",
    )
    vf = TTFont(TARGET)
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    before = hb.Font(hb.Face(BASE.read_bytes()))
    ds = DesignSpaceDocument.fromfile(OUT / "CPM.designspace")
    assert len(ds.sources) == 48
    assert not interpolatable.test([Font.open(x.path) for x in ds.sources], glyphs=LIGS)
    assert set(vf.getBestCmap()) == set(TTFont(BASE).getBestCmap())
    issues = []
    counts = {c: 0 for c in "fil"}
    cases = 0
    for s in GRID:
        for w in (400, 475, 550, 625, 700):
            last = {}
            for g in (0, 25, 70, 105, 140, 157.5, 175):
                loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
                cases += 1
                font.set_variations(loc)
                before.set_variations(loc)
                gs = vf.getGlyphSet(location=loc)
                data = [
                    (
                        shape(font, WORDS + " affine raffle ff! ff? ff)", liga),
                        wrap(font, liga),
                    )
                    for liga in (False, True)
                ]
                if g == 0:
                    baseline = data
                assert baseline == data and all(p[0] for run, _ in data for p in run)
                for word, expected in [
                    ("offer", "o ff e r"),
                    ("film", "fi l m"),
                    ("flat", "fl a t"),
                    ("affine", "a ffi n e"),
                    ("raffle", "r a ffl e"),
                ]:
                    assert [
                        vf.getGlyphName(p[0]) for p in shape(font, word, True)
                    ] == expected.split()
                for name in LIGS:
                    assert [vf.getGlyphName(p[0]) for p in shape(font, name, True)] == [
                        name
                    ]
                    assert [
                        vf.getGlyphName(p[0]) for p in shape(font, name, False)
                    ] == list(name)
                    p = outline(gs, name)
                    if len(list(pathops.simplify(p).contours)) != len(
                        list(p.contours)
                    ) or p.area <= last.get(name, 0):
                        issues.append((s, w, g, name, "outline"))
                    last[name] = p.area
                f = outline(gs, "f")
                for c in "fil":
                    right = outline(gs, c)
                    for test in (before, font):
                        dx = shape(test, "f" + c, False)[0][1]
                        overlap = pathops.op(
                            f,
                            right.transform(1, 0, 0, 1, dx, 0),
                            pathops.PathOp.INTERSECTION,
                        ).area
                        if overlap:
                            if test is before:
                                counts[c] += 1
                            else:
                                issues.append((s, w, g, c, overlap))
    report = {"positions": cases, "original_collisions": counts, "failures": issues}
    print(cases, counts, len(issues), issues[:12])
    (OUT / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    if issues:
        raise ValueError("Check audit.json")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
