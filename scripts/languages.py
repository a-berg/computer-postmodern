"""Generate review manifests for the author-approved 1.0 language targets."""

import json
from pathlib import Path
from string import ascii_lowercase, digits
from unicodedata import combining, normalize

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/data/languages.json"
COMMON = " " + digits + ".,:;!?-‐–—…()[]/’‘“”«»\u00a0"
CASES = {
    "en": (
        "English",
        "",
        "",
        "The first office opened in May. ‘Is it efficient?’",
        "Check ff, fi, fl, ffi and ffl with ligatures enabled and disabled.",
    ),
    "es": (
        "Spanish",
        "áéíóúüñ",
        "¡¿",
        "¿Qué leyó Íñigo? ¡Una guía de lingüística y una bibliografía!",
        "Review fí spacing and inverted punctuation at both heights.",
    ),
    "gl": (
        "Galician",
        "áéíóúüñ",
        "¡¿",
        "Na Coruña, a avoa leu unha páxina sobre a lingua e a súa historia.",
        "Review contractions, ñ, acute vowels and diaeresis in lingüística.",
    ),
    "ca": (
        "Catalan",
        "àçèéíïòóúü",
        "·",
        "L’alumna col·labora en una col·lecció sobre el raïm i la llengua.",
        "Review l·l, L·L and small caps. Use contextual spacing for the middle dot.",
    ),
    "eu": (
        "Basque",
        "ñü",
        "¡¿",
        "Iruñeko ikasleek euskaraz idatzi dute gaurko albistea.",
        "Review tx, tz, ts and ñ in Iruñea.",
    ),
    "pt": (
        "Portuguese",
        "áàâãçéêíóòôõúü",
        "ªº",
        "Às três da manhã, João pôs o pão e o café na mesa.",
        "Review tilde, cedilla, ordinal indicators and Brazilian and European samples.",
    ),
    "fr": (
        "French",
        "àâæçéèêëîïôœùûüÿ",
        "\u202f",
        "«\u202fOù est l’œuvre de Noël\u202f?\u202f» À côté du cœur de la ville.",
        "Check œ, æ, Œ, Æ, Ÿ, cedilla and narrow no-break spaces.",
    ),
    "it": (
        "Italian",
        "àèéìíîòóùú",
        "",
        "È già tardi, perché l’ultima città è più lontana del previsto.",
        "Compare perché and caffè, apostrophe spacing and grave vowels.",
    ),
    "de": (
        "German",
        "äöüß",
        "„‚ẞ",
        "„Die Straße führt über den Fluss“, erklärte Jörg.",
        "Check ß and ẞ as separate inputs. Test SS and ẞ in capitals and small caps.",
    ),
    "el": (
        "Modern Greek",
        "αβγδεζηθικλμνξοπρσςτυφχψωάέήίόύώϊϋΐΰ",
        "·;·",
        "Στις αρχές Μαΐου ο καιρός είναι ζεστός. Πού είναι το βιβλίο;",
        "Review medial and final sigma, tonos, dialytika, ΐ and ΰ. Check Greek-aware casing before shaping.",
    ),
    "ru": (
        "Russian",
        "абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
        "„№",
        "Ещё один тёплый день. В библиотеке открылась выставка книг.",
        "Check ё, й, ъ, ы, ь, э and cursive д, т, и, г.",
    ),
    "uk": (
        "Ukrainian",
        "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя",
        "ʼ„№",
        "Її сімʼя живе в Києві. На подвір’ї росте м’ята, а за ґанком шумить ліс.",
        "Check ґ, є, і, ї and both apostrophes in Roman, italic and small caps.",
    ),
}


def codes(s):
    return " ".join(f"U+{ord(c):04X}" for c in s)


def manifest(*, deferred=False):
    rows = {}
    for tag, (name, extra, punct, text, review) in CASES.items():
        script = {"el": "Grek", "ru": "Cyrl", "uk": "Cyrl"}.get(tag, "Latn")
        if deferred != (script != "Latn"):
            continue
        letters = (ascii_lowercase if script == "Latn" else "") + extra
        chars = set(letters + letters.upper() + COMMON + punct)
        decomposed = {
            c: normalize("NFD", c) for c in sorted(chars) if normalize("NFD", c) != c
        }
        chars.update("".join(decomposed.values()))
        assert not set(text) - chars, (tag, set(text) - chars)
        assert not set(normalize("NFD", text)) - chars
        rows[tag] = {
            "language": name,
            "script": script,
            "letters": letters,
            "points": codes(sorted(chars)),
            "sequences": {codes(k): codes(v) for k, v in decomposed.items()},
            "marks": codes(sorted(c for c in chars if combining(c))),
            "passage": text,
            "review": review,
            "reader_status": "pending",
        }
    return rows


def points(row):
    return {int(code.removeprefix("U+"), 16) for code in row["points"].split()}


def coverage(directory):
    from fontTools.ttLib import TTFont

    fonts = {
        style: set(
            TTFont(directory / f"ComputerPostmodernTest-{style}.ttf").getBestCmap()
        )
        for style in ("Regular", "Italic")
    }
    for tag, row in manifest().items():
        required = points(row)
        print(
            tag,
            *(
                f"{style} missing {len(required - cmap)}/{len(required)}"
                for style, cmap in fonts.items()
            ),
        )


if __name__ == "__main__":
    OUT.write_text(json.dumps(manifest(), ensure_ascii=False, indent=2) + "\n")

    OUT.with_name("deferred-languages.json").write_text(
        json.dumps(manifest(deferred=True), ensure_ascii=False, indent=2) + "\n"
    )
    coverage(ROOT / "build/latin")
