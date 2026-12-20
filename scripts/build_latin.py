"""Extend both family faces with CM specials, accents and regional punctuation."""

from pathlib import Path
from string import ascii_letters
from unicodedata import normalize

from build_family import OUT as FAMILY
from build_family import caps, figures, italic, label
from build_ligatures import compensate_rounding
from build_roman import glyphname
from build_spanish import ACCENTED
from build_text import small_size_ligatures
from build_weight import compile_designspace, coordinate, grade
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.transformPen import TransformPen
from languages import manifest, points
from opsz_fit import compatible
from opsz_sources import ROOT, SOURCE, source, trace
from pilot_caps import sc
from ufoLib2 import Font
from weight_fit import landmarks

OUT = ROOT / "build/latin"
SLOTS = {"ß": 25, "æ": 26, "œ": 27, "Æ": 29, "Œ": 30, "̧": 24}
TAGS = ("Regular", "Italic")


def extract(folder, w, s):
    slanted = folder.name == "Italic"
    if slanted:
        s = max(7, min(12, s))
        driver = italic.driver(s, w)
    else:
        if w == 700:
            s = min(12, s)
        driver = ROOT / SOURCE / (f"cmr{int(s)}.mf" if w == 400 else f"cmbx{s}.mf")
    frames, widths, _ = source(
        s,
        2048,
        driver,
        "".join(map(chr, SLOTS.values())),
        program=("italsp" if slanted else "romspl", "romspu", "accent"),
    )
    cap = (FAMILY if slanted else caps.OUT) / f"cpmsc{int(s)}w{w}.mf"
    if not slanted and (s, w) == (10, 400):
        cap = caps.ORIGINAL
    small, adv, _ = source(s, 2048, cap, chr(26) + chr(27), program=("csc", "romspu"))
    data = {}
    for c, slot in SLOTS.items():
        name = glyphname(c)
        data[name] = (
            trace(frames[chr(slot)], 2048, folder, f"{s}-{w}-{name}"),
            widths[chr(slot)],
        )
        if c in "æœ":
            data[name + ".sc"] = (
                trace(small[chr(slot)], 2048, folder, f"{s}-{w}-{name}-sc"),
                adv[chr(slot)],
            )
    return data


def generate(folder):
    folder.mkdir(exist_ok=True, parents=True)
    refs = [extract(folder, *key) for key in caps.KEYS]
    drawings = {}
    for name in refs[0]:
        paths = [ref[name][0] for ref in refs]
        print(
            folder.name,
            name,
            [sum(c.area > 2 for c in p.contours) for p in paths],
            flush=True,
        )
        drawings[name] = compatible(paths, name, align=landmarks)
    for i, (w, s) in enumerate(caps.KEYS):
        m = Font()
        for name, paths in drawings.items():
            glyph = m.newGlyph(name)
            glyph.width = round(refs[i][name][1])
            paths[i].replay(TransformPen(glyph.getPen(), (4, 0, 0, 4, 0, 0)))
        m.save(folder / f"extra-{s}-{w}.ufo", overwrite=True)


LATIN = {tag: r for tag, r in manifest().items() if r["script"] == "Latn"}
CHARS = sorted(set().union(*(points(r) for r in LATIN.values())))
NEW = "".join(
    chr(c)
    for c in CHARS
    if chr(c).islower() and chr(c) not in ascii_letters + ACCENTED + "ªº"
)


def sharp(m, w, g, slope):
    # Capital sharp S with a diagonal shoulder and a separate lower terminal.
    glyph = m.newGlyph(glyphname("ẞ"))
    glyph.width = m["B"].width
    h = m.info.capHeight
    t = (0.13 if w == 400 else 0.205) + g * 0.00015
    hair = (0.045 if w == 400 else 0.075) + g * 0.00016
    pen = TransformPen(glyph.getPen(), (glyph.width, 0, slope * h, h, 0, 0))
    pen.moveTo((0.045, 0))
    pen.lineTo((0.045, hair))
    pen.lineTo((0.15, hair))
    pen.lineTo((0.15, 0.66))
    pen.qCurveTo((0.15, 1.015), (0.55, 1.015))
    pen.qCurveTo((0.77, 1.015), (0.885, 0.88))
    pen.lineTo((0.65, 0.605))
    pen.qCurveTo((0.945, 0.55), (0.945, 0.3))
    pen.qCurveTo((0.945, -0.01), (0.63, -0.01))
    pen.qCurveTo((0.535, -0.01), (0.46, 0.036))
    pen.lineTo((0.46, 0.205))
    pen.lineTo((0.46 + hair, 0.205))
    pen.qCurveTo((0.475 + hair, hair), (0.63, hair))
    pen.qCurveTo((0.945 - t, hair), (0.945 - t, 0.275))
    pen.qCurveTo((0.945 - t, 0.485), (0.50, 0.54))
    pen.lineTo((0.50, 0.54 + hair))
    pen.lineTo((0.72, 0.87))
    pen.qCurveTo((0.65, 1 - hair), (0.55, 1 - hair))
    pen.qCurveTo((0.15 + t, 1 - hair), (0.15 + t, 0.68))
    pen.lineTo((0.15 + t, hair))
    pen.lineTo((0.42, hair))
    pen.lineTo((0.42, 0))
    pen.closePath()


def component(g, name, x=0, y=0):
    g.getPen().addComponent(name, (1, 0, 0, 1, round(x), round(y)))


def punctuation(m, slope):
    for c, src in (
        ("‐", "-"),
        ("‚", "’"),
        ("„", "”"),
        ("·", "."),
        ("ª", "a"),
        ("º", "o"),
    ):
        source = m[glyphname(src)]
        rise = {"‐": 0, "·": 700, "ª": 1500, "º": 1500, "‚": -2070, "„": -2070}[c]
        scale = 0.65 if c in "ªº" else 1
        figures.alternate(
            m, glyphname(c), source, scale, dx=round(slope * rise), dy=rise
        )
    m.newGlyph(glyphname(" ")).width = round(0.55 * m["space"].width)
    for c in "‐‚„·ªº ":
        m[glyphname(c)].unicode = ord(c)
    for c in ("l", "L", "l.sc"):
        for pair in [(c, glyphname("·")), (glyphname("·"), c)]:
            m.kerning[pair] = -100


def extend(m, extra, w, g, slope):
    if g:
        grade(extra, g, radius=370, glyphs=list(extra.keys()))
    for glyph in extra:
        m.addGlyph(glyph)
    for c in SLOTS:
        m[glyphname(c)].unicode = ord(c)
    for src, c in [("^", "̂"), ("`", "̀")]:
        glyph = figures.alternate(m, glyphname(c), m[glyphname(src)])
        glyph.unicode = ord(c)
    for c in "̧̂̀":
        glyph = m[glyphname(c)]
        glyph.move((-round(glyph.width / 2), 0))
        glyph.width = 0
    sharp(m, w, g, slope)
    m[glyphname("ẞ")].unicode = ord("ẞ")
    glyph = m.newGlyph(sc("ß"))
    glyph.width = 2 * m["s.sc"].width
    component(glyph, "s.sc")
    component(glyph, "s.sc", m["s.sc"].width)
    punctuation(m, slope)
    # Match the pre-grade anchor used in the existing small capitals.
    rise = m[sc("á")].components[1].transformation.dy
    aliases = {}
    for c in NEW:
        if c in SLOTS:
            continue
        for char in (c, c.upper(), c + ".sc"):
            small = char.endswith(".sc")
            base, mark = normalize("NFD", char[0])
            src = sc(base) if small else glyphname("ı" if base == "i" else base)
            name = sc(c) if small else glyphname(char)
            glyph = m.newGlyph(name)
            if not small:
                glyph.unicode = ord(char)
            glyph.width = m[src].width
            component(glyph, src)
            y = (
                60
                if mark == "̧"
                else (rise if small else (1060 if char.isupper() else 0))
            )
            component(glyph, glyphname(mark), glyph.width / 2 + slope * y, y)
            aliases.setdefault(sc(base) if small else base, []).append(name)
    for (a, b), value in list(m.kerning.items()):
        for left in [a] + aliases.get(a, []):
            for right in [b] + aliases.get(b, []):
                m.kerning[left, right] = value
    fea = m.features.text.replace(
        "markClass [acutecomb", "markClass [gravecomb uni0302 acutecomb"
    )
    for tag in ("smcp", "c2sc"):
        rules = " ".join(
            f"sub {glyphname(c if tag == 'smcp' else ('ẞ' if c == 'ß' else c.upper()))} by {sc(c)};"
            for c in NEW
        )
        fea = fea.replace("feature " + tag + " {", "feature " + tag + " { " + rules)
    fea += "\nmarkClass uni0327 <anchor 0 0> @BOTTOM;\nfeature mark {\n"
    for name in ("C", "c", "c.sc"):
        fea += f"pos base {name} <anchor {round(m[name].width / 2 + slope * 60)} 60> mark @BOTTOM;\n"
    for name, y in [("y", 0), ("Y", 1060), ("y.sc", rise)]:
        fea += f"pos base {name} <anchor {round(m[name].width / 2 + slope * y)} {y}> mark @TOP;\n"
    m.features.text = fea + "} mark;\n"


def assemble(tag):
    folder = OUT / tag
    slanted = tag == "Italic"
    ds = DesignSpaceDocument.fromfile(
        (FAMILY if slanted else figures.OUT) / "CPM.designspace"
    )
    for item in ds.sources:
        loc = item.location
        w, g = int(loc["Weight"]), int(loc["Grade"])
        s = min(caps.SIZES, key=lambda a: abs(coordinate(a) - loc["OpticalSize"]))
        m = Font.open(item.path)
        extra = Font.open(folder / f"extra-{s}-{w}.ufo")
        extend(m, extra, w, g, 0.25 if slanted else 0)
        item.path = str(folder / Path(item.path).name)
        m.save(item.path, overwrite=True)
    ds.write(folder / "CPM.designspace")
    compile_face(tag)


def compile_face(tag, spacing=None):
    slanted = tag == "Italic"

    def finalize(vf):
        (italic.finish if slanted else small_size_ligatures)(vf)
        label(vf, slanted, version="0.490")

    def prepare(m, loc):
        if not slanted:
            compensate_rounding(m, loc)
        if spacing:
            s = min(caps.SIZES, key=lambda a: abs(coordinate(a) - loc["OpticalSize"]))
            idx = caps.SIZES.index(s) * 2 + int(loc["Weight"] == 700)
            for pair, values in spacing.items():
                key = tuple(pair.split())
                m.kerning[key] = m.kerning.get(key, 0) + values[idx]

    compile_designspace(
        OUT / tag, OUT / f"ComputerPostmodernTest-{tag}.ttf", "0.490", prepare, finalize
    )


if __name__ == "__main__":
    for tag in TAGS:
        generate(OUT / tag)
        assemble(tag)
