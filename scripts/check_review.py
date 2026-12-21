"""Test application examples on the extracted private review archive."""

import json
import sys
from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import review_mixed as mixed
from check_candidate import BUILD
from package_review import contents, git, verify


def test(path):
    if not __debug__:
        raise RuntimeError("Run without -O")
    print(verify(path), "verified files")
    with TemporaryDirectory(dir=BUILD) as tmp:
        folder = Path(tmp)
        with ZipFile(path) as archive:
            # Only compile files from this local, verified revision.
            current = contents(git("rev-parse", "HEAD").decode().strip())
            assert set(archive.namelist()) == set(current) | {"SHA256SUMS"}
            for entry, data in current.items():
                assert archive.read(entry) == data, entry
            archive.extractall(folder)
        run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=folder, check=True)
        reference = mixed.ROOT / "experiments/mixed"
        expected = json.loads((reference / "audit.json").read_text())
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
            for engine, page in (("typst", typ), ("lua", text / "proof.pdf")):
                assert mixed.positions(page) == mixed.positions(
                    reference / f"{engine}-{grade}.pdf"
                ), (engine, grade)
            print(face, "Typst and LuaLaTeX passed")
        for pattern in ("{}.pdf", "build/hint/G{}/proof.pdf"):
            pair = mixed.GRADES.values() if pattern == "{}.pdf" else mixed.GRADES
            diff = mixed.differences(*(folder / pattern.format(g) for g in pair))
            print(diff)
            assert diff == expected["typst" if pattern == "{}.pdf" else "lua"]
        import check_browser

        check_browser.ROOT = folder
        check_browser.HINT = folder / "build/hint"
        check_browser.check()


if __name__ == "__main__":
    test(Path(sys.argv[1]))
