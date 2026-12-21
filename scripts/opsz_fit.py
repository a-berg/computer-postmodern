"""Match closed outlines and fit a shared quadratic subdivision."""

import itertools

import numpy as np
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen

N = 4096


def norm(v):
    return np.linalg.norm(v, axis=-1)


def samples(contour):
    points = []
    t = np.linspace(0, 1, 65)[1:, None]
    for op, args in contour.segments:
        if op in ("moveTo", "lineTo"):
            points.append(np.array(args[0]))
        elif op == "curveTo":
            a, b, c = np.array(args)
            points.extend(
                (1 - t) ** 3 * points[-1]
                + 3 * t * (1 - t) ** 2 * a
                + 3 * t * t * (1 - t) * b
                + t**3 * c
            )
        elif op == "qCurveTo":
            for a, b in decomposeQuadraticSegment(args):
                points.extend(
                    (1 - t) ** 2 * points[-1] + 2 * t * (1 - t) * a + t * t * b
                )
        elif op != "closePath":
            raise ValueError(op)
    p = np.array(points + points[:1])
    d = np.r_[0, norm(np.diff(p, axis=0)).cumsum()]
    x = np.arange(N) * d[-1] / N
    return np.stack([np.interp(x, d, u) for u in p.T], axis=1)


def unit(x):
    return x / np.maximum(norm(x)[..., None], 1e-10)


def match(rings, align=None):
    # Circular cross-correlation gives a common phase even for open bowls.
    xy = (rings - rings.min(axis=1, keepdims=True)) / np.ptp(
        rings, axis=1, keepdims=True
    )
    tangent = unit(np.roll(rings, -6, axis=1) - np.roll(rings, 6, axis=1))
    ft = np.fft.rfft(np.concatenate((xy, tangent * 0.16), axis=2), axis=1)
    reference = 5 if len(rings) > 5 else 0
    shifts = np.fft.irfft((ft * ft[reference].conj()).sum(axis=2), axis=1).argmax(axis=1)
    p = np.array([np.roll(r, -s, axis=0) for r, s in zip(rings, shifts)])
    if align is not None:
        return align(p)
    # Match the entire cyclic sequence of corners. Independent nearest
    # peaks can mistake opposite ends of a short serif for one another.
    incoming = unit(p - np.roll(p, 5, axis=1))
    outgoing = np.roll(incoming, -5, axis=1)
    turn = norm(incoming - outgoing)
    peaks = (
        (turn > 0.9)
        & (turn >= np.roll(turn, 1, axis=1))
        & (turn > np.roll(turn, -1, axis=1))
    )
    count = min(peaks.sum(axis=1))
    if not count:
        first = np.full(len(p), p[reference, :, 1].argmax())
        return p, [first, first + N]
    corners = []
    for mask, strength in zip(peaks, turn):
        candidates = np.flatnonzero(mask)
        corners.append(np.sort(candidates[np.argsort(strength[candidates])[-count:]]))
    ref = corners[reference]
    aligned = []
    for i, indices in enumerate(corners):

        def cost(idx, i=i):
            phase = ((idx - ref + N // 2) % N - N // 2) / N
            return np.sum(
                100 * phase**2
                + norm(incoming[i, idx] - incoming[reference, ref]) ** 2
                + norm(outgoing[i, idx] - outgoing[reference, ref]) ** 2
            )

        best = min((np.roll(indices, j) for j in range(count)), key=cost)
        aligned.append((best - best[0]) % N + best[0])
    anchors = list(np.array(aligned).T)
    return p, anchors + [anchors[0] + N]


def fit(contours, tolerance=0.55, align=None):
    p, anchors = match(np.array([samples(r) for r in contours]), align)
    pens = [RecordingPen() for _ in contours]
    writers = [ReverseContourPen(pen) for pen in pens]
    rows = np.arange(len(p))
    for pen, point in zip(writers, p[rows, anchors[0] % N]):
        pen.moveTo(tuple(map(float, point)))

    def section(lo, hi, closing):
        steps = max(6, min(256, int(max(hi - lo))))
        t = np.linspace(0, 1, steps + 1)[None, :, None]
        u = lo[:, None] + (hi - lo)[:, None] * t[:, :, 0]
        j = u.astype(int)
        frac = (u - j)[..., None]
        q = (1 - frac) * p[rows[:, None], j % N] + frac * p[rows[:, None], (j + 1) % N]
        a, b = q[:, :1], q[:, -1:]
        straight = norm(q - ((1 - t) * a + t * b)).max() <= tolerance
        base = (1 - t) ** 2 * a + t * t * b
        w = 2 * t * (1 - t)
        ctrl = ((q - base) * w).sum(axis=1, keepdims=True) / (w * w).sum()
        err = norm(q - base - w * ctrl)
        if not straight and err.max() > tolerance and min(hi - lo) > 2:
            f = np.clip(err.max(axis=0).argmax() / steps, 0.17, 0.83)
            mid = lo + np.clip(np.rint((hi - lo) * f).astype(int), 1, hi - lo - 1)
            section(lo, mid, False)
            section(mid, hi, closing)
        else:
            for pen, c, end in zip(writers, ctrl[:, 0], b[:, 0]):
                if not straight:
                    pen.qCurveTo(tuple(map(float, c)), tuple(map(float, end)))
                elif not closing:
                    pen.lineTo(tuple(map(float, end)))

    for lo, hi in itertools.pairwise(anchors):
        section(lo, hi, hi is anchors[-1])
    for pen in writers:
        pen.closePath()
    return pens


def compatible(paths, char, align=None):
    def ordered(path):
        rings = [r for r in path.contours if r.area > (40 if char == "y" else 2)]
        if char in ("ae", "oe", "ffl", "“", "”", "%", "\u0308"):
            # Equal-sized marks or counters can exchange area order.
            return sorted(rings, key=lambda r: r.bounds[0])
        return sorted(rings, key=lambda r: r.bounds[1] if char in (":", "=") else -r.area)

    contours = [ordered(path) for path in paths]
    output = [RecordingPen() for _ in paths]
    for group in zip(*contours, strict=True):
        for pen, recording in zip(output, fit(group, align=align)):
            recording.replay(pen)
    return output
