"""Measure actual FreeType rasterization of variable CPM text."""

import json
import os
from importlib.resources import files as package_files
from itertools import product
from subprocess import run

import freetype as ft
import numpy as np
import uharfbuzz as hb
from build_latin import OUT as LATIN
from build_latin import ROOT, TAGS, coordinate
from fontTools.ttLib import TTFont
from proof_caps import shape

OUT = ROOT / "build/hint"
TOOL = package_files("ttfautohint") / "ttfautohint"
SAMPLE = "Hamburgefontsiv  fío  Íñigo  für  Noël  0123"
CONFIGS = {
    "raw": None,
    "default": [],
    "natural": ["-a", "nnn", "-x", "0", "-G", "36", "-r", "36"],
}
SIZES = [
    (5, 7),
    (6, 8),
    (7, 9),
    (8, 11),
    (9, 12),
    (10, 13),
    (10, 16),
    (12, 16),
    (17.28, 23),
    (10, 27),
    (10, 40),
    (10, 83),
]


def hint(src, path, options):
    # ttfautohint expects Unix seconds, whereas head uses the 1904 epoch.
    with TTFont(src, recalcTimestamp=False) as font:
        timestamp = font["head"].modified - 2082844800
    run(
        [TOOL, *options, src, path],
        check=True,
        env=dict(os.environ, SOURCE_DATE_EPOCH=str(timestamp)),
    )


def candidates(tag):
    OUT.mkdir(exist_ok=True, parents=True)
    src = LATIN / f"ComputerPostmodernTest-{tag}.ttf"
    ref = TTFont(src)
    files = {}
    for mode, options in CONFIGS.items():
        path = src
        if options is not None:
            path = OUT / f"{tag}-{mode}.ttf"
            hint(src, path, options)
            test = TTFont(path)
            assert test.getGlyphOrder() == ref.getGlyphOrder()
            assert test.getBestCmap() == ref.getBestCmap()
            for table in ("gvar", "HVAR", "MVAR", "GSUB", "GPOS", "fvar"):
                assert ref.getTableData(table) == test.getTableData(table), table
            assert "prep" in test and "fpgm" in test
        files[mode] = path
    return files


class Raster:
    def __init__(self, path, mode):
        self.ft = ft.Face(str(path))
        self.hb = hb.Font(hb.Face(path.read_bytes()))
        self.axes = (
            [a.tag for a in self.ft.get_variation_info().axes]
            if self.ft.has_multiple_masters
            else []
        )
        self.flags = ft.FT_LOAD_RENDER | ft.FT_LOAD_NO_AUTOHINT
        if mode == "raw":
            self.flags |= ft.FT_LOAD_NO_HINTING

    def set(self, s, w, g, ppem):
        loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
        self.hb.set_variations(loc)
        if self.axes:
            self.ft.set_var_design_coords([loc[t] for t in self.axes])
        self.ft.set_pixel_sizes(0, ppem)
        self.ppem = ppem

    def glyph(self, gid):
        self.ft.load_glyph(gid, self.flags)
        slot = self.ft.glyph
        bm = slot.bitmap
        bitmap = np.asarray(bm.buffer, dtype=np.uint8).reshape((bm.rows, bm.pitch))[
            :, : bm.width
        ]
        return slot.bitmap_left, slot.bitmap_top, bitmap, slot.advance.x

    def line(self, text=SAMPLE):
        run = shape(self.hb, text, {})
        scale = self.ppem / 4000
        canvas = np.zeros(
            (self.ppem * 3, round(sum(r[1] for r in run) * scale) + 2 * self.ppem),
            dtype=np.uint8,
        )
        x = 0
        raw = 0
        for gid, advance, _, dx, dy in run:
            assert gid
            l, t, pixels, a = self.glyph(gid)
            raw += a
            x0 = round((x + dx) * scale) + l + self.ppem
            y0 = self.ppem * 2 - t - round(dy * scale)
            dst = canvas[y0 : y0 + pixels.shape[0], x0 : x0 + pixels.shape[1]]
            np.maximum(dst, pixels, out=dst)
            x += advance
        return run, raw, canvas


def measure(tag, paths):
    rasters = {mode: Raster(p, mode) for mode, p in paths.items()}
    rows = []
    for (s, ppem), w in product(SIZES, (400, 550, 700)):
        base = None
        for g in (0, 70, 140, 175):
            for mode, raster in rasters.items():
                raster.set(s, w, g, ppem)
                run, raw, canvas = raster.line()
                if base is None:
                    base = run
                assert run == base, (tag, mode, s, w, g)
                rows.append(
                    {
                        "style": tag,
                        "mode": mode,
                        "opsz": s,
                        "weight": w,
                        "grade": g,
                        "ppem": ppem,
                        "ink": round(float(canvas.sum()) / 255, 2),
                        "rawAdvance": raw,
                    }
                )
    return rows


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    data = []
    for tag in TAGS:
        files = candidates(tag)
        data += measure(tag, files)
    (OUT / "rows.json").write_text(json.dumps(data))
