"""Compare the development math faces with the released 1.0 Book face."""

from pathlib import Path
from subprocess import run
from sys import argv

from build_math import save
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from math_core import DIR, ROOT
from review_mixed import embedded


def main(book):
    out = ROOT / "build/issue41"
    out.mkdir(parents=True, exist_ok=True)
    family = "ComputerPostmodernMathBook-Regular"
    assert TTFont(book)["name"].getDebugName(6) == family
    axis = TTFont(DIR / "CPMMathAxis.ttf")
    save(instantiateVariableFont(axis, {"GRAD": 175}), "Dense", out)
    pdf = out / "grade.pdf"
    run(
        [
            "typst",
            "compile",
            "--font-path",
            DIR,
            "--font-path",
            book.parent,
            "--font-path",
            out,
            ROOT / "experiments/math-core/grade.typ",
            pdf,
        ],
        check=True,
    )
    assert {
        family,
        "CPMMathStatic-Regular",
        "CPMMathBook-Regular",
        "CPMMathDense-Regular",
    } <= set(embedded(pdf))
    print(pdf)


if __name__ == "__main__":
    main(Path(argv[1]))
