"""Render core Roman specimens from the compiled variable font."""

import string

from build_opsz import coordinate
from build_roman import OUT, TARGET
from PIL import Image, ImageDraw, ImageFont


def main():
    rows = [
        string.ascii_uppercase,
        string.ascii_lowercase,
        "0123456789 " + string.punctuation,
        "‘Single’ “Double” – — …  $99  £10  €75  ¥12  50¢",
        "The quick brown fox jumps over the lazy dog.",
    ]
    page = Image.new("RGB", (1760, 2200), "#fffef9")
    d = ImageDraw.Draw(page)
    for i, (s, w, g) in enumerate(
        [(10, 400, 0), (10, 400, 140), (5, 700, 175), (17.28, 400, 0)]
    ):
        y = 550 * i
        d.text(
            (40, y + 16),
            f"Computer Postmodern  /  Roman    {s:g} TeX pt    wght {w}    GRAD {g}",
            font=ImageFont.load_default(size=25),
            fill="#944223",
        )
        for j, text in enumerate(rows):
            size = 72
            while True:
                f = ImageFont.truetype(str(TARGET), size)
                f.set_variation_by_axes([coordinate(s), w, g])
                if f.getlength(text) < 1670:
                    break
                size -= 2
            d.text((40, y + 65 + 92 * j), text, font=f, fill="#171719")
    page.save(OUT / "roman.png")


if __name__ == "__main__":
    main()
