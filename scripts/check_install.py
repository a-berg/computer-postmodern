"""Install into disposable Fontconfig directories, independent of host fonts."""

import os
from pathlib import Path
from shutil import copyfile
from subprocess import check_output
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

from check_candidate import HINT, MATH


def test(group):
    with TemporaryDirectory(dir=HINT) as tmp:
        folder = Path(tmp)
        fonts = folder / "fonts"
        fonts.mkdir()
        config = folder / "fonts.conf"
        config.write_text(
            f"<fontconfig><dir>{escape(str(fonts))}</dir><cachedir>{escape(tmp)}/cache</cachedir></fontconfig>"
        )
        env = dict(os.environ, FONTCONFIG_FILE=str(config))

        def match(pattern):
            path = Path(
                check_output(["fc-match", "-f", "%{file}", pattern], env=env, text=True)
            )
            assert path.parent == fonts, path
            return path.name

        variable = group == "variable"
        for file in (
            HINT.glob("*-natural.ttf")
            if variable
            else (HINT / group).glob("ComputerPostmodernTest-*.ttf")
        ):
            copyfile(file, fonts / file.name)
        for file in MATH.glob("CPMMath*.ttf"):
            copyfile(file, fonts / file.name)
        for style in ("Regular", "Italic", "Bold", "Bold Italic"):
            expected = (
                ("Italic" if "Italic" in style else "Regular") + "-natural.ttf"
                if variable
                else "ComputerPostmodernTest-" + style.replace(" ", "") + ".ttf"
            )
            got = match("Computer Postmodern Test:style=" + style)
            assert got == expected, (group, style, got, expected)
        for face in ("Static", "Book", "Axis"):
            assert match("CPM Math " + face) == f"CPMMath{face}.ttf"
        print(group, "passed")


if __name__ == "__main__":
    for group in ("G0", "G140", "variable"):
        test(group)
