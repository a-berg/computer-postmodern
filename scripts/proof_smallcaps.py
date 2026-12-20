"""Render optical, weight and grade proofs of the complete small-cap alphabet."""

from pathlib import Path

import reportlab
import uharfbuzz as hb
from build_caps import OUT, TARGET, coordinate
from proof_caps import MODES, shape
from proof_text import A4, Canvas, PrintPen
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def main():
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    pdfmetrics.registerFont(
        TTFont("VeraBold", str(Path(reportlab.__file__).parent / "fonts/VeraBd.ttf"))
    )
    pdf = Canvas(str(OUT / "smallcaps.pdf"), pagesize=A4, invariant=1)
    pdf.setAuthor("Computer Postmodern")
    pdf.setTitle("Roman 0.3 | Small capitals")

    def label(y, text, size=10):
        pdf.setFillColor("#08655D")
        pdf.setFont("VeraBold", size)
        pdf.drawString(40, y, text)

    def draw(y, text, size, mode=1, start=40):
        pdf.saveState()
        pdf.translate(start, y)
        pdf.scale(size / 4000, size / 4000)
        pdf.setFillColor("#131B20")
        width = 0
        for gid, advance, _, x, dy in shape(font, text, MODES[mode]):
            assert gid
            path = pdf.beginPath()
            font.draw_glyph_with_pen(gid, PrintPen(path))
            pdf.translate(x, dy)
            pdf.drawPath(path, stroke=0, fill=1, fillMode=1)
            pdf.translate(advance - x, -dy)
            width += advance
        pdf.restoreState()
        end = start + width * size / 4000
        assert end < 558, text
        return end

    def set_axes(s, w, g):
        font.set_variations({"opsz": coordinate(s), "wght": w, "GRAD": g})

    for page, (s, w, g) in enumerate(((10, 400, 0), (10, 400, 140), (10, 700, 140)), 1):
        set_axes(s, w, g)
        label(
            796,
            f"COMPUTER POSTMODERN     /     ROMAN  0.3                                      SMALL CAPS    0{page}",
        )
        label(753, f"{s} TeX pt     /     wght {w}     /     GRAD {g}", 15)
        draw(690, "Historia natural", 50)
        draw(639, "Álvaro Núñez   /   Bibliografía", 26)
        draw(590, "abcdefghijklmnopqrstuvwxyz", 21)
        draw(548, "Áá Éé Íí Óó Úú Üü Ññ   AV Av av   Qj", 23)
        for i, title in enumerate(("Roman", "smcp", "c2sc", "smcp + c2sc")):
            y = 486 - 77 * i
            label(y, title)
            draw(y - 32, "¿Qué?  La oficina de ZÚRICH.  ¡Sí!  WAVE", 18, i)
        label(167, "Inline small capitals    /    12 pt")
        x = draw(130, "En ", 12, 0)
        x = draw(130, "Historia de España", 12, 1, x)
        draw(130, ", el autor describe las ciudades del norte.", 12, 0, x)
        x = draw(96, "The atlas lists ", 12, 0)
        x = draw(96, "Mexico", 12, 3, x)
        draw(96, " in the first chapter.", 12, 0, x)
        pdf.showPage()
    for w in (400, 700):
        label(795, f"OPTICAL SIZES     /     wght {w}     /     GRAD 175", 14)
        for i, s in enumerate((5, 6, 7, 8, 9, 10, 12, 17.28)):
            y = 752 - 89 * i
            set_axes(s, w, 175)
            label(y, f"{s} TeX pt")
            draw(y - 33, "Madrid / Boston / Química", 19)
            draw(y - 57, "a b c d e f g h i j k l m n o p q r s t u v w x y z", 10)
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    main()
