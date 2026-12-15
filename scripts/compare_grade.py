"""Measure optical grade at fixed layout. MLModern is read only from a local zip."""

import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pathops
import uharfbuzz as hb
from build_weight import TARGET, coordinate
from check_weight import WORD, draw, shape
from fontTools.ttLib import TTFont
from grade_trial import MAXIMUM, OUT
from grade_trial import TARGET as TRIAL
from opsz_sources import SIZES, SPEC, source
from PIL import Image, ImageDraw
from proof_weight import LABEL, line, specimen

TEXT = WORD + " " + " ".join(SPEC["samples"]["texture"].splitlines())
DETAIL = "minimum non roman. HIO AVA To. aereos, gramos, mayor, menor: 0123456789."


def main():
    archive = Path.home() / "Downloads/mlmodern.zip"
    report = {
        "sha256": sha256(archive.read_bytes()).hexdigest(),
        "text": TEXT,
        "sizes": {},
    }
    base = TTFont(TARGET)
    trial = TTFont(TRIAL)
    layout = hb.Font(hb.Face(TARGET.read_bytes()))
    with ZipFile(archive) as z:
        for size in SIZES:
            ml = TTFont(
                BytesIO(z.read(f"mlmodern/otf/mlmroman{int(size)}-regular.otf"))
            )
            gs = ml.getGlyphSet()
            assert ml["head"].unitsPerEm == 1000
            mlpaths = {}
            for c in set(TEXT + DETAIL) - {" "}:
                p = pathops.Path()
                gs[ml.getBestCmap()[ord(c)]].draw(p.getPen())
                mlpaths[c] = p
            layout.set_variations({"opsz": coordinate(size)})

            def paths(font, g, size=size):
                return draw(
                    font.getGlyphSet(location={"opsz": coordinate(size), "GRAD": g})
                )

            frames, _, _ = source(size, 500)
            rows = {
                "CM": None,
                "CPM 0": paths(base, 0),
                "CPM +25": paths(base, 25),
                f"Prueba +{MAXIMUM}": paths(trial, MAXIMUM),
                "MLModern": mlpaths,
            }
            sheet = Image.new("RGB", (1370, 735), "white")
            d = ImageDraw.Draw(sheet)
            d.text(
                (24, 16),
                f"Roman   /   {size:g} pt TeX     |     wght 400     /     64 px + 24 px",
                font=LABEL,
                fill="#884324",
            )
            ink = {}
            for j, (label, contours) in enumerate(rows.items()):
                y = 60 + 134 * j
                d.text((20, y + 28), label, font=LABEL, fill="#395263")
                ink[label] = sum(
                    (
                        contours[c].area
                        if contours
                        else frames[c]["image"].sum() * 4 / 255
                    )
                    for c in TEXT
                    if c != " "
                )
                for text, scale, top in [(WORD, 64, y), (DETAIL, 24, y + 80)]:
                    im = (
                        specimen(contours, layout, text)
                        if contours
                        else line(
                            text, frames, [p[1] for p in shape(layout, text)], 500
                        )
                    )
                    assert im.width * scale / 500 < 1200
                    sheet.paste(
                        im.resize(
                            (
                                round(im.width * scale / 500),
                                round(im.height * scale / 500),
                            ),
                            Image.Resampling.LANCZOS,
                        ),
                        (165, top),
                    )
            sheet.save(OUT / f"grade-{size:g}.png")
            report["sizes"][size] = {
                k: round(float(v / ink["CPM 0"]), 5) for k, v in ink.items()
            }
            print(size, report["sizes"][size])
    (OUT / "comparison.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
