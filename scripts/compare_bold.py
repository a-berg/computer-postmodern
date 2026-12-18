"""Rebuild the original Roman and bold designs for issue #24."""

import csv
from itertools import pairwise
from pathlib import Path
from subprocess import run

import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from build_weight import PARAMS
from opsz_sources import ROOT, SOURCE, UPM, source, trace
from proof_text import A4, Canvas, PrintPen

OUT = ROOT / "build/bold"
SIZES = (5, 6, 7, 8, 9, 10, 12)
WORD = "Hamburgefontsiv"
LINE = "The market moves. Los precios cambian."
DETAIL = "Hone"
INK = "".join(sorted(set(WORD + LINE + DETAIL) - {" "}))


def load(name, size):
    frames, widths, kern = source(size, 1024, ROOT / SOURCE / f"{name}.mf", INK)
    paths = {c: trace(frames[c], 1024, OUT, f"{name}-{ord(c)}") for c in INK}
    return paths, widths, kern


def layout(face, text):
    paths, widths, kern = face
    x = 0
    for a, b in pairwise(text + " "):
        yield paths.get(a), x
        x += (widths[a] + kern.get(a + b, 0)) / UPM
    yield None, x


def advance(face, text):
    return list(layout(face, text))[-1][1]


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    faces = {}
    sizes = {}
    with (OUT / "metrics.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["design", "tex_pt", "stem_per_1000", "word_em",
                         "word_change_pct", "line_em", "line_change_pct"])
        for size in SIZES:
            for family in (("cmr", "cmb", "cmbx") if size == 10 else ("cmr", "cmbx")):
                name = family + str(size)
                sizes[name] = size
                face = faces[name] = load(name, size)
                row = [name, size, PARAMS[name]["stem#"]["per_1000_design_size"]]
                for text in (WORD, LINE):
                    width = advance(face, text)
                    base = advance(faces[f"cmr{size}"], text)
                    row.extend([round(width, 5), round(100 * (width / base - 1), 2)])
                writer.writerow(row)

    fonts = Path(reportlab.__file__).parent / "fonts"
    pdfmetrics.registerFont(TTFont("Vera", str(fonts / "Vera.ttf")))
    pdfmetrics.registerFont(TTFont("VeraBold", str(fonts / "VeraBd.ttf")))
    pdf = Canvas(str(OUT / "bold.pdf"), pagesize=A4, invariant=1)
    pdf.setTitle("Computer Postmodern | Original Roman and bold designs")
    pdf.setAuthor("Computer Postmodern")
    teal = "#00665F"

    def label(x, y, text, size=10):
        pdf.setFillColor(teal)
        pdf.setFont("VeraBold", size)
        pdf.drawString(x, y, text)

    def start(page, title, note):
        label(40, 794, f"COMPUTER POSTMODERN     /     0.2.1                                        ROMAN     /     0{page}")
        label(40, 750, title, 23)
        pdf.setFillColor("#354853")
        pdf.setFont("Vera", 9)
        pdf.drawString(40, 726, note)

    def draw(name, text, x, y, pt):
        pdf.setFillColor("#16191B")
        for path, offset in layout(faces[name], text):
            if path is not None:
                pdf.saveState()
                pdf.translate(x + offset * pt, y)
                pdf.scale(pt / 1000, pt / 1000)
                pen = PrintPen(pdf.beginPath())
                path.draw(pen)
                pdf.drawPath(pen.path, stroke=0, fill=1)
                pdf.restoreState()
        end = x + offset * pt
        assert end < A4[0] - 25
        return end

    start(1, "Three designs at 10 TeX pt", "Same display size in each row. Rules show the full advance, including kerning.")
    for i, (name, title) in enumerate(zip(("cmr10", "cmb10", "cmbx10"),
                                          ("Roman", "Bold", "Bold Extended"))):
        y = 677 - i * 207
        width = advance(faces[name], WORD)
        delta = 100 * (width / advance(faces["cmr10"], WORD) - 1)
        label(40, y, f"{name}    /    {title}", 12)
        label(390, y, f"{width:.3f} em     /     {delta:+.2f}%")
        end = draw(name, WORD, 40, y - 51, 40)
        pdf.setStrokeColor(teal)
        pdf.setLineWidth(0.7)
        pdf.line(40, y - 66, end, y - 66)
        draw(name, DETAIL, 40, y - 154, 91)
    label(40, 47, "METAFONT bitmaps traced at 1024 ppem    /    TFM advances relative to cmr10")
    pdf.showPage()
    start(2, "Optical sizes at a common scale", "Each pair shows Roman above Bold Extended at 32 pt. Labels identify the source designs.")
    for i, size in enumerate(SIZES):
        for j, family in enumerate(("cmr", "cmbx")):
            name = family + str(size)
            y = 677 - 93 * i - 36 * j
            label(40, y, name)
            draw(name, WORD, 112, y, 32)
    label(40, 47, "Knuth supplied cmb only at 10 pt. There is no original cmbx17.")
    pdf.showPage()
    start(3, "At reading size", "Print at 100% on A4. Each line uses its design size in TeX points and natural word spacing.")
    for i, (name, face) in enumerate(faces.items()):
        size = sizes[name]
        y = 674 - 42 * i
        label(40, y, name)
        draw(name, LINE, 112, y, size * 72 / 72.27)
        label(492, y, f"{advance(face, LINE):.2f} em")
    label(40, 47, "The final column measures advance in units of the type size.")
    pdf.save()
    run(["pdftoppm", "-singlefile", "-r", "120", "-png",
         str(OUT / "bold.pdf"), str(OUT / "comparison")], check=True)


if __name__ == "__main__":
    main()
