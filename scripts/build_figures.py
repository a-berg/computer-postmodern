"""Editorial figures and punctuation for the Roman 0.3 candidate."""

from string import digits

from build_caps import KEYS, SIZES, coordinate
from build_caps import OUT as BASE
from build_ligatures import compensate_rounding
from build_roman import glyphname
from build_text import small_size_ligatures
from build_weight import compile_designspace, grade
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.transformPen import TransformPen
from opsz_fit import compatible
from opsz_sources import ROOT, SOURCE, source, trace
from ufoLib2 import Font
from weight_fit import landmarks

OUT = ROOT / "build/figures"
TARGET = OUT / "ComputerPostmodern-Test.ttf"


def extract(w, s):
    if w == 700:
        s = min(s, 12)
    driver = f"cmr{int(s)}" if w == 400 else f"cmbx{s}"
    mf = (ROOT / SOURCE / f"{driver}.mf").read_text().split("generate roman")[0]
    mf = mf.replace("THIS IS THE OFFICIAL", "BASED ON THE OFFICIAL")
    return capture(w, s, mf, OUT)


def capture(w, s, mf, out):
    path = out / f"cpmold{int(s)}w{w}.mf"
    path.write_text(
        mf
        + """
mode_setup; font_setup;
input romanu;
input olddig;
font_normal_space 6u#+2letter_fit#;
font_quad 18u#+4letter_fit#;
bye.
"""
    )
    frames, widths, _ = source(s, 2048, path, digits, program=("olddig",))
    return {c: trace(frames[c], 2048, out, f"{s}-{w}-{c}") for c in digits}, widths


def generate(out=OUT, extractor=extract):
    out.mkdir(exist_ok=True, parents=True)
    refs = [extractor(*key) for key in KEYS]
    drawings = {
        c: compatible([r[0][c] for r in refs], c, align=landmarks) for c in digits
    }
    for i, (w, s) in enumerate(KEYS):
        m = Font()
        for c in digits:
            glyph = m.newGlyph(glyphname(c) + ".tosf")
            glyph.width = round(refs[i][1][c])
            drawings[c][i].replay(TransformPen(glyph.getPen(), (4, 0, 0, 4, 0, 0)))
        m.save(out / f"old-{s}-{w}.ufo", overwrite=True)


def alternate(m, name, source_glyph, scale=1, dx=0, dy=0, width=None):
    glyph = m.newGlyph(name)
    glyph.width = round(source_glyph.width * scale if width is None else width)
    source_glyph.draw(TransformPen(glyph.getPen(), (scale, 0, 0, scale, dx, dy)))
    return glyph


def fraction_bar(m, w, g):
    bar = m.newGlyph("fraction")
    bar.unicode = 0x2044
    bar.width = 1200
    half = (72 if w == 400 else 115) + 0.30 * g
    pen = bar.getPen()
    pen.moveTo((20 - half, -100))
    pen.lineTo((20 + half, -100))
    pen.lineTo((1180 + half, 2750))
    pen.lineTo((1180 - half, 2750))
    pen.closePath()


def features():
    rules = []
    for tag, suffix in (
        ("ln", ""),
        ("old", ".tosf"),
        ("prop", ".pnum"),
        ("po", ".posf"),
        ("up", ".sups"),
        ("down", ".subs"),
        ("numer", ".numr"),
        ("denom", ".dnom"),
    ):
        names = " ".join(glyphname(c) + suffix for c in digits)
        rules.append(f"@{tag} = [{names}];")
    rules.append("""
feature onum { sub @ln by @old; sub @prop by @po; } onum;
feature lnum { sub @old by @ln; sub @po by @prop; } lnum;
feature pnum { sub @ln by @prop; sub @old by @po; } pnum;
feature tnum { sub @prop by @ln; sub @po by @old; } tnum;
@fig = [@ln @old @prop @po];
""")
    for tag, cls in (
        ("sups", "up"),
        ("subs", "down"),
        ("numr", "numer"),
        ("dnom", "denom"),
    ):
        rules.append(f"feature {tag} {{")
        for group in ("ln", "old", "prop", "po"):
            rules.append(f"sub @{group} by @{cls};")
        if tag in ("sups", "subs"):
            for c in "+-()":
                name = glyphname(c)
                rules.append(f"sub {name} by {name}.{tag};")
        rules.append(f"}} {tag};")
    rules.append("""
feature frac {
  sub @fig slash' @fig by fraction;
  lookup Numerators {
    rsub @ln' [fraction @numer] by @numer;
    rsub @old' [fraction @numer] by @numer;
    rsub @prop' [fraction @numer] by @numer;
    rsub @po' [fraction @numer] by @numer;
  } Numerators;
  lookup Denominators {
    sub [fraction @denom] @ln' by @denom;
    sub [fraction @denom] @old' by @denom;
    sub [fraction @denom] @prop' by @denom;
    sub [fraction @denom] @po' by @denom;
  } Denominators;
} frac;
feature case {
""")
    for c in CASE:
        name = glyphname(c)
        rules.append(f"sub {name} by {name}.case;")
    rules.append("} case;")
    return "\n".join(rules)


CASE = "()[]{}-–—«»¡¿"


def extend(m, s, w, g, out=OUT, base=BASE, prepare=None):
    old = Font.open(out / f"old-{s}-{w}.ufo")
    if prepare:
        prepare(old)
    if g:
        grade(
            old,
            g,
            radius=340,
            glyphs=[glyph.name for glyph in old if glyph.name != "two.tosf"],
        )
        grade(old, g, radius=460, glyphs=["two.tosf"])
    for glyph in old:
        m.addGlyph(glyph)
    # Reuse a smaller optical design for reduced figures. Freeze its
    # metrics across grade and centre the two heights on the same axis.
    subsize = min(SIZES, key=lambda a: abs(a - min(s, 12 if w == 700 else s) * 0.65))
    reduced = Font.open(base / f"Roman-{subsize}-{w}-G{g}.ufo")
    for c in digits:
        name = glyphname(c)
        width = m[name].width
        assert m[name + ".tosf"].width == width
        factor = (1, 0.87, 0.98, 0.99, 1.04, 0.98, 1, 0.97, 0.99, 1)[int(c)]
        advance = round(width * factor)
        for src, dst in (("", ".pnum"), (".tosf", ".posf")):
            alternate(
                m,
                name + dst,
                m[name + src],
                dx=round((advance - width) / 2),
                width=advance,
            )
        for tag, shift in (("numr", 1250), ("dnom", 0)):
            alternate(m, name + "." + tag, reduced[name], 0.55, dy=shift)
    for c in digits + "+-()":
        name = glyphname(c)
        for tag, shift in (("sups", 1520), ("subs", -450 if c in digits else -350)):
            alternate(m, name + "." + tag, reduced[name], 0.63, dy=shift)
    for c in CASE:
        name = glyphname(c)
        rise = 365 if c in "()[]{}" else 480
        if c in "¡¿":
            rise = 720
        alternate(m, name + ".case", m[name], dy=rise)
    fraction_bar(m, w, g)
    m.features.text += "\n" + features()


def assemble():
    ds = DesignSpaceDocument.fromfile(BASE / "CPM.designspace")
    for item in ds.sources:
        loc = item.location
        w, g = int(loc["Weight"]), int(loc["Grade"])
        s = min(SIZES, key=lambda a: abs(coordinate(a) - loc["OpticalSize"]))
        m = Font.open(item.path)
        extend(m, s, w, g)
        item.path = str(OUT / (item.name.replace(" ", "-") + ".ufo"))
        m.save(item.path, overwrite=True)
    ds.write(OUT / "CPM.designspace")
    compile_designspace(OUT, TARGET, "0.300", compensate_rounding, small_size_ligatures)


if __name__ == "__main__":
    generate()
    assemble()
