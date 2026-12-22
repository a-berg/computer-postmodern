"""Generate offline reader forms and proofs for the actual RC1 fonts."""

from itertools import product
from pathlib import Path

import reportlab
import uharfbuzz as hb
from check_latin import LATIN, coordinate, shape_lang
from check_readers import validate
from proof_text import A4, Canvas, PrintPen
from rc1 import FONTS, OUT
from reader_study import generate
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FILES = {
    tag: FONTS / "Variable" / f"ComputerPostmodernRC1-{tag}.ttf"
    for tag in ("Regular", "Italic")
}


def proof(files=FILES, path=OUT / "Latin-RC1.pdf", version="1.0 RC1"):
    pdfmetrics.registerFont(
        TTFont("Vera", str(Path(reportlab.__file__).parent / "fonts/Vera.ttf"))
    )
    fonts = {tag: hb.Font(hb.Face(path.read_bytes())) for tag, path in files.items()}
    pdf = Canvas(str(path), pagesize=A4, invariant=1)
    pdf.setTitle(f"Computer Postmodern {version} | Latin review")
    pdf.setAuthor("Computer Postmodern")

    def label(x, y, text, size=9):
        pdf.setFillColor("#09655D")
        pdf.setFont("Vera", size)
        pdf.drawString(x, y, text)

    def line(font, lang, text, x, y, size, features):
        run = shape_lang(font, text, features, lang)
        pdf.saveState()
        pdf.translate(x, y)
        pdf.scale(size / 4000, size / 4000)
        pdf.setFillColor("#171F26")
        for gid, advance, _, dx, dy in run:
            assert gid
            p = pdf.beginPath()
            font.draw_glyph_with_pen(gid, PrintPen(p))
            pdf.translate(dx, dy)
            pdf.drawPath(p, stroke=0, fill=1, fillMode=1)
            pdf.translate(advance - dx, -dy)
        pdf.restoreState()
        assert x + sum(r[1] for r in run) * size / 4000 < 555, (lang, text)
        return run

    for page, (lang, row) in enumerate(LATIN.items(), 1):
        label(
            40,
            796,
            f"COMPUTER POSTMODERN     /     {version}     /     LATIN REVIEW",
            10,
        )
        label(510, 796, f"{page:02} / 09")
        label(40, 751, row["language"], 24)
        label(40, 727, row["review"], 8)
        for block, (tag, w) in enumerate(product(files, (400, 700))):
            y = 686 - 133 * block
            font = fonts[tag]
            label(
                40,
                y,
                f"{tag.upper()}    /    WEIGHT {w}     /     10 TEX PT DESIGN AT 11 PT",
                9,
            )
            base = None
            for i, g in enumerate((0, 140, 175)):
                font.set_variations({"opsz": coordinate(10), "wght": w, "GRAD": g})
                label(40, y - 24 - i * 20, str(g), 8)
                run = line(font, lang, row["passage"], 75, y - 24 - i * 20, 11, {})
                if base is None:
                    base = run
                assert run == base
            font.set_variations({"opsz": coordinate(10), "wght": w, "GRAD": 140})
            label(40, y - 90, "SC", 8)
            line(font, lang, row["letters"], 75, y - 90, 10, {"smcp": True})
            line(font, lang, row["letters"].upper(), 75, y - 107, 10, {})
        label(40, 150, "OPTICAL COMPARISON    /    REGULAR 400     /     GRADE 140", 9)
        for i, s in enumerate((5, 10, 17.28)):
            font = fonts["Regular"]
            font.set_variations({"opsz": coordinate(s), "wght": 400, "GRAD": 140})
            label(40, 124 - i * 23, str(s), 8)
            line(font, lang, row["passage"], 75, 124 - i * 23, 10, {})
        label(
            40,
            38,
            "Print at actual size. Note the page, word and grade when reporting an observation.",
            8,
        )
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    proof()
    generate(OUT / "Readers", FILES)
    validate(OUT / "Readers")
