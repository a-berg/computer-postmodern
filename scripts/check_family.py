"""Run the same design-space audits against both packaged fonts."""

from concurrent.futures import ProcessPoolExecutor

import check_caps
import check_figures
import check_italic
import uharfbuzz as hb
from build_family import FAMILY, OUT
from build_weight import coordinate
from fontTools.ttLib import TTFont
from proof_caps import shape


def links():
    for style in ("Regular", "Italic", "Bold", "Bold Italic"):
        name = "ComputerPostmodernTest-" + style.replace(" ", "")
        bold = "Bold" in style
        slanted = "Italic" in style
        for folder in ("static",) if bold else ("static", "variable"):
            vf = TTFont(OUT / folder / (name + ".ttf"))
            names = vf["name"]
            assert names.getDebugName(1) == names.getDebugName(16) == FAMILY
            assert names.getDebugName(2) == names.getDebugName(17) == style
            assert names.getDebugName(6) == name
            assert vf["head"].macStyle == int(bold) + 2 * int(slanted)
            assert vf["OS/2"].fsSelection == ((32 * bold + slanted) or 64)
            assert vf["OS/2"].usWeightClass == (700 if bold else 400)
            assert len(vf.getBestCmap()) == 130 and len(vf.getGlyphOrder()) == 260
            assert ("fvar" in vf) == (folder == "variable")
            if "fvar" in vf:
                assert {a.axisTag for a in vf["fvar"].axes} == {"opsz", "GRAD", "wght"}
                assert {
                    names.getDebugName(i.subfamilyNameID)
                    for i in vf["fvar"].instances
                    if i.coordinates["GRAD"] == 0
                } == {style, "Bold Italic" if slanted else "Bold"}


def compare_instances():
    for face in ("Regular", "Italic"):
        vf = hb.Font(
            hb.Face(
                (OUT / "variable" / f"ComputerPostmodernTest-{face}.ttf").read_bytes()
            )
        )
        for w in (400, 700):
            style = (
                face if w == 400 else ("Bold" if face == "Regular" else "BoldItalic")
            )
            instance = hb.Font(
                hb.Face(
                    (
                        OUT / "static" / f"ComputerPostmodernTest-{style}.ttf"
                    ).read_bytes()
                )
            )
            vf.set_variations({"opsz": coordinate(10), "wght": w, "GRAD": 0})
            for text, features in (
                ("El equilibrio y la bibliografía", {}),
                ("Oficina e índice", {"smcp": True}),
                ("2026", {"onum": True}),
            ):
                static = shape(instance, text, features)
                variable = shape(vf, text, features)
                assert [g[0] for g in static] == [g[0] for g in variable]
                assert all(
                    abs(a[1] - b[1]) <= 1 for a, b in zip(static, variable, strict=True)
                ), style


def audit(job):
    style, kind = job
    slanted = style == "Italic"
    regular = OUT / "variable/ComputerPostmodernTest-Regular.ttf"
    target = OUT / "variable" / f"ComputerPostmodernTest-{style}.ttf"
    report = OUT / f"{style}-{kind}.json"
    assert set(TTFont(target).getGlyphOrder()) == set(TTFont(regular).getGlyphOrder())
    if kind == "caps":
        check_caps.main(target, report, 0.25 if slanted else 0)
    elif kind == "figures":
        check_figures.main(target, report)
    else:
        check_italic.main(target, regular, report, slanted)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    links()
    compare_instances()
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(
            pool.map(
                audit,
                [
                    (s, k)
                    for k in ("caps", "text", "figures")
                    for s in ("Regular", "Italic")
                ],
            )
        )
