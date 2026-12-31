"""Numbers behind "robotic": pauses, foot slip, posture freedom. Same yardstick for V2 and V4."""

import sys

import numpy as np

from skeleton import J, PIVOT  # noqa: F401  (adds motion_v2 to the path)
from rig import point, solve
from retarget import FWD

TRACK = ["head", "l-shoulder", "r-shoulder", "l-elbow", "r-elbow", "l-hand", "r-hand", "pelvis"]
SOLE = {s: [np.array([J[s + "-ankle"][0], 0.0, z]) for z in (-0.045, 0.127)] for s in "lr"}


def sample(poses, fps):
    pos = {k: np.array([point(p[k], J[k]) for p in poses]) for k in TRACK}
    feet = {s: [np.array([point(p[s + "-ankle"], q) for p in poses]) for q in SOLE[s]] for s in "lr"}
    speed = np.mean([np.linalg.norm(np.gradient(v, 1 / fps, axis=0), axis=1) for v in pos.values()], 0)
    slips = []
    for s in "lr":
        h, b = feet[s]
        low = np.where((h[:, 1] < b[:, 1])[:, None], h, b)
        for q in (h, b):
            v = np.linalg.norm(np.diff(q[:, [0, 2]], axis=0), axis=1) * fps
            down = (np.maximum(q[1:, 1], q[:-1, 1]) < 0.006)
            slips.extend(v[down])
    axis = lambda k: np.array([p[k][0] @ FWD for p in poses])
    yaw = lambda k: np.unwrap(np.arctan2(axis(k)[:, 0], axis(k)[:, 2]))
    return dict(speed=speed, slip=np.array(slips), low=min(f[:, 1].min() for s in "lr" for f in feet[s]),
                twist=np.degrees(np.ptp(yaw("spine-3") - yaw("pelvis"))))


def stops(speed, fps, share=0.16):
    """Whole-body freezes inside a moving phrase, per second."""
    a = np.flatnonzero(speed > 0.5 * speed.mean())
    if len(a) < 3:
        return 0.0
    body = speed[a[0] : a[-1] + 1]
    quiet = body < share * np.percentile(body, 75)
    starts = np.sum(np.diff(np.r_[0, quiet.astype(int)]) == 1)
    return starts / (len(body) / fps)


if __name__ == "__main__":
    from library import CLIPS

    out = []
    for c in CLIPS:
        if c.kind in ("travel", "face"):
            continue
        n = int(c.seconds * 60)
        m = sample([solve(c.sample(i / n)) for i in range(n + 1)], 60)
        out.append(stops(m["speed"], 60))
    print("V2 clips", len(out), "freezes per second", round(float(np.mean(out)), 2), "clips with freezes", round(float(np.mean(np.array(out) > 0)) * 100), "%")
    w = CLIPS[1]
    n = int(w.seconds * 60)
    m = sample([solve(w.sample(i / n)) for i in range(n + 1)], 60)
    print("V2 walk slip mm/s p95", round(float(np.percentile(m["slip"], 95)) * 1000, 1), "lowest mm", round(m["low"] * 1000, 1), "chest-hip twist", round(m["twist"], 1))
