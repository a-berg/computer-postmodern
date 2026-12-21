"""Measure grade, style selection and inline widths from Firefox output."""

from subprocess import run
from tempfile import TemporaryDirectory

import numpy as np
from check_candidate import HINT, ROOT
from PIL import Image


def check():
    target = HINT / "firefox.png"
    with TemporaryDirectory(dir=HINT) as profile:
        run(
            [
                "firefox",
                "--headless",
                "--no-remote",
                "--profile",
                profile,
                "--window-size",
                "1100,864",
                "--screenshot",
                target,
                (ROOT / "specimens/validation.html").as_uri(),
            ],
            timeout=90,
            check=True,
        )
    inspect_pixels(target)


def inspect_pixels(target):
    pixels = np.array(Image.open(target).convert("RGB"))
    scale = pixels.shape[1] // 1100
    assert scale >= 1 and pixels.shape == (864 * scale, 1100 * scale, 3)
    assert tuple(pixels[856 * scale, 976 * scale]) == (0, 128, 64), (
        "Check the paragraph report below the proof"
    )
    widths = []
    images = []
    for group in np.split(pixels, 6):
        edges = []
        coverage = []
        for row in np.split(group, 3):
            markers = np.flatnonzero(np.all(row[24 * scale] == [255, 0, 0], axis=1))
            assert len(markers) == 4 * scale, markers
            edges.append(int(markers[0]) / scale)
            coverage.append(int((255 - row[:, : markers[0], 0]).sum()))
        print(edges, coverage)
        assert len(set(edges)) == 1 and coverage[0] < coverage[1] < coverage[2]
        widths.append(edges[0])
        images.append(group)
    for i in [0, 3]:
        assert widths[i] < widths[i + 1] < widths[i + 2]
    for i in range(3):
        assert not np.array_equal(images[i], images[i + 3])


if __name__ == "__main__":
    check()
