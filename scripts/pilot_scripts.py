from io import BytesIO

import pathops
import uharfbuzz as hb
from check_latin import shape_lang
from check_text import contacts, outlines
from space_latin import adjustments

"""Small script studies at 10 TeX pt for reader review."""
from itertools import product
from unicodedata import normalize

from build_family import label
from build_latin import OUT as LATIN
from build_latin import (
    ROOT,
    SOURCE,
    TAGS,
    Font,
    component,
    glyphname,
    grade,
    source,
    trace,
)
from build_opsz import compile_master
from fontTools.pens.transformPen import TransformPen

OUT = ROOT / "build/scripts"
GREEK = {
    "Σ": 6,
    "Γ": 0,
    "Δ": 1,
    "Π": 5,
    "Ω": 10,
    "α": 11,
    "γ": 13,
    "δ": 14,
    "η": 17,
    "ι": 19,
    "κ": 20,
    "λ": 21,
    "μ": 22,
    "σ": 27,
    "τ": 28,
    "υ": 29,
    "φ": 39,
    "ω": 33,
    "ς": 38,
}


def greek(tag, w):
    driver = (
        ("cmti10" if w == 400 else "cmbxti10")
        if tag == "Italic"
        else ("cmr10" if w == 400 else "cmbx10")
    )
    mf = (
        (ROOT / SOURCE / (driver + ".mf"))
        .read_text()
        .split("generate ")[0]
        .replace("THIS IS THE OFFICIAL", "BASED ON THE OFFICIAL")
    )
    path = OUT / f"cpmel{driver}.mf"
    path.write_text(
        mf
        + """
mode_setup; font_setup;
input romanu;
input greeku;
input greekl;
font_normal_space 6u#+2letter_fit#;
font_quad 18u#+4letter_fit#;
bye.
"""
    )
    frames, widths, _ = source(
        10, 2048, path, "".join(map(chr, GREEK.values())), program=("greekl", "greeku")
    )
    m = Font()
    for c, code in GREEK.items():
        name = glyphname(c)
        p = trace(frames[chr(code)], 2048, OUT, f"{driver}-{name}")
        glyph = m.newGlyph(name)
        glyph.unicode = ord(c)
        glyph.width = round(widths[chr(code)])
        from opsz_fit import compatible

        paths = compatible([p], name)
        paths[0].replay(TransformPen(glyph.getPen(), (4, 0, 0, 4, 0, 0)))
    m.save(OUT / f"{tag}-{w}.ufo", overwrite=True)


GRADES = (0, 140, 175)
WORDS = (
    "Γ Δ Π Σ Ω   ΑΜΜΟΣ   ΚΟΣΜΟΣ",
    "α γ δ η ι κ λ μ ο σ ς τ υ φ ω",
    "κόσμος  γλώσσα  στάση  ήλιος",
    "ά ή ί ό ύ ώ   ϊ ϋ ΐ ΰ   Μαΐου  άυλος",
)
ACCENTS = "άήίόύώϊϋΐΰ"


def shared(m, c, src):
    glyph = m.newGlyph(glyphname(c))
    glyph.width = m[glyphname(src)].width
    glyph.unicode = ord(c)
    component(glyph, glyphname(src))


ALPHABET = "".join(GREEK) + "οΟΜΑΙΚ" + ACCENTS
PAIRS = " ".join(a + b for a, b in product(ALPHABET, repeat=2))


def make(tag, w, g, spacing=None):
    m = Font.open(LATIN / tag / f"Roman-10-{w}-G{g}.ufo")
    slope = 0.25 if tag == "Italic" else 0
    extra = Font.open(OUT / f"{tag}-{w}.ufo")
    if g:
        grade(extra, g, glyphs=list(extra.keys()))
    for glyph in extra:
        m.addGlyph(glyph)
    for c, src in zip("οΟΜΑΙΚ", "oOMAIK", strict=True):
        shared(m, c, src)
    top = []
    for c in "αηιουω":
        base = m[glyphname(c)]
        top.append(
            f"pos base {base.name} <anchor {round(base.width / 2)} 0> mark @TOP;"
        )
    m.features.text += "\nfeature mark { " + " ".join(top) + " } mark;\n"
    dx, dy = round(slope * 960), 960
    m.features.text += f"""markClass acutecomb <anchor 0 0> @TONOS;
feature mkmk {{ pos mark uni0308 <anchor {dx} {dy}> mark @TONOS; }} mkmk;
"""
    for c in ACCENTS:
        seq = normalize("NFD", c)
        base = m[glyphname(seq[0])]
        glyph = m.newGlyph(glyphname(c))
        glyph.width = base.width
        glyph.unicode = ord(c)
        component(glyph, base.name)
        for i, mark in enumerate(seq[1:]):
            component(glyph, glyphname(mark), round(base.width / 2) + i * dx, i * dy)
    m.kerning.update(spacing or {})
    vf = compile_master(m)
    label(vf, bool(slope), w == 700, version="0.491")
    if slope:
        vf["post"].italicAngle = -14.036
    vf.recalcTimestamp = False
    vf["head"].created = vf["head"].modified = 3880137600
    return vf


def hbfont(vf):
    buf = BytesIO()
    vf.save(buf)
    return hb.Font(hb.Face(buf.getvalue()))


def test(tag, w, g, spacing):
    vf = make(tag, w, g, spacing)
    font = hbfont(vf)
    vf.save(OUT / f"{tag}-{w}-{g}.ttf")
    paths = outlines(font)
    for c in GREEK:
        p = paths[font.get_nominal_glyph(ord(c))]
        if (
            len(list(p.contours)) != len(list(pathops.simplify(p).contours))
            or p.bounds[1] < -1100
        ):
            raise ValueError((tag, w, g, c, p.bounds))
    runs = []
    for line in (*WORDS, PAIRS):
        run = shape_lang(font, line, {}, "el")
        assert all(r[0] for r in run), line
        assert run == shape_lang(font, normalize("NFD", line), {}, "el")
        assert not list(contacts(paths, run)), (tag, w, g)
        runs.append(run)
    for subtable in vf["cmap"].tables:
        for c in ACCENTS:
            subtable.cmap.pop(ord(c), None)
    fallback = hbfont(vf)
    for c in ACCENTS:
        seq = normalize("NFD", c)
        run = shape_lang(fallback, seq, {}, "el")
        assert len(run) == len(seq), (c, run)
        assert run[0][1] == shape_lang(font, c, {}, "el")[0][1]
        for i, mark in enumerate(run[1:]):
            dx = 240 * i if tag == "Italic" else 0
            assert abs(run[0][1] / 2 + mark[3] - dx) <= 1, (tag, c, run)
            assert mark[1] == 0 and mark[4] == 960 * i, (c, run)
        p = paths[font.get_nominal_glyph(ord(c))]
        assert p.bounds[3] < 4100 and len(list(pathops.simplify(p).contours)) == len(
            list(p.contours)
        ), (tag, w, g, c)
    return runs


def build():
    if not __debug__:
        raise RuntimeError("Run without -O")
    for t, w in product(TAGS, (400, 700)):
        spacing = adjustments(hbfont(make(t, w, 175)), t, 10, w, PAIRS)
        print(t, w, len(spacing))
        base = test(t, w, 0, spacing)
        for g in GRADES[1:]:
            assert test(t, w, g, spacing) == base


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    for t, w in product(TAGS, (400, 700)):
        greek(t, w)
    build()
