"""Compare Roman and true italic with common body sizes."""

from pathlib import Path

import reportlab
import uharfbuzz as hb
from build_italic import OUT, ROOT, TARGET
from build_weight import coordinate
from check_ligatures import shape
from proof_text import A4, Canvas, PrintPen
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from space_italic import FINAL


def main():
    italic = hb.Font(hb.Face((FINAL / TARGET.name).read_bytes()))
    roman = hb.Font(
        hb.Face((ROOT / "build/figures/ComputerPostmodern-Test.ttf").read_bytes())
    )
    font = italic
    pdfmetrics.registerFont(
        TTFont("VeraBold", str(Path(reportlab.__file__).parent / "fonts/VeraBd.ttf"))
    )
    pdf = Canvas(str(OUT / "italic.pdf"), pagesize=A4, invariant=1)
    pdf.setAuthor("Computer Postmodern")
    pdf.setTitle("Italic 0.4 | Development proofs")

    def label(y, text, size=10):
        pdf.setFillColor("#08655D")
        pdf.setFont("VeraBold", size)
        pdf.drawString(40, y, text)

    def draw(y, text, size, liga=True, start=40):
        pdf.saveState()
        pdf.translate(start, y)
        pdf.scale(size / 4000, size / 4000)
        pdf.setFillColor("#131B20")
        width = 0
        for gid, advance, _, x, dy in shape(font, text, liga):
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

    for w, g in ((400, 0), (400, 140), (700, 140)):
        label(
            796,
            f"COMPUTER POSTMODERN     /     10 TeX pt     /     wght {w}     /     GRAD {g}",
        )
        for i, font in enumerate((roman, italic)):
            set_axes(10, w, g)
            y = 740 - 312 * i
            label(y, "Roman" if not i else "Text Italic", 18)
            draw(y - 78, "a g f j y z    fi ffi", 54)
            draw(y - 142, "Álvaro Núñez   /   Bibliografía", 25)
            draw(y - 190, "office   affine   raffle   flight   fifty", 22)
            draw(y - 233, "¿Qué significa escribir con fluidez?", 17)
            draw(y - 263, "The first train left the valley just after five.", 16)
        label(96, "Italic with ligatures disabled")
        draw(
            58, "ff   fi   fl   ffi   ffl      difícil   oficina   inflación", 18, False
        )
        pdf.showPage()
    for w in (400, 700):
        label(796, f"ITALIC     /     wght {w}     /     GRAD 175", 14)
        for i, s in enumerate((5, 7, 8, 9, 10, 12, 17.28)):
            set_axes(s, w, 175)
            y = 738 - i * 98
            label(y, f"{s} TeX pt    /    enlarged")
            draw(y - 39, "Hamburgefontsiv   Q    joven   ÁÉÍÓÚ", 21)
            draw(y - 70, "The quick brown fox jumps over the lazy dog.", 15)
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    main()
