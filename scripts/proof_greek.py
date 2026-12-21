"""Render Greek pilot pages with language-specific shaping."""

from pathlib import Path

import reportlab
import uharfbuzz as hb
from pilot_scripts import GRADES, OUT, TAGS, WORDS, shape_lang
from proof_text import A4, Canvas, PrintPen
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def proof(folder, title, lang, words, sample):
    pdfmetrics.registerFont(
        TTFont("VeraBold", str(Path(reportlab.__file__).parent / "fonts/VeraBd.ttf"))
    )
    pdf = Canvas(
        str(folder / ("greek.pdf" if lang == "el" else f"{lang}.pdf")),
        pagesize=A4,
        invariant=1,
    )
    pdf.setAuthor("Computer Postmodern")
    pdf.setTitle(title + " | Development proofs")

    def label(y, text, size=10):
        pdf.setFillColor("#08655D")
        pdf.setFont("VeraBold", size)
        pdf.drawString(40, y, text)

    def draw(y, text, size, language=lang, caps=False, start=40):
        pdf.saveState()
        pdf.translate(start, y)
        pdf.scale(size / 4000, size / 4000)
        pdf.setFillColor("#131B20")
        width = 0
        for gid, advance, _, x, dy in shape_lang(font, text, {"smcp": caps}, language):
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

    for tag in TAGS:
        for w in (400, 700):
            style = "Roman" if tag == "Regular" else "Italic"
            label(
                798,
                f"COMPUTER POSTMODERN   /   {title.upper()}     {style.upper()}    {w}",
            )
            for i, g in enumerate(GRADES):
                font = hb.Font(hb.Face((folder / f"{tag}-{w}-{g}.ttf").read_bytes()))
                y = 748 - i * 245
                label(y, f"10 TeX pt   /   GRAD {g}", 9)
                for j, line in enumerate(words):
                    draw(y - 40 - j * 42, line, 24)
                draw(y - 200, sample, 13)
            pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    proof(OUT, "Greek", "el", WORDS, "κόσμος, στάση, ήλιος, γλώσσα.   Μαΐου, άυλος.")
