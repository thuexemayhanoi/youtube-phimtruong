"""Store and load retargeted motion. Root path plus one quaternion per joint, 30 Hz."""

from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as Rot, Slerp

from retarget import Motion, finish
from skeleton import PIVOT

HERE = Path(__file__).resolve().parent
PARENT = {"waist": "pelvis", "ribs": "waist", "spine-3": "ribs", "neck": "spine-3", "head": "neck"}
for s in "lr":
    PARENT.update({
        s + "-clavicle": "spine-3", s + "-shoulder": s + "-clavicle", s + "-elbow": s + "-shoulder",
        s + "-hand": s + "-elbow", s + "-upper-leg": "pelvis", s + "-knee": s + "-upper-leg",
        s + "-ankle": s + "-knee", s + "-toe": s + "-ankle",
    })
JOINTS = ["pelvis", *PARENT]


def save(motion, path, fps=30, **note):
    step = np.arange(0, motion.seconds + 1e-6, 1 / fps)
    t = np.arange(len(motion)) / motion.fps
    q = np.stack([Slerp(t, Rot.from_matrix(motion.rot[k]))(np.minimum(step, t[-1])).as_quat() for k in JOINTS], 1)
    root = np.stack([np.interp(step, t, motion.pos["pelvis"][:, i]) for i in range(3)], 1)
    idx = np.minimum((step * motion.fps).round().astype(int), len(motion) - 1)
    data = dict(fps=fps, joints=JOINTS, root=root.astype("f4"), quat=np.round(q * 32767).astype("i2"),
                planted=np.stack([motion.planted[s][idx] for s in "lr"], 1))
    if "staff" in motion.report:
        data.update(staff=motion.report["staff"][idx].astype("f4"), grip=motion.report["grip"][idx].astype("f4"))
    np.savez_compressed(path, **data, **{k: np.array(v) for k, v in note.items()})


def load(name):
    d = np.load(HERE / "data" / f"{name}.npz", allow_pickle=False)
    q = d["quat"].astype(float)
    q /= np.linalg.norm(q, axis=-1, keepdims=True)
    R = {str(k): Rot.from_quat(q[:, i]).as_matrix() for i, k in enumerate(d["joints"])}
    P = {"pelvis": d["root"].astype(float)}
    for k, p in PARENT.items():
        P[k] = P[p] + np.einsum("nij,j->ni", R[p], PIVOT[k] - PIVOT[p])
    finish(R, P)
    report = {k: d[k].astype(float) for k in ("staff", "grip") if k in d}
    return Motion(float(d["fps"]), R, P, dict(l=d["planted"][:, 0], r=d["planted"][:, 1]), report)
