"""V4 skeleton: the V2 mesh with a three-joint spine, clavicles, toes and
forearm twist. Bind data stay in motion_v2/actor.npz. Metres, Y up, +Z forward."""

import sys
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "motion_v2"))
from rig import BONES, J, V, WEIGHTS, expression, morphs  # noqa: E402

EXTRA = ["waist", "ribs", "l-clavicle", "r-clavicle", "l-toe", "r-toe", "l-twist", "r-twist"]
ALL = [str(b) for b in BONES] + EXTRA
PIVOT = {k: np.array(J[k], float) for k in ALL if k in J}
PIVOT["waist"] = np.array(J["spine-4"], float)
PIVOT["ribs"] = np.array(J["spine-2"], float)
PIVOT["spine-3"] = np.array(J["spine-1"], float)  # chest: the name the costume uses
for s in "lr":
    PIVOT[s + "-clavicle"] = np.array(J[s + "-clavicle"], float)
    PIVOT[s + "-toe"] = np.array(J[s + "-foot-1"], float)
    PIVOT[s + "-twist"] = np.array(J[s + "-elbow"], float)


def smooth(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def split_weights():
    w = {k: WEIGHTS[:, i].astype(float).copy() for i, k in enumerate(map(str, BONES))}
    for k in EXTRA:
        w[k] = np.zeros(len(V))
    x, y, z = V.T
    # Torso: hand over from hips to waist, ribs and chest along the height.
    torso = w["spine-3"].copy()
    a = smooth(0.90, 1.03, y)
    b = smooth(1.00, 1.13, y)
    c = smooth(1.10, 1.24, y)
    w["pelvis"] += torso * (1 - a)
    w["waist"] = torso * a * (1 - b)
    w["ribs"] = torso * b * (1 - c)
    chest = torso * c
    # Shoulder girdle: the deltoid cap and trapezius travel with the clavicle.
    for s, sg in (("l", 1), ("r", -1)):
        g = smooth(0.05, 0.155, sg * x) * smooth(1.17, 1.28, y)
        w[s + "-clavicle"] = chest * g
        chest = chest * (1 - g)
        # Toe break across the ball of the foot.
        f = w[s + "-ankle"].copy()
        t = smooth(0.105, 0.150, z)
        w[s + "-ankle"], w[s + "-toe"] = f * (1 - t), f * t
        # Forearm pronation spreads along the bone instead of wringing the wrist.
        e, h = J[s + "-elbow"], J[s + "-hand"]
        d = h - e
        u = np.clip((V - e) @ d / (d @ d), 0, 1)
        f = w[s + "-elbow"].copy()
        t = smooth(0.12, 0.92, u)
        w[s + "-elbow"], w[s + "-twist"] = f * (1 - t), f * t
    w["spine-3"] = chest
    m = np.stack([w[k] for k in ALL], 1)
    return m / m.sum(1, keepdims=True)


W4 = split_weights()
_SPARSE = csr_matrix(W4.astype("f"))


def skin(pose, c, vertices=V):
    m = np.array([np.column_stack(pose[b]) for b in ALL], "f")
    bind = np.array(vertices, "f")
    e = expression(c)
    for i in np.nonzero(e)[0]:
        idx, delta = morphs[i]
        bind[idx] += e[i] * delta
    t = _SPARSE @ m.reshape(len(ALL), 12)
    return np.einsum("ijk,ik->ij", t.reshape(-1, 3, 4)[:, :, :3], bind) + t[:, 3::4]
