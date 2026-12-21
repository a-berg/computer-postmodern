"""Test application examples on the extracted private review archive."""

import sys
from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import review_mixed as mixed
from check_candidate import BUILD
from package_review import verify


def test(path):
    print(verify(path), "verified files")
    with TemporaryDirectory(dir=BUILD) as tmp:
        folder = Path(tmp)
        with ZipFile(path) as archive:
            archive.extractall(folder)
        run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=folder, check=True)
        for grade, face in mixed.GRADES.items():
            text = folder / f"build/hint/G{grade}"
            math = folder / "build/math/core"
            typ = folder / f"{face}.pdf"
            run(
                [
                    "typst",
                    "compile",
                    "--ignore-system-fonts",
                    "--font-path",
                    text,
                    "--font-path",
                    math,
                    "--input",
                    "math=CPM Math " + face,
                    "experiments/mixed/review.typ",
                    typ,
                ],
                cwd=folder,
                check=True,
            )
            mixed.verify(typ, grade)
            font = f"CPMMath{face}.ttf"
            copyfile(math / font, text / font)
            copyfile(folder / "experiments/mixed/review.tex", text / "review.tex")
            run(
                [
                    "lualatex",
                    "-halt-on-error",
                    "-interaction=batchmode",
                    "-jobname=proof",
                    rf"\def\mathfile{{CPMMath{face}}}\input{{review.tex}}",
                ],
                cwd=text,
                check=True,
            )
            mixed.verify(text / "proof.pdf", grade)
            print(face, "Typst and LuaLaTeX passed")
        for pattern in ("{}.pdf", "build/hint/G{}/proof.pdf"):
            pair = mixed.GRADES.values() if pattern == "{}.pdf" else mixed.GRADES
            diff = mixed.differences(*(folder / pattern.format(g) for g in pair))
            print(diff)
            assert diff["max_dx"] <= 0.01 and diff["max_dy"] <= 0.01
        run([sys.executable, "scripts/check_browser.py"], cwd=folder, check=True)


if __name__ == "__main__":
    test(Path(sys.argv[1]))
