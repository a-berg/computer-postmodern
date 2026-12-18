"""Build and check the bilingual Typst comparison for Roman 0.2.1."""

import json
from pathlib import Path
from subprocess import check_output, run
from xml.etree import ElementTree

from fontTools.agl import toUnicode
from fontTools.ttLib import TTFont
from ufoLib2 import Font
from build_spanish import ACCENTED, glyphname
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/review"
FONTS = OUT / "fonts"
GRADES = (0, 140, 175)


def freeze(path, family, grade, weight):
    font = TTFont(path)
    axes = {a.axisTag: a.defaultValue for a in font["fvar"].axes}
    axes.update(wght=weight, GRAD=grade)
    instantiateVariableFont(font, axes, inplace=True)
    bold = weight == 700
    style = "Bold" if bold else "Regular"
    ps = family.replace(" ", "") + "-" + style
    names = {1: family, 2: style, 3: ps, 4: family + " " + style,
             6: ps, 16: family, 17: style}
    for key, value in names.items():
        font["name"].removeNames(nameID=key)
        font["name"].setName(value, key, 3, 1, 1033)
    font["head"].macStyle = 1 if bold else 0
    font["OS/2"].fsSelection = 32 if bold else 64
    font.save(FONTS / (ps + ".ttf"))


def check(pdf):
    xml = check_output(["pdftotext", "-bbox", str(pdf), "-"])
    pages = ElementTree.fromstring(xml).findall(".//{*}page")
    if len(pages) != len(GRADES):
        raise ValueError("Expected one page per grade")
    reference = None
    for page in pages:
        words = [(w.text, w.get("xMin"), w.get("xMax"), w.get("yMin"), w.get("yMax"))
                 for w in page.findall(".//{*}word") if float(w.get("yMin")) > 80]
        if not words or (reference is not None and words != reference):
            raise ValueError("Grade changed word positions or text")
        reference = words
    embedded = check_output(["pdffonts", str(pdf)], text=True)
    for version in ("020", "021"):
        for grade in GRADES:
            for style in ("Regular", "Bold"):
                if f"CPM{version}G{grade}-{style}" not in embedded:
                    raise ValueError("Missing embedded review font")


def accent_proof():
    # Include pairs active at any anchor, even when zero at the displayed size.
    names = set(map(glyphname, ACCENTED))
    pairs = set()
    for path in (ROOT / "build/bx/text").glob("Roman-*-G0.ufo"):
        for key, value in Font.open(path).kerning.items():
            if value and names.intersection(key):
                pairs.add("".join("ff" if n == "ff" else toUnicode(n) for n in key))
    if not pairs or "fí" in pairs:
        raise ValueError("Check the corrected Spanish masters")
    (OUT / "pairs.json").write_text(json.dumps(sorted(pairs), ensure_ascii=False))
    source = OUT / "accents.typ"
    source.write_text((ROOT / "specimens/accents.typ").read_text())
    run(["typst", "compile", "--font-path", FONTS, source], check=True)


def main():
    FONTS.mkdir(exist_ok=True, parents=True)
    for version, folder in (("020", "build/text"), ("021", "build/bx/text")):
        for grade in GRADES:
            for weight in (400, 700):
                freeze(ROOT / folder / "ComputerPostmodern-Test.ttf",
                       f"CPM {version} G{grade}", grade, weight)
    samples = json.loads((ROOT / "specimens/text.json").read_text())
    (OUT / "text.json").write_text(json.dumps(samples, ensure_ascii=False))
    source = OUT / "review.typ"
    source.write_text((ROOT / "specimens/review.typ").read_text())
    pdf = OUT / "review.pdf"
    run(["typst", "compile", "--font-path", FONTS, source, pdf], check=True)
    check(pdf)
    accent_proof()
    run(["pdftoppm", "-f", "2", "-singlefile", "-scale-to", "1350", "-png",
         pdf, OUT / "screen"], check=True)


if __name__ == "__main__":
    main()
