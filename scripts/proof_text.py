"""Generate bilingual screen and A4 vector proofs for the Roman candidate."""

import json
from pathlib import Path

import reportlab
from build_weight import EXTENDED
from check_text import OUT, ROOT, TARGET, TEXT, UPM, coordinate, hb, lines, shape
from fontTools.pens.basePen import BasePen
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


class PrintPen(BasePen):
    def __init__(self, path):
        super().__init__(None)
        self.path = path

    def _moveTo(self, p):
        self.path.moveTo(*p)

    def _lineTo(self, p):
        self.path.lineTo(*p)

    def _curveToOne(self, a, b, c):
        self.path.curveTo(*a, *b, *c)

    def _closePath(self):
        self.path.close()


def main():
    html = (ROOT / "specimens/text.html").read_text()
    version = "0.201" if EXTENDED else "0.200"
    if EXTENDED:
        html = html.replace("Roman 0.2", "Roman 0.2.1").replace("0.2 CANDIDATE", "0.2.1 PROTOTYPE")
    (OUT / "text.html").write_text(
        html.replace("/*SAMPLES*/null", json.dumps(TEXT, ensure_ascii=False))
    )
    fonts = Path(reportlab.__file__).parent / "fonts"
    pdfmetrics.registerFont(TTFont("Vera", str(fonts / "Vera.ttf")))
    pdfmetrics.registerFont(TTFont("VeraBold", str(fonts / "VeraBd.ttf")))
    pdf = Canvas(str(OUT / "reading.pdf"), pagesize=A4, invariant=1, pageCompression=1)
    pdf.setAuthor("Computer Postmodern")
    pdf.setTitle(f"Computer Postmodern {version} | Roman text proofs")
    font = hb.Font(hb.Face(TARGET.read_bytes()))

    def label(x, y, t):
        pdf.setFillColorRGB(0.52, 0.21, 0.08)
        pdf.setFont("VeraBold", 9)
        pdf.drawString(x, y, t)

    for page, (tex, weight) in enumerate(
        [(7, 400), (10, 400), (10, 700), (17.28, 400)], 1
    ):
        size = coordinate(tex)
        pdf.setStrokeColorRGB(0.73, 0.7, 0.62)
        pdf.line(40, 792, 555, 792)
        label(40, 806, f"COMPUTER POSTMODERN     /     ROMAN  {version}")
        label(473, 806, f"A4     /     {page:02}   of   04")
        pdf.setFillColorRGB(0.10, 0.10, 0.10)
        pdf.setFont("Vera", 16)
        pdf.drawString(
            40, 759, f"{tex:g} TeX pt    /    {size:.2f} pt    /    Weight {weight}"
        )
        available = 515
        step = size * 1.35

        def draw_line(text, x, y, body, liga=True, page=page):
            pdf.saveState()
            pdf.translate(x, y)
            pdf.scale(body / UPM, body / UPM)
            pdf.setFillColorRGB(0, 0, 0)
            total = 0
            for gid, advance, _, dx, dy in shape(font, text, liga):
                if not gid:
                    raise ValueError(text)
                path = pdf.beginPath()
                font.draw_glyph_with_pen(gid, PrintPen(path))
                pdf.translate(dx, dy)
                pdf.drawPath(path, stroke=0, fill=1, fillMode=1)
                pdf.translate(advance - dx, -dy)
                total += advance
            pdf.restoreState()
            assert x + total * body / UPM <= 556 and y > 40, (page, text, y)

        for i, grade in enumerate((0, 140, 175)):
            font.set_variations({"opsz": size, "wght": weight, "GRAD": grade})
            top = 728 - 212 * i
            pdf.line(40, top, 555, top)
            label(40, top - 16, f"GRADE  +{grade}      /      ENGLISH   +   SPANISH")
            y = top - 26 - size
            for lang in ("en", "es"):
                paragraph = TEXT[lang]
                width = available if tex > 10 else min(available, 42 * size)
                wrapped = lines(font, paragraph, width * UPM / size, True)
                if tex > 10:
                    wrapped = lines(
                        font,
                        paragraph.split("”")[0].split("«")[0].split("“")[0].strip(),
                        width * UPM / size,
                        True,
                    )
                for line in wrapped:
                    draw_line(line, 40, y, size)
                    y -= step
                y -= 6
            assert y + step > top - 208, (page, grade, y)
        label(40, 86, "SPACING     /     KERN ON     /     LIGA ON")
        draw_line(
            "AV WA To Tó Tu Tr ax  ¿Qué?  ¡Sí!  «Árbol»  office  afín  12,50 €",
            40,
            62,
            13,
        )
        label(
            40,
            30,
            "Print at actual size   /   135% leading   /   Display page uses paragraph excerpts.",
        )
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    main()
