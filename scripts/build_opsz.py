"""Generate compatible quadratic UFOs and a kerned variable TrueType prototype."""

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.varLib import build
from opsz_fit import compatible
from opsz_sources import CHARS, INK, NAMES, OUT, SIZES, UPM, originals
from ufoLib2 import Font

FAMILY = "Computer Postmodern Optical Test"
NOTICE = "Research prototype derived from Computer Modern by D. E. Knuth. Original notices and renaming conditions apply."
TARGET = OUT / "ComputerPostmodern-Optical.ttf"


def coordinate(size):
    return round(size * 72 / 72.27, 5)


def compile_master(master):
    fb = FontBuilder(UPM, isTTF=True)
    order = [".notdef"] + list(NAMES.values())
    order.extend(sorted(set(master.keys()) - set(order)))
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({cp: glyph.name for glyph in master for cp in glyph.unicodes})
    glyphs = {}
    for name in order:
        pen = TTGlyphPen(master)
        master[name].draw(pen)
        glyphs[name] = pen.glyph()
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(
        {n: (master[n].width, getattr(g, "xMin", 0)) for n, g in glyphs.items()}
    )
    ascent = master.info.openTypeHheaAscender or 3400
    descent = master.info.openTypeHheaDescender or -1000
    fb.setupHorizontalHeader(ascent=ascent, descent=descent)
    fb.setupNameTable(
        {
            "familyName": master.info.familyName,
            "styleName": "Regular",
            "copyright": NOTICE,
            "psName": master.info.familyName.replace(" ", "") + "-Regular",
            "fullName": master.info.familyName + " Regular",
        }
    )
    fb.setupOS2(
        sCapHeight=master.info.capHeight or 0,
        sxHeight=master.info.xHeight or 0,
        sTypoAscender=ascent,
        sTypoDescender=descent,
        usWinAscent=ascent,
        usWinDescent=-descent,
    )
    fb.setupPost()
    rules = [f"pos {a} {b} {v};" for (a, b), v in sorted(master.kerning.items())]
    addOpenTypeFeaturesFromString(
        fb.font,
        "feature kern { " + " ".join(rules) + " } kern; " + master.features.text,
    )
    return fb.font


def make_master(size, i, drawings, widths, kern, pairs):
    master = Font()
    master.info.unitsPerEm = UPM
    master.info.familyName = FAMILY
    master.info.styleName = f"Roman {size}"
    master.info.copyright = NOTICE
    missing = master.newGlyph(".notdef")
    missing.width = UPM // 2
    pen = missing.getPen()
    for rect in (
        ((200, 0), (200, 2600), (1800, 2600), (1800, 0)),
        ((360, 160), (1640, 160), (1640, 2440), (360, 2440)),
    ):
        pen.moveTo(rect[0])
        for point in rect[1:]:
            pen.lineTo(point)
        pen.closePath()
    for c in CHARS:
        g = master.newGlyph(NAMES[c])
        g.width = round(widths[c])
        g.unicode = ord(c)
        if c in INK:
            scale = UPM / 1000
            drawings[c][i].replay(TransformPen(g.getPen(), (scale, 0, 0, scale, 0, 0)))
    for a, b in pairs:
        master.kerning[NAMES[a], NAMES[b]] = round(kern[a + b])
    return master


def main():
    paths, widths, kern = originals()
    drawings = {c: compatible([paths[s][c] for s in SIZES], c) for c in INK}
    pairs = sorted(pair for pair in kern[10] if any(kern[s][pair] for s in SIZES))
    ds = DesignSpaceDocument()
    ds.addAxisDescriptor(
        name="OpticalSize",
        tag="opsz",
        minimum=coordinate(5),
        default=coordinate(10),
        maximum=coordinate(17.28),
        labelNames={"en": "Optical Size"},
    )
    for i, size in enumerate(SIZES):
        master = make_master(size, i, drawings, widths[size], kern[size], pairs)
        path = OUT / f"CPM-{size}.ufo"
        master.save(path, overwrite=True)
        location = {"OpticalSize": coordinate(size)}
        ds.addSourceDescriptor(
            name=f"Roman{size}",
            path=str(path),
            location=location,
            font=compile_master(Font.open(path)),
        )
        ds.addInstanceDescriptor(
            familyName=FAMILY, styleName=f"Roman {size}", location=location
        )
    ds.write(OUT / "CPM.designspace")
    vf, _, _ = build(ds)
    vf.save(TARGET)
    print(TARGET)


if __name__ == "__main__":
    main()
