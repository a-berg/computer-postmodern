"""Bundle one committed development tree and exactly its reviewed binaries."""

import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from check_candidate import BUILD, ROOT, artifacts, audit, sources


def git(*args):
    return check_output(["git", *args], cwd=ROOT)


def contents(revision):
    # The Git tree contains only project files. Never walk the local build tree.
    with ZipFile(BytesIO(git("archive", "--format=zip", revision))) as tree:
        files = {n: tree.read(n) for n in tree.namelist() if not n.endswith("/")}
    assert not any(n.startswith(("build/", "dist/")) for n in files)
    required = [
        "REVIEW.md",
        "CHANGELOG.md",
        "OFL.txt",
        "sources/upstream/amsfonts/OFL.txt",
        "sources/upstream/computer-modern/mf.zip",
        "specimens/validation.html",
        "experiments/latin/latin.pdf",
        "experiments/math-core/alphabets.pdf",
    ]
    for name in required:
        assert files[name], name
    manifest = json.loads(files["experiments/validation/candidate.json"])
    report = {}
    for path, style, var in artifacts():
        key = path.relative_to(BUILD).as_posix()
        report[key] = audit(path, style, var)
        assert not path.is_symlink() and path.resolve().is_relative_to(BUILD.resolve())
        data = path.read_bytes()
        assert sha256(data).hexdigest() == manifest[key]["sha256"], key
        files["build/" + key] = data
    assert report == manifest
    files["REVISION"] = (revision + "\n").encode()
    return files


def write(files, path):
    hashes = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    )
    with ZipFile(path, "w") as archive:
        for name, data in sorted({**files, "SHA256SUMS": hashes.encode()}.items()):
            info = ZipInfo(name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=6)


def verify(path):
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        listing = archive.namelist()
        assert len(set(listing)) == len(listing)
        expected = {}
        for line in archive.read("SHA256SUMS").decode().splitlines():
            digest, name = line.split("  ", 1)
            assert (
                name not in expected
                and not Path(name).is_absolute()
                and ".." not in Path(name).parts
            )
            expected[name] = digest
        assert set(listing) == set(expected) | {"SHA256SUMS"}
        for name, digest in expected.items():
            assert sha256(archive.read(name)).hexdigest() == digest, name
        return len(expected)


def main():
    from check_matrix import main as check_matrix

    sources()
    if git("status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("Commit tracked edits before assembling a review archive")
    revision = git("rev-parse", "HEAD").decode().strip()
    folder = ROOT / "dist"
    folder.mkdir(exist_ok=True)
    target = folder / f"ComputerPostmodern-development-{revision[:12]}.zip"
    check_matrix()
    assert (BUILD / "matrix.json").read_bytes() == git(
        "show", revision + ":experiments/validation/matrix.json"
    )
    files = contents(revision)
    with TemporaryDirectory(dir=folder) as temp:
        path = Path(temp) / target.name
        write(files, path)
        count = verify(path)
        path.replace(target)
    digest = sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_text(f"{digest}  {target.name}\n")
    print(target, count, digest)


if __name__ == "__main__":
    main()
