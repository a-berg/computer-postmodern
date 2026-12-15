"""Audit variable spacing, grade invariance and optical/weight interactions."""

import itertools
import json

import numpy as np
import pathops
import uharfbuzz as hb
from build_opsz import coordinate
from build_weight import OUT, TARGET
from check_opsz import area
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import TTFont
from fontTools.varLib import interpolatable
from opsz_fit import norm, samples, unit
from opsz_sources import CHARS, INK, NAMES, SIZES, SPEC, UPM
from ufoLib2 import Font

PROOF = OUT / "proofs"
WORD = SPEC["samples"]["optical_word"]
TEXT = " ".join(SPEC["samples"]["texture"].splitlines()) + " " + WORD + " AVA To Yo"
GRID = sorted(
    set(SIZES) | {(a + b) / 2 for a, b in itertools.pairwise(SIZES)} | {13.64}
)


def shape(font, text):
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, {"kern": True, "clig": False, "liga": False})
    if len(b.glyph_infos) != len(text) or any(not g.codepoint for g in b.glyph_infos):
        raise ValueError(text)
    return [
        (g.codepoint, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
        for g, p in zip(b.glyph_infos, b.glyph_positions)
    ]


def wrap(font, width):
    result = []
    current = ""
    for word in (TEXT + " " + TEXT).split():
        candidate = (current + " " + word).strip()
        if sum(p[1] for p in shape(font, candidate)) > width:
            result.append(current)
            current = word
        else:
            current = candidate
    return result + [current]


def measure(font):
    advances = [shape(font, c)[0][1] for c in CHARS]
    runs = [
        shape(font, t)
        for t in (WORD, TEXT, *"\n".join(SPEC["samples"].values()).splitlines())
    ]
    pairs = shape(font, " ".join(a + b for a in INK for b in INK))
    return advances, runs, [wrap(font, UPM * w) for w in (12, 24, 36)], pairs


def draw(gs):
    out = {}
    for c in INK:
        p = pathops.Path()
        gs[NAMES[c]].draw(p.getPen())
        out[c] = p.transform(1000 / UPM, 0, 0, 1000 / UPM, 0, 0)
    return out


def serif_check(path, c):
    p = samples(next(path.contours))
    incoming = unit(p - np.roll(p, 5, axis=0))
    turn = norm(incoming - np.roll(incoming, -5, axis=0))
    peaks = (turn > 0.9) & (turn >= np.roll(turn, 1)) & (turn > np.roll(turn, -1))
    # The shorter bold brackets add eight sharp turns in H and four in n.
    return 20 <= peaks.sum() <= 28 if c == "H" else 12 <= peaks.sum() <= 16


def main(grades=(0, 25, 70, 105, 140, 157.5, 175), directory=OUT, target=TARGET):
    proof = directory / "proofs"
    proof.mkdir(exist_ok=True)
    vf = TTFont(target)
    font = hb.Font(hb.Face(target.read_bytes()))
    idx = [a.axisTag for a in vf["fvar"].axes].index("GRAD")
    for table in ("HVAR", "GDEF"):
        if any(
            r.VarRegionAxis[idx].PeakCoord
            for r in vf[table].table.VarStore.VarRegionList.Region
        ):
            raise ValueError("Grade-dependent metrics " + table)
    for variations in vf["gvar"].variations.values():
        for variation in variations:
            if "GRAD" in variation.axes and any(
                x not in (None, (0, 0)) for x in variation.coordinates[-4:-2]
            ):
                raise ValueError("Grade changes phantom points")
    masters = [
        s.path
        for s in DesignSpaceDocument.fromfile(directory / "CPM.designspace").sources
    ]
    if len(masters) != 48 or interpolatable.test(
        [Font.open(m) for m in masters], names=list(map(str, masters))
    ):
        raise ValueError("Incompatible masters")
    problems = []
    signatures = {}
    report = []
    for s in GRID:
        previous = {}
        for w in (400, 475, 550, 625, 700):
            last = None
            for g in grades:
                loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
                font.set_variations(loc)
                data = measure(font)
                if g == 0:
                    baseline = data
                if data != baseline:
                    raise ValueError(("spacing", loc))
                paths = draw(vf.getGlyphSet(location=loc))
                for c, p in paths.items():
                    sig = [np.sign(area(r)) for r in p.contours]
                    if sig != signatures.setdefault(c, sig) or len(
                        list(pathops.simplify(p).contours)
                    ) != len(sig):
                        problems.append((s, w, g, c, "topology"))
                    if c in "Hn" and not serif_check(p, c):
                        problems.append((s, w, g, c, "serif"))
                ink = np.array([p.area for p in paths.values()])
                if last is not None and not np.all(ink > last):
                    problems.append((s, w, g, "density"))
                if g in previous and ink.sum() <= previous[g]:
                    raise ValueError("Weight failed to increase ink")
                previous[g] = ink.sum()
                last = ink
                report.append(
                    {
                        "size": s,
                        "weight": w,
                        "grade": g,
                        "word_advance": sum(p[1] for p in data[1][0]),
                        "ink": round(float(ink.sum()), 2),
                        "lines": list(map(len, data[2])),
                    }
                )
    print(len(problems), problems[:12])
    (directory / "issues.json").write_text(json.dumps(problems))
    (proof / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    if problems:
        raise ValueError("Review issues.json")


if __name__ == "__main__":
    main()
