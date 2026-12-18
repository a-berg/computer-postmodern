"""Show CPM Bold Extended at reading and display sizes, including interpolation."""

from pathlib import Path

import reportlab
from build_weight import EXTENDED
from check_text import OUT, TARGET, UPM, coordinate, hb, shape
from proof_text import A4, Canvas, PrintPen, TTFont, pdfmetrics


def main():
    if not EXTENDED:
        raise SystemExit("Run with CPM_BOLD=cmbx after building the prototype")
    fonts = Path(reportlab.__file__).parent / "fonts"
    pdfmetrics.registerFont(TTFont("Vera", str(fonts / "Vera.ttf")))
    pdf = Canvas(str(OUT / "display.pdf"), pagesize=A4, invariant=1)
    pdf.setTitle("Computer Postmodern 0.2.1 | Bold Extended")
    font = hb.Font(hb.Face(TARGET.read_bytes()))

    def label(x, y, text, size=10):
        pdf.setFillColor("#00665F")
        pdf.setFont("Vera", size)
        pdf.drawString(x, y, text)

    def sample(y, text, size, weight, grade, points):
        font.set_variations(dict(opsz=coordinate(size), wght=weight, GRAD=grade))
        pdf.saveState()
        pdf.translate(44, y)
        pdf.scale(points / UPM, points / UPM)
        pdf.setFillColor("#131B20")
        width = 0
        for gid, advance, _, x, dy in shape(font, text, True):
            assert gid
            path = pdf.beginPath()
            font.draw_glyph_with_pen(gid, PrintPen(path))
            pdf.translate(x, dy)
            pdf.drawPath(path, stroke=0, fill=1, fillMode=1)
            pdf.translate(advance - x, -dy)
            width += advance
        pdf.restoreState()
        assert width * points / UPM < A4[0] - 88
        return width

    label(44, 790, "Computer Postmodern   /   Bold Extended", 20)
    label(44, 762, "17.28 TeX pt design at 32 pt     /     GRAD 0")
    for i, weight in enumerate((400, 475, 550, 625, 700)):
        y = 700 - 68 * i
        width = sample(y, "Bibliografía y referencias", 17.28, weight, 0, 32)
        label(44, y + 31, f"wght {weight}     /     {width / UPM:.3f} em")
    label(44, 365, "Grade and spacing   /   wght 700", 16)
    for i, grade in enumerate((0, 140, 175)):
        y = 300 - 85 * i
        label(44, y + 30, f"GRAD {grade}")
        width = sample(y, "Hamburgefontsiv   ff fi fl ffi ffl", 17.28, 700, grade, 28)
        if i == 0:
            baseline = width
        assert width == baseline
    label(44, 52, "The bold endpoint uses the same source design at 12 and 17.28 TeX pt.")
    pdf.showPage()
    label(44, 790, "Optical sizes   /   wght 700", 20)
    label(44, 762, "Common display size of 23 pt     /     GRAD 0")
    for i, size in enumerate((5, 6, 7, 8, 9, 10, 12, 17.28)):
        y = 692 - 84 * i
        label(44, y + 30, f"{size} TeX pt")
        sample(y, "¡Oferta! ¿Oficio?   ff fi fl ffi ffl", size, 700, 0, 23)
    pdf.save()


if __name__ == "__main__":
    main()
