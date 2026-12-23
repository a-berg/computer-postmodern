"""Audit the mapped CM math repertoire and engine output."""

import json
from hashlib import sha256
from io import BytesIO
from itertools import pairwise
from string import digits
from subprocess import run

import pathops
import uharfbuzz as hb
from check_text import contacts, outlines
from fontTools.ttLib import TTFont
from math_alphabets import BF, DS, FR
from math_core import DIR, FENCES, LARGE, LATIN, RULES
from math_repertoire import LOWER, SCRIPT, UPPER
from PIL import Image, ImageOps
from proof_caps import shape


def command(*args):
    p = run(args, cwd=DIR, capture_output=True, check=False)
    if p.returncode:
        raise RuntimeError((p.stdout + p.stderr).decode(errors="replace")[-1400:])
    return p.stdout


def proof(engine, style):
    stem = f"{engine}-{style}"
    family = "CPM Math " + style
    name = family.replace(" ", "")
    pdf = stem + ".pdf"
    if engine == "lua":
        command(
            "lualatex",
            "-halt-on-error",
            "-interaction=nonstopmode",
            "-jobname=" + stem,
            rf"\def\mathfile{{{name}}}\input{{../../../experiments/math-core/core.tex}}",
        )
        log = (DIR / (stem + ".log")).read_text()
        assert "Missing character" not in log and "Overfull" not in log
    else:
        command(
            "typst",
            "compile",
            "--ignore-system-fonts",
            "--font-path",
            ".",
            "--input",
            "family=" + family,
            "../../../experiments/math-core/core.typ",
            pdf,
        )
    fonts = command("pdffonts", pdf).decode().splitlines()[2:]
    assert len(fonts) == 1 and name + "-Regular" in fonts[0], fonts
    assert "Pages:           1" in command("pdfinfo", pdf).decode()
    text = command("pdftotext", "-raw", pdf, "-").decode()
    for c in "𝑎𝑏𝑥𝑦ΓΩ≤≥":
        assert c in text, (c, text[:120])
    assert all(c in text for c in "ℕℤℚℝℂ𝟙𝕩𝕪𝔤ℜℑ𝕬𝖟")
    if engine == "typst":
        assert all(c in text for c in "⟹↦⃗̄̇")
    raster = command("pdftoppm", "-scale-to", "1600", "-singlefile", "-gray", pdf)
    im = ImageOps.invert(Image.open(BytesIO(raster)))
    l, t, r, b = im.getbbox()
    assert min(l, t, im.width - r, im.height - b) > 20
    return {
        "raster": sha256(raster).hexdigest(),
        "bounds": [l, t, r, b],
        "ink": sum(i * v for i, v in enumerate(im.histogram())),
    }


def audit():
    path = DIR / "CPMMathAxis.ttf"
    vf = TTFont(path)
    cmap = vf.getBestCmap()
    required = set(
        map(
            ord,
            LATIN
            + digits
            + SCRIPT
            + UPPER
            + LOWER
            + "".join(FENCES)
            + "".join(LARGE.values())
            + "∂∇∈∉≠∀∃∅∞≤≥⋅×÷⇐⇒↔↦⟹⃗̂̃̇̈̄̆̀́̌",
        )
    )
    for start, length in [
        (0x1D400, 52),
        (0x1D434, 52),
        (0x1D468, 52),
        (0x1D4D0, 26),
        (0x1D7CE, 10),
    ]:
        required.update(range(start, start + length))
    required.remove(0x1D455)
    required.add(0x210E)
    required.update(map(ord, DS + FR + BF))
    assert len(set(DS + FR + BF)) == 166
    assert "American Mathematical Society" in vf["name"].getDebugName(0)
    assert required <= set(cmap), sorted(required - set(cmap))
    f = hb.Font(hb.Face(path.read_bytes()))
    for i in [1, 2]:
        buf = hb.Buffer()
        buf.add_str("𝑥7")
        buf.guess_segment_properties()
        hb.shape(f, buf, {"ssty": i})
        assert [f.glyph_to_string(a.codepoint) for a in buf.glyph_infos] == [
            "mi120.s" + str(9 - 2 * i),
            "seven.s" + str(9 - 2 * i),
        ]
    info = vf["MATH"].table.MathGlyphInfo
    variants = vf["MATH"].table.MathVariants
    assemblies = 0
    for axis in ("Vert", "Horiz"):
        for row in getattr(variants, axis + "GlyphConstruction"):
            sizes = [v.AdvanceMeasurement for v in row.MathGlyphVariantRecord]
            assert sizes == sorted(set(sizes)), sizes
            if row.GlyphAssembly:
                assemblies += 1
                parts = row.GlyphAssembly.PartRecords
                assert any(p.PartFlags == 1 for p in parts)
                assert any(p.PartFlags == 0 for p in parts)
                for a, b in pairwise(parts):
                    assert (
                        min(a.EndConnectorLength, b.StartConnectorLength)
                        >= variants.MinConnectorOverlap
                    )
    assert assemblies == 19
    previous = {}
    for g in range(176):
        f.set_variations({"GRAD": g})
        widths = [f.get_glyph_h_advance(i) for i in range(f.face.glyph_count)]
        vertical = [
            (box.y_bearing, box.height)
            for i in range(f.face.glyph_count)
            if f.glyph_to_string(i) not in RULES and (box := f.get_glyph_extents(i))
        ]
        if g == 0:
            control = vertical
            base = widths
        assert vertical == control, g
        assert widths == base
        if g not in (0, 25, 70, 100, 140, 160, 175):
            continue
        paths = outlines(f)
        areas = {gid: abs(p.area) for gid, p in paths.items() if p.area and gid}
        assert {
            f.glyph_to_string(i) for i in range(f.face.glyph_count) if i not in areas
        } == {".notdef", "space", "uni00A0", "uni202F"}
        if g:
            assert areas.keys() == previous.keys()
            failed = [f.glyph_to_string(i) for i in areas if areas[i] <= previous[i]]
            assert not failed, (g, failed)
        previous = areas
        chars = DS + FR + BF
        run = shape(f, " ".join(a + b for a in chars for b in chars), {})
        assert not list(contacts(paths, run)), g
        for gid, p in paths.items():
            name = f.glyph_to_string(gid)
            if name in (
                "Euro",
                "yen",
                "sterling",
                "cent",
                "ccedilla",
                "Ccedilla",
                "ccedilla.sc",
                "neg8713",
                "neg8800",
                "mapsto",
            ):
                continue
            assert len(list(p.contours)) == len(list(pathops.simplify(p).contours)), (
                g,
                name,
            )
    report = {
        "graded_outlines": len(areas),
        "codepoints": len(cmap),
        "glyphs": len(vf.getGlyphOrder()),
        "vertical": variants.VertGlyphCount,
        "horizontal": variants.HorizGlyphCount,
        "assemblies": assemblies,
        "kerns": info.MathKernInfo.MathKernCount,
        "accents": info.MathTopAccentAttachment.TopAccentAttachmentCount,
        "italic_corrections": info.MathItalicsCorrectionInfo.ItalicsCorrectionCount,
    }
    for engine in ("lua", "typst"):
        result = {s: proof(engine, s) for s in ("Static", "Axis", "Book")}
        assert result["Book"]["ink"] > result["Static"]["ink"]
        report[engine] = result
    (DIR / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    (DIR / "coverage.json").write_text(
        json.dumps({f"U+{c:04X}": n for c, n in sorted(cmap.items())}, indent=2) + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    audit()
