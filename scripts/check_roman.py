"""Audit Roman coverage, compatible contours, shaping and original CM fidelity."""

import json
from collections import Counter

import pathops
import uharfbuzz as hb
from build_ligatures import TARGET as PREVIOUS
from build_opsz import coordinate
from build_roman import (
    CUSTOM,
    DIRECT,
    EXTRA,
    NAMES,
    OUT,
    TARGET,
    extract,
    glyphname,
    manifest,
)
from check_ligatures import outline, shape
from check_opsz import PPEM, overlay
from check_weight import GRID
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import TTFont
from fontTools.varLib import interpolatable
from opsz_sources import ROOT, SIZES, SPEC, UPM
from ufoLib2 import Font

GRADES = (0, 25, 70, 105, 140, 157.5, 175)
SAMPLES = [
    *"\n".join(SPEC["samples"].values()).splitlines(),
    "offer affine film raffle ff fi fl ffi ffl",
    "“The quick brown fox jumps over the lazy dog.”",
    "€20 – £10 — ¥75 … 50¢ $5",
    "AV To Wa Te Yo FA Ly",
    "".join(sorted(set(DIRECT) | set(CUSTOM))),
]


def fidelity():
    vf = TTFont(TARGET)
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    report = []
    for s, w in [(s, 400) for s in SIZES] + [(10, 700)]:
        frames, widths, kern = extract(s, w, PPEM)
        loc = {"opsz": coordinate(s), "wght": w, "GRAD": 0}
        gs = vf.getGlyphSet(location=loc)
        font.set_variations(loc)
        advances = {c: shape(font, c, False)[0][1] for c in DIRECT}
        errors = [abs(advances[c] - widths[c]) * 1000 / UPM for c in EXTRA]
        kerr = (
            max(
                abs(shape(font, a + b, False)[0][1] - advances[a] - v)
                for (a, b), v in kern.items()
                if v
            )
            * 1000
            / UPM
        )
        scores = {}
        for c in EXTRA:
            p = outline(gs, NAMES[c]).transform(0.25, 0, 0, 0.25, 0, 0)
            metrics, _, _ = overlay(c, frames[c], p)
            scores[c] = round(metrics["iou"], 6)
        report.append(
            {
                "size": s,
                "weight": w,
                "max_advance_error_per_1000": max(errors),
                "max_nonzero_kern_error_per_1000": kerr,
                "iou": scores,
            }
        )
        print(
            s,
            w,
            max(errors),
            kerr,
            min(scores, key=scores.get),
            min(scores.values()),
            flush=True,
        )
    (OUT / "fidelity.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    )
    if any(
        min(r["iou"].values()) < 0.94
        or max(r["max_advance_error_per_1000"], r["max_nonzero_kern_error_per_1000"])
        > 1
        for r in report
    ):
        raise ValueError("Check fidelity.json")


def audit():
    vf = TTFont(TARGET, checkChecksums=2)
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    previous = hb.Font(hb.Face(PREVIOUS.read_bytes()))
    assert manifest() == (ROOT / "specimens/roman.json").read_text()
    expected = set(map(chr, range(32, 127))) | set("‘’“”–—…\u00a0£¥¢€")
    assert set(map(chr, vf.getBestCmap())) == expected
    ds = DesignSpaceDocument.fromfile(OUT / "CPM.designspace")
    masters = [Font.open(item.path) for item in ds.sources]
    assert len(masters) == 48
    errors = interpolatable.test(
        masters, glyphs=[glyphname(c) for c in expected if not c.isspace()]
    )
    if errors:
        print("compatibility", str(errors)[:700], flush=True)
    checks = 0
    issues = []
    for s in GRID:
        for w in (400, 475, 550, 625, 700):
            last = {}
            for g in GRADES:
                loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
                gs = vf.getGlyphSet(location=loc)
                font.set_variations(loc)
                previous.set_variations(loc)
                data = [shape(font, t, l) for l in (False, True) for t in SAMPLES]
                assert all(p[0] for run in data for p in run)
                if not g:
                    baseline = data
                assert baseline == data
                for text in SAMPLES[:-4]:
                    for liga in (True, False):
                        for engine in (font, previous):
                            run = shape(engine, text, liga)
                            if engine is font:
                                current = run
                            else:
                                assert [p[1:] for p in current] == [
                                    p[1:] for p in run
                                ], (loc, text)
                assert gs["space"].width == gs["uni00A0"].width
                for c in EXTRA + "".join(CUSTOM).replace(" ", "").replace("\u00a0", ""):
                    p = outline(gs, glyphname(c))
                    if p.area <= last.get(c, 0):
                        issues.append((s, w, g, c, "area"))
                    last[c] = p.area
                    if c not in "£€¢¥" and len(
                        list(pathops.simplify(p).contours)
                    ) != len(list(p.contours)):
                        issues.append((s, w, g, c, "contours"))
                checks += 1
    print(checks, Counter((x[3], x[4]) for x in issues), issues[:8])
    (OUT / "audit.json").write_text(
        json.dumps(
            {
                "positions": checks,
                "characters": len(expected),
                "incompatible": list(errors),
                "issues": issues,
            },
            indent=2,
        )
        + "\n"
    )
    if issues or errors:
        raise ValueError("See audit.json")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    audit()
    fidelity()
