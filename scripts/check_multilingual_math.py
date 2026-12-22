"""Pair approved Latin proof lines and separate script pilots with math."""

import json
from io import BytesIO
from shutil import copyfile
from subprocess import check_output, run

import numpy as np
import pilot_cyrillic as cyrillic
import pilot_scripts as greek
from check_candidate import BUILD, HINT, MATH, ROOT
from check_grade_layout import operators
from fontTools.ttLib import TTFont
from PIL import Image
from review_mixed import GRADES, differences, embedded, positions

OUT = BUILD / "multilingual"
STYLES = ["Regular", "Italic", "Bold", "BoldItalic"]
TEX = r"""\documentclass[10pt]{article}
\usepackage[paperwidth=560bp,paperheight=HEIGHTbp,margin=24bp]{geometry}
\usepackage{unicode-math}
\setmainfont{ComputerPostmodernTest}[Path=./,Extension=.ttf,Script=LANG,UprightFont=*-Regular,BoldFont=*-Bold,ItalicFont=*-Italic,BoldItalicFont=*-BoldItalic]
\setmathfont{CPMMathFACE}[Path=./,Extension=.ttf]
\pagestyle{empty}
\setlength{\parindent}{0pt}
\begin{document}
\fontsize{11bp}{18bp}\selectfont
"""
TYP = """#set page(width: 560pt,height: HEIGHTpt,margin: 24pt)
#set text(font: "Computer Postmodern Test",size: 11pt,fallback: false)
#show math.equation: set text(font: "CPM Math FACE",fallback:false)
"""
TEX_MATH = [
    r"x_i^2+y_i^2",
    r"\sqrt{1+x^2}",
    r"\sum_{k=1}^n k",
    r"\symbb{R}\supseteq\symbb{Q}",
]
TYP_MATH = ["x_i^2+y_i^2", "sqrt(1+x^2)", "sum_(k=1)^n k", "bb(R) supset.eq bb(Q)"]


def prepare(script, grade, face, lines):
    folder = OUT / f"{script}-{grade}"
    folder.mkdir(exist_ok=True, parents=True)
    file = f"CPMMath{face}.ttf"
    copyfile(MATH / file, folder / file)
    for i, style in enumerate(STYLES):
        name = "ComputerPostmodernTest-" + style + ".ttf"
        if script == "Latin":
            src = HINT / f"G{grade}" / name
        else:
            d = greek.OUT if script == "Greek" else cyrillic.DIR
            src = d / f"{STYLES[i % 2]}-{400 if i < 2 else 700}-{grade}.ttf"
        cmap = TTFont(src).getBestCmap()
        assert all(ord(c) in cmap for _, line in lines for c in line)
        copyfile(src, folder / name)
    height = str(62 + len(lines) * 84)
    t = TEX.replace("HEIGHT", height).replace("LANG", script).replace("FACE", face)
    p = TYP.replace("HEIGHT", height).replace("FACE", face)
    for lang, text in lines:
        for i, style in enumerate(STYLES):
            fmt = ["", r"\itshape ", r"\bfseries ", r"\bfseries\itshape "][i]
            t += r"\strut{" + fmt + text + r"}\quad $" + TEX_MATH[i] + "$\\par\n"
            params = (
                f'lang: "{lang}",weight: {400 if i < 2 else 700},style: "'
                + ("italic" if i % 2 else "normal")
                + '"'
            )
            p += f"#block(height: 18pt,above: 0pt,below: 0pt)[#text({params}, {json.dumps(text, ensure_ascii=False)}) #h(1em) ${TYP_MATH[i]}$]\n"
        t += r"\vskip 6bp" + "\n"
        p += "#v(6pt)\n"
    (folder / "sample.tex").write_text(t + r"\end{document}" + "\n")
    (folder / "sample.typ").write_text(p)
    return folder


def check(folder, face, engine, count):
    pdf = folder / (engine + ".pdf")
    if engine == "lua":
        run(
            [
                "lualatex",
                "-halt-on-error",
                "-interaction=batchmode",
                "-jobname=lua",
                "sample.tex",
            ],
            cwd=folder,
            check=True,
        )
        log = (folder / "lua.log").read_text()
        assert all(
            s not in log
            for s in [
                "Missing character",
                "Overfull",
                "not available",
                "does not contain requested Script",
            ]
        ), folder
    else:
        result = run(
            [
                "typst",
                "compile",
                "--ignore-system-fonts",
                "--font-path",
                ".",
                "sample.typ",
                pdf,
            ],
            cwd=folder,
            check=True,
            stderr=-1,
        )
        assert not result.stderr, result.stderr
    names = {"ComputerPostmodernTest-" + s for s in STYLES} | {
        "CPMMath" + face + "-Regular"
    }
    assert set(embedded(pdf)) == names, embedded(pdf)
    assert len(positions(pdf)) == 1
    img = (
        np.asarray(
            Image.open(
                BytesIO(
                    check_output(["pdftoppm", "-singlefile", "-r", "216", "-gray", pdf])
                )
            )
        )
        < 220
    )
    ys, xs = np.where(img)
    assert (
        min(ys.min(), xs.min(), img.shape[0] - ys.max(), img.shape[1] - xs.max()) > 30
    )
    rows = np.flatnonzero(img.any(axis=1))
    gaps = np.diff(rows)
    assert (gaps > 8).sum() == count - 1, (folder, engine, count, (gaps > 8).sum())
    return pdf


def main():
    import sys

    data = json.loads((ROOT / "docs/data/languages.json").read_text())
    studies = {
        "Latin": [(k, v["passage"]) for k, v in data.items() if v["script"] == "Latn"],
        "Greek": [("el", s) for s in greek.WORDS],
        "Cyrillic": [(k, s) for k, lines in cyrillic.WORDS.items() for s in lines],
    }
    if "--pilots" not in sys.argv:
        studies = {"Latin": studies["Latin"]}
    report = {}
    for script, lines in studies.items():
        pages = {"typst": [], "lua": []}
        for grade, face in GRADES.items():
            folder = prepare(script, grade, face, lines)
            for engine, pair in pages.items():
                pair.append(check(folder, face, engine, len(lines) * 4))
        for engine, pair in pages.items():
            delta = differences(*pair)
            print(script, engine, delta, flush=True)
            assert delta["max_dx"] == 0
            if engine == "lua":
                assert operators(pair[0]) == operators(pair[1])
                delta["identicalPageCommands"] = True
            else:
                assert delta["max_dy"] == 0
            report[script + "-" + engine] = delta
    (OUT / "audit.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
