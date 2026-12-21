"""Compare the text delivered in all formats with the audited Latin designs."""

import json
from io import BytesIO
from itertools import product
from unicodedata import normalize

import uharfbuzz as hb
from check_candidate import BUILD, HINT, ROOT
from check_latin import shape_lang
from fontTools.ttLib import TTFont
from proof_caps import MODES


def load(path):
    f = TTFont(path)
    f.flavor = None
    buf = BytesIO()
    f.save(buf)
    return hb.Font(hb.Face(buf.getvalue())), set(f.getBestCmap())


def main():
    languages = json.loads((ROOT / "docs/data/languages.json").read_text())
    report = {}
    for style in ("Regular", "Italic"):
        reference, cmap = load(BUILD / "latin" / f"ComputerPostmodernTest-{style}.ttf")
        coverage = {}
        corpus = []
        for tag, row in languages.items():
            missing = sorted({int(s.removeprefix("U+"), 16) for s in row["points"].split()} - cmap)
            coverage[tag] = [f"U+{pt:04X}" for pt in missing]
            if row["script"] != "Latn":
                continue
            assert not missing, (tag, missing)
            corpus.append(
                (tag, row["passage"] + " " + row["letters"] + row["letters"].upper())
            )
        assert len(corpus) == 9
        variable = [
            load(HINT / (style + suffix)) for suffix in ("-natural.ttf", ".woff2")
        ]
        checks = 0
        for weight in (400, 700):
            static = (
                style
                if weight == 400
                else ("Bold" if style == "Regular" else "BoldItalic")
            )
            base = {}
            for grade in (0, 140, 175):
                loc = {"GRAD": grade, "wght": weight}
                reference.set_variations(loc)
                variants = variable.copy()
                for font, _ in variants:
                    font.set_variations(loc)
                if grade != 175:
                    variants.append(
                        load(
                            HINT / f"G{grade}" / f"ComputerPostmodernTest-{static}.ttf"
                        )
                    )
                for (lang, text), mode in product(corpus, MODES):
                    golden = shape_lang(reference, text, mode, lang)
                    key = lang, tuple(mode)
                    assert golden == base.setdefault(key, golden)
                    for font, points in variants:
                        assert points == cmap
                        for form in ("NFC", "NFD"):
                            glyphs = shape_lang(font, normalize(form, text), mode, lang)
                            assert all(g[0] for g in glyphs)
                            assert glyphs == golden, (
                                style,
                                weight,
                                grade,
                                lang,
                                mode,
                                form,
                            )
                            checks += 1
        report[style] = {"missing": coverage, "shapingComparisons": checks}
        print(style, checks)
    (BUILD / "delivery.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
