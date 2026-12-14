"""Audit the compiled font and draw proofs against a second MF resolution."""

import itertools
import json

import numpy as np
import pathops
import uharfbuzz as hb
from build_opsz import TARGET, coordinate
from cm_contours import comparison, render
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont
from fontTools.varLib import interpolatable
from fontTools.varLib.instancer import instantiateVariableFont
from opsz_fit import norm, samples, unit
from opsz_sources import CHARS, INK, NAMES, OUT, SIZES, SPEC, UPM, source
from PIL import Image, ImageDraw, ImageFont
from ufoLib2 import Font

PPEM = 1536
PROOF = OUT / "proofs"
LABEL = ImageFont.load_default(size=18)


def shape(font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": False, "clig": False})
    if len(buf.glyph_infos) != len(text) or any(
        not g.codepoint for g in buf.glyph_infos
    ):
        raise ValueError(f"Unexpected substitution in {text}")
    return [p.x_advance for p in buf.glyph_positions]


def area(r):
    pen = AreaPen(None)
    r.draw(pen)
    return pen.value


def outlines(font):
    gs = font.getGlyphSet()
    paths = {}
    for c in INK:
        p = pathops.Path()
        gs[NAMES[c]].draw(p.getPen())
        paths[c] = p.transform(1000 / UPM, 0, 0, 1000 / UPM, 0, 0)
    return paths


def panel(sheet, image, x, y, width, height):
    sheet.paste(image.resize((width, height), Image.Resampling.LANCZOS), (x, y))


def overlay(c, frame, path):
    frame = dict(
        frame,
        image=np.pad(frame["image"], 32),
        xmin=frame["xmin"] - 32,
        ymax=frame["ymax"] + 32,
    )
    vec = render(path, frame, PPEM)
    if vec[[0, -1], :].any() or vec[:, [0, -1]].any():
        raise ValueError("clipped " + c)
    ref = frame["image"]
    a, b = vec > 127, ref > 127
    rgb = np.full((*a.shape, 3), 255, np.uint8)
    rgb[a & b], rgb[a & ~b], rgb[b & ~a] = (32, 32, 32), (25, 90, 225), (220, 40, 40)
    return comparison(vec, ref), Image.fromarray(rgb), frame


def line(text, images, adv, ppem=PPEM):
    canvas = Image.new(
        "L", (round(sum(adv) * ppem / UPM) + 200, round(ppem * 1.1)), 255
    )
    origin = 100.0
    for c, step in zip(text, adv):
        if c != " ":
            frame = images[c]
            mask = Image.fromarray(frame["image"])
            canvas.paste(
                0,
                (round(origin) + frame["xmin"], round(0.82 * ppem) - frame["ymax"] - 1),
                mask,
            )
        origin += step * ppem / UPM
    return canvas


def proof(size, paths, font):
    refs, widths, kern = source(size, PPEM)
    advances = {c: shape(font, c)[0] for c in CHARS}
    err = max(abs(advances[c] - widths[c]) for c in CHARS)
    pairerr = max(
        abs(shape(font, a + b)[0] - advances[a] - v) for (a, b), v in kern.items()
    )
    print(size, "advance/kern errors", err, pairerr)
    results = {}
    vectors = {}
    sheet = Image.new("RGB", (1800, 1270), "white")
    d = ImageDraw.Draw(sheet)
    d.text(
        (15, 5),
        f"CM {size} pt   /   red: MF only    blue: CPM only    black: both",
        font=LABEL,
        fill="black",
    )
    for j, c in enumerate(INK):
        metric, img, frame = overlay(c, refs[c], paths[c])
        results[c] = {k: round(v, 6) for k, v in metric.items()}
        results[c]["advance_delta"] = round(advances[c] - widths[c], 5)
        vectors[c] = dict(frame, image=render(paths[c], frame, PPEM))
        x, y = j % 9 * 200, j // 9 * 245 + 35
        scale = 0.12
        panel(
            sheet,
            img,
            x + round((200 - refs[c]["image"].shape[1] * scale) / 2) - 4,
            y + 170 - round(frame["ymax"] * scale),
            round(img.width * scale),
            round(img.height * scale),
        )
        d.text(
            (x + 45, y + 214), f"{c}    {metric['iou']:.2%}", font=LABEL, fill="#445566"
        )
    sheet.save(PROOF / f"compare-{size}.png")
    print("lowest", sorted((r["iou"], c) for c, r in results.items())[:3])
    dpi = 300
    sheet = Image.new("L", (2480, 3508), 255)
    d = ImageDraw.Draw(sheet)
    d.text(
        (160, 120),
        f"Computer Modern / Computer Postmodern     {size} pt TeX     opsz {coordinate(size)}",
        font=ImageFont.load_default(size=48),
        fill=0,
    )
    d.text(
        (160, 210),
        "First line: MF     Second line: optical prototype     300 dpi     kern on     ligatures off",
        font=ImageFont.load_default(size=32),
        fill=0,
    )
    y = 360
    for text in "\n".join(SPEC["samples"].values()).splitlines():
        refadv = [widths[c] + kern.get(text[i : i + 2], 0) for i, c in enumerate(text)]
        for imgs, adv in ((refs, refadv), (vectors, shape(font, text))):
            img = line(text, imgs, adv)
            scale = size * dpi / 72.27 / PPEM
            w, h = round(img.width * scale), round(img.height * scale)
            if w > 2220 or y + h > 3420:
                raise ValueError((text, w, y + h))
            panel(sheet, img, 150, y, w, h)
            y += h + 12
        y += 84
    sheet.save(PROOF / f"reading-{size}.png", dpi=(dpi, dpi))
    return {"max_advance_error": err, "max_kern_error": pairerr, "glyphs": results}


def serif_check(path, c):
    # A pointed serif loses two near-right-angle turns at its end.
    p = samples(next(path.contours))
    incoming = unit(p - np.roll(p, 5, axis=0))
    turn = norm(incoming - np.roll(incoming, -5, axis=0))
    peaks = (turn > 0.9) & (turn >= np.roll(turn, 1)) & (turn > np.roll(turn, -1))
    return peaks.sum() == {"H": 20, "n": 12}[c]


def main():
    PROOF.mkdir(exist_ok=True)
    masters = [Font.open(OUT / f"CPM-{s}.ufo") for s in SIZES]
    problems = interpolatable.test(masters, names=list(map(str, SIZES)))
    if problems:
        raise ValueError(problems)
    vf = TTFont(TARGET, checkChecksums=2)
    font = hb.Font(hb.Face(TARGET.read_bytes()))
    assert set(vf.getBestCmap()) == set(map(ord, CHARS))
    grid = sorted(
        set(SIZES)
        | {
            a + (b - a) * t / 8
            for a, b in itertools.pairwise(SIZES)
            for t in range(1, 8)
        }
        | {7.5, 13.64}
    )
    audit = {"sizes": grid, "anchors": {}, "harfbuzz": hb.version_string()}
    signatures = {}
    issues = []
    strips = [Image.new("L", (1500, 15 * 125), 255) for _ in range(3)]
    visual = sorted(set(SIZES) | {(a + b) / 2 for a, b in itertools.pairwise(SIZES)})
    words = Image.new("L", (1400, 1050), 255)
    for s in grid:
        coord = {"opsz": coordinate(s)}
        font.set_variations(coord)
        instance = instantiateVariableFont(vf, coord)
        paths = outlines(instance)
        for c, p in paths.items():
            if c in "Hn" and not serif_check(p, c):
                issues.append((s, c, "serif"))
            signed = [area(r) for r in p.contours]
            signs = list(np.sign(signed))
            if (
                signs != signatures.setdefault(c, signs)
                or min(map(abs, signed)) < 2
                or len(list(pathops.simplify(p).contours)) != len(signs)
            ):
                issues.append((s, c, "topology"))
            for r in p.contours:
                ops = list(r.segments)
                if ops[-1][0] != "closePath":
                    issues.append((s, c, "open"))
                for (_, a), (op, b) in itertools.pairwise(ops):
                    if b and a[-1] == b[-1]:
                        issues.append((s, c, "degenerate"))
            if s in visual:
                j = INK.index(c)
                row = visual.index(s)
                sheet = strips[j // 15]
                x, y = 100 + j % 15 * 93, row * 125
                if j % 15 == 0:
                    ImageDraw.Draw(sheet).text(
                        (5, y + 50), f"{s:g}", font=LABEL, fill=0
                    )
                frame = {
                    "image": np.zeros((440, 620), dtype=np.uint8),
                    "xmin": -14,
                    "ymax": 330,
                }
                im = Image.fromarray(255 - render(p, frame, 400))
                box = im.point(lambda v: 255 - v).getbbox()
                panel(
                    sheet,
                    im.crop((box[0], 0, box[2], 440)),
                    x,
                    y,
                    round((box[2] - box[0]) * 0.16),
                    70,
                )
        if s in SIZES:
            y = SIZES.index(s) * 130
            text = SPEC["samples"]["optical_word"]
            imgs = {
                c: {
                    "image": np.zeros((1100, 1500), dtype=np.uint8),
                    "xmin": -80,
                    "ymax": 800,
                }
                for c in set(text)
            }
            for c, frame in imgs.items():
                frame["image"] = render(paths[c], frame, 1000)
            ImageDraw.Draw(words).text((24, y + 52), f"{s:g} pt", font=LABEL, fill=0)
            word = line(text, imgs, shape(font, text), 1000)
            panel(words, word, 135, y + 6, round(word.width * 0.105), 116)
            audit["anchors"][s] = proof(s, paths, font)
    words.save(PROOF / "optical-word.png")
    for i, strip in enumerate(strips):
        strip.save(PROOF / f"transition-{i}.png")
    (PROOF / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(len(issues), issues[:20])
    if issues or any(
        max(r["max_advance_error"], r["max_kern_error"]) > UPM / 1000
        for r in audit["anchors"].values()
    ):
        raise ValueError("Optical checks failed")


if __name__ == "__main__":
    main()
