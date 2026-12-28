"""36 mm horizontal filmback. One action axis, continuous world coordinates."""

from dataclasses import dataclass
from math import sin, cos, pi, exp

import numpy as np
from rig import point

LENSES = (18, 24, 35, 50, 85, 135)
CUTS = {
    1: (0, 240),
    2: (0, 240),
    3: (0, 240),
    4: (0, 72, 141, 207, 240),
    5: (0, 36, 82, 120, 158, 176, 240, 278, 360),
}


def ease(x):
    u = max(0.0, min(1.0, x))
    return u * u * (3 - 2 * u)


@dataclass
class Camera:
    eye: np.ndarray
    target: np.ndarray
    lens: int
    aperture: float
    focus_shift: float = 0.0

    def __post_init__(self):
        if self.lens not in LENSES:
            raise ValueError("Unsupported prime")
        # Move focus down the original ray. Eye and framing stay fixed.
        ray = self.target - self.eye
        self.target = self.target + ray / np.linalg.norm(ray) * self.focus_shift


def camera(n, t, c, tr):
    cuts = CUTS[n]
    i = min(len(cuts) - 2, np.searchsorted(cuts, t * 24 + 1e-6, side="right") - 1)
    u = ease((t * 24 - cuts[i]) / (cuts[i + 1] - cuts[i]))
    z = c.get("z", 0.0)
    if n in (1, 2):
        # Tracking truck, changing into a three-quarter view as he stops.
        a = (1.04 - 0.56 * ease((t - 5.6) / 4.4)) if n == 1 else (1.27 - 0.29 * u)
        distance = (5.69 - 0.43 * u) if n == 1 else (4.25 - 0.45 * u)
        subject = np.array([0.0, 0.835, z + 0.135 * sin(pi * u)])
        return Camera(
            subject + [distance * sin(a), 0.32 - 0.28 * u, distance * cos(a)],
            subject,
            50 if n == 1 else 35,
            1.3,
        )
    if n == 3:
        head = point(tr["head"], [0, 1.494, 0.115])
        # Resist body sway; the eye follows a point close to the listening partner.
        target = 0.66 * head + 0.34 * np.array([0, 1.49, 0.122])
        return Camera(
            np.array([0.246 - 0.31 * u, 1.513, 2.129 - 0.441 * u]),
            target,
            85,
            8.0,
            0.12 * (1.0 - ease(t / 1.6)),
        )
    if n == 4:
        if i == 0:
            eye = [1.38 - 1.92 * u, 1.58 - 0.74 * u, 5.63 - 0.65 * u]
            target = [0, 1.106, 0]
            lens = 35
        elif i == 1:
            eye = [-2.93 + 0.76 * u, 1.42 + 0.46 * u, 3.08 + 0.16 * u]
            target = [0.11, 1.01, 0]
            lens = 24
        elif i == 2:
            eye = [1.01 - 1.28 * u, 0.642 + 0.39 * u, 5.24 - 0.43 * u]
            target = [0, 1.123, 0]
            lens = 35
        else:
            eye = [-0.44 - 0.81 * u, 0.95 + 1.05 * u, 5.12 + 1.05 * u]
            target = [0, 0.94, 0]
            lens = 35
        kick = sum(
            exp(-(((t - hit - 0.055) / 0.132) ** 2)) for hit in (2.25, 5.0, 7.75)
        )
        return Camera(
            np.array(eye)
            + kick * np.array([0.021 * sin(55 * t), 0.031 * cos(48 * t), 0.074]),
            np.array(target),
            lens,
            1.8,
        )
    # Test 05 keeps the cut frames of the V1 pilot.
    if i == 0:
        eye, target, lens = (
            [0.16, 2.43 - 0.88 * u, 4.53 - 0.74 * u],
            [0, 1.1, -0.95],
            18,
        )
    elif i in (1, 3):
        x = c["x"]
        side = np.sign(x)
        head = point(tr["head"], [0, 1.46, 0.072])
        target = head - [side * 0.112, 0.093, 0]
        eye = target + [-side * (1.95 - 0.49 * u), 0.12 - 0.2 * u, 1.39 - 0.19 * u]
        lens = 50
    elif i in (2, 5):
        x = c["x"]
        side = np.sign(x)
        target = np.array([x - side * 0.272, 1.24 + 0.17 * u, 0])
        eye = target + [-side * 0.91, 0.23 - 0.45 * u, 4.15 - 0.44 * u]
        lens = 35
    elif i == 4:
        target = point(tr["head"], [0, 1.471, 0.115])
        eye = target + [1.77, -0.13, 1.88 - 0.22 * u]
        lens = 135
    elif i == 6:
        eye, target, lens = (
            [-0.43 + 0.82 * u, 1.21 + 0.94 * u, 4.01 - 0.51 * u],
            [0, 1.72, -1.15],
            24,
        )
    else:
        eye, target, lens = (
            [0.58 - 0.98 * u, 0.84 + 0.42 * u, 5.43 - 0.93 * u],
            [0, 1.11, 0],
            35,
        )
    return Camera(np.asarray(eye), np.asarray(target), lens, 4 if lens >= 50 else 0.91)
