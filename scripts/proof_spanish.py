"""Proof Spanish paragraphs at optical and weight extremes and compare NFC/NFD."""

from io import BytesIO
from itertools import product
from unicodedata import normalize

from build_spanish import ACCENTED, OUT, TARGET, coordinate
from check_spanish import SPEC
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont


def main():
    vf = TTFont(TARGET)
    label = ImageFont.load_default(size=24)
    for grade in (0, 175):
        page = Image.new("RGB", (1760, 2000), "#fffef9")
        draw = ImageDraw.Draw(page)
        for i, (size, weight) in enumerate(product((5, 17.28), (400, 700))):
            loc = {"opsz": coordinate(size), "wght": weight, "GRAD": grade}
            buf = BytesIO()
            instantiateVariableFont(vf, loc).save(buf)
            font = ImageFont.truetype(BytesIO(buf.getvalue()), 45)
            large = ImageFont.truetype(BytesIO(buf.getvalue()), 76)
            y = 500 * i
            draw.text(
                (40, y + 14),
                f"Roman 0.140   /   {size:g} TeX pt   /   wght {weight}   /   GRAD {grade}",
                font=label,
                fill="#944223",
            )
            lines = [("¡¿« " + ACCENTED + " »?!", large)]
            for text in (SPEC["samples"][2], SPEC["samples"][3]):
                line = ""
                for word in text.split():
                    candidate = (line + " " + word).strip()
                    if font.getlength(candidate) > 1660:
                        lines.append((line, font))
                        candidate = word
                    line = candidate
                lines.append((line, font))
            top = y + 55
            for text, f in lines:
                a = f.getmask(text)
                b = f.getmask(normalize("NFD", text))
                assert a.size == b.size and bytes(a) == bytes(b), text
                bbox = draw.textbbox((40, top), text, font=f)
                assert (
                    bbox[0] > 0
                    and bbox[2] < 1760
                    and bbox[1] >= top
                    and bbox[3] < y + 500
                ), bbox
                draw.text((40, top), text, font=f, fill="#201f1d")
                top += 110 if f is large else 66
        page.save(OUT / f"spanish-{grade}.png")


if __name__ == "__main__":
    main()
