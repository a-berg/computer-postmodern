"""Variable companion with classical CM role mapping and MATH constructions."""

from string import digits

from build_latin import component
from build_math import (
    buildMathTable,
    compile_master,
    compile_math,
    constants,
    grade,
    metrics,
)
from build_roman import glyphname
from math_alphabets import BF, DS, FR, extend, license_metadata
from math_repertoire import DIR, GREEK, LARGE, LATIN, OTHER, ROOT, SHARED, Font

# A horizontal rule cannot gain thickness inside its original vertical box.
RULES = {
    "sy0",
    "mark22",
    "underscore",
    "emdash",
    "endash",
    "emdash.case",
    "endash.case",
}

FENCES = {
    "(": 0,
    ")": 1,
    "[": 2,
    "]": 3,
    "⌊": 4,
    "⌋": 5,
    "⌈": 6,
    "⌉": 7,
    "{": 8,
    "}": 9,
    "⟨": 10,
    "⟩": 11,
    "∣": 12,
    "∥": 13,
    "/": 14,
    "∖": 15,
    "√": 112,
    "↑": 120,
    "↓": 121,
    "↕": 63,
    "⇑": 126,
    "⇓": 127,
    "⇕": 119,
}
SOURCES = {
    "mi": "cmmi10",
    "bi": "cmmib10",
    "sy": "cmsy10",
    "bs": "cmbsy10",
    "ex": "cmex10",
}


def clone(m, base, code):
    name = f"u{code:05X}"
    glyph = m.newGlyph(name)
    glyph.width = m[base].width
    glyph.unicode = code
    component(glyph, base)


def drawings(g):
    m = Font.open(ROOT / f"build/latin/Regular/Roman-10-400-G{g}.ufo")
    bold = Font.open(ROOT / f"build/latin/Regular/Roman-10-700-G{g}.ufo")
    m.kerning.clear()
    m.features.text = """languagesystem DFLT dflt;
languagesystem math dflt;
feature dtls { sub i by dotlessi; sub mi105 by mi123; sub mi106 by mi124; } dtls;
"""
    for c in "{}<>":
        m[glyphname(c)].unicodes = []
    for group in (*SOURCES, "cmr10", "cmbx10", "supplements"):
        extra = Font.open(DIR / (group + ".ufo"))
        if g:
            names = list(extra.keys())
            # Preserve the hairline separations in calligraphic B and K.
            protected = []
            for n in names:
                if n not in ("bs66", "bs75", "sy66", "sy75"):
                    continue
                for contour in extra[n]:
                    for pt in contour.points:
                        if n.endswith("66"):
                            d = ((pt.x - 600) ** 2 + (pt.y - 200) ** 2) ** 0.5
                        else:
                            d = abs(pt.x - 1120)
                        protected.append(
                            (pt, pt.x, pt.y, max(0, min(1, (d - 280) / 390)))
                        )
            grade(extra, g, glyphs=names)
            for pt, x, y, factor in protected:
                pt.x = x + (pt.x - x) * factor
                pt.y = y + (pt.y - y) * factor
        for glyph in extra:
            m.addGlyph(glyph)
    m.features.text += (
        "feature ssty { "
        + " ".join(f"sub mi{ord(c)} from [mi{ord(c)}.s7 mi{ord(c)}.s5];" for c in LATIN)
        + " } ssty;"
    )
    for n in ("mi126", "mi127"):
        m[n].move((-round(m[n].width / 2), 0))
        m[n].width = 0
    for size in (7, 5):
        small = Font.open(ROOT / f"build/latin/Regular/Roman-{size}-400-G{g}.ufo")
        for c in digits:
            name = glyphname(c)
            glyph = m.newGlyph(f"{name}.s{size}")
            glyph.width = small[name].width
            small[name].draw(glyph.getPen())
    m.features.text += (
        "feature ssty { "
        + " ".join(
            f"sub {glyphname(c)} from [{glyphname(c)}.s7 {glyphname(c)}.s5];"
            for c in digits
        )
        + " } ssty;"
    )
    # OpenType places limits relative to the advance including the upper overhang.
    for slot in (72, 73, 82, 90):
        m[f"ex{slot}"].width += round(
            metrics("cmex10").chars[slot].get("italic", 0) * 4000
        )
    for i, c in enumerate(LATIN + digits):
        code = 0x1D400 + i if i < 52 else 0x1D7CE + int(c)
        glyph = m.newGlyph(f"u{code:05X}")
        glyph.unicode = code
        base = bold[glyphname(c)]
        glyph.width = base.width
        base.draw(glyph.getPen())
    for c, src in zip(OTHER, SHARED, strict=True):
        clone(m, src, ord(c))
        for start, base in [
            (0x1D6A8, f"u{0x1D400 + LATIN.index(src):05X}"),
            (0x1D6E2, "mi" + str(ord(src))),
            (0x1D71C, "bi" + str(ord(src))),
        ]:
            clone(m, base, start + GREEK.index(c))
    for start, base in [(0x1D6A8, "bs114"), (0x1D6E2, "sy114"), (0x1D71C, "bs114")]:
        clone(m, base, start + GREEK.index("∇"))
    for start in [0x1D6A8, 0x1D6E2, 0x1D71C]:
        clone(m, "mi64" if start == 0x1D6E2 else "bi64", start + GREEK.index("∂"))
    # Mapsto is the original zero-width CM tail and right arrow.
    glyph = m.newGlyph("mapsto")
    glyph.unicode = 0x21A6
    glyph.width = m["sy33"].width
    for name in ("sy55", "sy33"):
        component(glyph, name)
    for c, src in zip("⟵⟶⟷⟸⟹⟺", [32, 33, 36, 40, 41, 44], strict=True):
        base = m["sy" + str(src)]
        gl = m.newGlyph(f"long{src}")
        gl.unicode = ord(c)
        gl.width = base.width + 2000
        base.draw(gl.getPen())
        for contour in gl:
            for pt in contour.points:
                if pt.x > base.width / 2:
                    pt.x += 2000
    for c, base in [("≠", "equal"), ("∉", "sy50"), ("≮", "mi60"), ("≯", "mi62")]:
        gl = m.newGlyph(f"neg{ord(c)}")
        gl.unicode = ord(c)
        gl.width = m[base].width
        component(gl, base)
        component(gl, "sy54", (gl.width - 3110) / 2)
    for c, count in [("″", 2), ("‴", 3)]:
        gl = m.newGlyph(f"prime{count}")
        gl.unicode = ord(c)
        gl.width = count * m["sy48"].width
        for i in range(count):
            component(gl, "sy48", i * m["sy48"].width)
    clone(m, "sy107", 0x2016)
    clone(m, "sy63", 0x27C2)
    clone(m, "sy15", 0x2022)
    extend(m, g)
    assert len({cp for gl in m for cp in gl.unicodes}) == sum(
        len(gl.unicodes) for gl in m
    )
    m.info.familyName = "CPM Math"
    return m


def master(g):
    m = drawings(g)
    if g:
        # Keep the ink box used for TeX script and delimiter selection.
        # Spacing and the MATH table alone do not control that decision.
        default = drawings(0)
        for glyph in m:
            if not len(glyph):
                continue
            base = default[glyph.name].getControlBounds(default)
            ink = glyph.getControlBounds(m)
            if ink.yMax <= ink.yMin:
                continue
            if glyph.name in RULES:
                center = (base.yMax + base.yMin) / 2
                factor = 1 + 0.003 * g
                for contour, original in zip(glyph, default[glyph.name], strict=True):
                    for point, ref in zip(contour.points, original.points, strict=True):
                        point.x = ref.x
                        point.y = center + (ref.y - center) * factor
                continue
            scale = (base.yMax - base.yMin) / (ink.yMax - ink.yMin)
            for contour, original in zip(glyph, default[glyph.name], strict=True):
                for point, ref in zip(contour.points, original.points, strict=True):
                    # The two tips of the CM double dagger are only four units apart.
                    if glyph.name == "sy122" and abs(ref.y - 1000) < 200:
                        point.y = ref.y
                        continue
                    # Keep the same extremum witness throughout interpolation.
                    point.y = (
                        ref.y
                        if ref.y in (base.yMin, base.yMax)
                        else base.yMin + scale * (point.y - ink.yMin)
                    )
    return compile_master(m)


def math_table(vf):
    license_metadata(vf)
    ex = metrics("cmex10")
    cmap = vf.getBestCmap()
    glyf = vf["glyf"]
    variants, assemblies, horizontal, italics, anchors, kerns = {}, {}, {}, {}, {}, {}

    def height(name):
        return glyf[name].yMax - glyf[name].yMin

    for base, slot in {**FENCES, **{v: k for k, v in LARGE.items()}}.items():
        name = cmap[ord(base)]
        row = [] if name == f"ex{slot}" else [(name, height(name))]
        while True:
            info = ex.chars[slot]
            if "varchar" in info:
                parts = info["varchar"]
                seq = []
                order = (
                    ("bot", "rep", "mid", "rep", "top")
                    if "mid" in parts
                    else ("bot", "rep", "top")
                )
                for role in order:
                    if role not in parts:
                        continue
                    part = f"ex{parts[role]}"
                    seq.append(
                        (
                            part,
                            int(role == "rep"),
                            0 if role == "bot" else 140,
                            0 if role == "top" else 140,
                            height(part),
                        )
                    )
                # CM's single and double bars consist entirely of repeaters.
                # LuaTeX needs a fixed piece even when every outline is identical.
                if len(seq) == 1 and seq[0][1]:
                    glyph, _, _, end, advance = seq[0]
                    seq.insert(0, (glyph, 0, 0, end, advance))
                assemblies[name] = (seq, 0)
                break
            nxt = f"ex{slot}"
            if not row or height(nxt) > row[-1][1]:
                row.append((nxt, height(nxt)))
            if "nextlarger" not in info:
                break
            slot = info["nextlarger"]
        variants[name] = row
    for c, start in [("̂", 98), ("̃", 101)]:
        base = cmap[ord(c)]
        row = [(base, glyf[base].xMax - glyf[base].xMin)]
        for i in range(start, start + 3):
            part = f"ex{i}"
            row.append((part, glyf[part].xMax - glyf[part].xMin))
            anchors[part] = (glyf[part].xMax + glyf[part].xMin) / 2
        horizontal[base] = row
        anchors[base] = (glyf[base].xMax + glyf[base].xMin) / 2
    for prefix, source in SOURCES.items():
        tfm = metrics(source)
        for slot, info in tfm.chars.items():
            n = prefix + str(slot)
            if n not in glyf:
                continue
            ic = round(info.get("italic", 0) * 4000)
            if ic:
                italics[n] = ic
            if prefix in ("mi", "bi", "bs", "sy"):
                width = vf["hmtx"][n][0]
                anchors[n] = width / 2 + 4000 * tfm.kerning.get(slot, {}).get(127, 0)
                if prefix in ("mi", "bi") and ic:
                    # At subscript height remove only the empty italic overhang.
                    kerns[n] = {
                        "BottomRight": ([1000], [-min(ic, round(width * 0.1)), 0])
                    }
    for size in (7, 5):
        tfm = metrics(f"cmmi{size}")
        for c in LATIN:
            i = ord(c)
            n = f"mi{i}.s{size}"
            italics[n] = round(tfm.chars[i].get("italic", 0) * 4000)
            anchors[n] = (
                vf["hmtx"][n][0] / 2 + tfm.kerning.get(i, {}).get(127, 0) * 4000
            )
    for c in "⃗̂̃̇̈̄̆̀́̌":
        n = cmap[ord(c)]
        anchors[n] = (glyf[n].xMin + glyf[n].xMax) / 2
    for c in LATIN + digits + DS + FR + BF:
        n = cmap[ord(c)]
        anchors[n] = vf["hmtx"][n][0] / 2
    buildMathTable(
        vf,
        constants=constants(),
        italicsCorrections=italics,
        topAccentAttachments=anchors,
        mathKerns=kerns,
        extendedShapes=set(variants),
        minConnectorOverlap=80,
        vertGlyphVariants=variants,
        vertGlyphAssembly=assemblies,
        horizGlyphVariants=horizontal,
    )


if __name__ == "__main__":
    compile_math(master, math_table, DIR, "0.600")
