"""Check actual shaping on every font in the private review inventory."""

import json
from hashlib import sha256
from itertools import product
from string import ascii_lowercase

from build_opsz import coordinate
from check_candidate import BUILD, MATH, ROOT, artifacts
from check_delivery import load
from check_figures import check, names, shaped
from check_text import GRADES, GRID
from math_alphabets import BF, DS, FR
from proof_caps import shape


def text_runs(font, size):
    data = check(font, size)
    for seq in ("ff", "fi", "fl", "ffi", "ffl"):
        run = shape(font, seq, {"liga": True})
        assert len(run) == (len(seq) if size <= 5 else 1), (seq, size)
        assert len(shape(font, seq, {"liga": False})) == len(seq)
        data.append(run)
    lower = ascii_lowercase + "ñßœæ"
    upper = ascii_lowercase.upper() + "ÑẞŒÆ"
    small = shaped(font, lower, "smcp")
    assert all(n.endswith(".sc") for n in names(font, small))
    assert small == shaped(font, upper, "c2sc")
    caps = shaped(font, upper, "")
    assert all(a[0] != b[0] for a, b in zip(small, caps, strict=True))
    assert (
        font.get_glyph_extents(small[0][0]).height
        > font.get_glyph_extents(caps[0][0]).height
    )
    data.append(small)
    pairs = "AV To WA Bibliografía"
    kern = shape(font, pairs, {"kern": True})
    assert kern != shape(font, pairs, {"kern": False})
    data.append(kern)
    assert all(g[0] for run in data for g in run)
    return data


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    languages = json.loads((ROOT / "docs/data/languages.json").read_text())
    mathmap = json.loads((ROOT / "experiments/math-core/coverage.json").read_text())
    manifest = json.loads((ROOT / "experiments/validation/candidate.json").read_text())
    results = {}
    points = {}
    sizes = sorted({coordinate(s) for s in GRID} | {5, 5.01})
    widths = {}
    master = {}
    for path, style, var in artifacts():
        key = path.relative_to(BUILD).as_posix()
        assert sha256(path.read_bytes()).hexdigest() == manifest[key]["sha256"]
        f, cmap = load(path)
        count = 0
        if path.parent == MATH:
            assert {f"U+{n:04X}" for n in cmap} == set(mathmap)
            for grade in range(176) if var else [140 if style == "Book" else 0]:
                if var:
                    f.set_variations({"GRAD": grade})
                runs = [shaped(f, chars, "") for chars in (DS, FR, BF)]
                assert len({g[0] for r in runs for g in r if g[0]}) == 166
                assert runs == master.setdefault("math", runs)
                count += 1
        else:
            for tag, row in languages.items():
                target = {int(n.removeprefix("U+"), 16) for n in row["points"].split()}
                values = (len(target & cmap), len(target))
                assert values == points.setdefault(tag, values)
                if row["script"] == "Latn":
                    assert values[0] == values[1]
            coords = (
                product(sizes, (400, 475, 550, 625, 700), GRADES)
                if var
                else [(coordinate(10), 700 if "Bold" in style else 400, 0)]
            )
            for size, w, g in coords:
                if var:
                    f.set_variations({"opsz": size, "wght": w, "GRAD": g})
                data = text_runs(f, size)
                loc = ("Italic" in style, size, w)
                assert data == master.setdefault(loc, data), (path, size, w, g)
                widths[loc] = sum(glyph[1] for glyph in data[-1])
                count += 1
        results[key] = count
        print(key, count, flush=True)
    for italic, size in product((False, True), sizes):
        assert widths[italic, size, 400] < widths[italic, size, 700]
    assert set(results) == set(manifest)
    report = {
        "testedLocations": results,
        "coverage": points,
        "opticalPoints": sizes,
        "grades": GRADES,
    }
    (BUILD / "matrix.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
