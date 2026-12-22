"""Stage a private 1.0 RC1 without modifying the audited development fonts."""

import json
from hashlib import sha256

from check_candidate import BUILD, MATH, ROOT, artifacts, audit, sources
from fontTools.ttLib import TTFont

OUT = BUILD / "rc1"
FONTS = OUT / "Fonts"
FAMILY = "Computer Postmodern RC1"
MATH_FAMILY = "CPM Math RC1"
VERSION = "0.991"


def identify(src, style, variable):
    if src.parent == MATH:
        family = f"{MATH_FAMILY} {style}"
        return family, FONTS / "Math" / (family.replace(" ", "") + ".ttf")
    group = (
        "Web" if src.suffix == ".woff2" else "Variable" if variable else src.parent.name
    )
    family = FAMILY if variable else FAMILY + " " + group
    return family, FONTS / group / (family.replace(" ", "") + "-" + style + src.suffix)


def relabel(src, dest, family, revision=VERSION, label="; 1.0 RC1"):
    dest.parent.mkdir(parents=True, exist_ok=True)
    f = TTFont(src, recalcTimestamp=False, recalcBBoxes=False)
    names = f["name"]
    style = names.getDebugName(2)
    ps = (family + "-" + style).replace(" ", "")
    post = names.getDebugName(5).partition(";")[2]
    version = "Version " + revision + label + (";" + post if post else "")
    for i, value in {
        1: family,
        3: revision + ";" + ps,
        4: family + " " + style,
        5: version,
        6: ps,
        16: family,
    }.items():
        names.removeNames(nameID=i)
        names.setName(value, i, 3, 1, 1033)
    f["head"].fontRevision = float(revision)
    f.save(dest)
    return ps


def verify(src, dest, ps, revision=VERSION):
    a = TTFont(src, recalcTimestamp=False)
    b = TTFont(dest, recalcTimestamp=False, checkChecksums=2)
    assert a.keys() == b.keys()
    for tag in a.reader.keys():  # noqa: SIM118 (SFNTReader has no key iterator)
        if tag in ("name", "head"):
            continue
        assert a.getTableData(tag) == b.getTableData(tag), (dest, tag)
    assert (
        a.getTableData("head")[:4] + a.getTableData("head")[12:]
        == b.getTableData("head")[:4] + b.getTableData("head")[12:]
    )
    assert abs(b["head"].fontRevision - float(revision)) < 0.00001
    assert b["name"].getDebugName(6) == ps
    for i in (0, 2, 13, 14, 17):
        assert a["name"].getDebugName(i) == b["name"].getDebugName(i)


def stage():
    sources()
    OUT.mkdir(exist_ok=True)
    expected = json.loads((ROOT / "experiments/validation/candidate.json").read_text())
    rows = {}
    installed = set()
    for src, style, variable in artifacts():
        k = src.relative_to(BUILD).as_posix()
        assert audit(src, style, variable) == expected[k], k
        family, dest = identify(src, style, variable)
        ps = relabel(src, dest, family)
        verify(src, dest, ps)
        if dest.suffix == ".ttf":
            assert ps not in installed
            installed.add(ps)
        rows[dest.relative_to(OUT).as_posix()] = {
            "family": family,
            "postscript": ps,
            "sha256": sha256(dest.read_bytes()).hexdigest(),
            "source": k,
            "sourceSHA256": expected[k]["sha256"],
        }
    assert len(installed) == 13 and len(rows) == 15
    assert set(FONTS.rglob("*.ttf")) | set(FONTS.rglob("*.woff2")) == {
        OUT / name for name in rows
    }
    (OUT / "fonts.json").write_text(json.dumps(rows, indent=2) + "\n")
    print(len(rows), "RC1 files verified")


if __name__ == "__main__":
    stage()
