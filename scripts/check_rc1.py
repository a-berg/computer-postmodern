"""Verify simultaneous installation, web wrapping and mixed layout in RC1."""

import json
import os
from hashlib import sha256
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

from check_browser import inspect_pixels
from check_grade_layout import operators
from fontTools.ttLib import TTFont
from rc1 import FAMILY, MATH_FAMILY, OUT, ROOT
from review_mixed import GRADES, embedded, positions


def installation(rows, output=OUT):
    with TemporaryDirectory(dir=output) as tmp:
        cfg = Path(tmp) / "fonts.conf"
        dirs = "".join(
            f"<dir>{escape(str(output / 'Fonts' / d))}</dir>"
            for d in ("Variable", "Math", "G0", "G140")
        )
        cfg.write_text(
            f"<fontconfig>{dirs}<cachedir>{escape(tmp)}/cache</cachedir></fontconfig>"
        )
        for name, row in rows.items():
            path = output / name
            assert sha256(path.read_bytes()).hexdigest() == row["sha256"]
            if path.suffix == ".woff2":
                continue
            style = TTFont(path)["name"].getDebugName(2)
            result = check_output(
                ["fc-match", "-f", "%{file}", row["family"] + ":style=" + style],
                env=dict(os.environ, FONTCONFIG_FILE=str(cfg)),
                text=True,
            )
            assert Path(result) == path, (name, result)
    print("13 installed faces passed", flush=True)


def web(output=OUT, prefix="ComputerPostmodernRC1"):
    html = (ROOT / "specimens/validation.html").read_text()
    for tag in ("Regular", "Italic"):
        html = html.replace(
            f"../build/hint/{tag}.woff2", f"Fonts/Web/{prefix}-{tag}.woff2"
        )
    page = output / "Web.html"
    page.write_text(html)
    target = output / "Web.png"
    with TemporaryDirectory(dir=output) as tmp:
        run(
            [
                "firefox",
                "--headless",
                "--no-remote",
                "--profile",
                tmp,
                "--window-size",
                "1100,864",
                "--screenshot",
                target,
                page.as_uri(),
            ],
            check=True,
            timeout=90,
        )
    inspect_pixels(target)


def mixed(output=OUT, family_name=FAMILY, math_name=MATH_FAMILY):
    source = ROOT / "experiments/mixed"
    commands = []
    for g, face in GRADES.items():
        folder = output / "Examples" / f"G{g}"
        folder.mkdir(parents=True, exist_ok=True)
        family = family_name + f" G{g}"
        math = math_name + " " + face
        tex = (
            (source / "review.tex")
            .read_text()
            .replace("ComputerPostmodernTest", family.replace(" ", ""))
            .replace("Path=./,", "Path=../../Fonts/G" + str(g) + "/,", 1)
        )
        tex = tex.replace(
            r"\setmathfont{\mathfile}[Path=./",
            r"\setmathfont{\mathfile}[Path=../../Fonts/Math/",
        )
        (folder / "sample.tex").write_text(
            r"\def\stablegrade{1}\def\mathfile{" + math.replace(" ", "") + "}\n" + tex
        )
        typ = (
            (source / "review.typ")
            .read_text()
            .replace("Computer Postmodern Test", family)
            .replace('sys.inputs.at("math")', '"' + math + '"')
        )
        (folder / "sample.typ").write_text(typ)
        run(
            [
                "typst",
                "compile",
                "--ignore-system-fonts",
                "--font-path",
                "../../Fonts",
                "sample.typ",
                "typst.pdf",
            ],
            cwd=folder,
            check=True,
        )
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
        assert "Missing character" not in log and "Overfull" not in log
        expected = {
            family.replace(" ", "") + "-" + s
            for s in ("Regular", "Italic", "Bold", "BoldItalic")
        } | {math.replace(" ", "") + "-Regular"}
        for engine, ref in [("typst", "typst"), ("lua", "stable")]:
            page = folder / (engine + ".pdf")
            assert set(embedded(page)) == expected, embedded(page)
            assert positions(page) == positions(source / f"{ref}-{g}.pdf"), (g, engine)
        commands.append(operators(folder / "lua.pdf"))
    assert commands[0] == commands[1]
    print("Four pages match the audited positions")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    installation(json.loads((OUT / "fonts.json").read_text()))
    mixed()
    web()
