"""Unicode role assignments for the CM core, separate from TeX slot numbers."""

from string import ascii_lowercase, ascii_uppercase

from build_math import metrics
from math_sources import (
    OUT,
    ROOT,
    SOURCE,
    Font,
    TransformPen,
    compatible,
    read_gf,
    trace,
)
from opsz_sources import source

DIR = OUT / "core"
LATIN = ascii_uppercase + ascii_lowercase
UPPER = "ΓΔΘΛΞΠΣΥΦΨΩ"
LOWER = "αβγδϵζηθικλμνξπρστυϕχψωεϑϖϱςφ"
OTHER = "ΑΒΕΖΗΙΚΜΝΟΡΤΧο"
SHARED = "ABEZHIKMNOPTXo"
SCRIPT = "𝒜ℬ𝒞𝒟ℰℱ𝒢ℋℐ𝒥𝒦ℒℳ𝒩𝒪𝒫𝒬ℛ𝒮𝒯𝒰𝒱𝒲𝒳𝒴𝒵"
SYMBOLS = (
    "−⋅×∗÷⋄±∓⊕⊖⊗⊘⊙◯∘∙"
    "≍≡⊆⊇≤≥⪯⪰∼≈⊂⊃≪≫≺≻"
    "←→↑↓↔↗↘≃⇐⇒⇑⇓⇔↖↙∝"
    "′∞∈∋△▽̸_∀∃¬∅ℜℑ⊤⊥"
    "ℵ" + SCRIPT + "∪∩⊎∧∨"
    "⊢⊣⌊⌋⌈⌉{}⟨⟩∣∥↕⇕∖≀"
    "√_∇_⊔⊓⊑⊒§†‡¶♣♢♡♠"
)
LARGE = {
    70: "⨆",
    72: "∮",
    74: "⨀",
    76: "⨁",
    78: "⨂",
    80: "∑",
    81: "∏",
    82: "∫",
    83: "⋃",
    84: "⋂",
    85: "⨄",
    86: "⋀",
    87: "⋁",
    96: "∐",
}
CAPS = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡϴΣΤΥΦΧΨΩ"
SMALL = "αβγδεζηθικλμνξοπρςστυφχψω"
GREEK = CAPS + "∇" + SMALL + "∂ϵϑϰϕϱϖ"
MISC = {
    40: "↼",
    41: "↽",
    42: "⇀",
    43: "⇁",
    46: "⊳",
    47: "⊲",
    60: "<",
    61: "∕",
    62: ">",
    63: "⋆",
    64: "∂",
    91: "♭",
    92: "♮",
    93: "♯",
    94: "⌣",
    95: "⌢",
    96: "ℓ",
    123: "𝚤",
    124: "𝚥",
    125: "℘",
    126: "⃗",
    127: "͡",
}


def codes(name):
    if name == "cmex10":
        return LARGE
    if name == "cmsy10":
        assert len(SYMBOLS) == 128
        return {i: c for i, c in enumerate(SYMBOLS) if c != "_"}
    if name == "cmbsy10":
        return {65 + i: chr(0x1D4D0 + i) for i in range(26)}
    bold = name == "cmmib10"
    chars = {
        ord(c): chr((0x1D468 if bold else 0x1D434) + i) for i, c in enumerate(LATIN)
    }
    if bold:
        chars[64] = None
    if not bold:
        chars.update(MISC)
        chars[ord("h")] = "ℎ"
    for i, c in enumerate(UPPER + LOWER):
        chars[i] = chr((0x1D71C if bold else 0x1D6E2) + GREEK.index(c))
    return chars


def draw(m, n, frame, ppem, width, c, ex=None):
    path = trace(frame, ppem, DIR, n)
    glyph = m.newGlyph(n)
    if c:
        glyph.unicode = ord(c)
    glyph.width = round(width)
    y = 0
    if ex in {*range(48, 68), *range(116, 128), 12, 13}:
        y = -4 * path.bounds[1]
    elif ex in range(98, 104):
        y = 1800 - 4 * path.bounds[1]
    elif ex is not None or c == "√":
        y = 1000 - 2 * (path.bounds[1] + path.bounds[3])
    compatible([path], n)[0].replay(TransformPen(glyph.getPen(), (4, 0, 0, 4, 0, y)))


def extract():
    DIR.mkdir(exist_ok=True, parents=True)
    for name, prefix in [
        ("cmmi10", "mi"),
        ("cmmib10", "bi"),
        ("cmsy10", "sy"),
        ("cmbsy10", "bs"),
        ("cmex10", "ex"),
    ]:
        print(name, flush=True)
        tfm = metrics(name)
        ppem = 960 if prefix == "ex" else 1536
        frames = read_gf(OUT / f"study{name}.{round(ppem * 72.27 / 10)}gf")
        table = codes(name)
        m = Font()
        for i in range(128):
            if (
                i not in table
                and prefix != "ex"
                and (prefix, i) not in [("bs", 114), ("sy", 55)]
            ):
                continue
            draw(
                m,
                prefix + str(i),
                frames[i],
                ppem,
                tfm.chars[i]["width"] * 4000,
                table.get(i),
                i if prefix == "ex" else None,
            )
        m.save(DIR / f"{prefix}.ufo", overwrite=True)
    for bold in (False, True):
        name = "cmbx10" if bold else "cmr10"
        mf = (
            (ROOT / SOURCE / (name + ".mf"))
            .read_text()
            .split("generate roman")[0]
            .replace("THIS IS THE OFFICIAL", "BASED ON THE OFFICIAL")
        )
        path = DIR / f"mathgr{name}.mf"
        path.write_text(
            mf
            + "\nmode_setup; font_setup; input romanu; input greeku; input greekl; font_normal_space 6u#; font_quad 18u#; bye.\n"
        )
        ink = "".join(map(chr, range(40)))
        frames, widths, _ = source(10, 1536, path, ink, program=("greeku", "greekl"))
        m = Font()
        for i, c in enumerate(UPPER + LOWER):
            code = chr(0x1D6A8 + GREEK.index(c)) if bold else c
            draw(
                m,
                ("bg" if bold else "gr") + str(i),
                frames[chr(i)],
                1536,
                widths[chr(i)],
                code,
            )
        m.save(DIR / f"{name}.ufo", overwrite=True)


def supplements():
    m = Font()
    accents = {20: "̌", 21: "̆", 22: "̄", 23: "̊", 95: "̇", 125: "̋"}
    frames, widths, _ = source(
        10,
        1536,
        ROOT / SOURCE / "cmr10.mf",
        "".join(map(chr, accents)),
        program=("accent",),
    )
    for slot, c in accents.items():
        name = "mark" + str(slot)
        draw(m, name, frames[chr(slot)], 1536, 0, c)
        m[name].move((-round(widths[chr(slot)] / 2), 0))
    for size in (7, 5):
        name = f"cmmi{size}"
        f = read_gf(OUT / f"study{name}.{round(1536 * 72.27 / size)}gf")
        tfm = metrics(name)
        for c in LATIN:
            i = ord(c)
            draw(m, f"mi{i}.s{size}", f[i], 1536, tfm.chars[i]["width"] * 4000, None)
    m.save(DIR / "supplements.ufo", overwrite=True)


if __name__ == "__main__":
    extract()
    supplements()
