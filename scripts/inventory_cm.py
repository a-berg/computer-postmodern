#!/usr/bin/env python3
"""Inventory the selected CM parameter drivers; this is not a METAFONT parser."""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("sources/upstream/computer-modern/mf")
FONTS = (
    *(f"cmr{size}" for size in (5, 6, 7, 8, 9, 10, 12, 17)),
    "cmb10",
    *(f"cmbx{size}" for size in (5, 6, 7, 8, 9, 10, 12)),
)
ASSIGNMENT = re.compile(r"([a-z_]+#?)\s*:=\s*([^;]+);")
POINTS = re.compile(r"([+-]?(?:\d+(?:\.\d*)?|\.\d+))(?:/(\d+))?pt#")


def tex_points(expression):
    match = POINTS.fullmatch(expression)
    if not match:
        raise ValueError(f"Unsupported point expression: {expression!r}")
    return Fraction(match[1]) / int(match[2] or 1)


def inventory(root):
    fonts = []
    parameter_names = None
    for name in FONTS:
        source = SOURCE / f"{name}.mf"
        data = (root / source).read_bytes()
        text = data.decode("ascii")
        size_match = re.search(r"font_size\s+([^;]+);", text)
        if not size_match:
            raise ValueError(f"Missing font_size in {source}")
        size = tex_points(size_match[1].strip())
        dimensions = {}
        settings = {}
        for line_number, line in enumerate(text.splitlines(), 1):
            code = line.split("%", 1)[0]
            for match in ASSIGNMENT.finditer(code):
                parameter, expression = match.groups()
                expression = expression.strip()
                target = dimensions if parameter.endswith("#") else settings
                if parameter in target:
                    raise ValueError(f"Repeated assignment: {source}:{parameter}")
                entry = {"expression": expression, "line": line_number}
                if parameter.endswith("#"):
                    value = tex_points(expression)
                    entry.update(
                        tex_pt_fraction=str(value),
                        tex_pt=round(float(value), 9),
                        per_1000_design_size=round(float(value / size * 1000), 6),
                    )
                target[parameter] = entry
        if len(dimensions) != 48:
            raise ValueError(f"Expected 48 dimensions in {source}, got {len(dimensions)}")
        if parameter_names is None:
            parameter_names = set(dimensions)
        elif set(dimensions) != parameter_names:
            raise ValueError(f"Different parameter set in {source}")
        if not re.search(r"^generate roman\s*(?:%.*)?$", text, re.MULTILINE):
            raise ValueError(f"Unexpected driver in {source}")
        fonts.append({
            "name": name,
            "source": source.as_posix(),
            "sha256": hashlib.sha256(data).hexdigest(),
            "design_size_tex_pt": float(size),
            "design_size_ot_pt_equivalent": round(float(size * Fraction(7200, 7227)), 9),
            "dimensions": dimensions,
            "settings": settings,
        })
    return {
        "schema_version": 1,
        "scope": "16 upright serif CM parameter drivers; originals are read only",
        "units": {
            "tex_pt": "1/72.27 inch",
            "per_1000_design_size": "1000 * dimension / source design size; not a final UPM decision or TFM QUAD",
            "design_size_ot_pt_equivalent": "Physical equivalent in 1/72-inch points; not an adopted opsz mapping",
            "settings": "Literal source expressions; dimensionless values and switches are not evaluated",
        },
        "fonts": fonts,
    }


def summary(data):
    rows = [
        "# Parámetros de referencia de CM (generado)",
        "",
        "Generado con `python3 scripts/inventory_cm.py`. No editar a mano.",
        "",
        "Dimensiones normalizadas como `1000 × valor / font_size`, antes de rasterizar.",
        "No son anchuras finales de glifos ni una elección definitiva de UPM.",
        "",
        "| Fuente | Cuerpo (pt TeX) | u | letter_fit | hair | stem | curve | x_height |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for font in data["fonts"]:
        values = [font["dimensions"][name + "#"]["per_1000_design_size"]
                  for name in ("u", "letter_fit", "hair", "stem", "curve", "x_height")]
        rows.append(f"| {font['name']} | {font['design_size_tex_pt']:g} | "
                    + " | ".join(f"{value:.3f}" for value in values) + " |")
    rows.extend(["", "Los valores y expresiones completos, líneas y hashes están en [cm-parameters.json](cm-parameters.json).", ""])
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check committed outputs without writing")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args()
    data = inventory(args.root)
    outputs = {
        "docs/data/cm-parameters.json": json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        "docs/data/cm-summary.md": summary(data),
    }
    for relative, content in outputs.items():
        path = args.root / relative
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Outdated inventory: {relative}; rerun scripts/inventory_cm.py")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    print(f"{'Checked' if args.check else 'Generated'}: 16 drivers, 48 dimensions each; source expressions, locations and hashes included.")


if __name__ == "__main__":
    main()
