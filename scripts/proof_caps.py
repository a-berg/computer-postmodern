"""Validate small-cap shaping and render the pilot as vector outlines."""

from itertools import product
from pathlib import Path
from unicodedata import normalize

import pathops
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import uharfbuzz as hb
from check_text import GRADES, contacts, outlines
from pilot_caps import LETTERS, OUT, TARGET, glyphname, sc
from proof_text import A4, Canvas, PrintPen

TEXT = "Álvaro, Señor, ECONOMÍA. ¿Historia? ¡Análisis!"
MODES = ({}, {"smcp": True}, {"c2sc": True}, {"smcp": True, "c2sc": True})


def shape(font, text, mode):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, mode)
    return [(g.codepoint, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
            for g, p in zip(buf.glyph_infos, buf.glyph_positions)]


def check(font):
    baseline = {}
    letters = LETTERS + LETTERS.upper()
    sample = letters + ".,:;¿?¡!"
    corpus = " ".join(a + b for a, b in product(letters, repeat=2))
    for grade in GRADES:
        font.set_variations({"GRAD": grade})
        paths = outlines(font)
        for c in LETTERS:
            p = paths[font.get_glyph_from_name(sc(c))]
            assert len(list(pathops.simplify(p).contours)) == len(list(p.contours)), (grade, c)
        for i, mode in enumerate(MODES):
            run = shape(font, sample, mode)
            expected = [sc(c) if c in letters and mode.get("smcp" if c.islower() else "c2sc")
                        else glyphname(c) for c in sample]
            assert [font.glyph_to_string(r[0]) for r in run] == expected
            data = shape(font, corpus, mode)
            assert data == shape(font, normalize("NFD", corpus), mode)
            assert data == baseline.setdefault(i, data)
            hits = {(font.glyph_to_string(a), font.glyph_to_string(b))
                    for a, b, _ in contacts(paths, data)}
            if hits:
                print(grade, i, sorted(hits))
            assert not hits
    print(len(GRADES), "grades,", len(letters)**2, "pairs per mode")


def main():
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    check(font)
    pdfmetrics.registerFont(TTFont("VeraBold", str(Path(reportlab.__file__).parent / "fonts/VeraBd.ttf")))
    pdf = Canvas(str(OUT / "pilot.pdf"), pagesize=A4, invariant=1)
    pdf.setAuthor("Computer Postmodern")
    pdf.setTitle("Roman 0.3 | Small capitals pilot")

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

    font.set_variations({"GRAD": 0})
    label(796, "COMPUTER POSTMODERN     /     ROMAN  0.3                                      SMALL CAPS    01")
    label(749, "Height and colour", 22)
    label(724, "10 TeX pt design    /    Regular    /    GRAD 0")
    for height in (0, 1723, 2055, 2733):
        y = 606 + height * 90 / 4000
        pdf.setStrokeColor("#AACBC7")
        pdf.setLineWidth(0.45)
        pdf.line(35, y, 558, y)
    draw(606, "xHh Oo Vv", 90)
    for i, title in enumerate(("Roman", "smcp    /    lowercase", "c2sc    /    uppercase", "smcp + c2sc")):
        y = 550 - 81 * i
        label(y, title)
        draw(y - 35, TEXT, 16, i)
    label(213, "Pilot repertoire    /    capital and small capital")
    draw(167, "Aa Cc Ee Hh Ii Ll Mm", 33)
    draw(115, "Nn Oo Rr Ss Tt Uu Vv", 33)
    draw(63, "Áá Éé Íí Óó Úú Üü Ññ", 33)
    pdf.showPage()
    label(796, "COMPUTER POSTMODERN     /     ROMAN  0.3                                      SMALL CAPS    02")
    label(749, "Mixed case and grade", 22)
    for i, grade in enumerate((0, 140, 175)):
        font.set_variations({"GRAD": grade})
        y = 699 - 215 * i
        label(y, f"GRAD {grade}     /     smcp")
        draw(y - 52, "Historia natural", 43)
        draw(y - 98, "Álvaro Martín   /   Economía", 27)
        draw(y - 134, "AV Av av VA Va va   To Ta   «Señor»   ¡Sí!", 20)
        draw(y - 169, "Análisis   /   Teoría   /   Historia   /   América", 12)
    pdf.showPage()
    label(796, "COMPUTER POSTMODERN     /     ROMAN  0.3                                      SMALL CAPS    03")
    label(749, "Small capitals in running text", 22)
    for i, grade in enumerate((0, 140, 175)):
        font.set_variations({"GRAD": grade})
        y = 695 - 210 * i
        label(y, f"GRAD {grade}     /     10, 12 and 16 pt")
        for j, size in enumerate((10, 12, 16)):
            line = y - 34 - j * 54
            x = draw(line, "En ", size, 0)
            x = draw(line, "Historia natural", size, 1, x)
            draw(line, ", el autor describe la costa.", size, 0, x)
            x = draw(line - size * 1.35, "The atlas lists ", size, 0)
            x = draw(line - size * 1.35, "America", size, 3, x)
            draw(line - size * 1.35, " in the first chapter.", size, 0, x)
    pdf.save()


if __name__ == "__main__":
    main()
