"""Check the natural policy on variable web fonts and static print instances."""

import json
from itertools import pairwise, product
from shutil import copyfile
from subprocess import run

import review_mixed as mixed
from fontTools.ttLib import TTFont
from hint_trial import CONFIGS, OUT, ROOT, TAGS, Raster, candidates, hint, measure
from PIL import Image, ImageChops


def screen(tag):
    files = candidates(tag)
    data = measure(tag, files)
    groups = {}
    for row in data:
        key = (row["mode"], row["opsz"], row["ppem"], row["weight"])
        groups.setdefault(key, []).append(row)
    for k, rows in groups.items():
        assert all(a["ink"] < b["ink"] for a, b in pairwise(rows)), k
        assert len({r["rawAdvance"] for r in rows}) == 1, k
    web = OUT / (tag + ".woff2")
    vf = TTFont(files["natural"], recalcTimestamp=False)
    vf.flavor = "woff2"
    vf.save(web)
    decoded = OUT / (tag + "-decoded.ttf")
    vf = TTFont(web, recalcTimestamp=False)
    vf.flavor = None
    vf.save(decoded)
    assert measure(tag, {"natural": decoded}) == [
        r for r in data if r["mode"] == "natural"
    ]
    raster = Raster(decoded, "natural")
    ids = {
        vf.getGlyphID(name)
        for name in vf.getBestCmap().values()
        if vf["glyf"][name].numberOfContours
    }
    for s, w, g in product((5, 10, 17.28), (400, 550, 700), (0, 140, 175)):
        raster.set(s, w, g, round(4 * s / 3))
        for gid in ids:
            assert raster.glyph(gid)[2].any(), (tag, s, w, g, gid)
    return {
        "lines": len(data),
        "visibleGlyphChecks": len(ids) * 27,
        "inkAt13ppem": {
            mode: [r["ink"] for r in groups[mode, 10, 13, 400]] for mode in CONFIGS
        },
    }


def print_test(g, face):
    src = mixed.OUT / f"G{g}"
    dest = OUT / f"G{g}"
    dest.mkdir(exist_ok=True)
    for p in src.glob("ComputerPostmodernTest-*.ttf"):
        hint(p, dest / p.name, [*CONFIGS["natural"], "-R", mixed.OUT / "G0" / p.name])
    math = f"CPMMath{face}.ttf"
    copyfile(src / math, dest / math)
    pdf = dest / "review.pdf"
    run(
        [
            "typst",
            "compile",
            "--ignore-system-fonts",
            "--font-path",
            dest,
            "--input",
            "math=CPM Math " + face,
            ROOT / "experiments/mixed/review.typ",
            pdf,
        ],
        check=True,
    )
    mixed.verify(pdf, g)
    before = src / "review.pdf"
    delta = mixed.differences(before, pdf)
    assert delta["max_dx"] == delta["max_dy"] == 0
    pages = []
    for i, p in enumerate((before, pdf)):
        png = dest / f"print{i}.png"
        run(
            [
                "gs",
                "-q",
                "-dSAFER",
                "-dBATCH",
                "-dNOPAUSE",
                "-sDEVICE=pnggray",
                "-r600",
                "-dTextAlphaBits=4",
                "-sOutputFile=" + str(png),
                p,
            ],
            check=True,
        )
        pages.append(Image.open(png))
    diff = ImageChops.difference(*pages)
    delta["changedPixels"] = sum(diff.histogram()[1:])
    assert delta["changedPixels"] < pages[0].width * pages[0].height * 0.0001
    return delta


if __name__ == "__main__":
    report = {tag: screen(tag) for tag in TAGS}
    report["print"] = {g: print_test(g, f) for g, f in mixed.GRADES.items()}
    print(report)
    (OUT / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
