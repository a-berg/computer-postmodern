"""Render editorial specimens for the Roman figure features."""

from pathlib import Path

import reportlab
import uharfbuzz as hb
from build_figures import OUT, TARGET, coordinate
from check_figures import shaped
from proof_text import A4, Canvas, PrintPen
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def main():
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    pdfmetrics.registerFont(
        TTFont("VeraBold", str(Path(reportlab.__file__).parent / "fonts/VeraBd.ttf"))
    )
    pdf = Canvas(str(OUT / "figures.pdf"), pagesize=A4, invariant=1)
    pdf.setAuthor("Computer Postmodern")
    pdf.setTitle("Roman 0.3 | Editorial figures")

    def label(y, text, size=10):
        pdf.setFillColor("#08655D")
        pdf.setFont("VeraBold", size)
        pdf.drawString(40, y, text)

    def draw(y, text, size, mode="", start=40):
        pdf.saveState()
        pdf.translate(start, y)
        pdf.scale(size / 4000, size / 4000)
        pdf.setFillColor("#131B20")
        width = 0
        for gid, advance, _, x, dy in shaped(font, text, mode):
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

    for g in (0, 140, 175):
        set_axes(10, 400, g)
        label(
            796,
            f"ROMAN   /   0.3          EDITORIAL FIGURES          10 TeX pt          GRAD {g}",
        )
        draw(732, "Cuaderno de cifras", 36, "smcp")
        for i, (caption, mode) in enumerate(
            (
                ("Lining   /   tabular (default)", ""),
                ("Oldstyle   /   tabular", "onum"),
                ("Lining   /   proportional", "pnum"),
                ("Oldstyle   /   proportional", "onum pnum"),
            )
        ):
            y = 677 - 78 * i
            label(y, caption)
            draw(y - 36, "0123456789   1111   8888   2026", 30, mode)
        for x, mode in ((40, "tnum"), (295, "tnum onum")):
            pdf.setFillColor("#08655D")
            pdf.setFont("VeraBold", 10)
            pdf.drawString(x, 352, "Tabular oldstyle" if x == 295 else "Tabular lining")
            for j, text in enumerate(
                ("1.111,11   11,11 %", "8.888,88   88,88 %", "2.026,35   72,40 %")
            ):
                draw(321 - j * 28, text, 19, mode, x)
        label(209, "Running text   /   oldstyle proportional and small capitals")
        x = draw(176, "Cuadro 12. ", 15, "smcp onum pnum")
        draw(176, "En 2025 el ingreso aumentó un 3,7 %.", 15, "onum pnum", x)
        draw(144, "The index rose from 98.4 in 1997 to 114.2 in 2006.", 15, "onum pnum")
        set_axes(10, 700, g)
        draw(74, "Total   123.456,78 €", 25, "smcp tnum")
        pdf.showPage()
    for w in (400, 700):
        set_axes(10, w, 140)
        label(
            796,
            f"ROMAN   /   0.3          EDITORIAL FEATURES          wght {w}          GRAD 140",
        )
        label(743, "Contextual fractions")
        draw(685, "1/2   3/4   17/32   125/256", 39, "frac")
        draw(631, "1/8   2/5   4/9   13/24   100/101", 27, "frac")
        label(564, "Superscripts and subscripts")
        x = draw(504, "x", 36)
        x = draw(504, "(-12)", 36, "sups", x)
        x = draw(504, "    CO", 36, "", x)
        x = draw(504, "2", 36, "subs", x)
        x = draw(504, "    H", 36, "", x)
        x = draw(504, "2", 36, "subs", x)
        draw(504, "O", 36, "", x)
        label(432, "Normal and case-sensitive punctuation")
        for y, mode in ((383, ""), (335, "case")):
            draw(y, "¿QUÉ?   (A-Z)   [I–IV]   «UNO»", 23, mode)
        label(260, "Optical progression   /   oldstyle at maximum grade")
        for j, s in enumerate((5, 7, 10, 17.28)):
            set_axes(s, w, 175)
            draw(215 - j * 43, "0123456789   1984", 25, "onum")
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    main()
