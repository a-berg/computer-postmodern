"""Russian and Ukrainian pilot letters at 10 TeX pt."""

from itertools import product
from unicodedata import normalize

from fontTools.pens.reverseContourPen import ReverseContourPen
from opsz_fit import compatible
from pilot_scripts import (
    GRADES,
    LATIN,
    OUT,
    ROOT,
    SOURCE,
    TAGS,
    Font,
    TransformPen,
    adjustments,
    compile_master,
    component,
    contacts,
    glyphname,
    grade,
    hbfont,
    label,
    outlines,
    shape_lang,
    shared,
    source,
    trace,
)

WORDS = {
    "ru": (
        "МИР  МОСТ    Ё ё   Й й",
        "мир  мост  текст  дом  дело",
        "моё  ёлка  край  море  река",
        "д  и  т  г     дом  мир  текст",
    ),
    "uk": (
        "КИЇВ   Г Ґ   Є І Ї   г ґ є і ї",
        "Київ  її  місто  мова  дім",
        "ґрати  грати  моє  мій  рік",
        "пʼять  п’ять     сімʼя  сім’я",
    ),
}
ACCENTS = "ёЁйЙїЇ"
DIR = OUT / "cyrillic"


def breve(tag, w):
    name = (
        ("cmti10" if w == 400 else "cmbxti10")
        if tag == "Italic"
        else ("cmr10" if w == 400 else "cmbx10")
    )
    frames, widths, _ = source(
        10, 2048, ROOT / SOURCE / (name + ".mf"), chr(21), program=("accent",)
    )
    path = trace(frames[chr(21)], 2048, DIR, name + "breve")
    m = Font()
    glyph = m.newGlyph(glyphname("̆"))
    glyph.unicode = 0x306
    compatible([path], "breve")[0].replay(
        TransformPen(glyph.getPen(), (4, 0, 0, 4, -round(widths[chr(21)] / 2), 0))
    )
    m.save(DIR / f"{tag}-{w}.ufo", overwrite=True)


def add(m, c, width):
    glyph = m.newGlyph(glyphname(c))
    glyph.width = round(width)
    glyph.unicode = ord(c)
    return glyph


def copy(m, c, src, scale=1, mirror=False, slope=0):
    base = m[src]
    glyph = add(m, c, scale * base.width)
    pen = glyph.getPen()
    if mirror:
        pen = ReverseContourPen(pen)
    base.draw(
        TransformPen(
            pen,
            (-scale, 0, 2 * slope * scale, scale, glyph.width, 0)
            if mirror
            else (scale, 0, 0, scale, 0, 0),
        )
    )
    return glyph


def polygon(glyph, slope, *points):
    pen = TransformPen(glyph.getPen(), (1, 0, slope, 1, 0, 0))
    pen.moveTo(points[0])
    for point in points[1:]:
        pen.lineTo(point)
    pen.closePath()


def forms(m, tag, w, g):
    slope = 0.25 if tag == "Italic" else 0
    h = m.info.xHeight
    ratio = h / 2055
    stem = (330 if w == 400 else 530) + 0.6 * g
    hair = (110 if w == 400 else 180) + 0.55 * g
    for c, src in zip("АВЕКМОРСТІаеорсіх", "ABEKMOPCTIaeopcix", strict=True):
        shared(m, c, src)
    for c, src in [("в", "b"), ("м", "m"), ("к", "k"), ("т", "t"), ("п", "h")]:
        if slope and c in "тп":
            shared(m, c, "m" if c == "т" else "n")
        elif c == "п":
            x = m["n"].width
            glyph = add(m, c, x)
            a, b = 310, x - 310
            polygon(
                glyph,
                slope,
                (a, 0),
                (a, h),
                (b, h),
                (b, 0),
                (b - stem, 0),
                (b - stem, h - hair),
                (a + stem, h - hair),
                (a + stem, 0),
            )
        else:
            copy(m, c, src + ".sc", ratio)
    copy(m, "И", "N", mirror=True, slope=slope)
    if slope:
        shared(m, "и", "u")
        shared(m, "д", "g")
    else:
        copy(m, "и", "n.sc", ratio, True)
    # A sloping left leg, a level top and a right stem shared by el and de.
    for c in ("л", "д"):
        if c == "д" and slope:
            continue
        width = m["n"].width + 160
        glyph = add(m, c, width)
        x = width - 360
        polygon(
            glyph,
            slope,
            (140, 0),
            (140, stem * 0.72),
            (310, stem * 0.72),
            (660, h),
            (x + 180, h),
            (x + 180, h - hair),
            (x, h - hair),
            (x, hair),
            (x + 180, hair),
            (x + 180, 0),
            (x - stem - 180, 0),
            (x - stem - 180, hair),
            (x - stem, hair),
            (x - stem, h - hair),
            (660 + hair, h - hair),
            (360, 0),
        )
        if c == "д":
            polygon(
                glyph,
                slope,
                (70, -390),
                (70, hair),
                (width - 70, hair),
                (width - 70, -390),
                (width - 70 - hair, -390),
                (width - 70 - hair, 0),
                (70 + hair, 0),
                (70 + hair, -390),
            )
    copy(m, "я", "r.sc", ratio, True, slope)
    glyph = add(m, "ь", m["b"].width)
    pen = TransformPen(glyph.getPen(), (1, 0, slope, 1, 0, 0))
    x = 300
    right = glyph.width - 170
    mid = h * 0.58
    pen.moveTo((110, 0))
    for point in [
        (110, hair),
        (x, hair),
        (x, h - hair),
        (110, h - hair),
        (110, h),
        (x + stem, h),
        (x + stem, mid),
    ]:
        pen.lineTo(point)
    pen.qCurveTo((right, mid), (right, mid / 2))
    pen.qCurveTo((right, 0), (x + stem, 0))
    pen.closePath()
    pen.moveTo((x + stem, hair))
    pen.qCurveTo((right - stem * 0.7, hair), (right - stem * 0.7, mid / 2))
    pen.qCurveTo((right - stem * 0.7, mid - hair), (x + stem, mid - hair))
    pen.closePath()
    for c in "ГҐгґ":
        height = m.info.capHeight if c.isupper() else h
        width = m["F" if c.isupper() else "r"].width
        glyph = add(m, c, width)
        x = 310
        r = width - 160
        up = 360 if c in "Ґґ" else 0
        down = 0 if up else 310
        polygon(
            glyph,
            slope,
            (95, 0),
            (95, hair),
            (x, hair),
            (x, height - hair),
            (95, height - hair),
            (95, height),
            (r - hair, height),
            (r - hair, height + up),
            (r, height + up),
            (r, height - hair - down),
            (r - hair, height - hair - down),
            (r - hair, height - hair),
            (x + stem, height - hair),
            (x + stem, hair),
            (x + stem + 260, hair),
            (x + stem + 260, 0),
        )
    for c, src in [("Є", "C"), ("є", "c")]:
        glyph = copy(m, c, src)
        y = (m.info.capHeight if c.isupper() else h) * 0.5
        a, b = glyph.width * 0.16, glyph.width * 0.7
        polygon(
            glyph,
            slope,
            (a, y - hair / 2),
            (a, y + hair / 2),
            (b, y + hair / 2),
            (b, y - hair / 2),
        )
    shared(m, "ʼ", "’")


def make(tag, w, g, spacing=None):
    m = Font.open(LATIN / tag / f"Roman-10-{w}-G{g}.ufo")
    extra = Font.open(DIR / f"{tag}-{w}.ufo")
    if g:
        grade(extra, g, glyphs=list(extra.keys()))
    m.addGlyph(extra[glyphname("̆")])
    forms(m, tag, w, g)
    m.features.text = m.features.text.replace(
        "markClass [gravecomb", "markClass [uni0306 gravecomb"
    )
    rules = []
    for c in ACCENTS:
        base, mark = normalize("NFD", c)
        name = glyphname("ı" if base == "і" else base)
        glyph = add(m, c, m[name].width)
        y = 1060 if c.isupper() else 0
        x = round(glyph.width / 2 + (0.25 * y if tag == "Italic" else 0))
        component(glyph, name)
        component(glyph, glyphname(mark), x, y)
        if base != "і":
            rules.append(f"pos base {name} <anchor {x} {y}> mark @TOP;")
    m.features.text += "\nfeature mark {" + " ".join(rules) + "} mark;\n"
    m.features.text += (
        f"feature ccmp {{ sub {glyphname('і')}' uni0308 by dotlessi; }} ccmp;"
    )
    m.kerning.update(spacing or {})
    vf = compile_master(m)
    label(vf, tag == "Italic", w == 700, version="0.492")
    vf["post"].italicAngle = -14.036 if tag == "Italic" else 0
    vf.recalcTimestamp = False
    vf["head"].created = vf["head"].modified = 3880137600
    return vf


def build():
    for tag, w in product(TAGS, (400, 700)):
        sample = make(tag, w, 175)
        chars = (
            "".join(chr(c) for c in sample.getBestCmap() if 0x400 <= c < 0x500) + "ʼ’"
        )
        pairs = " ".join(a + b for a, b in product(chars, repeat=2))
        spacing = adjustments(hbfont(sample), tag, 10, w, pairs)
        # Separate adjacent pairs of dots in the Ukrainian pronoun її.
        pair = (glyphname("ї"), glyphname("ї"))
        spacing[pair] = spacing.get(pair, 0) + 180
        print(tag, w, len(chars), len(spacing))
        baseline = {}
        for g in GRADES:
            vf = make(tag, w, g, spacing)
            vf.save(DIR / f"{tag}-{w}-{g}.ttf")
            font = hbfont(vf)
            paths = outlines(font)
            for c in chars:
                p = paths[font.get_nominal_glyph(ord(c))]
                assert p.bounds[1] >= -1100 and p.bounds[3] <= 4100, (c, p.bounds)
            for lang, lines in WORDS.items():
                for text in (*lines, pairs):
                    run = shape_lang(font, text, {}, lang)
                    assert all(r[0] for r in run), text[:60]
                    assert run == shape_lang(font, normalize("NFD", text), {}, lang)
                    assert run == baseline.setdefault((text, lang), run)
                    assert not list(contacts(paths, run)), (tag, w, g, lang)
            for table in vf["cmap"].tables:
                for c in ACCENTS:
                    table.cmap.pop(ord(c), None)
            fallback = hbfont(vf)
            for c in ACCENTS:
                seq = normalize("NFD", c)
                a, b = shape_lang(fallback, seq, {}, "uk" if c in "їЇ" else "ru")
                assert not b[1] and b[4] == (1060 if c.isupper() else 0), (c, a, b)
                assert (
                    abs(a[1] / 2 + b[3] - (0.25 * b[4] if tag == "Italic" else 0)) <= 1
                )
                if c == "ї":
                    assert font.glyph_to_string(a[0]) == "dotlessi"


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    DIR.mkdir(exist_ok=True, parents=True)
    for t, w in product(TAGS, (400, 700)):
        breve(t, w)
    build()
