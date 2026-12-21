"""AMS capitals, Euler Fraktur and CM-derived double-struck small letters and digits."""

from hashlib import sha256
from string import ascii_lowercase, ascii_uppercase, digits

import pathops
from build_roman import glyphname
from build_weight import grade
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.t1Lib import T1Font
from math_repertoire import DIR, LATIN, ROOT, Font

AMS = ROOT / "sources/upstream/amsfonts"
DS = (
    "𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ"
    + "".join(chr(0x1D552 + i) for i in range(26))
    + "".join(chr(0x1D7D8 + i) for i in range(10))
)
FR = "𝔄𝔅ℭ𝔇𝔈𝔉𝔊ℌℑ𝔍𝔎𝔏𝔐𝔑𝔒𝔓𝔔ℜ𝔖𝔗𝔘𝔙𝔚𝔛𝔜ℨ" + "".join(chr(0x1D51E + i) for i in range(26))
BF = "".join(chr(0x1D56C + i) for i in range(52))
# Endpoints and optional quadratic control for the internal stroke on the 10 pt Bold Extended drawing.
CHANNELS = {
    "a": (1652, 280, 1670, 1440),
    "b": (650, 230, 650, 2450),
    "c": (665, 245, 135, 877, 665, 1550),
    "d": (1900, 220, 1900, 2460),
    "e": (635, 235, 156, 886, 655, 1550),
    "f": (685, 190, 685, 2100),
    "g": (635, 775, 288, 1180, 625, 1600),
    "h": (683, 200, 683, 2460),
    "i": (684, 210, 684, 1560),
    "j": (855, -430, 855, 1560),
    "k": (638, 200, 638, 2460),
    "l": (684, 200, 684, 2460),
    "m": (684, 200, 684, 1570),
    "n": (684, 200, 684, 1570),
    "o": (630, 210, 132, 885, 630, 1570),
    "p": (650, -550, 650, 1540),
    "q": (1905, -550, 1905, 1460),
    "r": (635, 210, 635, 1560),
    "s": (360, 1180, 920, 900, 1440, 640),
    "t": (640, 340, 640, 1740),
    "u": (690, 350, 690, 1550),
    "v": (630, 1530, 1230, 335),
    "w": (601, 1510, 1085, 370),
    "x": (674, 1540, 1760, 260),
    "y": (628, 1530, 1235, 335),
    "z": (485, 245, 1475, 1540),
    "0": (605, 310, 280, 1310, 590, 2250),
    "1": (1180, 200, 1180, 2330),
    "2": (1450, 1170, 1970, 1710, 1625, 2220),
    "3": (1540, 225, 1990, 765, 1480, 1230),
    "4": (1555, 200, 1555, 2260),
    "5": (1510, 230, 2010, 885, 1515, 1510),
    "6": (656, 300, 224, 1300, 664, 2200),
    "7": (1030, 235, 950, 1110, 1450, 1650),
    "8": (600, 1800, 1695, 930),
    "9": (1640, 360, 2020, 1320, 1630, 2220),
}


def channel(c, width=150):
    a, b, *rest = CHANNELS[c]
    p = pathops.Path()
    p.moveTo(a, b)
    if len(rest) == 2:
        p.lineTo(*rest)
    else:
        p.quadTo(*rest)
    p.stroke(width, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4)
    return p


def extract():
    for line in (AMS / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        assert sha256((AMS / name).read_bytes()).hexdigest() == digest
    m = Font()
    for name, codes, chars in [
        ("msbm10", DS[:26], ascii_uppercase),
        ("eufm10", FR, LATIN),
        ("eufb10", BF, LATIN),
    ]:
        src = T1Font(str(AMS / (name + ".pfb")))
        for c, ch in zip(chars, codes, strict=True):
            gl = src.getGlyphSet()[c]
            glyph = m.newGlyph(f"u{ord(ch):05X}")
            glyph.unicode = ord(ch)
            gl.draw(
                TransformPen(
                    Cu2QuPen(glyph.getPen(), max_err=0.7, reverse_direction=True),
                    (4, 0, 0, 4, 0, 0),
                )
            )
            glyph.width = 4 * gl.width
    bold = Font.open(ROOT / "build/latin/Regular/Roman-10-700-G0.ufo")
    for ch, c in zip(DS[26:], ascii_lowercase + digits, strict=True):
        base = bold[glyphname(c)]
        p = pathops.Path()
        base.draw(p.getPen())
        # Leave ink on both sides at every point along the inner stroke.
        for width in range(260, 119, -10):
            cut = channel(c, width)
            if (
                pathops.op(channel(c, width + 30), p, pathops.PathOp.DIFFERENCE).area
                == 0
            ):
                break
        excess = pathops.op(cut, p, pathops.PathOp.DIFFERENCE).area
        assert not excess, (c, excess)
        q = pathops.op(p, cut, pathops.PathOp.DIFFERENCE, clockwise=True)
        glyph = m.newGlyph(f"u{ord(ch):05X}")
        glyph.unicode = ord(ch)
        glyph.width = base.width
        q.draw(glyph.getPen())
    # Reserve 35 units at each side even at maximum grade. Mathematical
    # alphabets must remain usable in engines which ignore pair kerning.
    for gl in m:
        bounds = gl.getBounds(m)
        left = max(0, round(56 - bounds.xMin))
        right = max(0, round(bounds.xMax + 56 - gl.width))
        gl.move((left, 0))
        gl.width += left + right
    m.save(DIR / "alphabets.ufo", overwrite=True)


def extend(m, g):
    # The AMS Fraktur R and I take over the canonical Letterlike Symbols.
    m["sy60"].unicodes = []
    m["sy61"].unicodes = []
    alpha = Font.open(DIR / "alphabets.ufo")
    if g:
        grade(alpha, 0.35 * g, glyphs=list(alpha.keys()))
    for glyph in alpha:
        m.addGlyph(glyph)


def license_metadata(vf):
    names = vf["name"]
    base = names.getDebugName(0)
    for k, value in {
        0: "Copyright (c) 2026 Adrián Berges. "
        + base
        + " Copyright (c) 1997, 2009, 2011 American Mathematical Society (http://www.ams.org), with Reserved Font Names MSBM10, EUFM10, EUFB10.",
        13: "SIL Open Font License 1.1. See OFL.txt and sources/upstream/amsfonts/OFL.txt. Reserved Font Names include Computer Postmodern, MSBM10, EUFM10 and EUFB10.",
        14: "https://openfontlicense.org/",
    }.items():
        names.removeNames(nameID=k)
        names.setName(value, k, 3, 1, 1033)


if __name__ == "__main__":
    extract()
