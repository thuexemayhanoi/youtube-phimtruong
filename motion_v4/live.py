"""Performance on top of the recording: hands, eyes, blinks, props, cloth lag.
Recordings contain no fingers, eyes or cloth, so those are the only generated parts."""

import numpy as np
from scipy.spatial.transform import Rotation as Rot

from retarget import FWD, UP, basis, bind_frames, finish, lowpass, unit
from skeleton import J, PIVOT

CURL = {1: 0.24, 2: 0.29, 3: 0.37, 4: 0.44, 5: 0.49}


def rotate(axis, deg):
    return Rot.from_rotvec(unit(np.asarray(axis, float)) * np.radians(deg)).as_matrix()


def fingers(pose, t, grip=None, seed=0):
    """Relaxed hands: each finger a little more curled than the last, never still."""
    for s, sg in (("l", 1), ("r", -1)):
        held = (grip or {}).get(s)
        for d in range(1, 6):
            r, o = pose[s + "-hand"]
            slow = 0.05 * np.sin(0.9 * t + d * 0.7 + sg + seed) + 0.03 * np.sin(2.3 * t + d * 1.9 + seed)
            curl = CURL[d] + slow if held is None else held * (0.66 if d == 1 else 1.0)
            if held is not None:
                axis = [-0.92, -sg * 0.25, sg * 0.15] if d == 1 else -sg * (
                    np.array(J[s + "-finger-2-1"], float) - J[s + "-finger-5-1"])
            else:
                axis = [-0.75, sg * 0.35, -sg * 0.5] if d == 1 else [0, sg * 0.36, -sg]
            for seg in range(1, 4):
                k = f"{s}-finger-{d}-{seg}"
                full = 84 if seg == 2 else (32 if d == 1 else 68)
                q = r @ rotate(axis, curl * full)
                b = np.array(J[k], float)
                o = r @ b + o - q @ b
                r = q
                pose[k] = (r, o)
    return pose


def eyes(motion, seed=3):
    """Gaze leads the head by about 150 ms; blinks cluster on large gaze shifts."""
    fps, n = motion.fps, len(motion)
    f = motion.rot["head"] @ FWD
    yaw = np.unwrap(np.arctan2(f[:, 0], f[:, 2]))
    lead = round(0.15 * fps)
    ahead = np.r_[yaw[lead:], np.full(lead, yaw[-1])]
    gaze = np.degrees(np.clip(ahead - yaw, -0.3, 0.3))
    rng = np.random.default_rng(seed)
    t, sac, value = 0.0, np.zeros(n), 0.0
    while t < n / fps:
        i = int(t * fps)
        sac[i:] = value = rng.normal(0, 2.2)
        t += rng.uniform(0.35, 1.7)
    gaze = gaze + lowpass(sac, fps, 11)
    speed = np.abs(np.gradient(yaw)) * fps
    times, t = [], 0.9
    while t < n / fps:
        times.append(t)
        t += rng.uniform(1.6, 4.4)
    for a in np.flatnonzero((speed[1:-1] > 0.9) & (speed[1:-1] >= speed[:-2]) & (speed[1:-1] > speed[2:])):
        if min([9.0] + [abs(a / fps - b) for b in times]) > 0.8:
            times.append(a / fps)
    return gaze, np.array(sorted(times))


def blink(times, t):
    out = 0.0
    for b in times:
        d = t - b
        if -0.07 < d < 0.2:  # close fast, open slower
            out = max(out, 1 - abs(d) / 0.07 if d < 0 else (1.0 if d < 0.03 else 1 - (d - 0.03) / 0.17))
    return float(np.clip(out, 0, 1))


def swing(motion, anchor, bone, hz=1.25, damp=0.32, gain=0.55):
    """World offset of a free end hung from a moving anchor (damped pendulum)."""
    p = motion.pos[bone] + np.einsum("nij,j->ni", motion.rot[bone], np.asarray(anchor) - PIVOT[bone])
    v = np.gradient(lowpass(p, motion.fps, 6), 1 / motion.fps, axis=0)
    a = np.gradient(v, 1 / motion.fps, axis=0)
    w = 2 * np.pi * hz
    x, u, dt = np.zeros(3), np.zeros(3), 1 / motion.fps / 4
    out = np.empty_like(p)
    x = -v[0] * 0.10
    for i in range(len(p)):
        for _ in range(4):
            # Air drag pulls the end behind the walk, inertia resists each change.
            f = -w * w * (x + 0.10 * v[i]) - 2 * damp * w * u - gain * a[i]
            u = u + f * dt
            x = x + u * dt
        n = np.linalg.norm(x)
        out[i] = x * min(1.0, 0.24 / max(n, 1e-6))
    return out


def two_hand_staff(motion, lead="l", gap=0.25, hz=7.0):
    """Both hands on one pole. `lead` is the hand nearer the head of the staff.
    Direction pools the line between the hands with the way both fists point;
    wrists and elbows are then re-solved so palms and fingers meet the wood."""
    R, P = motion.rot, motion.pos
    fps, n = motion.fps, len(motion)
    rear = "r" if lead == "l" else "l"
    palm = {s: 0.35 * np.array(J[s + "-hand"], float) + 0.65 * np.array(J[s + "-finger-3-1"], float) for s in "lr"}
    across = {s: np.array(J[s + "-finger-2-1"], float) - J[s + "-finger-5-1"] for s in "lr"}
    at = lambda s: P[s + "-hand"] + np.einsum("nij,j->ni", R[s + "-hand"], palm[s] - PIVOT[s + "-hand"])
    front, back = lowpass(at(lead), fps, 9), lowpass(at(rear), fps, 9)
    line = P[lead + "-hand"] - P[rear + "-hand"]
    w = np.clip((np.linalg.norm(line, axis=1) - 0.08) / 0.10, 0, 1)[:, None]
    fist = sum(R[s + "-hand"] @ unit(across[s]) for s in "lr")
    axis = unit(lowpass(unit(1.3 * w * unit(line) + 0.5 * fist), fps, hz))
    centre = (front + back) / 2 + axis * gap / 2
    # Keep the pole clear of the chest and face: push it out along the arms.
    for _ in range(3):
        for bone, c0, radius in (("spine-3", [0, 1.24, 0.03], 0.20), ("head", [0, 1.53, 0.045], 0.15),
                                 ("pelvis", [0, 0.92, 0.02], 0.21)):
            c = P[bone] + np.einsum("nij,j->ni", R[bone], np.array(c0) - PIVOT[bone])
            s_ = np.clip(np.sum((c - centre) * axis, 1), -0.53, 1.05)[:, None]
            d = centre + axis * s_ - c
            ahead = R["spine-3"] @ FWD
            dist = np.linalg.norm(d, axis=1, keepdims=True)
            push = np.maximum(0, radius - dist) * unit(d + 0.6 * ahead * radius)
            centre = centre + lowpass(push, fps, 5)
    # The carved head (1.04 m up the pole) skims the ground, never enters it.
    for tip in (1.02, -0.53):
        low = np.clip((0.13 if tip > 0 else 0.05) - centre[:, 1], -abs(tip), abs(tip)) / tip
        y = np.maximum(axis[:, 1], low) if tip > 0 else np.minimum(axis[:, 1], low)
        flat = unit(axis * [1, 0, 1]) * np.sqrt(np.maximum(0, 1 - y**2))[:, None]
        axis = unit(flat + y[:, None] * UP)
    # The rear hand may slide along the wood, as it does in real staff work.
    slide = np.clip(np.sum((centre - at(rear)) * axis, 1), 0.13, 0.42)
    slide = lowpass(slide, fps, 4).clip(0.12, 0.44)[:, None]
    grips = {lead: centre, rear: centre - axis * slide}
    bind = bind_frames()
    for s in "lr":
        mid = np.array(J[s + "-finger-3-1"], float) - J[s + "-hand"]
        shoulder, elbow0 = P[s + "-shoulder"], P[s + "-elbow"]
        up = np.linalg.norm(PIVOT[s + "-elbow"] - PIVOT[s + "-shoulder"])
        lo = np.linalg.norm(PIVOT[s + "-hand"] - PIVOT[s + "-elbow"])
        elbow = elbow0
        for _ in range(8):
            q = basis(axis, unit(grips[s] - elbow)) @ basis(across[s], mid).T
            hand = grips[s] - np.einsum("nij,j->ni", q, palm[s] - PIVOT[s + "-hand"])
            d = hand - shoulder
            length = np.linalg.norm(d, axis=1).clip(abs(up - lo) + 1e-3, up + lo - 2e-3)
            a = unit(d)
            pole = elbow0 - shoulder - 0.05 * UP
            pole = unit(pole - np.sum(pole * a, 1, keepdims=True) * a)
            along = (up**2 - lo**2 + length**2) / (2 * length)
            elbow = shoulder + a * along[:, None] + pole * np.sqrt(np.maximum(0, up**2 - along**2))[:, None]
            hand = shoulder + a * length[:, None]
        hinge = np.cross(elbow - shoulder, hand - elbow)
        R[s + "-shoulder"] = basis(elbow - shoulder, hinge) @ bind[s + "-shoulder"].T
        R[s + "-elbow"] = basis(hand - elbow, hinge) @ bind[s + "-elbow"].T
        R[s + "-hand"], P[s + "-elbow"], P[s + "-hand"] = q, elbow, hand
    finish(R, P)
    miss = {s: np.linalg.norm(at(s) - grips[s], axis=1) for s in "lr"}
    motion.report.update(staff=axis, grip=centre, grip_miss_mm={s: round(1000 * float(np.percentile(m, 95)), 1) for s, m in miss.items()})
    return motion


def look(motion, keys, fps=None):
    """Direct the gaze. keys: (seconds, yaw, pitch) in degrees relative to the
    recorded chest; None releases the head back to the recording. Eyes go first
    (see `eyes`), then head, then neck, then a trace of the upper spine."""
    from scipy.interpolate import PchipInterpolator

    n, fps = len(motion), motion.fps
    t = np.arange(n) / fps
    k = np.array([[a, 0 if y is None else y, 0 if p is None else p, 0 if y is None else 1] for a, y, p in keys], float)
    track = [PchipInterpolator(k[:, 0], k[:, i], extrapolate=False)(np.clip(t, k[0, 0], k[-1, 0])) for i in (1, 2, 3)]
    R, P = motion.rot, motion.pos
    chest = R["spine-3"]
    f = np.einsum("nji,nj->ni", chest, R["head"] @ FWD)
    yaw = np.degrees(np.arctan2(f[:, 0], f[:, 2]))
    level = R["head"] @ FWD
    pitch = np.degrees(np.arcsin(np.clip(level[:, 1], -1, 1)))
    dy, dp = (track[0] - yaw) * track[2], (track[1] - pitch) * track[2]
    side = unit(np.cross(UP, R["head"] @ FWD))
    delay = lambda x, s: np.interp(t - s, t, x)
    for bone, share, lag in (("neck", 0.42, 0.05), ("head", 1.0, 0.0)):
        a = Rot.from_rotvec(np.radians(delay(dy, lag) * share)[:, None] * (chest @ UP)).as_matrix()
        b = Rot.from_rotvec(np.radians(-delay(dp, lag) * share)[:, None] * side).as_matrix()
        R[bone] = a @ b @ R[bone]
    P["head"] = P["neck"] + np.einsum("nij,j->ni", R["neck"], PIVOT["head"] - PIVOT["neck"])
    return motion
