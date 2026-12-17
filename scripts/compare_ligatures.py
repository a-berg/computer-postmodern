"""Compare shaped 0.120 ligatures against independent original CM rasters."""

import json

import uharfbuzz as hb
from build_ligatures import LIGS, OUT, SLOTS, TARGET
from build_opsz import coordinate
from check_ligatures import outline, shape
from check_opsz import PPEM, overlay
from fontTools.ttLib import TTFont
from opsz_sources import ROOT, SIZES, SOURCE, UPM, source
from PIL import Image, ImageDraw, ImageFont


def main():
    vf = TTFont(TARGET)
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    designs = [(s, 400, f"cmr{int(s)}") for s in SIZES if s != 5] + [(10, 700, "cmb10")]
    sheet = Image.new("RGB", (1510, 90 + len(designs) * 218), "white")
    pen = ImageDraw.Draw(sheet)
    label = ImageFont.load_default(size=22)
    pen.text(
        (20, 12),
        f"CM only in red    /    CPM only in blue    /    shared ink in black    /    GRAD 0    /    {PPEM} ppem",
        font=label,
        fill="#283444",
    )
    rows = []
    for i, (size, weight, driver) in enumerate(designs):
        frames, widths, _ = source(size, PPEM, ROOT / SOURCE / (driver + ".mf"), SLOTS)
        loc = {"opsz": coordinate(size), "wght": weight, "GRAD": 0}
        font.set_variations(loc)
        gs = vf.getGlyphSet(location=loc)
        y = 90 + i * 218
        pen.text((16, y + 70), driver, font=label, fill="#283444")
        for j, (text, c) in enumerate(zip(LIGS, SLOTS, strict=True)):
            x = 145 + j * 270
            if i == 0:
                pen.text((x + 90, 54), text, font=label, fill="#283444")
            run = shape(font, text, True)
            if len(run) != 1 or vf.getGlyphName(run[0][0]) != text:
                raise ValueError((driver, text, run))
            advance = run[0][1]
            p = outline(gs, text).transform(1000 / UPM, 0, 0, 1000 / UPM, 0, 0)
            metrics, img, frame = overlay(text, frames[c], p)
            rows.append(
                dict(
                    driver=driver,
                    ligature=text,
                    tfm=widths[c],
                    advance=advance,
                    **metrics,
                )
            )
            scale = 210 / PPEM
            sheet.paste(
                img.resize(
                    (round(img.width * scale), round(img.height * scale)),
                    Image.Resampling.LANCZOS,
                ),
                (
                    x
                    + round(120 + (frame["xmin"] - widths[c] * PPEM / UPM / 2) * scale),
                    y + 157 - round(frame["ymax"] * scale),
                ),
            )
            pen.text(
                (x + 75, y + 170), f"{metrics['iou']:.2%}", font=label, fill="#344955"
            )
    sheet.save(OUT / "cm-overlay.png")
    (OUT / "cm-audit.json").write_text(json.dumps(rows, indent=2) + "\n")
    print(
        min(rows, key=lambda r: r["iou"]),
        max(r["iou"] for r in rows),
        sum(r["advance"] == round(r["tfm"]) for r in rows),
        max(abs(r["advance"] - r["tfm"]) for r in rows),
    )
    for row in rows:
        if row["advance"] != round(row["tfm"]) or row["iou"] < 0.975:
            raise ValueError(row)


if __name__ == "__main__":
    main()
