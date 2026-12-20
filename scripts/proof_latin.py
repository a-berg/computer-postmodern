"""Render Latin proof pages with language-specific shaping."""

from pathlib import Path

import reportlab
import uharfbuzz as hb
from check_latin import LATIN, OUT, TAGS, coordinate, shape_lang, target
from proof_text import A4, Canvas, PrintPen
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def main():
    pdfmetrics.registerFont(
        TTFont("VeraBold", str(Path(reportlab.__file__).parent / "fonts/VeraBd.ttf"))
    )
    pdf = Canvas(str(OUT / "latin.pdf"), pagesize=A4, invariant=1)
    pdf.setAuthor("Computer Postmodern")
    pdf.setTitle("Latin 0.5 | Development proofs")

    def label(y, text, size=10):
        pdf.setFillColor("#08655D")
        pdf.setFont("VeraBold", size)
        pdf.drawString(40, y, text)

    def draw(y, text, size, lang="en", caps=False, start=40):
        pdf.saveState()
        pdf.translate(start, y)
        pdf.scale(size / 4000, size / 4000)
        pdf.setFillColor("#131B20")
        width = 0
        for gid, advance, _, x, dy in shape_lang(font, text, {"smcp": caps}, lang):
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

    for tag in TAGS:
        font = hb.Font(hb.Face(target(tag).read_bytes()))
        for w, g in [(400, 0), (400, 140), (700, 175)]:
            set_axes(10, w, g)
            label(
                798,
                f"COMPUTER POSTMODERN   /   {'ROMAN' if tag == 'Regular' else 'ITALIC'}    {w}     GRAD {g}",
            )
            draw(750, "Æ Œ Ç À Ñ Ï Ÿ ẞ    æ œ ç à ñ ï ÿ ß", 26)
            draw(712, "L·L l·l  Straße  STRAẞE   „Öl“   1ª 2º   Cœur", 21)
            for i, (lang, row) in enumerate(LATIN.items()):
                y = 666 - 69 * i
                label(y, row["language"].upper(), 8)
                draw(y - 18, row["passage"], 11, lang)
                draw(y - 36, row["letters"], 11, lang, True)
            pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    main()
