"""Public mixed text/math corpus."""

import json
from itertools import product
from shutil import copyfile
from subprocess import check_output, run
from xml.etree import ElementTree

from build_family import label
from build_latin import OUT as LATIN
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from math_core import DIR, ROOT

OUT = ROOT / "build/mixed"
GRADES = {0: "Static", 140: "Book"}


def prepare(g):
    folder = OUT / f"G{g}"
    folder.mkdir(exist_ok=True, parents=True)
    for face, w in product(("Regular", "Italic"), (400, 700)):
        vf = TTFont(LATIN / f"ComputerPostmodernTest-{face}.ttf", recalcTimestamp=False)
        axes = {a.axisTag: a.defaultValue for a in vf["fvar"].axes}
        axes.update(GRAD=g, wght=w)
        instantiateVariableFont(vf, axes, inplace=True)
        vf.save(folder / label(vf, face == "Italic", w == 700, version="0.490"))
    file = f"CPMMath{GRADES[g]}.ttf"
    copyfile(DIR / file, folder / file)
    return folder


def embedded(pdf):
    return [
        l.split()[0].split("+")[-1]
        for l in check_output(["pdffonts", pdf], text=True).splitlines()[2:]
    ]


def positions(pdf):
    xml = ElementTree.fromstring(check_output(["pdftotext", "-bbox", pdf, "-"]))
    return [
        [
            (w.text, float(w.get("xMin")), float(w.get("yMin")))
            for w in page.findall(".//{*}word")
        ]
        for page in xml.findall(".//{*}page")
    ]


def differences(first, second):
    a, b = positions(first), positions(second)
    assert len(a) == len(b)
    rows = [
        (x, y) for p, q in zip(a, b, strict=True) for x, y in zip(p, q, strict=True)
    ]
    assert all(x[0] == y[0] for x, y in rows)
    return {
        "pages": len(a),
        "words": len(rows),
        "max_dx": round(max(abs(x[1] - y[1]) for x, y in rows), 6),
        "max_dy": round(max(abs(x[2] - y[2]) for x, y in rows), 6),
    }


def verify(pdf, g):
    expected = {
        "ComputerPostmodernTest-" + s
        for s in ("Regular", "Italic", "Bold", "BoldItalic")
    }
    expected.add("CPMMath" + GRADES[g] + "-Regular")
    assert set(embedded(pdf)) == expected, (pdf, embedded(pdf))
    pages = positions(pdf)
    assert len(pages) == 1
    assert all(10 < x < 410 and 10 < y < 590 for page in pages for _, x, y in page)


def metrics(path):
    import re

    log = path.read_text()
    assert "Missing character" not in log and "Overfull" not in log
    rows = {}
    for n, line in re.findall(r"^PROBE (\w+) (.+)$", log, re.MULTILINE):
        rows[n] = [float(x.removesuffix("pt")) for x in line.split(",")]
    assert len(rows) == 7
    rows["axis_rule"] = [
        float(x.removesuffix("pt"))
        for x in re.search(r"^LAYOUT (.+)$", log, re.MULTILINE).group(1).split(",")
    ]
    return rows


def tex(folder, engine, job, src):
    p = run(
        [engine, "-halt-on-error", "-interaction=nonstopmode", "-jobname=" + job, src],
        cwd=folder,
        capture_output=True,
        check=False,
    )
    if p.returncode:
        raise RuntimeError(p.stdout.decode(errors="replace")[-1400:])
    return metrics(folder / (job + ".log"))


def public():
    src = ROOT / "experiments/mixed"
    OUT.mkdir(exist_ok=True, parents=True)
    copyfile(src / "review.tex", OUT / "review.tex")
    report = {"CM": tex(OUT, "pdflatex", "cm", "review.tex")}
    for g, face in GRADES.items():
        folder = prepare(g)
        report[face] = tex(
            folder,
            "lualatex",
            "lua",
            rf"\def\mathfile{{CPMMath{face}}}\input{{../review.tex}}",
        )
        run(
            [
                "typst",
                "compile",
                "--ignore-system-fonts",
                "--font-path",
                folder,
                "--input",
                "math=CPM Math " + face,
                src / "review.typ",
                folder / "review.pdf",
            ],
            check=True,
        )
        for file in ("lua.pdf", "review.pdf"):
            verify(folder / file, g)
    assert report["Static"] == report["Book"]
    assert all(
        abs(a - b) < 0.001
        for a, b in zip(
            report["CM"]["axis_rule"], report["Static"]["axis_rule"], strict=True
        )
    )
    for engine, file in (("lua", "lua.pdf"), ("typst", "review.pdf")):
        d = differences(OUT / "G0" / file, OUT / "G140" / file)
        assert d["max_dx"] < 0.05 and d["max_dy"] < 0.6, d
        if engine == "typst":
            assert d["max_dx"] == d["max_dy"] == 0
        report[engine] = d
    (OUT / "audit.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    public()
