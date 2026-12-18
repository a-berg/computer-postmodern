"""Extend the Roman sources with CM ligatures from TeX slots 11–15."""

from build_weight import OUT as BASE_DIR
from build_weight import BUILD, EXTENDED, WEIGHTS, compile_designspace, coordinate, driver, grade
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.transformPen import TransformPen
from opsz_fit import compatible
from opsz_sources import SIZES, source, trace
from ufoLib2 import Font
from weight_fit import landmarks

OUT = BUILD / "ligatures"
LIGS = ("ff", "fi", "fl", "ffi", "ffl")
SLOTS = "".join(map(chr, range(11, 16)))


def references(size, w):
    mf = driver(size, w)
    if size == 5:
        text = (
            mf.read_text()
            .replace("ligs:=1;", "ligs:=2;")
            .replace("THIS IS THE OFFICIAL", "BASED ON THE OFFICIAL")
        )
        mf = OUT / f"cpmligfive{w}.mf"
        mf.write_text(text)
    frames, widths, _ = source(size, 2048, mf, SLOTS)
    return {
        name: (trace(frames[c], 2048, OUT, f"{size}-{w}-{name}"), widths[c])
        for name, c in zip(LIGS, SLOTS)
    }


TARGET = OUT / "ComputerPostmodern-Test.ttf"
# Extra clearance in thousandths of an em at the optical anchors, measured
# against maximum grade. Keep the same array across all grade masters.
CLEARANCE = {
    400: (
        (0, 0, 0, 0, 0, 0, 0, 0),
        (0, 0, 0, 0, 0, 0, 0, 0),
        (0, 0, 16, 36, 42, 42, 34, 28),
    ),
    700: (
        (0, 0, 8, 18, 22, 24, 16, 14),
        (0, 26, 44, 64, 68, 70, 60, 56),
        (24, 52, 66, 86, 92, 92, 86, 78),
    ),
}


def compensate_rounding(master, location):
    # The 6 pt support accumulates +0.53 units from rounded optical deltas.
    # Compensate in memory at both weights and all grades. Keep UFOs at TFM.
    if abs(location["OpticalSize"] - coordinate(6)) < 1e-5:
        for name in ("fi", "fl"):
            master[name].width -= 1


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    keys = [(s, w) for w in WEIGHTS for s in SIZES]
    refs = [references(s, w) for s, w in keys]
    drawings = {
        name: compatible([r[name][0] for r in refs], name, align=landmarks)
        for name in LIGS
    }
    ds = DesignSpaceDocument.fromfile(BASE_DIR / "CPM.designspace")
    for item in ds.sources:
        loc = item.location
        w = loc["Weight"]
        s = min(SIZES, key=lambda x: abs(coordinate(x) - loc["OpticalSize"]))
        i = keys.index((s, w))
        master = Font.open(item.path)
        for name in LIGS:
            glyph = master.newGlyph(name)
            glyph.width = round(refs[i][name][1])
            drawings[name][i].replay(TransformPen(glyph.getPen(), (4, 0, 0, 4, 0, 0)))
        if loc["Grade"]:
            grade(master, loc["Grade"], glyphs=LIGS)
        spacing_size = min(s, 12) if EXTENDED and w == 700 else s
        for c, values in zip("fil", CLEARANCE[w]):
            master.kerning["f", c] = values[SIZES.index(spacing_size)] * 4
        for (left, right), value in list(master.kerning.items()):
            if left == "f" and right in ("exclam", "question", "parenright"):
                master.kerning["ff", right] = value
        rules = [
            f"sub {' '.join(n)} by {n};" for n in sorted(LIGS, key=len, reverse=True)
        ]
        master.features.text = "feature liga { " + " ".join(rules) + " } liga;"
        item.path = str(OUT / (item.name.replace(" ", "-") + ".ufo"))
        master.save(item.path, overwrite=True)
    ds.write(OUT / "CPM.designspace")
    compile_designspace(OUT, TARGET, "0.120", compensate_rounding)


if __name__ == "__main__":
    main()
