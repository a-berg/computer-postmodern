"""Experimental CM MATH companion at 10 TeX pt."""

from build_opsz import compile_master
from build_weight import grade
from fontTools.designspaceLib import (
    AxisDescriptor,
    DesignSpaceDocument,
    InstanceDescriptor,
    SourceDescriptor,
)
from fontTools.otlLib.builder import buildMathTable
from fontTools.ttLib import TTFont
from fontTools.varLib import build
from fontTools.varLib.instancer import instantiateVariableFont
from math_sources import OUT, SLOTS, TFM, Font, dimensions
from opsz_sources import ROOT


def metrics(name):
    return TFM(str(OUT / f"study{name}.tfm"))


def constants():
    sy, ex = [dimensions(n, metrics(n)) for n in ("cmsy10", "cmex10")]
    rule = ex["DEFAULTRULETHICKNESS"]
    return {
        "ScriptPercentScaleDown": 70,
        "ScriptScriptPercentScaleDown": 50,
        "DelimitedSubFormulaMinHeight": sy["DELIM1"],
        "DisplayOperatorMinHeight": 5300,
        "MathLeading": 0,
        "AxisHeight": sy["AXISHEIGHT"],
        "AccentBaseHeight": sy["XHEIGHT"],
        "FlattenedAccentBaseHeight": 2700,
        "SubscriptShiftDown": sy["SUB1"],
        "SubscriptTopMax": round(0.8 * sy["XHEIGHT"]),
        "SubscriptBaselineDropMin": sy["SUBDROP"],
        "SuperscriptShiftUp": sy["SUP2"],
        "SuperscriptShiftUpCramped": sy["SUP3"],
        "SuperscriptBottomMin": round(0.25 * sy["XHEIGHT"]),
        "SuperscriptBaselineDropMax": sy["SUPDROP"],
        "SubSuperscriptGapMin": 4 * rule,
        "SuperscriptBottomMaxWithSubscript": round(0.8 * sy["XHEIGHT"]),
        "SpaceAfterScript": 200,
        "UpperLimitGapMin": ex["BIGOPSPACING1"],
        "UpperLimitBaselineRiseMin": ex["BIGOPSPACING3"],
        "LowerLimitGapMin": ex["BIGOPSPACING2"],
        "LowerLimitBaselineDropMin": ex["BIGOPSPACING4"],
        "StackTopShiftUp": sy["NUM3"],
        "StackTopDisplayStyleShiftUp": sy["NUM1"],
        "StackBottomShiftDown": sy["DENOM2"],
        "StackBottomDisplayStyleShiftDown": sy["DENOM1"],
        "StackGapMin": 3 * rule,
        "StackDisplayStyleGapMin": 7 * rule,
        "FractionNumeratorShiftUp": sy["NUM2"],
        "FractionNumeratorDisplayStyleShiftUp": sy["NUM1"],
        "FractionDenominatorShiftDown": sy["DENOM2"],
        "FractionDenominatorDisplayStyleShiftDown": sy["DENOM1"],
        "FractionNumeratorGapMin": rule,
        "FractionNumDisplayStyleGapMin": 3 * rule,
        "FractionRuleThickness": rule,
        "FractionDenominatorGapMin": rule,
        "FractionDenomDisplayStyleGapMin": 3 * rule,
        "OverbarVerticalGap": 3 * rule,
        "OverbarRuleThickness": rule,
        "OverbarExtraAscender": rule,
        "UnderbarVerticalGap": 3 * rule,
        "UnderbarRuleThickness": rule,
        "UnderbarExtraDescender": rule,
        "RadicalVerticalGap": round(1.25 * rule),
        "RadicalDisplayStyleVerticalGap": rule + round(sy["XHEIGHT"] / 4),
        "RadicalRuleThickness": rule,
        "RadicalExtraAscender": rule,
        "RadicalKernBeforeDegree": 1100,
        "RadicalKernAfterDegree": -2200,
        "RadicalDegreeBottomRaisePercent": 60,
    }


def math_table(vf):
    ex = metrics("cmex10")
    mi = metrics("cmmi10")
    italics = {
        f"mi{s}": round(mi.chars[s]["italic"] * 4000)
        for s in SLOTS["cmmi10"]
        if "italic" in mi.chars[s]
    }
    variants = {}
    assemblies = {}

    def height(name):
        g = vf["glyf"][name]
        return g.yMax - g.yMin

    for base, slot in [
        ("parenleft", 0),
        ("parenright", 1),
        ("sy112", 112),
        ("ex80", 80),
    ]:
        row = [] if base == "ex80" else [(base, height(base))]
        while True:
            info = ex.chars[slot]
            if "varchar" in info:
                parts = info["varchar"]
                seq = []
                for role in ("bot", "rep", "top"):
                    name = f"ex{parts[role]}"
                    seq.append(
                        (
                            name,
                            int(role == "rep"),
                            0 if role == "bot" else 140,
                            0 if role == "top" else 140,
                            height(name),
                        )
                    )
                assemblies[base] = (seq, 0)
                break
            name = f"ex{slot}"
            row.append((name, height(name)))
            if "nextlarger" not in info:
                break
            slot = info["nextlarger"]
        variants[base] = row
    buildMathTable(
        vf,
        constants=constants(),
        italicsCorrections=italics,
        extendedShapes=set(variants),
        minConnectorOverlap=80,
        vertGlyphVariants=variants,
        vertGlyphAssembly=assemblies,
    )


def master(g):
    m = Font.open(ROOT / f"build/latin/Regular/Roman-10-400-G{g}.ufo")
    m.features.text = "languagesystem DFLT dflt; languagesystem math dflt; feature dtls { sub i by dotlessi; } dtls;"
    m.kerning.clear()
    for name in SLOTS:
        extra = Font.open(OUT / (name + ".ufo"))
        if g:
            grade(
                extra,
                g,
                glyphs=[
                    n
                    for n in (glyph.name for glyph in extra)
                    if n.startswith("mi") or n in ("ex80", "ex88")
                ],
            )
        for glyph in extra:
            m.addGlyph(glyph)
    m.info.familyName = "CPM Math"
    return compile_master(m)


def save(vf, style, folder=OUT, version="0.590"):
    family = "CPM Math " + style
    ps = family.replace(" ", "") + "-Regular"
    vf.recalcTimestamp = False
    vf["head"].created = vf["head"].modified = 3880137600
    vf["head"].fontRevision = float(version)
    vf["OS/2"].fsType = 0
    for k, v in {
        1: family,
        2: "Regular",
        3: version + ";" + ps,
        4: family + " Regular",
        5: "Version " + version,
        6: ps,
        16: family,
        17: "Regular",
    }.items():
        vf["name"].removeNames(nameID=k)
        vf["name"].setName(v, k, 3, 1, 1033)
    path = folder / (family.replace(" ", "") + ".ttf")
    vf.save(path)
    f = TTFont(path)
    assert f["MATH"].table.MathVariants.VertGlyphCount >= 4
    print(path, len(f.getBestCmap()))


def compile_math(master, math_table, folder=OUT, version="0.590"):
    ds = DesignSpaceDocument()
    ds.addAxis(
        AxisDescriptor(tag="GRAD", name="Grade", minimum=0, default=0, maximum=175)
    )
    for g in (0, 140, 175):
        ds.addSource(
            SourceDescriptor(name=f"G{g}", font=master(g), location={"Grade": g})
        )
    for g, style in ((0, "Regular"), (140, "Book"), (175, "Dense")):
        ds.addInstance(
            InstanceDescriptor(name=style, styleName=style, location={"Grade": g})
        )
    vf, _, _ = build(ds)
    math_table(vf)
    save(vf, "Axis", folder, version)
    for g, name in ((0, "Static"), (140, "Book")):
        save(instantiateVariableFont(vf, {"GRAD": g}), name, folder, version)


if __name__ == "__main__":
    compile_math(master, math_table)
