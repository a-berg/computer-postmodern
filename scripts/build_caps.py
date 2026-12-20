"""Generate dedicated small capitals for the Roman variable family."""

import re
from itertools import product
from string import ascii_lowercase
from unicodedata import normalize

from build_ligatures import compensate_rounding
from build_spanish import glyphname
from build_text import small_size_ligatures
from build_weight import PARAMS, WEIGHTS, compile_designspace, coordinate, grade
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.transformPen import TransformPen
from opsz_fit import compatible
from opsz_sources import ROOT, SIZES, SOURCE, source, trace
from pilot_caps import sc
from ufoLib2 import Font
from weight_fit import landmarks

BASE = ROOT / "build/bx/text"
OUT = ROOT / "build/smallcaps"
TARGET = OUT / "ComputerPostmodern-Test.ttf"
LETTERS = ascii_lowercase + "áéíóúüñ"
KEYS = list(product(WEIGHTS, SIZES))
ORIGINAL = ROOT / SOURCE / "cmcsc10.mf"


def driver(s, w):
    if (s, w) == (10, 400):
        return ORIGINAL
    name = f"cmr{int(s)}" if w == 400 else f"cmbx{min(s, 12)}"
    params = PARAMS[name]
    roman = (ROOT / SOURCE / (name + ".mf")).read_text().split("generate roman")[0]
    roman = roman.replace("THIS IS THE OFFICIAL", "BASED ON THE OFFICIAL")
    roman = re.sub(r"ligs:=\d;", "ligs:=1;", roman)
    return custom_driver(s, w, roman, params, OUT)


def custom_driver(s, w, roman, params, out):
    path = out / f"cpmsc{int(s)}w{w}.mf"
    lines = [roman]
    for key, num, den in re.findall(
        r"^lower\.(\w+#):=([\d.]+)(?:/(\d+))?pt#;", ORIGINAL.read_text(), re.MULTILINE
    ):
        base = PARAMS["cmr10"][key]["tex_pt"]
        native = params[key]["tex_pt"]
        ref = float(num) / float(den or 1)
        if key == "letter_fit#":
            value = 0.8 * native + ref * s / 10
        elif key == "width_adj#":
            value = 0.8 * native
        else:
            value = native * ref / base
        if key == "cap_hair#":
            value = max(value, params["tiny#"]["tex_pt"] + s / 1000)
        lines.append(f"lower.{key}:={value:.7f}pt#;")
    path.write_text("\n".join(lines) + "\nlower.fudge:=1; generate csc\n")
    return path


def extract(w, s):
    if w == 700:
        s = min(s, 12)
    return capture(w, s, driver(s, w), OUT)


def capture(w, s, path, out):
    frames, widths, kern = source(
        s,
        2048,
        path,
        ascii_lowercase + ascii_lowercase.upper(),
        program=("csc", "cscspu"),
    )
    paths = {c: trace(frames[c], 2048, out, f"{s}-{w}-{c}") for c in ascii_lowercase}
    return paths, widths, kern


def generate(out=OUT, extractor=extract):
    out.mkdir(exist_ok=True, parents=True)
    refs = [extractor(*key) for key in KEYS]
    drawings = {}
    for c in ascii_lowercase:
        paths = [r[0][c] for r in refs]
        drawings[c] = compatible(paths, c.upper(), align=landmarks)
    for i, (w, s) in enumerate(KEYS):
        m = Font()
        _, widths, kern = refs[i]
        for c in ascii_lowercase:
            glyph = m.newGlyph(sc(c))
            glyph.width = round(widths[c])
            drawings[c][i].replay(TransformPen(glyph.getPen(), (4, 0, 0, 4, 0, 0)))
        for a, b in product(LETTERS + LETTERS.upper(), LETTERS):
            pair = normalize("NFD", a)[0] + normalize("NFD", b)[0]
            if kern[pair]:
                left = sc(a) if a.islower() else glyphname(a)
                m.kerning[left, sc(b)] = round(kern[pair])
        m.save(out / f"caps-{s}-{w}.ufo", overwrite=True)


def extend(m, s, w, g, out=OUT, slope=0):
    extra = Font.open(out / f"caps-{s}-{w}.ufo")
    rise = round(extra[sc("h")].getBounds(extra).yMax - m.info.xHeight)
    if g:
        # Smooth the tight middle joins of B and M over a longer arc.
        grade(
            extra,
            g,
            radius=280,
            glyphs=[sc(c) for c in ascii_lowercase if c not in "bm"],
        )
        grade(extra, g, radius=460, glyphs=[sc("b"), sc("m")])
    for glyph in extra:
        m.addGlyph(glyph)
    m.kerning.update(extra.kerning)
    # With c2sc alone the Q tail can meet a lowercase j at high grade.
    m.kerning[sc("q"), "j"] = 80 if w == 700 and s >= 7 else 0
    for c in LETTERS[26:]:
        letter, mark = normalize("NFD", c)
        glyph = m.newGlyph(sc(c))
        glyph.width = m[sc(letter)].width
        pen = glyph.getPen()
        pen.addComponent(sc(letter), (1, 0, 0, 1, 0, 0))
        pen.addComponent(
            glyphname(mark), (1, 0, 0, 1, round(glyph.width / 2 + slope * rise), rise)
        )
    rules = []
    for tag, chars in (("smcp", LETTERS), ("c2sc", LETTERS.upper())):
        subs = " ".join(f"sub {glyphname(c)} by {sc(c)};" for c in chars)
        if tag == "smcp":
            subs += " sub dotlessi by i.sc;"
        rules.append(f"feature {tag} {{ {subs} }} {tag};")
    m.features.text = "\n".join(rules) + "\n" + m.features.text
    # GPOS fallback for shapers that leave combining marks decomposed.
    anchors = [
        f"pos base {sc(c)} <anchor {round(m[sc(c)].width / 2 + slope * rise)} {rise}> mark @TOP;"
        for c in "aeinou"
    ]
    m.features.text += "feature mark { " + " ".join(anchors) + " } mark;\n"


def assemble():
    ds = DesignSpaceDocument.fromfile(BASE / "CPM.designspace")
    for item in ds.sources:
        loc = item.location
        w, g = int(loc["Weight"]), loc["Grade"]
        s = min(SIZES, key=lambda a: abs(coordinate(a) - loc["OpticalSize"]))
        m = Font.open(item.path)
        extend(m, s, w, g)
        item.path = str(OUT / (item.name.replace(" ", "-") + ".ufo"))
        m.save(item.path, overwrite=True)
    ds.write(OUT / "CPM.designspace")
    compile_designspace(OUT, TARGET, "0.290", compensate_rounding, small_size_ligatures)


if __name__ == "__main__":
    generate()
    assemble()
