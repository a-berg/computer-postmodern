"""Generate one offline, print-friendly reader study per target language."""

import json
from base64 import b64encode
from hashlib import sha256
from html import escape
from itertools import product

import pilot_cyrillic as cyrillic
import pilot_scripts as greek
from check_candidate import BUILD, HINT, ROOT
from fontTools.ttLib import TTFont

OUT = BUILD / "readers-1.0"
GRADES = (0, 140, 175)


def study(lang, row, output=OUT, variable=None):
    pilot = row["script"] != "Latn"
    texts = {"el": greek.WORDS, **cyrillic.WORDS}.get(
        lang, [row["passage"], row["letters"], row["letters"].upper()]
    )
    data = {
        "language": row["language"],
        "tag": lang,
        "pilot": pilot,
        "texts": texts,
        "review": row["review"],
        "fonts": {},
    }
    for face, w, g in product(
        ("Regular", "Italic"),
        (400, 700) if pilot else (400,),
        GRADES if pilot else (0,),
    ):
        if pilot:
            path = (greek.OUT if lang == "el" else cyrillic.DIR) / f"{face}-{w}-{g}.ttf"
        else:
            path = HINT / f"{face}-natural.ttf" if variable is None else variable[face]
        font = TTFont(path)
        missing = set(map(ord, "".join(texts))) - set(font.getBestCmap())
        assert not missing, (lang, missing)
        assert pilot == ("fvar" not in font)
        buf = path.read_bytes()
        data["fonts"][f"{face}-{w}-{g}"] = {
            "sha256": sha256(buf).hexdigest(),
            "file": path.name,
            "bytes": b64encode(buf).decode(),
        }
    template = (ROOT / "specimens/readers.html").read_text()
    notices = "\n\n".join(
        (ROOT / p).read_text()
        for p in (
            "OFL.txt",
            "sources/upstream/computer-modern/PROVENANCE.md",
            "sources/upstream/metapost/PROVENANCE.md",
        )
    )
    text = template.replace(
        "@@DATA@@", json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
    ).replace("@@LICENSE@@", escape(notices))
    (output / f"{lang}.html").write_text(text)
    return f'<li><a href="{lang}.html">{escape(row["language"])}</a> · {"10 pt pilot" if pilot else "Latin variable"}</li>'


def generate(output=OUT, variable=None):
    output.mkdir(exist_ok=True, parents=True)
    records = json.loads((ROOT / "docs/data/languages.json").read_text())
    links = "".join(study(lang, row, output, variable) for lang, row in records.items())
    (output / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Computer Postmodern · Reader studies</title><style>body{font:18px/1.8 system-ui;max-width:38em;margin:5% auto;padding:1em;color:#23373d;background:#faf9f5}a{color:#006855}</style><h1>Computer Postmodern</h1><p>Choose your language. Each study works offline. Save a separate record for each observation. No data leaves this device automatically.</p><ul>'
        + links
        + "</ul>"
    )


if __name__ == "__main__":
    generate()
