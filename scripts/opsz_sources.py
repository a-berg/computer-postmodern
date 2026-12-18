"""Rebuild the Roman reference set from original MF drivers."""

import json
import os

from cm_contours import read_gf, trace
from experiment_contours import run
from fontTools.agl import UV2AGL
from fontTools.tfmLib import TFM
from inventory_cm import ROOT, SOURCE
from optical_o import SIZES, UPM

OUT = ROOT / "build/opsz"
SPEC = json.loads((ROOT / "specimens/prototype.json").read_text())
CHARS = SPEC["unicode_characters"]
INK = CHARS.replace(" ", "")
NAMES = {c: UV2AGL[ord(c)] for c in CHARS}
ENV = dict(os.environ, MFINPUTS=str(ROOT / SOURCE) + os.pathsep, max_print_line="10000")


def source(size, ppem, driver=None, ink=INK, *, program=("roman", "romanl")):
    OUT.mkdir(exist_ok=True, parents=True)
    driver = driver or ROOT / SOURCE / f"cmr{int(size)}.mf"
    name = driver.stem
    # Rasterize a reused design at its native size to keep ppem constant.
    if name == "cmbx12":
        size = 12
    job = f"cpmsrc-{name}-{ppem}"
    selected = " or ".join(f"(charcode={ord(c)})" for c in ink)
    mode = (
        r"\mode_def cpm = proofing:=0; fontmaking:=1; tracingtitles:=0; "
        "pixels_per_inch:=1000; blacker:=0; fillin:=0; o_correction:=1; enddef; "
        "mode:=cpm; let origship=shipit; def shipit=if "
        + selected
        + ": origship; fi enddef; "
        f"mag:=(72.27/{size:g})*({ppem}/1000); input {name}"
    )
    run(
        ["mf", "-halt-on-error", "-interaction=nonstopmode", f"-jobname={job}", mode],
        OUT,
        dict(ENV, MFINPUTS=str(driver.parent) + os.pathsep + ENV["MFINPUTS"]),
    )
    log = (OUT / f"{job}.log").read_text().replace("\n", "")
    for file in (name, *program, "romanu", "cmbase"):
        expected = driver if file == name else ROOT / SOURCE / f"{file}.mf"
        if str(expected) not in log:
            raise RuntimeError(f"Unexpected MF source for {file}")
    tfm = TFM(str(OUT / f"{job}.tfm"))
    frames = read_gf(next(OUT.glob(f"{job}.*gf")))
    widths = {c: tfm.chars[ord(c)]["width"] * UPM for c in ink}
    widths[" "] = tfm.fontdimens["SPACE"] * UPM
    kern = {
        a + b: tfm.kerning.get(ord(a), {}).get(ord(b), 0) * UPM
        for a in ink
        for b in ink
    }
    return {c: frames[ord(c)] for c in ink}, widths, kern


def originals():
    paths, widths, kern = {}, {}, {}
    for size in SIZES:
        frames, widths[size], kern[size] = source(size, 2048)
        paths[size] = {
            c: trace(frames[c], 2048, OUT, f"{size}-{NAMES[c]}") for c in INK
        }
    return paths, widths, kern
