"""Visual proofs and direct MF/TFM comparisons for the weight experiment."""

import json

import numpy as np
import uharfbuzz as hb
from build_opsz import coordinate
from build_weight import OUT, TARGET, WEIGHTS, driver
from check_opsz import line, overlay, panel
from check_weight import WORD, draw, shape
from cm_contours import render
from fontTools.ttLib import TTFont
from opsz_sources import CHARS, INK, ROOT, SIZES, SOURCE, UPM, source
from PIL import Image, ImageDraw, ImageFont

PROOF = OUT / "proofs"
LABEL = ImageFont.load_default(size=20)


def specimen(paths, font, text):
    images = {}
    for c in set(text) - {" "}:
        frame = {"xmin": -80, "ymax": 410, "image": np.zeros((560, 880), np.uint8)}
        images[c] = dict(frame, image=render(paths[c], frame, 500))
    return line(text, images, [p[1] for p in shape(font, text)], 500)


def main():
    PROOF.mkdir(exist_ok=True)
    vf = TTFont(TARGET)
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    report = []
    for s in SIZES:
        for w in WEIGHTS:
            loc = {"opsz": coordinate(s), "wght": w, "GRAD": 0}
            font.set_variations(loc)
            paths = draw(vf.getGlyphSet(location=loc))
            ref = driver(s, w)
            frames, widths, kern = source(s, 1536, ref)
            adv = {c: shape(font, c)[0][1] for c in CHARS}
            error = max(abs(adv[c] - widths[c]) for c in CHARS)
            kerr = max(
                abs(shape(font, a + b)[0][1] - adv[a] - v) for (a, b), v in kern.items()
            )
            sheet = Image.new("RGB", (1800, 1270), "white")
            d = ImageDraw.Draw(sheet)
            d.text(
                (10, 5),
                f"{ref.stem} / wght {w}     MF only in red, prototype only in blue",
                font=LABEL,
                fill="black",
            )
            ious = {}
            for j, c in enumerate(INK):
                metric, img, frame = overlay(c, frames[c], paths[c])
                ious[c] = round(metric["iou"], 6)
                x, y = j % 9 * 200, j // 9 * 245 + 35
                panel(
                    sheet,
                    img,
                    x + round((200 - img.width * 0.119) / 2),
                    y + 170 - round(frame["ymax"] * 0.119),
                    round(img.width * 0.119),
                    round(img.height * 0.119),
                )
                d.text(
                    (x + 44, y + 214), f"{c}  {ious[c]:.2%}", font=LABEL, fill="#445566"
                )
            if s == 10:
                sheet.save(PROOF / f"{ref.stem}.png")
            report.append(
                {
                    "reference": ref.name,
                    "advance_error": error,
                    "kern_error": kerr,
                    "iou": ious,
                }
            )
            print(ref.stem, error, kerr, min(ious.values()))
            if error > UPM / 1000 or kerr > UPM / 1000 or min(ious.values()) < 0.95:
                raise ValueError(ref)
    (PROOF / "references.json").write_text(json.dumps(report, indent=2) + "\n")
    for s in (5, 10, 17.28):
        sheet = Image.new("L", (1700, 1790), 255)
        d = ImageDraw.Draw(sheet)
        d.text(
            (24, 16),
            f"Computer Postmodern     /     {s} pt TeX     /     wght 400-700     /     GRAD 0-175",
            font=LABEL,
            fill=0,
        )
        for i, w in enumerate((400, 475, 550, 625, 700)):
            for j, g in enumerate((0, 140, 175)):
                loc = {"opsz": coordinate(s), "wght": w, "GRAD": g}
                font.set_variations(loc)
                paths = draw(vf.getGlyphSet(location=loc))
                y = 70 + i * 345 + j * 104
                d.text((24, y + 31), f"{w}   /   +{g:g}", font=LABEL, fill=0)
                for x, text, scale in [
                    (178, WORD, 0.155),
                    (1080, "AV To Yo 0689", 0.112),
                ]:
                    im = specimen(paths, font, text)
                    panel(
                        sheet,
                        im,
                        x,
                        y,
                        round(im.width * scale),
                        round(im.height * scale),
                    )
        sheet.save(PROOF / f"weight-grade-{s}.png")
    # BX is a separate, extended reference with its own spacing.
    sheet = Image.new("L", (1750, 550), 255)
    for j, name in enumerate(("cmr10", "cmb10", "cmbx10")):
        frames, widths, kern = source(10, 1536, ROOT / SOURCE / (name + ".mf"))
        text = WORD + " AVA To"
        im = line(
            text,
            frames,
            [widths[c] + kern.get(text[i : i + 2], 0) for i, c in enumerate(text)],
        )
        ImageDraw.Draw(sheet).text((20, 60 + 175 * j), name, font=LABEL, fill=0)
        panel(
            sheet,
            im,
            155,
            15 + 175 * j,
            round(im.width * 0.068),
            round(im.height * 0.068),
        )
    sheet.save(PROOF / "originals.png")


if __name__ == "__main__":
    main()
