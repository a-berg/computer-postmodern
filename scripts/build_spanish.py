"""Build Spanish Roman masters from the core Roman and original CM marks."""

import unicodedata

from build_ligatures import compensate_rounding
from build_roman import KEYS, glyphname
from build_roman import OUT as BASE
from build_weight import BUILD, EXTENDED, compile_designspace, coordinate, driver, grade
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.transformPen import TransformPen
from opsz_fit import compatible
from opsz_sources import ROOT, source, trace
from ufoLib2 import Font
from weight_fit import landmarks

OUT = BUILD / "spanish"
TARGET = OUT / "ComputerPostmodern-Test.ttf"
ACCENTED = "áéíóúüñÁÉÍÓÚÜÑ"
MARKS = "\u0301\u0308\u0303"
SYMBOLS = "ı" + MARKS + "¡¿"


def extract(s, w):
    # cmr5 uses ligs=1 and remaps inverted punctuation. cmbx5 uses ligs=2.
    inverted = (14, 15) if s == 5 and not (EXTENDED and w == 700) else (60, 62)
    slots = "".join(map(chr, (16, 19, 127, 126, *inverted)))
    frames, widths, _ = source(s, 2048, driver(s, w), slots)
    return {
        c: (trace(frames[slot], 2048, OUT, f"{s}-{w}-{ord(c)}"), widths[slot])
        for c, slot in zip(SYMBOLS, slots, strict=True)
    }


def generate():
    OUT.mkdir(exist_ok=True, parents=True)
    refs = [extract(*key) for key in KEYS]
    drawings = {
        c: compatible([r[c][0] for r in refs], c, align=landmarks) for c in SYMBOLS
    }
    for i, (s, w) in enumerate(KEYS):
        m = Font()
        for c in SYMBOLS:
            g = m.newGlyph(glyphname(c))
            g.unicode = ord(c)
            g.width = round(refs[i][c][1])
            drawings[c][i].replay(TransformPen(g.getPen(), (4, 0, 0, 4, 0, 0)))
        m.save(OUT / f"marks-{s}-{w}.ufo", overwrite=True)


def guillemets(m, w, g):
    width = m["zero"].width
    half = width * 0.22
    t = (175 if w == 400 else 265) + g * 0.46
    for c in "«»":
        glyph = m.newGlyph(glyphname(c))
        glyph.unicode = ord(c)
        glyph.width = width
        for start in (0.09, 0.46):
            x = width * start
            points = [
                (x, 880),
                (x + half, 1540),
                (x + half + t, 1540),
                (x + t, 880),
                (x + half + t, 220),
                (x + half, 220),
            ]
            if c == "»":
                points = [(width - x, y) for x, y in reversed(points)]
            pen = glyph.getPen()
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()


def accents(m, extra, slope=0):
    marks = []
    for c in SYMBOLS:
        glyph = extra[glyphname(c)]
        if c in MARKS:
            glyph.move((-round(glyph.width / 2), 0))
            glyph.width = 0
            glyph.appendAnchor({"name": "_top", "x": 0, "y": 0})
            marks.append(glyph.name)
        m.addGlyph(glyph)
    # Keep CM's built-in lowercase accent heights and raise capitals together.
    bases = "aeounıAEIOUN"
    rules = []
    for c in bases:
        base = m[glyphname(c)]
        x, y = round(base.width / 2), 1060 if c.isupper() else 0
        x += round(slope * y)
        base.appendAnchor({"name": "top", "x": x, "y": y})
        rules.append(f"pos base {base.name} <anchor {x} {y}> mark @TOP;")
    aliases = {}
    for c in ACCENTED:
        letter, mark = unicodedata.normalize("NFD", c)
        base = m[glyphname("ı" if letter == "i" else letter)]
        anchor = base.anchors[0]
        glyph = m.newGlyph(glyphname(c))
        glyph.unicode = ord(c)
        glyph.width = m[letter].width
        pen = glyph.getPen()
        pen.addComponent(base.name, (1, 0, 0, 1, 0, 0))
        pen.addComponent(glyphname(mark), (1, 0, 0, 1, anchor.x, anchor.y))
        aliases.setdefault(letter, []).append(glyph.name)
    for (a, b), value in list(m.kerning.items()):
        for left in [a] + aliases.get(a, []):
            for right in [b] + aliases.get(b, []):
                # The f/i clearance protects the dot. The acute replaces it
                # and the text stage checks the actual contours separately.
                if EXTENDED and (left, right) == ("f", "iacute"):
                    continue
                m.kerning[left, right] = value
    m.features.text += "\nmarkClass [" + " ".join(marks) + "] <anchor 0 0> @TOP;\n"
    m.features.text += "feature ccmp { sub i' @TOP by dotlessi; } ccmp;\n"
    m.features.text += "feature mark {\n" + "\n".join(rules) + "\n} mark;\n"


def assemble():
    ds = DesignSpaceDocument.fromfile(BASE / "CPM.designspace")
    for item in ds.sources:
        loc = item.location
        w = int(loc["Weight"])
        s = min(
            (s for s, weight in KEYS if w == weight),
            key=lambda x: abs(coordinate(x) - loc["OpticalSize"]),
        )
        m = Font.open(item.path)
        extra = Font.open(OUT / f"marks-{s}-{w}.ufo")
        if loc["Grade"]:
            grade(extra, loc["Grade"], glyphs=[glyphname(c) for c in SYMBOLS])
        accents(m, extra)
        guillemets(m, w, loc["Grade"])
        m.info.openTypeHheaAscender = 4100
        m.info.openTypeHheaDescender = -1100
        item.path = str(OUT / (item.name.replace(" ", "-") + ".ufo"))
        m.save(item.path, overwrite=True)
    ds.write(OUT / "CPM.designspace")
    compile_designspace(OUT, TARGET, "0.140", compensate_rounding)


if __name__ == "__main__":
    generate()
    assemble()
