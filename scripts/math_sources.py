"""Measure the original math programs independently of installed TeX fonts."""

import json
from hashlib import sha256
from string import ascii_lowercase, ascii_uppercase

from fontTools.pens.transformPen import TransformPen
from opsz_fit import compatible
from opsz_sources import ENV, ROOT, SOURCE, TFM, read_gf, run, trace
from ufoLib2 import Font

OUT = ROOT / "build/math"
SLOTS = {
    "cmmi10": dict(
        zip(
            map(ord, ascii_uppercase + ascii_lowercase),
            [0x1D434 + i if i != 33 else 0x210E for i in range(52)],
            strict=True,
        )
    ),
    "cmsy10": {
        0: 0x2212,
        112: 0x221A,
        1: 0x22C5,
        2: 0xD7,
        20: 0x2264,
        21: 0x2265,
        49: 0x221E,
    },
    "cmex10": {
        s: None
        for s in [
            0,
            1,
            16,
            17,
            18,
            19,
            32,
            33,
            48,
            49,
            64,
            65,
            66,
            67,
            80,
            88,
            *range(112, 119),
        ]
    },
}
SLOTS["cmex10"][80] = 0x2211
SLOTS["cmmi10"].update({11: 0x1D6FC, 12: 0x1D6FD})
PROGRAMS = {
    "mi": ("mathit", "italms", "greekl"),
    "sy": ("mathsy", "symbol"),
    "ex": ("mathex", "bigdel", "bigop"),
}


def family(name):
    if name.startswith("cmex"):
        return "ex"
    return "sy" if "sy" in name else "mi"


def render(name, size):
    slots = SLOTS.get(name, {})
    job = "study" + name
    ppem = 960 if family(name) == "ex" else 1536
    mode = (
        r"\mode_def cpm = proofing:=0; fontmaking:=1; tracingtitles:=0; "
        "pixels_per_inch:=1000; blacker:=0; fillin:=0; o_correction:=1; enddef; "
        "mode:=cpm; "
        f"mag:=(72.27/{size:g})*({ppem}/1000); input {name}"
    )
    run(
        ["mf", "-halt-on-error", "-interaction=nonstopmode", f"-jobname={job}", mode],
        OUT,
        ENV,
    )
    log = (OUT / f"{job}.log").read_text().replace("\n", "")
    for f in (name, *PROGRAMS[family(name)], "cmbase"):
        if str(ROOT / SOURCE / (f + ".mf")) not in log:
            raise ValueError((name, f))
    tfm = TFM(str(OUT / f"{job}.tfm"))
    if slots:
        frames = read_gf(
            max(OUT.glob(f"{job}.*gf"), key=lambda p: p.stat().st_mtime_ns)
        )
        m = Font()
        for slot, code in slots.items():
            n = f"{family(name)}{slot}"
            path = trace(frames[slot], ppem, OUT, n)
            glyph = m.newGlyph(n)
            if code:
                glyph.unicode = code
            info = tfm.chars[slot]
            glyph.width = round(4000 * info["width"])
            y = 0
            if family(name) == "ex" or code == 0x221A:
                if (
                    slot in [48, 49, 64, 65, 66, 67, 116, 117, 118]
                    and family(name) == "ex"
                ):
                    y = -4 * path.bounds[1]
                else:
                    y = 1000 - 2 * (path.bounds[1] + path.bounds[3])
            compatible([path], n)[0].replay(
                TransformPen(glyph.getPen(), (4, 0, 0, 4, 0, y))
            )
        m.save(OUT / (name + ".ufo"), overwrite=True)
    return tfm


def dimensions(name, tfm):
    result = {k: round(v * 4000) for k, v in tfm.fontdimens.items()}
    keys = {
        "sy": "NUM1 NUM2 NUM3 DENOM1 DENOM2 SUP1 SUP2 SUP3 SUB1 SUB2 SUPDROP SUBDROP DELIM1 DELIM2 AXISHEIGHT",
        "ex": "DEFAULTRULETHICKNESS BIGOPSPACING1 BIGOPSPACING2 BIGOPSPACING3 BIGOPSPACING4 BIGOPSPACING5",
    }
    for i, k in enumerate(keys.get(family(name), "").split(), 8):
        if k not in result:
            result[k] = result.pop(f"PARAMETER{i}")
    return result


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    data = {}
    for path in sorted((ROOT / SOURCE).glob("cm*.mf")):
        name = path.stem
        if not name.startswith(("cmmi", "cmsy", "cmbsy", "cmex")):
            continue
        size = int("".join(c for c in name if c.isdigit()))
        tfm = render(name, size)
        print(name, len(tfm.chars), flush=True)
        assert len(tfm.chars) == 128
        data[name] = {
            "size": size,
            "sha256": sha256(path.read_bytes()).hexdigest(),
            "slots": len(tfm.chars),
            "dimensions": dimensions(name, tfm),
        }
    (OUT / "inventory.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
