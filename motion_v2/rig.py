"""Metric Y-up, +Z forward, anatomical left is +X. Absolute FK matrices
map bind positions to posed positions. IK uses a projected pole vector."""

from pathlib import Path
import numpy as np
from math import sin, cos, radians, sqrt

DATA = np.load(Path(__file__).with_name("actor.npz"))
J = dict(zip(DATA["joints"], DATA["points"]))
BONES = list(DATA["bones"])
V = DATA["vertices"]
TRI = DATA["tri"]
DELTA = DATA["delta"]
SHAPES = list(DATA["shapes"])
WEIGHTS = DATA["weights"]
I = np.eye(3)


def unit(v):
    return v / max(1e-10, sqrt(v @ v))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return np.array([y * w - z * v, z * u - x * w, x * v - y * u])


def rotate(axis, deg):
    x, y, z = unit(np.asarray(axis, dtype=float))
    a = radians(deg)
    c = cos(a)
    s = sin(a)
    d = 1 - c
    return np.array(
        [
            [c + x * x * d, x * y * d - z * s, x * z * d + y * s],
            [y * x * d + z * s, c + y * y * d, y * z * d - x * s],
            [z * x * d - y * s, z * y * d + x * s, c + z * z * d],
        ]
    )


def angles(pitch=0, yaw=0, roll=0):
    return rotate(I[1], yaw) @ rotate(I[0], pitch) @ rotate(I[2], roll)


def align(a, b):
    a, b = unit(a), unit(b)
    axis = cross(a, b)
    if axis @ axis < 1e-12:
        return I if a @ b > 0 else rotate(cross(a, I[np.argmin(abs(a))]), 180)
    return rotate(axis, np.degrees(np.arccos(np.clip(a @ b, -1, 1))))


def frame(axis, pole):
    y = unit(axis)
    x = unit(cross(y, pole))
    if x @ x < 0.99:
        x = unit(cross(y, I[np.argmin(abs(y))]))
    return np.column_stack([x, y, cross(x, y)])


def ik(start, target, pole, a, b):
    d = target - start
    length = sqrt(d @ d)
    u = unit(d) if length > 1e-8 else I[2]
    reach = min(a + b - 0.00001, max(abs(a - b) + 0.00001, length))
    bend = frame(u, pole)[:, 2]
    along = (a * a - b * b + reach * reach) / (2 * reach)
    return (
        start + along * u + sqrt(max(0, a * a - along * along)) * bend,
        start + reach * u,
    )


def fk(parent, bind, rotation):
    """Compose local rotations around bind joint."""
    r, t = parent
    return r @ rotation, t + r @ (bind - rotation @ bind)


def point(transform, p):
    r, t = transform
    return r @ p + t


def solve(c):
    out = {}

    def add(k, p, r):
        out[k] = (r, p - r @ J[k])

    base = angles(0, c.get("yaw", 0))
    add("pelvis", np.array([c.get("x", 0), 0.825 + c.get("y", 0), c.get("z", 0)]), base)
    out["spine-3"] = fk(
        out["pelvis"],
        J["spine-3"],
        angles(c.get("bend", 0), c.get("twist", 0), c.get("lean", 0)),
    )
    neck = angles(
        c.get("nod", 0) * 0.35, c.get("look", 0) * 0.35, c.get("tilt", 0) * 0.35
    )
    out["neck"] = fk(out["spine-3"], J["neck"], neck)
    out["head"] = fk(
        out["neck"],
        J["head"],
        angles(
            c.get("nod", 0) * 0.65, c.get("look", 0) * 0.65, c.get("tilt", 0) * 0.65
        ),
    )
    # Separate crossing wrists along depth, without changing the shoulder span.
    # The offset is symmetric, continuous and confined to a close pass.
    left = np.asarray(c.get("l-wrist", [0.065, -0.445, 0.115]))
    right = np.asarray(c.get("r-wrist", [0.065, -0.445, 0.115]))
    dx = J["l-shoulder"][0] - J["r-shoulder"][0] + left[0] + right[0]
    proximity = dx * dx + (left[1] - right[1]) ** 2
    clearance = (
        0.046
        * max(0, 1 - proximity / 0.0144) ** 2
        * max(0, 1 - ((left[2] - right[2]) / 0.075) ** 2) ** 2
    )
    for side, s in [("l", 1), ("r", -1)]:
        k = side + "-"
        for leg in [True, False]:
            a, b, d = [
                k + x
                for x in (
                    ["upper-leg", "knee", "ankle"]
                    if leg
                    else ["shoulder", "elbow", "hand"]
                )
            ]
            parent = out["pelvis" if leg else "spine-3"]
            r = parent[0]
            start = point(parent, J[a])
            u, v = J[b] - J[a], J[d] - J[b]
            if leg:
                target = np.asarray(c.get(k + "foot", [s * 0.125, 0.067, 0]), float)
                pole = base @ np.array([s * 0.14, 0, 1])
                if k + "foot" not in c:
                    target = base @ target + [c.get("x", 0), 0, c.get("z", 0)]
            else:
                target = start + r @ (
                    np.asarray(c.get(k + "wrist", [0.065, -0.445, 0.115])) * [s, 1, 1]
                )
                target += s * clearance * r[:, 2]
                # A raised hand passes close to the negative of a fixed pole.
                # Relax the backward component as the arm rises.
                lift = 0.5 + 0.5 * np.tanh(9 * (c.get(k + "wrist", [0, 0])[1] - 0.02))
                pole = r @ np.array(
                    [s * c.get(k + "flare", 0.76), -1, -0.92 + lift * 0.89]
                )
            mid, end = ik(start, target, pole, np.linalg.norm(u), np.linalg.norm(v))
            if leg:
                upper = align(r @ u, mid - start) @ r
                lower = align(r @ v, end - mid) @ r
                distal = angles(
                    c.get(k + "toe", 0), c.get(k + "turn", c.get("yaw", 0) + s * 5)
                )
            else:
                # Match the flexion plane of the bind elbow to that of the posed arm.
                bindpole = -v
                upper = frame(mid - start, mid - end) @ frame(u, bindpole).T
                # Use the same bend plane for both segments. Reprojecting
                # the pole onto each segment flips roll when it passes the pole.
                lower = frame(end - mid, mid - start) @ frame(v, u).T
                distal = lower @ angles(
                    0, c.get(k + "roll", 0) * s, c.get(k + "flex", 0) * s
                )
                if k + "shaft" in c:
                    across = J[k + "finger-2-1"] - J[k + "finger-5-1"]
                    palm = J[k + "finger-3-1"] - J[k + "hand"]
                    distal = frame(c[k + "shaft"], end - mid) @ frame(across, palm).T
            add(a, start, upper)
            add(b, mid, lower)
            add(d, end, distal)
        for digit in range(1, 6):
            chain = out[k + "hand"]
            curl = c.get(k + "grip", 0.19)
            if digit == 2:
                curl = c.get(k + "index", curl)
            for segment in range(1, 4):
                key = k + f"finger-{digit}-{segment}"
                axis = [-0.75, s * 0.35, -s * 0.5] if digit == 1 else [0, s * 0.36, -s]
                if k + "shaft" in c:
                    if digit > 1:
                        axis = -s * (J[k + "finger-2-1"] - J[k + "finger-5-1"])
                    else:
                        axis = [-0.92, -s * 0.25, s * 0.15]
                        curl *= 0.69
                chain = fk(
                    chain,
                    J[key],
                    rotate(
                        axis,
                        curl * ((32 if digit == 1 else 68) if segment != 2 else 84),
                    ),
                )
                out[key] = chain
    return out


def expression(c):
    blend = {}
    for name, ch in [
        ("open", "jaw"),
        ("pursing", "round"),
        ("compression", "press"),
        ("corner-puller", "smile"),
        ("depression", "frown"),
        ("retraction", "wide"),
        ("upward-retraction", "snarl"),
    ]:
        blend["mouth-" + name] = c.get(ch, 0)
    for side in ["left", "right"]:
        k = side[0] + "-"
        brow = c.get("brow", 0) + c.get(k + "brow", 0)
        blend["eyebrows-" + side + "-up"] = max(0, brow)
        blend["eyebrows-" + side + "-down"] = max(0, -brow)
        blend["eyebrows-" + side + "-inner-up"] = c.get("sad", 0)
        blend["eye-" + side + "-closure"] = min(
            1, c.get("blink", 0) + c.get(k + "blink", 0) + c.get("squint", 0)
        )
        blend["eye-" + side + "-opened-up"] = c.get("alert", 0) * (
            1 - blend["eye-" + side + "-closure"]
        )
    return np.array([blend[q] for q in SHAPES], dtype="f")


def skin(transforms, c, vertices=V):
    # Vectorized linear blend skinning. Keep only the nonzero influences.
    matrices = np.array([np.column_stack(transforms[b]) for b in BONES], dtype="f")
    bind = vertices.copy()
    expr = expression(c)
    for i in np.nonzero(expr)[0]:
        idx, delta = morphs[i]
        bind[idx] += expr[i] * delta
    m = weight_matrix @ matrices.reshape(len(BONES), 12)
    return np.einsum("ijk,ik->ij", m.reshape(-1, 3, 4)[:, :, :3], bind) + m[:, 3::4]


morphs = []
for delta in DELTA:
    valid = np.flatnonzero(delta.any(axis=1))
    morphs.append((valid, delta[valid]))
from scipy.sparse import csr_matrix

weight_matrix = csr_matrix(WEIGHTS)
