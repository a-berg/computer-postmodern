"""Audit Spanish shaping using both normal cmap and forced mark attachment."""

import json
from io import BytesIO
from unicodedata import normalize

import uharfbuzz as hb
from build_roman import TARGET as ROMAN
from build_spanish import ACCENTED, OUT, ROOT, SYMBOLS, TARGET, coordinate, glyphname
from check_ligatures import shape
from check_roman import GRADES, GRID, SAMPLES
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.varLib import interpolatable
from ufoLib2 import Font

SPEC = json.loads((ROOT / "specimens/spanish.json").read_text())
TEXTS = [ACCENTED, *SPEC["samples"]]


def without_composites():
    vf = TTFont(TARGET)
    for t in vf["cmap"].tables:
        for c in ACCENTED:
            t.cmap.pop(ord(c), None)
    buf = BytesIO()
    vf.save(buf)
    return hb.Font(hb.Face(buf.getvalue()))


def main():
    vf = TTFont(TARGET, checkChecksums=2)
    assert set(vf.getBestCmap()) == set(TTFont(ROMAN).getBestCmap()) | set(
        map(ord, ACCENTED + SYMBOLS + "«»")
    )
    ds = DesignSpaceDocument.fromfile(OUT / "CPM.designspace")
    assert len(ds.sources) == 48
    new = ACCENTED + SYMBOLS + "«»"
    issues = interpolatable.test(
        [Font.open(x.path) for x in ds.sources], glyphs=list(map(glyphname, new))
    )
    if issues:
        raise ValueError(str(issues)[:500])
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    forced = without_composites()
    original = hb.Font(hb.Face(ROMAN.read_bytes()))
    report = {
        "characters": len(vf.getBestCmap()),
        "positions": 0,
        "min_gap": 4000,
        "top": 0,
        "bottom": 0,
        "max_anchor_error": 0,
    }
    for size in GRID:
        for weight in (400, 475, 550, 625, 700):
            for g in GRADES:
                loc = {"opsz": coordinate(size), "wght": weight, "GRAD": g}
                for engine in (font, forced, original):
                    engine.set_variations(loc)
                data = []
                for liga in (True, False):
                    for text in TEXTS:
                        run = shape(font, text, liga)
                        assert all(p[0] for p in run) and run == shape(
                            font, normalize("NFD", text), liga
                        ), (text, loc)
                        data.append(run)
                    for text in SAMPLES:
                        assert [p[1:] for p in shape(font, text, liga)] == [
                            p[1:] for p in shape(original, text, liga)
                        ], (text, loc)
                gs = vf.getGlyphSet(location=loc)

                def bounds(name, gs=gs):
                    pen = BoundsPen(gs)
                    gs[name].draw(pen)
                    return pen.bounds

                for c in ACCENTED:
                    seq = normalize("NFD", c)
                    base = glyphname("ı" if c == "í" else seq[0])
                    mark = glyphname(seq[1])
                    run = shape(forced, seq, True)
                    assert [vf.getGlyphName(r[0]) for r in run] == [base, mark] and run[
                        1
                    ][1] == 0, (c, run)
                    assert run[0][1] == shape(font, c, True)[0][1], (c, loc)
                    data.append(run)
                    x = run[0][1] + run[1][3]
                    y = run[1][4]
                    error = max(
                        abs(x - run[0][1] / 2), abs(y - (1060 if c.isupper() else 0))
                    )
                    report["max_anchor_error"] = max(report["max_anchor_error"], error)
                    gap = bounds(mark)[1] + y - bounds(base)[3]
                    report["min_gap"] = min(report["min_gap"], gap)
                    assert gap > 0, (c, gap, loc)
                for c in new:
                    _, lo, _, hi = bounds(glyphname(c))
                    report["top"] = max(report["top"], hi)
                    report["bottom"] = min(report["bottom"], lo)
                    assert lo >= vf["hhea"].descent and hi <= vf["hhea"].ascent, (
                        c,
                        lo,
                        hi,
                        loc,
                    )
                if g == 0:
                    baseline = data
                assert baseline == data, loc
                report["positions"] += 1
    print(report)
    (OUT / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    assert report["max_anchor_error"] <= 2


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
