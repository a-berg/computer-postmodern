"""Recheck new Latin pairs at maximum grade after spacing corrections."""

import json
from hashlib import sha256
from itertools import product

import uharfbuzz as hb
from check_latin import GRID, OUT, TAGS, target
from space_latin import adjustments, runs


def audit(tag):
    data = target(tag).read_bytes()
    font = hb.Font(hb.Face(data))
    text = runs()
    issues = []
    weights = (400, 475, 550, 625, 700)
    for s, w in product(GRID, weights):
        for a, b in adjustments(font, tag, s, w, text):
            issues.append([s, w, a, b])
    report = {
        "sha256": sha256(data).hexdigest(),
        "pairs": len(text.split()),
        "locations": len(GRID) * len(weights),
        "grade": 175,
        "issues": issues,
    }
    (OUT / f"{tag}-pairs.json").write_text(json.dumps(report, indent=2) + "\n")
    print(tag, len(issues), issues[:8], flush=True)
    if issues:
        raise ValueError("Unresolved Latin pair collisions")


if __name__ == "__main__":
    for tag in TAGS:
        audit(tag)
