"""Promote only approved RC1 binaries and package the final, verified family."""

import json
import os
from hashlib import sha256

from check_rc1 import installation, mixed, web
from package_review import git, write
from package_review import verify as verify_archive
from rc1 import BUILD, ROOT, relabel, verify
from rc1 import OUT as RC
from rc1_readers import proof

OUT = BUILD / "release-1.0"
TEXT = "Computer Postmodern"
MATH = TEXT + " Math"


def stage():
    rows = {}
    approved = json.loads((ROOT / "experiments/rc1/fonts.json").read_text())
    for key, row in approved.items():
        src = BUILD / row["source"]
        assert sha256(src.read_bytes()).hexdigest() == row["sourceSHA256"]
        assert sha256((RC / key).read_bytes()).hexdigest() == row["sha256"]
        family = row["family"].replace(" RC1", "").replace("CPM Math", MATH)
        name = key.replace("RC1", "").replace("CPMMath", "ComputerPostmodernMath")
        dest = OUT / name
        ps = relabel(src, dest, family, "1.000", "")
        verify(RC / key, dest, ps, "1.000")
        rows[name] = dict(
            row,
            family=family,
            postscript=ps,
            sha256=sha256(dest.read_bytes()).hexdigest(),
        )
    assert len(rows) == 15 and len({r["postscript"] for r in rows.values()}) == 13
    (OUT / "fonts.json").write_text(json.dumps(rows, indent=2) + "\n")
    return rows


def main():
    if not __debug__:
        raise RuntimeError("Release checks require assertions")
    os.environ.update(SOURCE_DATE_EPOCH="1704067200", FORCE_SOURCE_DATE="1")
    rows = stage()
    installation(rows, OUT)
    mixed(OUT, TEXT, MATH)
    web(OUT, "ComputerPostmodern")
    proof(
        {
            tag: OUT / f"Fonts/Variable/ComputerPostmodern-{tag}.ttf"
            for tag in ("Regular", "Italic")
        },
        OUT / "Latin.pdf",
        "1.0",
    )
    names = [*rows, "fonts.json", "Web.html", "Latin.pdf"]
    for grade in ("G0", "G140"):
        names.extend(
            f"Examples/{grade}/{file}"
            for file in ("sample.typ", "sample.tex", "lua.pdf", "typst.pdf")
        )
    files = {name: (OUT / name).read_bytes() for name in names}
    files["REVISION"] = git("rev-parse", "HEAD")
    files["README.md"] = (ROOT / "docs/release-1.0.md").read_bytes()
    for name in (
        "OFL.txt",
        "CHANGELOG.md",
        "sources/upstream/amsfonts/OFL.txt",
        *(
            f"sources/upstream/{folder}/PROVENANCE.md"
            for folder in ("computer-modern", "metapost", "amsfonts")
        ),
    ):
        files[name] = (ROOT / name).read_bytes()
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    archive = dist / "ComputerPostmodern-1.0.zip"
    write(files, archive)
    assert verify_archive(archive) == len(files)
    digest = sha256(archive.read_bytes()).hexdigest()
    (dist / "ComputerPostmodern-1.0-SHA256SUMS.txt").write_text(
        f"{digest}  {archive.name}\n"
    )
    print(digest, archive)


if __name__ == "__main__":
    main()
