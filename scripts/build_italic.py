"""Generate compatible italic masters from the CM text italic programs."""

from itertools import product

from build_ligatures import LIGS
from build_roman import DIRECT, glyphname
from build_weight import WEIGHTS
from fontTools.pens.transformPen import TransformPen
from inventory_cm import ASSIGNMENT, tex_points
from opsz_fit import compatible
from opsz_sources import ROOT, SIZES, SOURCE, source, trace
from ufoLib2 import Font
from weight_fit import landmarks

OUT = ROOT / "build/italic"
TARGET = OUT / "ComputerPostmodernTest-Italic.ttf"
KEYS = list(product(WEIGHTS, SIZES))
SLOTS = {glyphname(c): code for c, code in DIRECT.items()}
SLOTS.update(zip(LIGS, range(11, 16), strict=False))
SLOTS.update(
    {
        glyphname(c): slot
        for c, slot in zip("ı́̈̃¡¿", (16, 19, 127, 126, 60, 62), strict=False)
    }
)


def dimensions(name):
    text = (ROOT / SOURCE / f"{name}.mf").read_text()
    return {
        k: float(tex_points(v.strip()))
        for k, v in ASSIGNMENT.findall(text)
        if k.endswith("#")
    }


def driver(s, w):
    if w == 400:
        return ROOT / SOURCE / f"cmti{s}.mf"
    if s == 10:
        return ROOT / SOURCE / "cmbxti10.mf"
    regular, bold = dimensions("cmti10"), dimensions("cmbxti10")
    parent = f"cmti{s}"
    lines = [
        (ROOT / SOURCE / f"{parent}.mf")
        .read_text()
        .split("generate textit")[0]
        .replace("THIS IS THE OFFICIAL", "BASED ON THE OFFICIAL")
    ]
    for key, v in dimensions(parent).items():
        delta = (bold[key] - regular[key]) * s / 10
        if delta:
            lines.append(f"{key}:={v + delta:.7f}pt#;")
    path = OUT / f"cpmbxti{s}.mf"
    path.write_text("\n".join(lines) + "\ngenerate textit\n")
    return path


def extract(w, s):
    s = min(max(s, 7), 12)
    slots = "".join(map(chr, SLOTS.values()))
    frames, widths, kern = source(
        s, 2048, driver(s, w), slots, program=("textit", "itall", "italig")
    )
    paths = {
        n: trace(frames[chr(slot)], 2048, OUT, f"{s}-{w}-{n}")
        for n, slot in SLOTS.items()
    }
    return paths, widths, kern


def generate():
    OUT.mkdir(exist_ok=True, parents=True)
    native = {(w, s): extract(w, s) for w, s in KEYS if 7 <= s <= 12}
    refs = [native[w, min(max(s, 7), 12)] for w, s in KEYS]
    for n in SLOTS:
        counts = [sum(r.area > 2 for r in p[n].contours) for p, _, _ in refs]
        if len(set(counts)) > 1:
            print(n, counts, flush=True)
    labels = {glyphname(c): c for c in [*DIRECT, "̈"]}
    drawings = {
        n: compatible([r[0][n] for r in refs], labels.get(n, n), align=landmarks)
        for n in SLOTS
    }
    for i, (w, s) in enumerate(KEYS):
        m = Font()
        _, widths, kern = refs[i]
        for n, slot in SLOTS.items():
            glyph = m.newGlyph(n)
            glyph.width = round(widths[chr(slot)])
            drawings[n][i].replay(TransformPen(glyph.getPen(), (4, 0, 0, 4, 0, 0)))
        for c in [*DIRECT, "ı", "́", "̈", "̃", "¡", "¿"]:
            m[glyphname(c)].unicode = ord(c)
        for a, b in product(SLOTS, repeat=2):
            k = kern[chr(SLOTS[a]) + chr(SLOTS[b])]
            if k:
                m.kerning[a, b] = round(k)
        space = m.newGlyph("space")
        space.width = round(widths[" "])
        space.unicode = 32
        m.save(OUT / f"ink-{s}-{w}.ufo", overwrite=True)


def finish(vf):
    from build_text import small_size_ligatures

    small_size_ligatures(vf)
    vf["head"].macStyle = 2
    vf["OS/2"].fsSelection = 1
    vf["post"].italicAngle = -14.03624
    vf["hhea"].caretSlopeRise = 4
    vf["hhea"].caretSlopeRun = 1
    names = vf["name"]
    for key, value in {
        2: "Italic",
        3: "0.390;ComputerPostmodernTest-Italic",
        4: "Computer Postmodern Test Italic",
        6: "ComputerPostmodernTest-Italic",
        16: "Computer Postmodern Test",
        17: "Italic",
    }.items():
        names.removeNames(nameID=key)
        names.setName(value, key, 3, 1, 1033)
    for instance in vf["fvar"].instances:
        name = "Bold Italic" if instance.coordinates["wght"] == 700 else "Italic"
        if instance.coordinates["GRAD"]:
            name += f" Grade {instance.coordinates['GRAD']:g}"
        names.setName(name, instance.subfamilyNameID, 3, 1, 1033)


def assemble():
    from build_roman import symbols
    from build_spanish import SYMBOLS, accents, guillemets
    from build_weight import compile_designspace, coordinate, grade
    from fontTools.designspaceLib import DesignSpaceDocument

    parent = ROOT / "build/bx/text"
    ds = DesignSpaceDocument.fromfile(parent / "CPM.designspace")
    for item in ds.sources:
        loc = item.location
        g, w = int(loc["Grade"]), int(loc["Weight"])
        s = min(SIZES, key=lambda a: abs(coordinate(a) - loc["OpticalSize"]))
        original = Font.open(item.path)
        m = Font.open(OUT / f"ink-{s}-{w}.ufo")
        m.addGlyph(original[".notdef"])
        m.info.familyName = "Computer Postmodern Test"
        m.info.styleName = "Italic"
        m.info.unitsPerEm = 4000
        m.info.openTypeHheaAscender = 4100
        m.info.openTypeHheaDescender = -1100
        m.info.capHeight = round(m["H"].getBounds(m).yMax)
        m.info.xHeight = round(m["x"].getBounds(m).yMax)
        if g:
            special = ("B", "M", "six", "ff", "fl", "ffi")
            grade(m, g, glyphs=[n for n in SLOTS if n not in special])
            grade(m, g, radius=460, glyphs=("B", "M", "six", "fl"))
            # Preserve the narrow opening between the two ascending f strokes.
            points = [p for contour in m["ffi"] for p in contour.points]
            before = [(p.x, p.y) for p in points]
            grade(m, g, radius=640, glyphs=("ff", "ffi"))
            if w == 700:
                for p, (x, y) in zip(points, before, strict=False):
                    factor = min(1, max(0, (y - 1800) / 400)) * max(
                        0, min(1, (1100 - abs(x - 2100)) / 500)
                    )
                    p.x -= 0.62 * factor * (p.x - x)
                    p.y -= 0.62 * factor * (p.y - y)
        extra = Font()
        for c in SYMBOLS:
            n = glyphname(c)
            extra.addGlyph(m[n])
            del m[n]
        rules = [
            f"sub {' '.join(n)} by {n};" for n in sorted(LIGS, key=len, reverse=True)
        ]
        m.features.text = "feature liga { " + " ".join(rules) + " } liga;"
        accents(m, extra, slope=0.25)
        symbols(m, w, g)
        guillemets(m, w, g)
        item.path = str(
            OUT / (item.name.replace("Roman", "Italic").replace(" ", "-") + ".ufo")
        )
        m.save(item.path, overwrite=True)
    ds.write(OUT / "CPM.designspace")
    compile_designspace(OUT, TARGET, "0.390", finalize=finish)


if __name__ == "__main__":
    generate()
    assemble()
