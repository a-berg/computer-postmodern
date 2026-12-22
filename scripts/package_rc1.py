"""Pack only private RC1 outputs and the corresponding committed sources."""

import json
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from package_review import git, verify, write
from rc1 import BUILD, OUT, ROOT, sources


def collect(revision):
    files = {
        "REVISION": (revision + "\n").encode(),
        "Source.zip": git("archive", "--format=zip", revision),
    }
    for key in (
        "OFL.txt",
        "CHANGELOG.md",
        "sources/upstream/amsfonts/OFL.txt",
        *[
            f"sources/upstream/{folder}/PROVENANCE.md"
            for folder in ("computer-modern", "amsfonts", "metapost")
        ],
    ):
        files[key] = (ROOT / key).read_bytes()
    files["README.md"] = (ROOT / "experiments/rc1/README.md").read_bytes()
    for name in ("fonts.json", "Latin-RC1.pdf"):
        files[name] = (OUT / name).read_bytes()
        assert files[name] == (ROOT / "experiments/rc1" / name).read_bytes()
    fonts = json.loads(files["fonts.json"])
    assert len(fonts) == 15
    for name, record in fonts.items():
        data = (OUT / name).read_bytes()
        assert sha256(data).hexdigest() == record["sha256"]
        files[name] = data
    for name in ("Web.html", "Web.png", "Readers/index.html"):
        files[name] = (OUT / name).read_bytes()
    for lang in json.loads((ROOT / "docs/data/languages.json").read_text()):
        key = f"Readers/{lang}.html"
        files[key] = (OUT / key).read_bytes()
        data = json.loads(
            files[key].decode().split("const data=", 1)[1].split(";\nconst el=", 1)[0]
        )
        assert data["tag"] == lang and not data["pilot"]
        for info in data["fonts"].values():
            assert (
                b64decode(info["bytes"], validate=True)
                == files["Fonts/Variable/" + info["file"]]
            )
    for g in (0, 140):
        for name in ("sample.tex", "sample.typ", "lua.pdf", "typst.pdf"):
            key = f"Examples/G{g}/{name}"
            files[key] = (OUT / key).read_bytes()
    for path in [
        BUILD / "latin" / f"{tag}-{kind}.json"
        for tag in ("Regular", "Italic")
        for kind in ("audit", "pairs")
    ] + [BUILD / "matrix.json", BUILD / "delivery.json"]:
        folder = "latin" if path.parent.name == "latin" else "validation"
        assert (
            path.read_bytes()
            == (ROOT / "experiments" / folder / path.name).read_bytes()
        )
        files["QA/" + path.name] = path.read_bytes()
    return files


def main():
    sources()
    assert not git("status", "--porcelain", "--untracked-files=no")
    revision = git("rev-parse", "HEAD").decode().strip()
    files = collect(revision)
    target = ROOT / "dist" / f"ComputerPostmodern-1.0-RC1-{revision[:12]}.zip"
    target.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        path = Path(tmp) / target.name
        write(files, path)
        count = verify(path)
        path.replace(target)
    digest = sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_text(f"{digest}  {target.name}\n")
    print(target, count, digest)


if __name__ == "__main__":
    main()
