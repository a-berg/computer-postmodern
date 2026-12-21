"""Compare actual LuaLaTeX page operators separately from extracted ink bounds."""

import json
import re
from hashlib import sha256
from shutil import copyfile
from subprocess import check_output

from hint_trial import OUT as HINT
from hint_trial import ROOT
from review_mixed import GRADES, differences, positions, tex, verify


def operators(pdf):
    listing = check_output(["qpdf", "--show-pages", pdf], text=True)
    obj = re.findall(r"^    (\d+) 0 R$", listing, re.MULTILINE)
    assert len(obj) == 1, listing
    data = check_output(
        ["qpdf", "--show-object=" + obj[0], "--filtered-stream-data", pdf]
    )
    assert data.count(b" Tm") > 50 and b"TJ" in data
    return data


def main():
    pages = []
    commands = []
    reference = ROOT / "experiments/mixed"
    for g, face in GRADES.items():
        folder = HINT / f"G{g}"
        copyfile(reference / "review.tex", folder / "review.tex")
        source = rf"\def\mathfile{{CPMMath{face}}}\input{{review.tex}}"
        tex(folder, "lualatex", "stable", r"\def\stablegrade{1}" + source)
        pdf = folder / "stable.pdf"
        verify(pdf, g)

        def words(path):
            return [w[0] for w in positions(path)[0]]

        assert words(pdf) == words(reference / f"lua-{g}.pdf")
        pages.append(pdf)
        commands.append(operators(pdf))
    assert commands[0] == commands[1]
    result = {
        "contentSHA256": sha256(commands[0]).hexdigest(),
        "bytes": len(commands[0]),
        "textMatrices": commands[0].count(b" Tm"),
        "extraction": differences(*pages),
    }
    (HINT / "stable.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)


if __name__ == "__main__":
    main()
