"""Build the 10 TeX pt regular small-cap pilot from Knuth's cmcsc10."""

from itertools import product
from unicodedata import normalize

from build_opsz import compile_master
from build_spanish import glyphname
from build_weight import GRADES, grade
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib import build
from opsz_sources import ROOT, SOURCE, source, trace
from ufoLib2 import Font

OUT = ROOT / "build/caps"
TARGET = OUT / "CPM-SmallCaps-Pilot.ttf"
BASE = "acehilmnorstuv"
LETTERS = BASE + "áéíóúüñ"
FAMILY = "Computer Postmodern Small Caps Pilot"


def sc(c):
    return glyphname(c.lower()) + ".sc"


def add_caps(m, paths, widths, kern, g):
    for c in BASE:
        glyph = m.newGlyph(sc(c))
        glyph.width = round(widths[c])
        pen = Cu2QuPen(glyph.getPen(), max_err=0.6, reverse_direction=True)
        paths[c].draw(TransformPen(pen, (4, 0, 0, 4, 0, 0)))
    if g:
        grade(m, g, glyphs=[sc(c) for c in BASE])

    # Raise the lowercase marks by the difference in flat heights.
    for c in LETTERS[len(BASE):]:
        letter, mark = normalize("NFD", c)
        glyph = m.newGlyph(sc(c))
        glyph.width = m[sc(letter)].width
        pen = glyph.getPen()
        pen.addComponent(sc(letter), (1, 0, 0, 1, 0, 0))
        pen.addComponent(glyphname(mark), (1, 0, 0, 1, round(glyph.width / 2), 332))

    for a, b in product(LETTERS + LETTERS.upper(), LETTERS):
        pair = normalize("NFD", a)[0] + normalize("NFD", b)[0]
        if kern[pair]:
            left = sc(a) if a.islower() else glyphname(a)
            m.kerning[left, sc(b)] = round(kern[pair])
    rules = []
    for tag, chars in (("smcp", LETTERS), ("c2sc", LETTERS.upper())):
        subs = " ".join(f"sub {glyphname(c)} by {sc(c)};" for c in chars)
        rules.append(f"feature {tag} {{ {subs} }} {tag};")
    m.features.text = "\n".join(rules) + "\n" + m.features.text


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    frames, widths, kern = source(
        10, 2048, ROOT / SOURCE / "cmcsc10.mf", BASE + BASE.upper(),
        program=("csc", "cscspu"),
    )
    paths = {c: trace(frames[c], 2048, OUT, c) for c in BASE}
    ds = DesignSpaceDocument()
    ds.addAxisDescriptor(name="Grade", tag="GRAD", minimum=0, default=0, maximum=175)
    for g in GRADES:
        m = Font.open(ROOT / f"build/bx/text/Roman-10-400-G{g}.ufo")
        m.info.familyName = FAMILY
        add_caps(m, paths, widths, kern, g)
        ds.addSourceDescriptor(name=f"Grade {g}", location={"Grade": g},
                               font=compile_master(m))
    vf, _, _ = build(ds)
    vf.recalcTimestamp = False
    vf["head"].created = vf["head"].modified = 3880137600
    vf["OS/2"].fsType = 0
    vf["name"].setName("SIL Open Font License 1.1", 13, 3, 1, 1033)
    vf.save(TARGET)


if __name__ == "__main__":
    main()
