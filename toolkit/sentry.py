"""Machined sentries. Profiles are in metres, +Z is the firing direction."""

import itertools
from math import cos, dist, sin, tau


def _shell(b, profile, colors, n, *, axis="y", power=1.0, bearing=0.0):
    """Sweep sections (station, offset, height, half-width, half-depth).

    Develop UVs by mean arc length along both directions. The
    return on a rolled lip can run backwards without reversing the UV chart.
    """
    rings = []
    for h, x, z, w, d in profile:
        row = []
        for i in range(n):
            a = tau * i / n
            u, v = sin(a), cos(a)
            u = x + w * (0 if abs(u) < 1e-8 else u * abs(u) ** (power - 1))
            v = z + d * (0 if abs(v) < 1e-8 else v * abs(v) ** (power - 1))
            if axis == "z":
                row.append((u, -v, h))
            elif axis == "x":
                row.append((h, -u, v))
            else:
                row.append((u * cos(bearing) + v * sin(bearing), h, v * cos(bearing) - u * sin(bearing)))
        rings.append(row)

    def distances(row):
        arc = [0.0]
        for p, q in itertools.pairwise(row):
            arc.append(arc[-1] + dist(p, q))
        return arc

    us = [distances(row + [row[0]]) for row in rings]
    vs = [distances(path) for path in zip(*rings)]
    # Shared columns keep the seam from shearing across a narrowing collar.
    u = [sum(col) / len(col) for col in zip(*us)]
    v = [sum(row) / len(row) for row in zip(*vs)]
    span = max(u[-1], v[-1])
    for k in range(len(rings) - 1):
        for j in range(n):
            ids = [(k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j)]
            points = [rings[i][l % n] for i, l in ids]
            uv = [(u[l] / span, v[i] / span) for i, l in ids]
            for ix in ((0, 1, 2), (0, 2, 3)):
                b._face([points[t] for t in ix], colors[k], [uv[t] for t in ix])
    for end in (0, -1):
        row = rings[end]
        center = tuple(sum(c) / n for c in zip(*row))
        a1, a2 = {"x": (1, 2), "y": (0, 2), "z": (0, 1)}[axis]
        scale = 0.48 / max(abs(p[j] - center[j]) for p in row for j in (a1, a2))
        uv = [(0.5 + scale * (p[a1] - center[a1]), 0.5 + scale * (p[a2] - center[a2])) for p in row]
        for j in range(n):
            a, c = (j - 1, j) if end else (j, j - 1)
            b._face((center, row[a], row[c]), colors[end], ((0.5, 0.5), uv[a], uv[c]))


def _turned(b, x, y, profile, colors, n):
    _shell(b, [(z, x, -y, r, r) for z, r in profile], colors, n, axis="z")


def _mount(b, spread, legs):
    # Continuous ground flange, tapered gearbox and recessed slew race.
    profile = [
        (0, 0.54),
        (0.07, 0.54),
        (0.12, 0.49),
        (0.16, 0.43),
        (0.51, 0.34),
        (0.64, 0.40),
        (0.71, 0.41),
        (0.74, 0.37),
        (0.79, 0.37),
        (0.81, 0.45),
        (0.88, 0.45),
        (0.92, 0.41),
        (0.98, 0.41),
    ]
    _shell(b, [(y, 0, 0, r, r) for y, r in profile], [0, 2, 1, 1, 2, 1, 2, 0, 2, 3, 2, 0], 16)
    for i in range(legs):
        a = tau * (i + 0.5) / legs
        # Each cast outrigger blends the hip and knee into a narrow web
        # above the rubber isolate. Pad and foot share the same footprint.
        _shell(
            b,
            [
                (0, 0, spread, 0.19, 0.25),
                (0.065, 0, spread, 0.19, 0.25),
                (0.10, 0, spread, 0.18, 0.22),
                (0.14, 0, spread - 0.015, 0.15, 0.17),
                (0.20, 0, spread - 0.04, 0.10, 0.13),
                (0.52, 0, 0.72, 0.135, 0.19),
                (0.60, 0, 0.61, 0.16, 0.27),
                (0.65, 0, 0.51, 0.16, 0.26),
                (0.70, 0, 0.46, 0.12, 0.21),
            ],
            [0, 2, 1, 0, 1, 2, 3, 1],
            8,
            power=0.56,
            bearing=a,
        )
        b.rod(
            (0.34 * sin(a), 0.26, 0.34 * cos(a)),
            ((spread - 0.12) * sin(a), 0.28, (spread - 0.12) * cos(a)),
            0.046,
            2,
            8,
        )


def _pod(b, y, w, power):
    # The bearing spans both the static race and the belly of the casting.
    _shell(
        b,
        [
            (0.94, 0, 0, 0.36, 0.36),
            (0.99, 0, 0, 0.39, 0.39),
            (1.055, 0, 0, 0.39, 0.39),
            (y - 0.17, 0, 0, 0.32, 0.32),
        ],
        [2, 1, 0],
        16,
    )
    _shell(
        b,
        [
            (-0.85, 0, -y, w * 0.62, 0.21),
            (-0.80, 0, -y, w * 0.8, 0.29),
            (-0.68, 0, -y, w, 0.36),
            (-0.58, 0, -y, w, 0.36),
            (-0.55, 0, -y, w * 0.95, 0.34),
            (-0.49, 0, -y, w * 0.95, 0.34),
            (-0.46, 0, -y, w, 0.36),
            (0.22, 0, -y, w, 0.33),
            (0.43, 0, -y, w * 0.88, 0.28),
            (0.48, 0, -y, w * 0.79, 0.23),
            (0.49, 0, -y, w * 0.72, 0.205),
        ],
        [0, 1, 2, 1, 0, 2, 1, 1, 2, 0],
        16,
        axis="z",
        power=power,
    )
    for side in (-1, 1):
        x = side * w
        # Recessed trunnion covers with flush hex retainers.
        for shape, colors, sides in (
            ([(-0.14, 0.24), (0.025, 0.24), (0.055, 0.21), (0.055, 0.16), (0.035, 0.14)], [0, 2, 1, 3], 12),
            ([(0.03, 0.092), (0.072, 0.092), (0.09, 0.07)], [0, 2], 6),
        ):
            rows = [(x + side * t, -y, -0.15, r, r) for t, r in shape]
            _shell(b, rows[::side], colors[::side], sides, axis="x")
        if b.style == "mecha_scifi":
            _shell(
                b,
                [
                    (z, side * 0.61, -y - 0.14, r, h)
                    for z, r, h in (
                        (-0.87, 0.10, 0.21),
                        (-0.72, 0.19, 0.31),
                        (-0.26, 0.19, 0.34),
                        (0.44, 0.15, 0.21),
                        (0.56, 0.09, 0.13),
                    )
                ],
                [2, 1, 2, 3],
                8,
                axis="z",
                power=0.38,
            )
    # Three different sighting assemblies, all seated into the hood.
    if b.style == "cyberpunk_neon":
        _shell(
            b,
            [
                (z, 0, -y - 0.25, r, h)
                for z, r, h in (
                    (-0.22, 0.39, 0.12),
                    (0.20, 0.48, 0.145),
                    (0.48, 0.42, 0.11),
                    (0.53, 0.40, 0.09),
                    (0.53, 0.33, 0.046),
                    (0.51, 0.32, 0.042),
                )
            ],
            [1, 0, 2, 0, 4],
            12,
            axis="z",
            power=0.36,
        )
    else:
        for x, r in [(0, 0.17)] if b.style == "realistic_industrial" else [(-0.14, 0.11), (0.14, 0.11)]:
            _turned(
                b,
                x,
                y + 0.37,
                [
                    (-0.23, r * 0.82),
                    (-0.18, r),
                    (0.28, r),
                    (0.34, r * 0.89),
                    (0.34, r * 0.68),
                    (0.30, r * 0.63),
                    (0.325, r * 0.46),
                ],
                [0, 1, 2, 0, 0, 4],
                14,
            )


def _barrels(b, y, spacing, length):
    for side in (-1, 1):
        x = side * spacing
        # Recoil sleeve, exposed slide, brake collar, rolled rim and blind bore.
        _turned(
            b,
            x,
            y,
            [
                (0.24, 0.12),
                (0.56, 0.14),
                (0.60, 0.14),
                (0.62, 0.12),
                (0.68, 0.12),
                (0.71, 0.14),
                (0.96, 0.13),
                (1.02, 0.10),
                (1.03, 0.072),
                (length - 0.23, 0.072),
                (length - 0.21, 0.103),
                (length - 0.03, 0.103),
                (length, 0.086),
                (length, 0.055),
                (length - 0.013, 0.048),
                (length - 0.19, 0.048),
            ],
            [0, 2, 1, 0, 2, 1, 3, 2, 0, 2, 1, 2, 2, 0, 0],
            12,
        )


def build(b):
    # Receiver centre, half-width, cross-section exponent, gun spacing, reach, stance.
    y, w, power, spacing, length, spread, legs = {
        "realistic_industrial": (1.38, 0.56, 0.59, 0.24, 1.78, 1.08, 3),
        "mecha_scifi": (1.49, 0.63, 0.40, 0.32, 1.58, 1.18, 4),
        "cyberpunk_neon": (1.34, 0.61, 0.35, 0.29, 1.96, 0.94, 3),
    }[b.style]
    _mount(b, spread, legs)
    with b.part("turret_head", pivot=(0.0, 0.98, 0.0)):
        _pod(b, y, w, power)
        with b.part("turret_barrels", pivot=(0.0, y, 0.42)):
            _barrels(b, y, spacing, length)
