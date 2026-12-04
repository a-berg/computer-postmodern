#!/usr/bin/env python3
"""Compile original CM sources in a temporary directory and record TFM metrics."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from inventory_cm import FONTS, ROOT, SOURCE


MODE = (
    "mode_def cpmreference = proofing:=0; fontmaking:=1; tracingtitles:=0; "
    "pixels_per_inch:=2601.72; blacker:=0; fillin:=0; o_correction:=1; "
    "enddef; mode:=cpmreference; nonstopmode; input "
)
PROBES = "HOVaegnos0123456789"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    parser.add_argument("--output", type=Path, help="Override the output JSON path")
    args = parser.parse_args()
    try:
        import fontTools
        from fontTools.tfmLib import TFM
    except ImportError as error:
        raise SystemExit("Install requirements-research.txt to read TFM files") from error
    executable = shutil.which("mf")
    if not executable:
        raise SystemExit("METAFONT (mf) is required; see docs/cm-inventory.md")
    source = (args.root / SOURCE).resolve()
    environment = {
        **os.environ,
        "MFINPUTS": str(source) + os.pathsep + os.environ.get("MFINPUTS", ""),
        "max_print_line": "10000",
    }
    version = subprocess.run([executable, "--version"], check=True,
                             capture_output=True, text=True).stdout.splitlines()[0]
    measurements = []
    with tempfile.TemporaryDirectory(prefix="cpm-reference-") as temporary:
        for name in FONTS:
            run = subprocess.run([executable, "\\" + MODE + name], cwd=temporary,
                                 env=environment, capture_output=True, text=True, timeout=60)
            if run.returncode:
                raise SystemExit(f"METAFONT failed for {name}:\n{run.stdout[-3000:]}\n{run.stderr}")
            log = (Path(temporary) / f"{name}.log").read_text()
            unwrapped = log.replace("\n", "")
            for filename in (f"{name}.mf", "cmbase.mf", "roman.mf", "romanl.mf", "romanu.mf"):
                if str(source / filename) not in unwrapped:
                    raise SystemExit(f"Cannot verify supplied source was used: {filename}")
            tfm = TFM(str(Path(temporary) / f"{name}.tfm"))
            measurements.append({
                "name": name,
                "driver_sha256": hashlib.sha256((source / f"{name}.mf").read_bytes()).hexdigest(),
                "design_size_tex_pt": tfm.designsize,
                "fontdimens": tfm.fontdimens,
                "advance_per_design_size": {character: tfm.chars[ord(character)]["width"]
                                            for character in PROBES},
            })
    result = {
        "schema_version": 1,
        "environment": {"metafont": version, "fonttools": fontTools.__version__},
        "mode_definition": MODE,
        "units": "TFM advance and dimensional fontdimens are fractions of design size; SLANT is dimensionless",
        "scope": "Original CM metrics only; no shaping, outline extraction or variable-font validation",
        "fonts": measurements,
    }
    output = args.output or args.root / "docs/data/cm-reference-metrics.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Measured {len(measurements)} original drivers; temporary GF, TFM and logs removed. Output: {output}")


if __name__ == "__main__":
    main()
