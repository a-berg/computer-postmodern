"""Measure G140/G0 ink ratios across nine Latin languages and four styles."""

import json
from itertools import product
from statistics import median

from check_latin import LATIN
from hint_trial import CONFIGS, OUT, Raster, hint
from review_mixed import OUT as MIXED


def run(style):
    name = f"ComputerPostmodernTest-{style}.ttf"
    ref = OUT / "G0" / name
    other = OUT / "G140" / name
    independent = OUT / ("independent-" + name)
    hint(MIXED / "G140" / name, independent, CONFIGS["natural"])
    fonts = [Raster(file, "natural") for file in (ref, independent, other)]
    ratios = {"independent": [], "shared": []}
    for size, row in product(range(7, 41), LATIN.values()):
        data = []
        for font in fonts:
            font.set(10, 400, 0, size)
            run, raw, img = font.line(row["passage"])
            data.append((run, raw, float(img.sum())))
        baseline = data[0]
        for mode, (run, advance, ink) in zip(ratios, data[1:], strict=True):
            assert (run, advance) == baseline[:2]
            ratios[mode].append(ink / baseline[2])
    report = {}
    for mode, values in ratios.items():
        report[mode] = [round(f(values), 4) for f in (min, median, max)]
    assert min(ratios["shared"]) > 1 and len(ratios["shared"]) == 306
    assert max(ratios["shared"]) - min(ratios["shared"]) < max(
        ratios["independent"]
    ) - min(ratios["independent"])
    print(style, report, flush=True)
    return report


if __name__ == "__main__":
    data = {style: run(style) for style in ("Regular", "Italic", "Bold", "BoldItalic")}
    (OUT / "static.json").write_text(json.dumps(data, indent=2) + "\n")
