"""Generate CM-derived weight masters and constant-advance grade variants."""

import argparse
import json
import os
from copy import deepcopy

import numpy as np
from build_opsz import compile_master, coordinate, make_master
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.varLib import build
from opsz_fit import compatible, norm
from opsz_sources import INK, NAMES, ROOT, SIZES, SOURCE, source, trace
from ufoLib2 import Font
from weight_fit import landmarks

EXTENDED = os.environ.get("CPM_BOLD") == "cmbx"
BUILD = ROOT / ("build/bx" if EXTENDED else "build")
OUT = BUILD / "weight"
TARGET = OUT / "ComputerPostmodern-Test.ttf"
FAMILY = "Computer Postmodern Test"
WEIGHTS = (400, 700)
GRADES = (0, 140, 175)
PARAMS = {
    f["name"]: f["dimensions"]
    for f in json.loads((ROOT / "docs/data/cm-parameters.json").read_text())["fonts"]
}


def driver(size, weight):
    regular = ROOT / SOURCE / f"cmr{int(size)}.mf"
    if weight == 400:
        return regular
    if EXTENDED:
        # LaTeX OT1/cmr/bx/n scales cmbx12 at larger display sizes.
        return ROOT / SOURCE / f"cmbx{min(int(size), 12)}.mf"
    if size == 10:
        return ROOT / SOURCE / "cmb10.mf"
    # Transfer the unextended bold difference in em units to each optical design.
    path = OUT / f"cpmheavy{int(size)}.mf"
    changes = []
    for key, dim in PARAMS["cmb10"].items():
        delta = (
            dim["per_1000_design_size"] - PARAMS["cmr10"][key]["per_1000_design_size"]
        )
        if delta:
            value = PARAMS[regular.stem][key]["tex_pt"] + delta * size / 1000
            changes.append(f"{key}:={max(0, value):.7f}pt#;")
    text = regular.read_text().split("generate roman")[0]
    path.write_text(
        "% Renamed experimental derivative of "
        + regular.name
        + " by D. E. Knuth.\n"
        + text.replace("THIS IS THE OFFICIAL", "BASED ON THE OFFICIAL")
        + "\n".join(changes)
        + "\ngenerate roman\n"
    )
    return path


def grade(master, amount, radius=320, glyphs=None):
    # TrueType outer rings are clockwise. Move points along the left normal
    # of a short, smoothed control polygon chord, including inside counters.
    for c in INK if glyphs is None else glyphs:
        # Limit smoothing across the straight crossbar and slab-like terminals.
        reach = min(radius, 130) if c in "HIT" else radius
        # Protect the shoulder of r near the bold 12 pt design.
        if c == "r" and amount > 140:
            reach = 375
        for ring in master[NAMES.get(c, c)]:
            p = np.array([(pt.x, pt.y) for pt in ring.points])
            distances = np.r_[0, norm(np.diff(np.vstack([p, p[0]]), axis=0)).cumsum()]

            def at(offset, p=p, distances=distances):
                return np.stack(
                    [
                        np.interp(
                            (distances[:-1] + offset) % distances[-1],
                            distances,
                            np.r_[v, v[0]],
                        )
                        for v in p.T
                    ],
                    axis=1,
                )

            dx, dy = (at(reach) - at(-reach)).T
            shift = np.stack([-dy, dx], axis=1) * (amount * 0.32 / (2 * reach))
            for pt, (x, y) in zip(ring.points, p + shift):
                pt.x, pt.y = float(x), float(y)


def generate_sources():
    OUT.mkdir(parents=True, exist_ok=True)
    keys = [(s, w) for w in WEIGHTS for s in SIZES]
    widths, kerns, paths = {}, {}, {}
    for key in keys:
        size, weight = key
        frames, widths[key], kerns[key] = source(size, 2048, driver(size, weight))
        paths[key] = {
            c: trace(frames[c], 2048, OUT, f"{size}-{weight}-{NAMES[c]}") for c in INK
        }
    drawings = {
        c: compatible([paths[k][c] for k in keys], c, align=landmarks) for c in INK
    }
    pairs = sorted({pair for d in kerns.values() for pair, val in d.items() if val})
    ds = DesignSpaceDocument()
    for name, tag, lo, default, hi in [
        ("OpticalSize", "opsz", coordinate(5), coordinate(10), coordinate(17.28)),
        ("Weight", "wght", 400, 400, 700),
        ("Grade", "GRAD", 0, 0, GRADES[-1]),
    ]:
        ds.addAxisDescriptor(
            name=name, tag=tag, minimum=lo, default=default, maximum=hi
        )
    for i, (size, weight) in enumerate(keys):
        master = make_master(
            size, i, drawings, widths[size, weight], kerns[size, weight], pairs
        )
        master.info.familyName = FAMILY
        original = master
        for g in GRADES:
            master = deepcopy(original)
            name = f"Roman {size} {weight} G{g}"
            master.info.styleName = name
            if g:
                grade(master, g)
            path = OUT / (name.replace(" ", "-") + ".ufo")
            master.save(path, overwrite=True)
            loc = {"OpticalSize": coordinate(size), "Weight": weight, "Grade": g}
            ds.addSourceDescriptor(
                name=name,
                path=str(path),
                location=loc,
            )
            if size == 10:
                ds.addInstanceDescriptor(
                    familyName=FAMILY,
                    styleName=("Regular" if weight == 400 else "Bold")
                    + (f" Grade {g}" if g else ""),
                    location=loc,
                )
    ds.write(OUT / "CPM.designspace")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--from-ufo",
        action="store_true",
        help="Compile existing masters without regenerating them",
    )
    if not parser.parse_args().from_ufo:
        generate_sources()
    compile_designspace(OUT, TARGET)


def compile_designspace(directory, target, version="0.110", prepare=None, finalize=None):
    ds = DesignSpaceDocument.fromfile(directory / "CPM.designspace")
    for item in ds.sources:
        master = Font.open(item.path)
        if prepare is not None:
            prepare(master, item.location)
        item.font = compile_master(master)
    vf, _, _ = build(ds)
    # Stable revision date for the first integrated prototype (OpenType epoch).
    vf.recalcTimestamp = False
    vf["head"].created = vf["head"].modified = 3880137600
    vf["head"].fontRevision = float(version)
    vf["OS/2"].fsType = 0
    names = vf["name"]
    for key, value in {
        0: "Copyright 2026 Adrián Berges. Derived from Computer Modern by D. E. Knuth.",
        3: f"{version};ComputerPostmodernTest-Regular",
        5: f"Version {version}",
        13: "Original contributions under SIL Open Font License 1.1. Reserved Font Name: Computer Postmodern. See OFL.txt and provenance.",
        14: "https://openfontlicense.org/",
        vf["fvar"].axes[0].axisNameID: "Optical Size",
    }.items():
        names.removeNames(nameID=key)
        names.setName(value, key, 3, 1, 0x409)

    if finalize is not None:
        finalize(vf)
    vf.save(target)
    print(target)


if __name__ == "__main__":
    main()
