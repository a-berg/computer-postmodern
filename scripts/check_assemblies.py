"""Force every vertical MATH assembly through both typesetters."""

import json
from io import BytesIO
from itertools import product
from shutil import copyfile
from subprocess import check_output

import numpy as np
from fontTools.ttLib import TTFont
from math_core import DIR, ROOT
from PIL import Image
from review_mixed import embedded

OUT = ROOT / "build/assemblies"
CHARS = "()[]⌈⌉⌊⌋{}∣∥↕⇕↑↓⇑⇓√"
TYP = r"""#set page(width: 520pt,height: 180pt,margin: 10pt)
#show math.equation: set text(font: "CPM Math FACE",size: 12pt,fallback:false)
#for c in "CHARS".clusters() {
  box(width: 26pt, align(center, $stretch(#symbol(c),size: #SIZEpt)$))
}
"""
TEX = r"""\documentclass{article}
\usepackage[paperwidth=520bp,paperheight=180bp,margin=10bp]{geometry}
\usepackage{unicode-math}
\setmathfont{CPMMathFACE.ttf}[Path=./]
\pagestyle{empty}
\begin{document}
\fontsize{12bp}{14bp}\selectfont
\def\cell#1{\hbox to 26bp{\hss$\left\Udelimiter 4 0 "#1 \vrule height HIGHbp depth LOWbp width 0pt\right.$\hss}}
\noindent
CELLS
\end{document}
"""


def compile_page(engine, face, size):
    stem = f"{engine}-{face}-{size}"
    pdf = OUT / (stem + ".pdf")
    if engine == "lua":
        cells = "".join(rf"\cell{{{ord(c):04X}}}" for c in CHARS)
        src = (
            TEX.replace("FACE", face)
            .replace("HIGH", str(size / 2 + 3))
            .replace("LOW", str(size / 2 - 3))
            .replace("CELLS", cells)
        )
        (OUT / (stem + ".tex")).write_text(src)
        check_output(
            ["lualatex", "-halt-on-error", "-interaction=batchmode", stem + ".tex"],
            cwd=OUT,
        )
        log = (OUT / (stem + ".log")).read_text()
        assert "Missing character" not in log and "Overfull" not in log
    else:
        src = (
            TYP.replace("CHARS", CHARS).replace("FACE", face).replace("SIZE", str(size))
        )
        (OUT / (stem + ".typ")).write_text(src)
        check_output(
            [
                "typst",
                "compile",
                "--ignore-system-fonts",
                "--font-path",
                ".",
                stem + ".typ",
            ],
            cwd=OUT,
        )
    assert embedded(pdf) == ["CPMMath" + face + "-Regular"]
    assert "Pages:           1" in check_output(["pdfinfo", pdf], text=True)
    return pdf


def inspect(pdf, size, scale):
    raw = check_output(["pdftoppm", "-singlefile", "-gray", "-r", str(72 * scale), pdf])
    ink = np.asarray(Image.open(BytesIO(raw))) < 215
    heights = []
    for i, c in enumerate(CHARS):
        x = (10 + i * 26) * scale
        tile = ink[:, x : x + 26 * scale]
        rows, cols = np.where(tile)
        assert len(rows) and rows.min() > 0 and rows.max() < len(tile) - 1
        assert cols.min() > 0 and cols.max() < tile.shape[1] - 1
        strip = tile[rows.min() : rows.max() + 1]
        height = len(strip) / scale
        assert height >= size * 0.85, (pdf, c, height)
        assert strip.any(axis=1).all(), (pdf, c, "gap")
        for side in (
            np.split(strip, [(cols.min() + cols.max() + 1) // 2], axis=1)
            if c == "∥"
            else [strip]
        ):
            # Antialiasing can round the two bar endpoints independently.
            assert side[:2].any() and side[-2:].any()
            side = side[1:-1]
            # Every neighboring pair of scanlines must touch within one pixel.
            adjacent = side[:-1] & (
                side[1:] | np.roll(side[1:], 1, axis=1) | np.roll(side[1:], -1, axis=1)
            )
            assert adjacent.any(axis=1).all(), (pdf, c, "disconnected", scale)
        heights.append(height)
    return heights


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    report = {"order": CHARS, "pages": {}}
    for face in ("Static", "Book", "Axis"):
        name = "CPMMath" + face + ".ttf"
        copyfile(DIR / name, OUT / name)
        f = TTFont(OUT / name)
        m = f["MATH"].table.MathVariants
        assembled = {
            g
            for g, v in zip(
                m.VertGlyphCoverage.glyphs, m.VertGlyphConstruction, strict=True
            )
            if v.GlyphAssembly
        }
        assert assembled == {f.getBestCmap()[ord(c)] for c in CHARS}
        for engine, size in product(("typst", "lua"), (76, 100)):
            pdf = compile_page(engine, face, size)
            for scale in (2, 8):
                heights = inspect(pdf, size, scale)
                if scale == 8:
                    report["pages"][pdf.stem] = heights
            print(pdf.name, min(heights), max(heights), flush=True)
    for engine in ("typst", "lua"):
        for size in (76, 100):
            assert (
                report["pages"][f"{engine}-Static-{size}"]
                == report["pages"][f"{engine}-Book-{size}"]
                == report["pages"][f"{engine}-Axis-{size}"]
            )
    (OUT / "audit.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
