"""Complete the italic with CM small capitals and old-style figures."""

from pathlib import Path

import build_caps as caps
import build_figures as figures
import build_italic as italic
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from inventory_cm import ASSIGNMENT, tex_points
from opsz_sources import ROOT

OUT = ROOT / "build/family"
BASE = italic.OUT / "spaced"


def extract(w, s, kind):
    s = max(7, min(12, s))
    mf = (
        italic.driver(s, w)
        .read_text()
        .split("generate textit")[0]
        .replace("THIS IS THE OFFICIAL", "BASED ON THE OFFICIAL")
    )
    if kind is figures:
        return figures.capture(w, s, mf, OUT)
    params = {
        k: {"tex_pt": float(tex_points(v.strip()))}
        for k, v in ASSIGNMENT.findall(mf)
        if k.endswith("#")
    }
    return caps.capture(w, s, caps.custom_driver(s, w, mf, params, OUT), OUT)


def generate():
    for kind in (caps, figures):
        kind.generate(OUT, lambda w, s, kind=kind: extract(w, s, kind))


FAMILY = "Computer Postmodern Test"


def label(font, slanted, bold=False, version="0.400"):
    style = (
        ("Bold Italic" if slanted else "Bold")
        if bold
        else ("Italic" if slanted else "Regular")
    )
    ps = FAMILY.replace(" ", "") + "-" + style.replace(" ", "")
    names = font["name"]
    font["head"].fontRevision = float(version)
    font["head"].macStyle = int(bold) + 2 * int(slanted)
    font["OS/2"].fsSelection = (32 * int(bold) + int(slanted)) or 64
    font["OS/2"].usWeightClass = 700 if bold else 400
    for key, value in {
        1: FAMILY,
        2: style,
        3: version + ";" + ps,
        4: FAMILY + " " + style,
        5: "Version " + version,
        6: ps,
        16: FAMILY,
        17: style,
    }.items():
        names.removeNames(nameID=key)
        names.setName(value, key, 3, 1, 1033)
    if "fvar" in font:
        for i in font["fvar"].instances:
            names.removeNames(nameID=i.subfamilyNameID, platformID=1)
    return ps + ".ttf"


def trim(old):
    # Remove retraced MF hairlines at the two acute corners before grading.
    for name, start, end, direction in (
        ("two.tosf", 38, 58, 1),
        ("seven.tosf", 51, 72, -1),
    ):
        pts = old[name][0].points
        a, b = pts[start], pts[end]
        x = a.x - 0.25 * a.y
        corner = pts[start + 1]
        corner.y = a.y + direction * 35
        corner.x = x + 0.25 * corner.y
        corner.type = "line"
        b.type = "line"
        pts[start + 1 : end] = [corner]


def assemble():
    ds = caps.DesignSpaceDocument.fromfile(BASE / "CPM.designspace")
    for item in ds.sources:
        loc = item.location
        w, g = int(loc["Weight"]), int(loc["Grade"])
        s = min(caps.SIZES, key=lambda a: abs(caps.coordinate(a) - loc["OpticalSize"]))
        m = caps.Font.open(item.path)
        caps.extend(m, s, w, g, OUT, 0.25)
        figures.extend(m, s, w, g, OUT, BASE, trim)
        # Keep the inner curve of the reduced 9 clear of its stem after
        # TrueType rounding at the largest optical size and maximum grade.
        if s > 12 and w == 400 and g == 175:
            for tag in ("subs", "sups"):
                m["nine." + tag][0].points[20].x -= 5
        m.kerning["iacute.sc", "quotesingle"] = 320
        for c in figures.digits:
            for suffix in ("", ".tosf", ".pnum", ".posf"):
                m.kerning[figures.glyphname(c) + suffix, "Euro"] = 440
        item.path = str(OUT / Path(item.path).name)
        m.save(item.path, overwrite=True)
    ds.write(OUT / "CPM.designspace")
    caps.compile_designspace(
        OUT, OUT / italic.TARGET.name, "0.400", finalize=italic.finish
    )
    package()


def package():
    for folder in ("variable", "static"):
        (OUT / folder).mkdir(exist_ok=True)
    for slanted, path in enumerate((figures.TARGET, OUT / italic.TARGET.name)):
        vf = TTFont(path, recalcTimestamp=False)
        vf.save(OUT / "variable" / label(vf, slanted))
        for w in (400, 700):
            static = instantiateVariableFont(
                vf, {"opsz": caps.coordinate(10), "wght": w, "GRAD": 0}
            )
            static.save(OUT / "static" / label(static, slanted, w == 700))


if __name__ == "__main__":
    generate()
    assemble()
