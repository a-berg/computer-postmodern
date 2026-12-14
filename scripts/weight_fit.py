"""Align differently bracketed CM contours with a monotone, bounded warp."""

import itertools

import numpy as np
from opsz_fit import N, norm, unit


def landmarks(p):
    # A cyclic global shift has already been applied. Align local directions
    # to the Roman 10 reference, limiting slope to avoid collapsed intervals.
    ref = 5
    xy = (p - p.min(axis=1, keepdims=True)) / np.ptp(p, axis=1, keepdims=True)
    tang = unit(np.roll(p, -12, axis=1) - np.roll(p, 12, axis=1))
    # Cut at the centre of a smooth interval, away from sharp corners.
    step = 8
    length = N // step
    band = 72
    cut = int(np.argmin(norm(tang - np.roll(tang, 45, axis=1)).sum(axis=0)))
    features = np.concatenate([xy, tang * 0.16], axis=2)
    offsets = np.arange(-band, band + 1)
    rows = np.arange(len(p))[:, None]
    history = []
    prev = np.zeros((len(p), len(offsets)))
    prev2 = prev.copy()
    for i in range(-band, length + band + 1):
        centre = (cut + i * step) % N
        cost = (
            (features[:, (centre + step * offsets) % N] - features[ref, centre]) ** 2
        ).sum(axis=2)
        left = np.roll(prev, 1, axis=1) + 0.0004
        right = np.roll(prev2, -1, axis=1) + 0.0004
        left[:, 0] = right[:, -1] = np.inf
        moves = np.stack([prev, left, right])
        history.append(moves.argmin(axis=0))
        prev2, prev = prev, cost + moves.min(axis=0)
    # Backtrack 1:1, 1:2 or 2:1 steps and interpolate skipped reference samples.
    mapping = []
    for row, end in enumerate(prev.argmin(axis=1)):
        i = length + band
        x, y = [], []
        while i >= -band:
            x.append(cut + i * step)
            y.append(cut + (i + end - band) * step)
            move = history[i + band][row, end]
            i -= 2 if move == 2 else 1
            end += int(move == 2) - int(move == 1)
        mapping.append(np.interp(np.arange(N) + cut, x[::-1], y[::-1]))
    mapping = np.array(mapping)
    incoming = unit(p - np.roll(p, 5, axis=1))
    outgoing = np.roll(incoming, -5, axis=1)
    turn = norm(incoming - outgoing)
    peaks = np.flatnonzero(
        (turn[ref] > 0.8)
        & (turn[ref] >= np.roll(turn[ref], 1))
        & (turn[ref] > np.roll(turn[ref], -1))
    )
    anchors = []
    for t in sorted((peaks - cut) % N):
        target = (t + cut) % N
        center = np.rint(mapping[:, t]).astype(int)
        indices = center[:, None] + np.arange(-20, 21)
        cost = (
            norm(incoming[rows, indices % N] - incoming[ref, target])
            + norm(outgoing[rows, indices % N] - outgoing[ref, target])
            + 0.035 * abs(indices - center[:, None])
        )
        anchors.append((t, center + cost.argmin(axis=1) - 20))
    if not anchors:
        return p, [
            np.rint(mapping[:, 0]).astype(int),
            np.rint(mapping[:, 0]).astype(int) + N,
        ]
    first = anchors[0]
    anchors.append((first[0] + N, first[1] + N))
    result = []
    for (a, start), (b, end) in itertools.pairwise(anchors):
        if np.min(end - start) < 3:
            raise ValueError((a, b, end - start))
        result.append(start)
        for t in np.arange(a + 110, b - 70, 110):
            mid = np.rint(mapping[:, t % N]).astype(int) + (t // N) * N
            if np.min(mid - result[-1]) > 25 and np.min(end - mid) > 25:
                result.append(mid)
    return p, result + [first[1] + N]
