"""Measure two math engines and reject silent font substitution."""

import json
from hashlib import sha256
from io import BytesIO
from itertools import pairwise
from subprocess import run

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from math_sources import OUT, ROOT
from PIL import Image, ImageChops, ImageOps

SPEC = ROOT / "experiments/math"


def command(*args):
    p = run(args, cwd=OUT, capture_output=True, check=False)
    if p.returncode:
        raise RuntimeError((p.stdout + p.stderr).decode(errors="replace")[-1400:])
    return p.stdout


def render(engine, face, case, option=""):
    stem = f"{engine}-{case}"
    family = "CPM Math " + face
    file = family.replace(" ", "")
    pdf = stem + ".pdf"
    if engine == "lua":
        src = rf"\def\mathfile{{{file}}}\def\mathoption{{{option}}}\input{{../../experiments/math/pilot.tex}}"
        command(
            "lualatex",
            "-halt-on-error",
            "-interaction=nonstopmode",
            "-jobname=" + stem,
            src,
        )
        assert "Missing character" not in (OUT / (stem + ".log")).read_text()
    else:
        command(
            "typst",
            "compile",
            "--ignore-system-fonts",
            "--font-path",
            ".",
            "--input",
            "family=" + family,
            str(SPEC / "pilot.typ"),
            pdf,
        )
    fonts = command("pdffonts", pdf).decode().splitlines()[2:]
    assert len(fonts) == 1 and file + "-Regular" in fonts[0], fonts
    text = command("pdftotext", "-raw", pdf, "-").decode()
    assert all(c in text for c in "𝑥𝑖𝑦𝑛𝑎𝑏𝑐𝑑") and "𝑋" not in text
    assert "Pages:           1" in command("pdfinfo", pdf).decode()
    raw = command("pdftoppm", "-singlefile", "-scale-to", "1600", "-gray", pdf)
    img = Image.open(BytesIO(raw))
    ink = sum((255 - n) * count for n, count in enumerate(img.histogram()))
    (OUT / (stem + ".pgm")).write_bytes(raw)
    return {
        "bounds": list(ImageOps.invert(img).getbbox()),
        "sha256": sha256(raw).hexdigest(),
        "ink": ink,
    }


def audit():
    path = OUT / "CPMMathAxis.ttf"
    vf = TTFont(path)
    assert vf.getBestCmap()[0x1D465] == "mi120"
    assert vf.getBestCmap()[0x1D44E] == "mi97"
    assert vf.getBestCmap()[0x210E] == "mi104"
    math = vf["MATH"].table
    assert math.MathConstants.AxisHeight.Value == 1000
    assert math.MathConstants.FractionRuleThickness.Value == 160
    assemblies = []
    for base, row in zip(
        math.MathVariants.VertGlyphCoverage.glyphs,
        math.MathVariants.VertGlyphConstruction,
        strict=True,
    ):
        sizes = [v.AdvanceMeasurement for v in row.MathGlyphVariantRecord]
        assert sizes == sorted(set(sizes))
        if row.GlyphAssembly:
            assemblies.append(base)
            parts = row.GlyphAssembly.PartRecords
            assert [p.PartFlags for p in parts] == [0, 1, 0]
            assert all(p.FullAdvance > 0 for p in parts)
            assert all(
                min(a.EndConnectorLength, b.StartConnectorLength)
                >= math.MathVariants.MinConnectorOverlap
                for a, b in pairwise(parts)
            )
    assert set(assemblies) == {"parenleft", "parenright", "sy112"}
    f = hb.Font(hb.Face(path.read_bytes()))
    for grade in (0, 25, 70, 100, 140, 160, 175):
        f.set_variations({"GRAD": grade})
        widths = [f.get_glyph_h_advance(i) for i in range(f.face.glyph_count)]
        if grade == 0:
            base = widths
        assert widths == base
    report = {}
    for engine in ("lua", "typst"):
        results = report[engine] = {}
        for face, case in (
            ("Static", "regular"),
            ("Book", "book"),
            ("Axis", "default"),
        ):
            results[case] = render(engine, face, case)
        with (
            Image.open(OUT / f"{engine}-regular.pgm") as a,
            Image.open(OUT / f"{engine}-default.pgm") as b,
        ):
            diff = ImageChops.difference(a, b)
            change = (
                sum(i * v for i, v in enumerate(diff.histogram()))
                / results["regular"]["ink"]
            )
            assert (
                change < 0.02
                and results["regular"]["bounds"] == results["default"]["bounds"]
            ), (engine, change)
            results["default_delta"] = change
        assert results["book"]["ink"] > results["regular"]["ink"]
    named = render("lua", "Axis", "named", "instance=Book")
    numeric = render("lua", "Axis", "numeric", "axis={GRAD=140}")
    assert named["bounds"] == report["lua"]["book"]["bounds"]
    assert abs(named["ink"] / report["lua"]["book"]["ink"] - 1) < 0.01
    report["lua"].update(named=named, numeric=numeric)
    report["tools"] = [
        command(*args).decode().splitlines()[0]
        for args in (("lualatex", "--version"), ("typst", "--version"))
    ]
    (OUT / "audit.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    audit()
