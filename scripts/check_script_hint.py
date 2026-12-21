"""Measure density and accent visibility in the static reader studies."""

import json
from itertools import product
from unicodedata import normalize

import numpy as np
import pilot_cyrillic as cyrillic
import pilot_scripts as greek
from hint_trial import CONFIGS, OUT, Raster, hint
from PIL import Image, ImageDraw

DIR = OUT / "pilots"
CASES = {
    "el": (
        "κόσμος  γλώσσα  στάση  ήλιος  Μαΐου  άυλος",
        "άα ήη ίι όο ύυ ώω ϊι ϋυ ΐϊ ΰϋ",
    ),
    "ru": ("моё  ёлка  край  море  река  текст  дом", "ЁЕ ёе ЙИ йи"),
    "uk": ("Київ  її  місто  мова  дім  ґрати  пʼять  сім’я", "ЇІ їі ҐГ ґг йи"),
}
SIZES = range(7, 41)


def paint(font, text):
    run, raw, img = font.line(text)
    assert run == font.line(normalize("NFD", text))[0]
    return (run, raw), img


def test(script, folder):
    sheet = Image.new("L", (960, 2240), 255)
    draw = ImageDraw.Draw(sheet)
    report = {"lines": 0, "pairs": 0, "weakest": {}, "reversals": []}
    y = 12
    for style, w in product(("Regular", "Italic"), (400, 700)):
        draw.text(
            (15, y),
            f"{script}   /   {style}   /   {w}     ·     13 ppem and 24 ppem",
            fill=0,
        )
        y += 20
        fonts = {}
        for g in (0, 140, 175):
            src = folder / f"{style}-{w}-{g}.ttf"
            dst = DIR / f"{script}-{src.name}"
            hint(src, dst, CONFIGS["natural"])
            ref = DIR / f"ref-{script}-{src.name}"
            hint(src, ref, [*CONFIGS["natural"], "-R", folder / f"{style}-{w}-0.ttf"])
            fonts[g] = {
                "raw": Raster(src, "raw"),
                "natural": Raster(dst, "natural"),
                "shared": Raster(ref, "natural"),
            }
        lang = script
        for size in SIZES:
            sample, pairs = CASES[lang]
            base = None
            for mode in ("raw", "natural", "shared"):
                previous = 0
                for g in (0, 140, 175):
                    font = fonts[g][mode]
                    font.set(10, w, g, size)
                    (run, raw), img = paint(font, sample)
                    if base is None:
                        base = run
                    if g == 0:
                        advance = raw
                    assert base == run and raw == advance
                    report["lines"] += 1
                    ink = int(img.sum())
                    if ink <= previous:
                        report["reversals"].append([style, w, lang, mode, size, g])
                    previous = ink
                    if size not in (7, 9, 11, 13, 16, 24, 40):
                        continue
                    for a, b in pairs.split():
                        left, right = [paint(font, c)[1] for c in (a, b)]
                        width = max(left.shape[1], right.shape[1])

                        def pad(x, width=width):
                            return np.pad(
                                x.astype(int), ((0, 0), (0, width - x.shape[1]))
                            )

                        delta = round(float(abs(pad(left) - pad(right)).sum()) / 255, 3)
                        assert delta > 0, (style, w, g, size, a, b, mode)
                        report["pairs"] += 1
                        key = mode
                        record = [delta, a + b, style, w, g, size]
                        report["weakest"][key] = min(
                            report["weakest"].get(key, record), record
                        )
                    if size in (13, 24):
                        draw.text((15, y), f"{mode}  {g}", fill=50)
                        sheet.paste(Image.fromarray(255 - img[size:]), (110, y))
                        y += int(size * 1.35) + 4
    sheet.crop((0, 0, 950, y + 20)).save(DIR / f"{script}.png")
    return report


if __name__ == "__main__":
    DIR.mkdir(exist_ok=True, parents=True)
    records = {
        lang: test(lang, greek.OUT if lang == "el" else cyrillic.DIR) for lang in CASES
    }
    (DIR / "audit.json").write_text(
        json.dumps(records, indent=2, ensure_ascii=False) + "\n"
    )
    for lang, r in records.items():
        print(lang, r["lines"], r["pairs"], r["reversals"][:4])
        assert all(row[3] == "natural" for row in r["reversals"])
