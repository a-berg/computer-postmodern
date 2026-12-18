"""Expand the ligature masters into the core Roman repertoire."""

import json
import string

from build_ligatures import OUT as BASE
from build_ligatures import compensate_rounding
from build_weight import (
    BUILD, EXTENDED, PARAMS, WEIGHTS, compile_designspace, coordinate, driver, grade,
)
from fontTools.agl import UV2AGL
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from opsz_fit import compatible
from opsz_sources import INK, SIZES, source, trace
from ufoLib2 import Font
from weight_fit import landmarks

OUT = BUILD / "roman"
DIRECT = {
    c: ord(c) for c in string.ascii_letters + string.digits + "!#$%&()*+,-./:;=?@[]^~"
}
DIRECT.update({"‘": 96, "’": 39, "“": 92, "”": 34, "–": 123, "—": 124, "`": 18})
EXTRA = "".join(c for c in DIRECT if c not in INK)
NAMES = {c: UV2AGL.get(ord(c), f"uni{ord(c):04X}") for c in EXTRA}


def extract(size, w, ppem=2048):
    slots = "".join(map(chr, DIRECT.values()))
    frames, widths, kern = source(size, ppem, driver(size, w), slots)
    return (
        {c: frames[chr(DIRECT[c])] for c in EXTRA},
        {c: widths[chr(DIRECT[c])] for c in EXTRA},
        {
            (a, b): round(kern[chr(x) + chr(y)])
            for a, x in DIRECT.items()
            for b, y in DIRECT.items()
            if a in EXTRA or b in EXTRA
        },
    )


def traces(s, w):
    frames, widths, kern = extract(s, w)
    return (
        {c: trace(f, 2048, OUT, f"{s}-{w}-{NAMES[c]}") for c, f in frames.items()},
        widths,
        kern,
    )


KEYS = [(s, w) for w in WEIGHTS for s in SIZES]
TARGET = OUT / "ComputerPostmodern-Test.ttf"


def generate():
    OUT.mkdir(exist_ok=True, parents=True)
    refs = [traces(s, w) for s, w in KEYS]
    pairs = sorted({pair for _, _, k in refs for pair, v in k.items() if v})
    drawings = {
        c: compatible([r[0][c] for r in refs], c, align=landmarks) for c in EXTRA
    }
    for i, (s, w) in enumerate(KEYS):
        m = Font()
        for c in EXTRA:
            g = m.newGlyph(NAMES[c])
            g.width = round(refs[i][1][c])
            g.unicode = ord(c)
            drawings[c][i].replay(TransformPen(g.getPen(), (4, 0, 0, 4, 0, 0)))
        for a, b in pairs:
            m.kerning[UV2AGL[ord(a)], UV2AGL[ord(b)]] = refs[i][2][a, b]
        m.save(OUT / f"extra-{s}-{w}.ufo", overwrite=True)


CUSTOM = {
    " ": "TFM SPACE",
    "\u00a0": "Same advance as space",
    "…": "Three CM periods",
    "\\": "Mirrored slash",
    "'": "Straight tapered quote",
    '"': "Two straight quotes",
    "<": "Angle",
    ">": "Mirrored angle",
    "_": "Low rule",
    "|": "Vertical rule",
    "{": "Curved brace",
    "}": "Mirrored brace",
    "€": "C with two bars",
    "¢": "c with vertical stroke",
    "¥": "Y with two bars",
    "£": "Custom curved sterling with crossbar",
}


def glyphname(c):
    return UV2AGL.get(ord(c), f"uni{ord(c):04X}")


def manifest():
    rows = [
        {
            "code": f"U+{ord(c):04X}",
            "character": c,
            "glyph": glyphname(c),
            "cm_slot": DIRECT.get(c),
            "source": CUSTOM.get(c, "CM Roman"),
        }
        for c in sorted(set(DIRECT) | set(CUSTOM))
    ]
    return json.dumps(rows, ensure_ascii=False, indent=2) + "\n"


def symbols(m, w, amount):
    def new(c, width):
        glyph = m.newGlyph(glyphname(c))
        glyph.unicode = ord(c)
        glyph.width = round(width)
        return glyph

    def copy(g, c, x=0, mirror=False):
        pen = g.getPen()
        if mirror:
            pen = ReverseContourPen(pen)
        m[glyphname(c)].draw(TransformPen(pen, (-1 if mirror else 1, 0, 0, 1, x, 0)))

    def poly(g, *points):
        p = g.getPen()
        p.moveTo(points[0])
        for xy in points[1:]:
            p.lineTo(xy)
        p.closePath()

    def bar(g, x, y, width, height):
        poly(g, (x, y), (x, y + height), (x + width, y + height), (x + width, y))

    def bounds(c):
        p = BoundsPen(None)
        m[glyphname(c)].draw(p)
        return p.bounds

    def width(c):
        return m[glyphname(c)].width

    def reflect(c, src):
        copy(new(c, width(src)), src, width(src), True)

    h = bounds("H")[3]
    top = bounds("l")[3]
    bottom = bounds("(")[1]
    thickness = (145 if w == 400 else 215) + amount * 0.48
    new("\u00a0", width(" "))
    ell = new("…", 3 * width("."))
    for j in range(3):
        copy(ell, ".", j * width("."))
    reflect("\\", "/")
    unit = width("’")
    for n, c in enumerate(["'", '"'], 1):
        g = new(c, n * unit)
        for j in range(n):
            x = (j + 0.5) * unit
            t = thickness * 0.85
            poly(
                g,
                (x - t * 0.35, top - 840),
                (x - t, top),
                (x + t, top),
                (x + t * 0.35, top - 840),
            )
    wide = width("=")
    a = wide * 0.12
    b = wide - a
    t = thickness
    poly(
        new("<", wide),
        (a, 980 - t / 2),
        (a, 980 + t / 2),
        (b, 1960 + t / 2),
        (b, 1960 - t / 2),
        (a + t * 1.25, 980),
        (b, t / 2),
        (b, -t / 2),
    )
    reflect(">", "<")
    bar(new("_", width("0")), 0, -490, width("0"), t)
    bar(new("|", unit), (unit - t) / 2, bottom, t, top - bottom)
    g = new("{", width("0"))
    p = g.getPen()
    x = g.width * 0.55
    y = (top + bottom) / 2
    p.moveTo((x + 420, top))
    p.qCurveTo((x - t, top), (x - t, top - 730))
    p.lineTo((x - t, y + 540))
    p.qCurveTo((x - t, y + 60), (x - 790, y + 60))
    p.lineTo((x - 790, y - 60))
    p.qCurveTo((x - t, y - 60), (x - t, y - 540))
    p.lineTo((x - t, bottom + 730))
    p.qCurveTo((x - t, bottom), (x + 420, bottom))
    p.lineTo((x + 420, bottom + 110))
    p.qCurveTo((x + t * 0.4, bottom + 110), (x + t * 0.4, bottom + 730))
    p.lineTo((x + t * 0.4, y - 540))
    p.qCurveTo((x + t * 0.4, y - 120), (x - 350, y))
    p.qCurveTo((x + t * 0.4, y + 120), (x + t * 0.4, y + 540))
    p.lineTo((x + t * 0.4, top - 730))
    p.qCurveTo((x + t * 0.4, top - 110), (x + 420, top - 110))
    p.closePath()
    reflect("}", "{")
    for c, src in (("€", "C"), ("¢", "c"), ("¥", "Y")):
        g = new(c, width(src))
        copy(g, src)
        if c == "¢":
            bar(g, (g.width - t) / 2, -350, t, bounds("c")[3] + 700)
        else:
            for j in (0, 1):
                bar(
                    g,
                    g.width * (0.01 if c == "€" else 0.23),
                    h * (0.40 if c == "€" else 0.25) + j * 420,
                    g.width * 0.55,
                    t,
                )
    g = new("£", width("0") * 1.18)
    p = g.getPen()
    x = g.width
    p.moveTo((0.09 * x, 0))
    p.lineTo((0.09 * x, t))
    p.qCurveTo((0.33 * x, t * 2), (0.33 * x, h * 0.39))
    p.lineTo((0.26 * x, h * 0.67))
    p.qCurveTo((0.19 * x, h), (0.59 * x, h))
    p.qCurveTo((0.9 * x, h), (0.9 * x, 0.79 * h))
    p.qCurveTo((0.9 * x - t, 0.79 * h - t), (0.9 * x - 2 * t, 0.79 * h))
    p.qCurveTo((0.9 * x - 2 * t, h - t), (0.6 * x, h - t))
    p.qCurveTo((0.26 * x + 2 * t, h - t), (0.26 * x + 2 * t, 0.67 * h))
    p.lineTo((0.33 * x + 2 * t, h * 0.39))
    p.qCurveTo((0.33 * x + 2 * t, 0.22 * h), (0.27 * x, 2 * t))
    p.lineTo((0.74 * x, 2 * t))
    p.qCurveTo((0.91 * x, 2 * t), (0.91 * x, 0.21 * h))
    p.lineTo((0.97 * x, 0.21 * h))
    p.lineTo((0.93 * x, 0))
    p.closePath()
    bar(g, 0.10 * x, h * 0.42, 0.61 * x, t)


def dash_metrics(extra, size, weight):
    # Recover the unrounded vertical construction in comlig.mf. Keep
    # traced horizontal extents, including the deliberate overhang.
    def dimension(key):
        def value(font):
            return 4 * PARAMS[font][key]["per_1000_design_size"]

        if weight == 700 and EXTENDED:
            return value(driver(size, weight).stem)
        result = value(f"cmr{int(size)}")
        if weight == 700:
            result += value("cmb10") - value("cmr10")
        return result

    center = 0.61803 * dimension("x_height#")
    height = dimension("vair#")
    for name in ("endash", "emdash"):
        glyph = extra[name]
        bounds = BoundsPen(None)
        glyph.draw(bounds)
        _, low, _, high = bounds.bounds
        for ring in glyph:
            for point in ring.points:
                point.y = center + height * ((point.y - low) / (high - low) - 0.5)


def assemble():
    ds = DesignSpaceDocument.fromfile(BASE / "CPM.designspace")
    for item in ds.sources:
        loc = item.location
        w = int(loc["Weight"])
        s = min(SIZES, key=lambda x: abs(coordinate(x) - loc["OpticalSize"]))
        m = Font.open(item.path)
        extra = Font.open(OUT / f"extra-{s}-{w}.ufo")
        dash_metrics(extra, s, w)
        if loc["Grade"]:
            grade(
                extra,
                loc["Grade"],
                glyphs=[n for n in NAMES.values() if n not in ("B", "M")],
            )
            grade(extra, loc["Grade"], radius=460, glyphs=("B", "M"))
        for glyph in extra:
            m.addGlyph(glyph)
        m.kerning.update(extra.kerning)
        symbols(m, w, loc["Grade"])
        item.path = str(OUT / (item.name.replace(" ", "-") + ".ufo"))
        m.save(item.path, overwrite=True)
    ds.write(OUT / "CPM.designspace")
    compile_designspace(OUT, TARGET, "0.130", compensate_rounding)


if __name__ == "__main__":
    generate()
    assemble()
