"""Audit the italic prototype and compare its topology to Roman."""

import json
from collections import Counter
from hashlib import sha256
from unicodedata import normalize

import pathops
import uharfbuzz as hb
from build_italic import TARGET
from build_weight import coordinate
from check_text import GRADES, GRID, PAIRS, TEXT, contacts, outlines, shape
from fontTools.ttLib import TTFont
from opsz_sources import ROOT
from space_italic import FINAL


def main(
    target=FINAL / TARGET.name,
    reference=ROOT / "build/bx/text" / "ComputerPostmodern-Test.ttf",
    report_path=FINAL / "audit.json",
    slanted=True,
):
    vf = TTFont(target)
    roman = TTFont(reference)
    assert vf.getBestCmap() == roman.getBestCmap()
    assert (
        vf["head"].macStyle == 2 * slanted
        and bool(vf["OS/2"].fsSelection & 1) == slanted
    )
    assert vf["name"].getDebugName(2) == ("Italic" if slanted else "Regular")
    differences = [
        n
        for n in vf.getGlyphOrder()
        if vf["glyf"][n].numberOfContours != roman["glyf"][n].numberOfContours
    ]
    assert ("g" in differences) == slanted
    font = hb.Font(hb.Face(target.read_bytes()))
    issues = Counter()
    topology = {}
    for s in GRID:
        for w in (400, 475, 550, 625, 700):
            for g in GRADES:
                loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
                font.set_variations(loc)
                paths = outlines(font)
                for gid, p in paths.items():
                    n = font.glyph_to_string(gid)
                    if n not in ("Euro", "sterling", "yen", "cent"):
                        count = len(list(p.contours))
                        if (
                            topology.setdefault(n, count) != count
                            or len(list(pathops.simplify(p).contours)) != count
                        ):
                            issues["outline " + n] += 1
                    if p.bounds[1] < -1100 or p.bounds[3] > 4100:
                        issues["bounds " + n] += 1
                data = []
                for liga in (False, True):
                    for text in TEXT.values():
                        run = shape(font, text, liga)
                        assert all(r[0] for r in run)
                        assert run == shape(font, normalize("NFD", text), liga)
                        data.append(run)
                    for text in ("ff", "fi", "fl", "ffi", "ffl"):
                        assert len(shape(font, text, liga)) == (
                            1 if liga and s > 5 else len(text)
                        )
                for text, liga in PAIRS:
                    data.append(shape(font, text, liga))
                # A common inverse shear preserves intersections and avoids
                # expensive clipping of disjoint slanted sidebearings.
                upright = {
                    gid: p.transform(1, 0, -0.25, 1, 0, 0) for gid, p in paths.items()
                }
                if not slanted:
                    upright = paths
                for run in data:
                    assert not any(row[4] for row in run)
                    for a, b, _ in contacts(upright, run):
                        issues[
                            font.glyph_to_string(a) + " " + font.glyph_to_string(b)
                        ] += 1
                if g == 0:
                    baseline = data
                assert data == baseline, loc
        print(s, issues.most_common(10), flush=True)
    report = {
        "sha256": sha256(target.read_bytes()).hexdigest(),
        "locations": len(GRID) * 5 * len(GRADES),
        "different_contour_counts": differences,
        "issues": dict(issues),
    }
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    if issues:
        raise ValueError(issues)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
