"""Audit the actual baked 24 Hz frames against the rig, including the last key."""

import json, sys
from pathlib import Path
import numpy as np
from rig import J, solve, point, expression


def audit(record):
    data = dict(np.load(record["path"]))
    keys = [
        s + "-" + b
        for s in "lr"
        for b in ("ankle", "knee", "hand", "elbow", "shoulder")
    ]
    positions = []
    rotations = []
    anchors = []
    facial = []
    for i in range(record["frames"]):
        c = {k: v[i] for k, v in data.items()}
        t = solve(c)
        positions.append([point(t[k], J[k]) for k in keys])
        rotations.append([t[k][0] for k in ["l-hand", "r-hand", "head"]])
        anchors.append([c["l-foot"], c["r-foot"]])
        facial.append(expression(c))
    p = np.array(positions)
    r = np.array(rotations)
    errs = np.linalg.norm(p[:, ::5] - anchors, axis=-1)
    angles = np.rad2deg(
        np.arccos(np.clip(((r[1:] * r[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1))
    )
    dp = np.linalg.norm(np.diff(p, axis=0), axis=-1)
    return dict(
        ankle_mm=round(float(errs.max() * 1000), 3),
        rotation_deg=round(float(angles.max()), 2),
        hand_step_mm=round(float(dp[:, 2::5].max() * 1000), 2),
        separation_mm=round(
            float(np.linalg.norm(p[:, 2] - p[:, 7], axis=-1).min() * 1000), 2
        ),
        face_span=round(float(np.ptp(facial, axis=0).max()), 2),
    )


if __name__ == "__main__":
    for n in map(int, sys.argv[1:]):
        root = Path("batches") / f"{n:02}"
        out = {
            r["id"]: audit(r) for r in json.loads((root / "manifest.json").read_text())
        }
        (root / "joints.json").write_text(json.dumps(out, indent=1) + "\n")
