"""Show all three math alphabets at regular and book grades."""

from pathlib import Path

import reportlab
import uharfbuzz as hb
from check_text import contacts, outlines
from math_alphabets import BF, DIR, DS, FR
from proof_caps import shape
from proof_text import A4, Canvas, PrintPen
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def main():
    pdfmetrics.registerFont(
        TTFont("VeraBold", str(Path(reportlab.__file__).parent / "fonts/VeraBd.ttf"))
    )
    pdf = Canvas(str(DIR / "alphabets.pdf"), pagesize=A4, invariant=1)
    pdf.setAuthor("Computer Postmodern")
    pdf.setTitle("Double-struck and Fraktur studies")
    font = hb.Font(hb.Face((DIR / "CPMMathAxis.ttf").read_bytes()))
    for grade in (0, 140, 175):
        font.set_variations({"GRAD": grade})
        paths = outlines(font)
        y = 800
        for name, alphabet in [
            ("Double-struck", DS),
            ("Fraktur", FR),
            ("Bold Fraktur", BF),
        ]:
            pdf.setFillColor("#08655D")
            pdf.setFont("VeraBold", 10)
            pdf.drawString(40, y, f"{name.upper()}    /    GRAD {grade}")
            y -= 42
            for line in (
                alphabet[:13],
                alphabet[13:26],
                alphabet[26:39],
                alphabet[39:52],
                alphabet[52:],
            ):
                if not line:
                    continue
                pdf.saveState()
                pdf.translate(40, y)
                pdf.setFillColor("#131B20")
                pdf.scale(0.008, 0.008)
                run = shape(font, line, {})
                for a, b, area in contacts(paths, run):
                    print(grade, name, a, b, area)
                for gid, advance, *_ in run:
                    assert gid
                    path = pdf.beginPath()
                    font.draw_glyph_with_pen(gid, PrintPen(path))
                    pdf.drawPath(path, stroke=0, fill=1, fillMode=1)
                    pdf.translate(advance + 1050, 0)
                assert sum(r[1] + 1050 for r in run) * 0.008 < 535
                pdf.restoreState()
                y -= 44
            y -= 14
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    main()
