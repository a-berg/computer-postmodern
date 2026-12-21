"""Validate the development binaries independently of their source masters."""

import json
import sys
from hashlib import sha256
from importlib.metadata import version
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
HINT = BUILD / "hint"
MATH = BUILD / "math/core"


def sources():
    if not __debug__:
        raise RuntimeError("Run checks without Python optimization")

    def pins(path):
        for line in path.read_text().splitlines():
            if line.startswith("-r "):
                pins(path.parent / line[3:])
            elif line and not line.startswith("#"):
                name, want = line.split("==")
                assert version(name) == want, (name, version(name), want)

    pins(ROOT / "requirements-validation.txt")
    for p in (ROOT / "OFL.txt", ROOT / "sources/upstream/amsfonts/OFL.txt"):
        assert "SIL Open Font License, Version 1.1" in p.read_text(), p
    for kind in ("amsfonts", "computer-modern", "metapost"):
        assert (ROOT / "sources/upstream" / kind / "PROVENANCE.md").stat().st_size > 100


def artifacts():
    for style in ("Regular", "Italic"):
        yield HINT / (style + "-natural.ttf"), style, True
        yield HINT / (style + ".woff2"), style, True
    for grade, style in product(
        ("G0", "G140"), ("Regular", "Italic", "Bold", "BoldItalic")
    ):
        yield HINT / grade / f"ComputerPostmodernTest-{style}.ttf", style, False
    for face in ("Static", "Book", "Axis"):
        yield MATH / f"CPMMath{face}.ttf", face, face == "Axis"


def audit(path, style, variable):
    from fontTools.ttLib import TTFont

    font = TTFont(path, checkChecksums=2)
    math = path.parent == MATH
    name = font["name"].getDebugName
    ps = f"CPMMath{style}-Regular" if math else f"ComputerPostmodernTest-{style}"
    assert name(6) == ps and name(1).replace(" ", "") == ps.split("-")[0], path
    assert "Knuth" in name(0) and "Berges" in name(0)
    assert "SIL Open Font License 1.1" in name(13) and "Computer Postmodern" in name(13)
    assert name(14) == "https://openfontlicense.org/" and font["OS/2"].fsType == 0
    assert {
        "head",
        "hhea",
        "maxp",
        "hmtx",
        "cmap",
        "loca",
        "glyf",
        "post",
        "GSUB",
    } <= set(font.keys())
    assert len(font.getBestCmap()) == (939 if math else 182)

    def features(tag):
        return {r.FeatureTag for r in font[tag].table.FeatureList.FeatureRecord}

    if math:
        assert "American Mathematical Society" in name(0)
        assert "MATH" in font and {"dtls", "ssty"} <= features("GSUB")
        assert "fpgm" not in font
    else:
        bold = "Bold" in style
        italic = "Italic" in style
        assert name(2).replace(" ", "") == style
        assert font["head"].macStyle == bold + 2 * italic
        assert font["OS/2"].usWeightClass == (700 if bold else 400)
        assert font["OS/2"].fsSelection == ((32 * bold + italic) or 64)
        assert {"prep", "fpgm", "cvt ", "GDEF"} <= set(font.keys())
        assert {"kern", "mark"} <= features("GPOS")
        assert {
            "c2sc",
            "case",
            "ccmp",
            "dnom",
            "frac",
            "liga",
            "lnum",
            "numr",
            "onum",
            "pnum",
            "smcp",
            "subs",
            "sups",
            "tnum",
        } <= features("GSUB")
    if variable:
        assert {"gvar", "HVAR", "STAT"} <= set(font.keys())
        axes = {
            a.axisTag: (a.minValue, a.defaultValue, a.maxValue)
            for a in font["fvar"].axes
        }
        assert axes.pop("GRAD") == (0, 0, 175)
        if not math:
            assert axes.pop("wght") == (400, 400, 700)
            assert all(
                abs(n - t * 72 / 72.27) < 0.00002
                for n, t in zip(axes.pop("opsz"), (5, 10, 17.28), strict=True)
            )
        assert not axes
    else:
        assert not {"fvar", "gvar", "HVAR"} & set(font.keys())
    return {
        "postscript": ps,
        "sha256": sha256(path.read_bytes()).hexdigest(),
        "characters": len(font.getBestCmap()),
    }


if __name__ == "__main__":
    sources()
    if sys.argv[1:] != ["--sources"]:
        report = {str(p.relative_to(BUILD)): audit(p, s, v) for p, s, v in artifacts()}
        (BUILD / "candidate.json").write_text(json.dumps(report, indent=2) + "\n")
        print("Validated", len(report), "development artifacts")
