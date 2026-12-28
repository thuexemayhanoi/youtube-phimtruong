"""Animation channels. Angles in degrees. Contact tracks are absolute world anchors."""

import numpy as np
from math import sin, cos, pi, sqrt, floor
from rig import angles


def ease(a):
    a = min(1, max(a, 0))
    return a * a * (3 - 2 * a)


def mix(a, b, u):
    return {
        k: np.asarray(a.get(k, 0)) * (1 - u) + np.asarray(b.get(k, 0)) * u
        for k in a.keys() | b.keys()
    }


def curve(keys, t):
    if t <= keys[0][0]:
        return keys[0][1].copy()
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b:
            return mix(p, q, ease((t - a) / (b - a)))
    return keys[-1][1].copy()


REST = {
    "l-wrist": [0.065, -0.445, 0.115],
    "r-wrist": [0.065, -0.445, 0.115],
    "l-grip": 0.19,
    "r-grip": 0.19,
    "l-foot": [0.125, 0.067, 0],
    "r-foot": [-0.125, 0.067, 0],
    "l-turn": 5,
    "r-turn": -5,
}


def alive(c, t):
    c = c.copy()
    for k, val in {
        "blink": max(0, 1 - abs((t + 0.94) % 3.17 - 0.11) / 0.106),
        "twist": 1.2 * sin(2 * t),
        "nod": 1.25 * sin(t * 2.7),
        "look": 2 * sin(t * 1.6),
        "gaze": 3 * sin(t * 4),
        "bend": 0.65 * sin(3 * t),
    }.items():
        c[k] = min(1, c.get(k, 0) + val) if k == "blink" else c.get(k, 0) + val
    return c


def stride(t, steps=8, pace=0.52, length=0.40, rise=0, run=False, side=0):
    """Alternate feet to fixed footprints, include entry & exit from rest.
    Steps are indexed by tread; advance after takeoff, arrive before loading."""
    q = np.clip(t / pace, 0, steps)
    i = min(steps - 1, floor(q))
    u = q - i
    beat = pi * q
    z = length * (
        max(0, q - 0.5) if 0.5 < q < steps - 0.5 else (0 if q <= 0.5 else steps - 1)
    )
    # C1 integration of the start and stop ramps.
    if q < 1:
        z = length * q * q / 2
    if q > steps - 1:
        z = length * (steps - 1 - (steps - q) ** 2 / 2)
    c = REST.copy()
    foots = []
    for s, k in ((1, "l-"), (-1, "r-")):
        swing = (i % 2 == 0) == (s == 1)
        old = max(0, i - 1) if swing else i
        new = min(steps - 1, i + 1) if swing else i
        contact = ease((u - 0.14) / 0.82) if rise >= 0 else ease(u / 0.82)
        if run:
            contact = ease(u)
        d = old + (new - old) * contact
        h = rise * (
            old + (new - old) * ease(u * 1.65 if rise > 0 else (u - 0.394) * 1.65)
        )
        if swing:
            h += (0.175 if run else 0.094) * sin(pi * u) ** 2
        if run and not swing:
            h += 0.048 * max(0, (u - 0.65) / 0.35) ** 2 * min(1, steps - q)
        anchor = np.array([s * 0.125 + side * d, 0.067 + h, length * d])
        c[k + "foot"] = anchor
        c[k + "toe"] = (
            (19 if run else 9) * sin(2 * pi * u) * sin(pi * u) ** 2 if swing else 0
        )
        foots.append(anchor)
        arm = s * cos(beat) * min(1, q * 2, (steps - q) * 2)
        c[k + "wrist"] = (
            [0.057, -0.17 + 0.15 * arm, 0.30 + 0.13 * arm]
            if run
            else [0.07, -0.413 + 0.041 * arm, 0.10 + 0.218 * arm]
        )
        c[k + "grip"] = 0.68 if run else 0.25
    gain = min(1, q * 2, (steps - q) * 2)
    x = side * (z / length if length else q) + (-0.038 if not run else -0.016) * sin(
        beat
    )
    y = (
        0.825
        + rise * (z / length if length else q)
        + gain * (0.011 - 0.023 * cos(2 * beat))
    )
    if run:
        y += gain * (0.018 + 0.049 * cos(2 * beat))
    for s, foot in zip([1, -1], foots):
        ceiling = foot[1] + sqrt(
            max(
                0,
                0.786**2 - (x + s * 0.102 - foot[0]) ** 2 - (z - 0.0104 - foot[2]) ** 2,
            )
        )
        if not run:
            y = min(y, ceiling)
        elif y > ceiling:
            foot[1] += y - ceiling
    c.update(
        x=x,
        y=y - 0.825,
        z=z,
        bend=(14 if run else 5) * gain,
        twist=-gain * cos(beat) * 10,
        lean=2 * sin(beat),
        nod=-gain * 4,
    )
    return c


def turn(u, deg=95):
    c = REST.copy()
    c["yaw"] = deg * ease(u)
    c["look"] = deg * 0.32 * sin(2 * pi * u)
    c["twist"] = deg * 0.14 * sin(2 * pi * u)
    for s, k in ((1, "l-"), (-1, "r-")):
        p = ease(2 * u - (s * deg > 0))
        c[k + "foot"] = angles(0, deg * p) @ [s * 0.125, 0.067 + 0.082 * sin(pi * p), 0]
        c[k + "turn"] = deg * p + 5 * s
    return c


def sit(u):
    p = ease(u)
    return dict(
        REST,
        y=-0.318 * p,
        z=-0.333 * p,
        bend=32 * sin(pi * p) + 6 * p,
        nod=-18 * sin(pi * p),
        **{
            k
            + "-wrist": [
                0.065,
                -0.445 + 0.135 * p,
                0.115 + 0.263 * p + 0.148 * sin(pi * p),
            ]
            for k in "lr"
        }
    )


def leap(u, height=0.30, travel=0.52):
    # 9.81 m/s², with a compression and recovery on either side
    air = sqrt(8 * height / 9.81)
    p = max(0, min(1, u))
    jump = 4 * height * p * (1 - p)
    squash = -0.203 * (
        ease(2 * (u + 1)) * (1 - ease(2 * (u + 0.5)))
        + ease((u - 1) * 3) * (1 - ease((u - 1.333) * 1.5))
    )
    c = dict(REST, y=jump + squash, z=travel * p, bend=-squash * 130)
    for s, k in [(1, "l-"), (-1, "r-")]:
        c[k + "foot"] = [
            s * 0.125,
            0.067 + jump * (1.26 + 0.21 * s),
            travel * p + jump * s * 0.5,
        ]
        c[k + "wrist"] = [0.12, -0.414 + jump * 1.9, 0.12 + squash * 1.32 + jump * 0.51]
    return c
