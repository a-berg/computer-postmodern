"""One device pixel per pixel in FreeType grayscale comparisons."""

from pathlib import Path

import reportlab
from hint_trial import OUT, SAMPLE, TAGS, Raster, candidates
from PIL import Image, ImageDraw, ImageFont


def proof(tag, files):
    fonts = {k: Raster(p, k) for k, p in files.items()}
    text = SAMPLE
    img = Image.new("L", (1200, 1200), 255)
    draw = ImageDraw.Draw(img)
    label = ImageFont.truetype(
        str(Path(reportlab.__file__).parent / "fonts/Vera.ttf"), 13
    )
    y = 20
    for s, ppem, w, g in [
        (5, 7, 400, 0),
        (7, 9, 400, 140),
        (10, 13, 400, 0),
        (10, 13, 400, 140),
        (10, 13, 700, 140),
        (10, 27, 400, 140),
        (10, 40, 400, 0),
    ]:
        draw.text(
            (22, y),
            f"{tag.upper()}    /    {s} TeX pt   ·   {ppem} ppem   ·   wght {w}   ·   GRAD {g}",
            font=label,
            fill=40,
        )
        y += 32
        for mode, r in fonts.items():
            r.set(s, w, g, ppem)
            _, _, canvas = r.line(text if ppem < 40 else text[:36])
            bitmap = Image.fromarray(255 - canvas)
            img.paste(bitmap, (135 - ppem, y - ppem))
            y += ppem + 5
            draw.text((22, y - 15), mode, font=label, fill=100)
            y += max(8, ppem // 2)
        y += 10
        draw.line((22, y, 1170, y), fill=220)
        y += 16
    img.crop((0, 0, img.width, y)).save(OUT / (tag + ".png"))


if __name__ == "__main__":
    for t in TAGS:
        proof(t, candidates(t))
