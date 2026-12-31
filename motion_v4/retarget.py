"""Real human motion onto the V4 skeleton.

1. Match rest poses bone by bone, using each limb's hinge plane, not only its axis.
2. Scale the path by leg length, so speed and stride stay in proportion.
3. Find ground contacts on the recording, pin heel or ball, ease the correction
   in and out between contacts, and re-solve the legs with two-bone IK.
Everything works on whole takes, so filters are zero-phase and nothing lags.
"""

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import binary_closing, binary_opening
from scipy.signal import butter, sosfiltfilt
from scipy.spatial.transform import Rotation as Rot, Slerp

from skeleton import J, PIVOT, V

XSENS = dict(
    pelvis="Hips", waist="Chest", ribs="Chest3", chest="Chest4", neck="Neck", head="Head",
    clavicle="{S}Collar", shoulder="{S}Shoulder", elbow="{S}Elbow", hand="{S}Wrist",
    tip="{S}WristEnd", hip="{S}Hip", knee="{S}Knee", ankle="{S}Ankle", toe="{S}Toe",
    toetip="{S}ToeEnd", side=("Left", "Right"),
)
CMU = dict(
    pelvis="root", waist="lowerback", ribs="upperback", chest="thorax", neck="upperneck",
    head="head", clavicle="{S}clavicle", shoulder="{S}humerus", elbow="{S}radius",
    hand="{S}hand", tip="{S}fingersEnd", hip="{S}femur", knee="{S}tibia", ankle="{S}foot",
    toe="{S}toes", toetip="{S}toesEnd", side=("l", "r"),
)
UP = np.array([0.0, 1.0, 0.0])
FWD = np.array([0.0, 0.0, 1.0])


def unit(v):
    return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def basis(axis, plane):
    """Columns: bone axis, hinge normal, remaining direction."""
    a = unit(np.asarray(axis, float))
    p = np.asarray(plane, float)
    n = unit(p - np.sum(p * a, -1, keepdims=True) * a)
    return np.stack([a, n, np.cross(a, n)], -1)


def lowpass(x, fps, hz):
    if len(x) < 30:
        return x
    return sosfiltfilt(butter(2, hz, fs=fps, output="sos"), x, axis=0)


def smooth_rotations(r, fps, hz):
    q = Rot.from_matrix(r).as_quat()
    flip = np.cumprod(np.where(np.sum(q[1:] * q[:-1], 1) < 0, -1, 1))
    q[1:] *= flip[:, None]
    return Rot.from_quat(unit(lowpass(q, fps, hz))).as_matrix()


def runs(mask):
    d = np.diff(np.r_[0, mask.astype(int), 0])
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def contact(p, fps, speed, height):
    v = np.linalg.norm(np.gradient(lowpass(p, fps, 12), 1 / fps, axis=0), axis=1)
    floor = np.percentile(p[:, 1], 3)
    m = (v < speed) & (p[:, 1] < floor + height)
    k = max(3, round(0.07 * fps))
    return binary_opening(binary_closing(np.pad(m, k, mode="edge"), np.ones(k)), np.ones(k))[k:-k]


def spread(intervals, values, n):
    """Per-frame correction: constant on contacts, minimum-jerk in between."""
    out = np.zeros((n, 3))
    if not intervals:
        return out
    out[: intervals[0][0]] = values[0][0]
    for (a, b), v in zip(intervals, values):
        out[a : b + 1] = v
    for (a, b), (c, d), v, w in zip(intervals, intervals[1:], values, values[1:]):
        u = (np.arange(b + 1, c) - b) / (c - b)
        u = (u**3 * (10 - 15 * u + 6 * u * u))[:, None]
        out[b + 1 : c] = v[-1] * (1 - u) + w[0] * u
    out[intervals[-1][1] + 1 :] = values[-1][-1]
    return out


@dataclass
class Motion:
    """World transforms of the V4 skeleton for every frame."""

    fps: float
    rot: dict
    pos: dict  # world position of each pivot
    planted: dict
    report: dict

    def __len__(self):
        return len(self.pos["pelvis"])

    @property
    def seconds(self):
        return (len(self) - 1) / self.fps

    def at(self, t):
        """Pose at any time, as {bone: (R, offset)} maps from bind to world."""
        f = np.clip(t * self.fps, 0, len(self) - 1)
        i = min(int(f), len(self) - 2)
        u = f - i
        out = {}
        for k, p in self.pos.items():
            r = self.rot[k]
            q = r[i] if u < 1e-6 else Slerp([0, 1], Rot.from_matrix(r[i : i + 2]))(u).as_matrix()
            out[k] = (q, p[i] * (1 - u) + p[i + 1] * u - q @ PIVOT[k])
        return out


def bind_frames():
    """Bind-pose bone frames of the target. The bind elbow is already flexed."""
    out = {}
    for s, sg in (("l", 1), ("r", -1)):
        a, b, c = (np.array(J[s + k], float) for k in ("-shoulder", "-elbow", "-hand"))
        hinge = np.cross(b - a, c - b)
        out[s + "-shoulder"] = basis(b - a, hinge)
        out[s + "-elbow"] = basis(c - b, hinge)
        mid = np.array(J[s + "-finger-3-1"], float) - c
        across = np.array(J[s + "-finger-2-1"], float) - J[s + "-finger-5-1"]
        out[s + "-hand"] = basis(mid, across)
        a, b, c = (np.array(J[s + k], float) for k in ("-upper-leg", "-knee", "-ankle"))
        out[s + "-upper-leg"] = basis(b - a, FWD)
        out[s + "-knee"] = basis(c - b, FWD)
    return out


TRUNK = ("pelvis", "waist", "ribs", "chest", "neck", "head")


def neutral(take, names, at, width=0.5):
    """How this performer stands at ease. Marker suits put a constant tilt on the
    spine, neck and collar bones; measuring it once removes the hunched back."""
    i, k = round(at * take.fps), round(width * take.fps)
    hips = take.rot[i, take.index(names["pelvis"])]
    yaw = np.arctan2(hips[0, 2], hips[2, 2])
    level = Rot.from_rotvec(yaw * UP).as_matrix()
    out = {}
    keys = [(b, names[b]) for b in TRUNK]
    keys += [(s + "-clavicle", names["clavicle"].format(S=names["side"]["lr".index(s)])) for s in "lr"]
    for key, name in keys:
        r = level.T @ take.rot[i - k : i + k + 1, take.index(name)]
        out[key] = Rot.from_matrix(r).mean().as_matrix().T
    return out


def flat_foot(r, mask):
    """Rotation that makes this performer's planted foot level."""
    f = r[mask] @ FWD
    yaw = np.arctan2(f[:, 0], f[:, 2])
    level = Rot.from_rotvec(yaw[:, None] * UP).as_matrix()
    rel = Rot.from_matrix(np.swapaxes(r[mask], 1, 2) @ level)
    q = np.median(rel.as_rotvec(), axis=0)
    return Rot.from_rotvec(q).as_matrix()


def retarget(take, names, ease=None, smooth_hz=9.0, spread_arms=4.0):
    fps, n = take.fps, len(take)
    rest = take.rest()
    ease = ease or {}

    def j(key, side=None):
        return take.index(names[key].format(S=names["side"]["lr".index(side)] if side else ""))

    R, bind = {}, bind_frames()
    src = lambda k, s=None: take.rot[:, j(k, s)]
    for a, b in (("pelvis", "pelvis"), ("waist", "waist"), ("ribs", "ribs"), ("spine-3", "chest"),
                 ("neck", "neck"), ("head", "head")):
        R[a] = src(b) @ ease.get(b, np.eye(3))
    for s, sg in (("l", 1), ("r", -1)):
        rp = lambda k: rest[j(k, s)]
        R[s + "-clavicle"] = src("clavicle", s) @ ease.get(s + "-clavicle", np.eye(3))
        # Elbow folds forward from a T pose with palms down.
        for bone, a, b in (("shoulder", "shoulder", "elbow"), ("elbow", "elbow", "hand")):
            d = rp(b) - rp(a)
            R[s + "-" + bone] = src(bone, s) @ basis(d, np.cross(d, FWD)) @ bind[s + "-" + bone].T
        d = rp("tip") - rp("hand")
        R[s + "-hand"] = src("hand", s) @ basis(d, FWD) @ bind[s + "-hand"].T
        for bone, a, b in (("upper-leg", "hip", "knee"), ("knee", "knee", "ankle")):
            R[s + "-" + bone] = src(a, s) @ basis(rp(b) - rp(a), FWD) @ bind[s + "-" + bone].T
        still = contact(take.pos[:, j("toe", s)], fps, 0.12, 0.03) & contact(take.pos[:, j("ankle", s)], fps, 0.12, 0.03)
        R[s + "-ankle"] = src("ankle", s)
        R[s + "-toe"] = src("toe", s)
        if still.sum() > 0.2 * fps:
            R[s + "-ankle"] = R[s + "-ankle"] @ flat_foot(R[s + "-ankle"], still)
            R[s + "-toe"] = R[s + "-toe"] @ flat_foot(R[s + "-toe"], still)
        # Broader chest and layered sleeves than the performer: open the arms a little.
        if spread_arms:
            axis = R["spine-3"] @ FWD
            open_ = Rot.from_rotvec(axis * np.radians(sg * spread_arms)).as_matrix()
            hang = np.clip(-(R[s + "-shoulder"] @ unit(J[s + "-elbow"] - J[s + "-shoulder"]))[:, 1], 0, 1)
            part = Rot.from_rotvec(axis * np.radians(sg * spread_arms * hang)[:, None]).as_matrix()
            for bone in ("shoulder", "elbow", "hand"):
                R[f"{s}-{bone}"] = part @ R[f"{s}-{bone}"]
    R = {k: smooth_rotations(v, fps, smooth_hz) for k, v in R.items()}

    # Scale by leg length and sit both skeletons on the same floor.
    leg = lambda a, b, c: np.linalg.norm(b - a) + np.linalg.norm(c - b)
    target_leg = leg(J["l-upper-leg"], J["l-knee"], J["l-ankle"])
    source_leg = leg(*(rest[j(k, "l")] for k in ("hip", "knee", "ankle")))
    scale = target_leg / source_leg
    foot = {s: take.pos[:, j("ankle", s)] for s in "lr"}
    ground = min(np.percentile(foot[s][:, 1], 4) for s in "lr")
    fit = lambda p: scale * (p - [0, ground, 0]) + [0, J["l-ankle"][1], 0]
    hips = lowpass(fit((take.pos[:, j("hip", "l")] + take.pos[:, j("hip", "r")]) / 2), fps, smooth_hz)
    mid = (PIVOT["l-upper-leg"] + PIVOT["r-upper-leg"]) / 2
    P = {"pelvis": hips - R["pelvis"] @ (mid - PIVOT["pelvis"])}

    # Contacts from the recording: heel first, ball last.
    ankle, mask, slide = {}, {}, {}
    for s in "lr":
        raw = lowpass(fit(foot[s]), fps, smooth_hz + 3)
        toe = take.pos[:, j("toe", s)]
        m_ball = contact(toe, fps, 0.32, 0.045)
        m_heel = contact(foot[s], fps, 0.32, 0.055)
        mask[s] = m_ball | m_heel
        ra, rt = R[s + "-ankle"], R[s + "-toe"]
        heel = np.array([J[s + "-ankle"][0], 0.0, -0.045]) - PIVOT[s + "-ankle"]
        ball = PIVOT[s + "-toe"] * [1, 0, 1] - PIVOT[s + "-ankle"]
        spans, fixes = [], []
        for a, b in runs(mask[s]):
            t = np.arange(a, b + 1)
            hw = raw[t] + ra[t] @ heel
            bw = raw[t] + ra[t] @ ball
            # Weight rolls from the heel to the ball: whichever is lower is the pivot.
            w = 1 / (1 + np.exp((bw[:, 1] - hw[:, 1]) / 0.006))[:, None]
            # Integrate the pivot's slip and remove it, keeping the mean footprint.
            vel = np.zeros((len(t), 3))
            vel[1:] = (1 - w[1:]) * np.diff(hw, axis=0) + w[1:] * np.diff(bw, axis=0)
            slip = np.cumsum(vel, 0)
            fix = -(slip - slip.mean(0))
            fix[:, 1] = 0
            spans.append((a, b))
            fixes.append(fix)
        slide[s] = raw
        ankle[s] = raw + spread(spans, fixes, n)

    # Nothing goes through the floor; a planted sole rests on it.
    for s in "lr":
        x0 = V[:, 0] * (1 if s == "l" else -1)
        sole = V[(x0 > 0) & (V[:, 1] < 0.03)]
        back, front = sole[sole[:, 2] < 0.128], sole[sole[:, 2] >= 0.128]
        ra, rt = R[s + "-ankle"], R[s + "-toe"]
        contact_u = lowpass(mask[s].astype(float), fps, 6).clip(0, 1)
        # Keep the toes on the ground while the heel peels off.
        fwd = rt @ FWD
        yaw = np.arctan2(fwd[:, 0], fwd[:, 2])
        level = Rot.from_rotvec(yaw[:, None] * UP).as_matrix()
        rel = Rot.from_matrix(np.swapaxes(level, 1, 2) @ rt).as_rotvec()
        rel *= (1 - contact_u)[:, None]
        rt = R[s + "-toe"] = level @ Rot.from_rotvec(rel).as_matrix()
        heel_low = np.einsum("nij,kj->nki", ra, back - PIVOT[s + "-ankle"])[..., 1].min(1)
        toe_at = np.einsum("nij,j->ni", ra, PIVOT[s + "-toe"] - PIVOT[s + "-ankle"])
        toe_low = toe_at[:, 1] + np.einsum("nij,kj->nki", rt, front - PIVOT[s + "-toe"])[..., 1].min(1)
        low = np.minimum(heel_low, toe_low)
        gap = ankle[s][:, 1] + low
        want = np.where(gap < 0, -gap, 0) * (1 - contact_u) + (-gap) * contact_u
        ankle[s] = ankle[s] + np.maximum(lowpass(want, fps, 8), -gap)[:, None] * UP

    # Pelvis must stay within reach of both planted feet.
    reach = target_leg * 0.9965
    drop = np.zeros(n)
    for s in "lr":
        h = P["pelvis"] + R["pelvis"] @ (PIVOT[s + "-upper-leg"] - PIVOT["pelvis"])
        d = h - ankle[s]
        lim = np.sqrt(np.maximum(0, reach**2 - d[:, 0] ** 2 - d[:, 2] ** 2))
        drop = np.maximum(drop, d[:, 1] - lim)
    k = max(3, round(0.18 * fps)) | 1
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d

    P["pelvis"] = P["pelvis"] - gaussian_filter1d(maximum_filter1d(drop, k), k / 4)[:, None] * UP

    child = lambda k, p: P[p] + np.einsum("nij,j->ni", R[p], PIVOT[k] - PIVOT[p])
    P["waist"] = child("waist", "pelvis")
    P["ribs"] = child("ribs", "waist")
    P["spine-3"] = child("spine-3", "ribs")
    P["neck"] = child("neck", "spine-3")
    P["head"] = child("head", "neck")
    for s in "lr":
        P[s + "-clavicle"] = child(s + "-clavicle", "spine-3")
        P[s + "-shoulder"] = child(s + "-shoulder", s + "-clavicle")
        P[s + "-elbow"] = child(s + "-elbow", s + "-shoulder")
        P[s + "-hand"] = child(s + "-hand", s + "-elbow")
        # Two-bone IK. Bend toward where the recorded knee points.
        h = child(s + "-upper-leg", "pelvis")
        up, lo = (np.linalg.norm(PIVOT[s + a] - PIVOT[s + b]) for a, b in (("-knee", "-upper-leg"), ("-ankle", "-knee")))
        d = ankle[s] - h
        length = np.linalg.norm(d, axis=1).clip(abs(up - lo) + 1e-4, up + lo - 1e-5)
        axis = unit(d)
        pole = R[s + "-upper-leg"] @ FWD + 0.35 * (R[s + "-ankle"] @ FWD)
        pole = unit(pole - np.sum(pole * axis, 1, keepdims=True) * axis)
        along = (up**2 - lo**2 + length**2) / (2 * length)
        knee = h + axis * along[:, None] + pole * np.sqrt(np.maximum(0, up**2 - along**2))[:, None]
        foot_at = h + axis * length[:, None]
        R[s + "-upper-leg"] = basis(knee - h, pole) @ bind[s + "-upper-leg"].T
        R[s + "-knee"] = basis(foot_at - knee, pole) @ bind[s + "-knee"].T
        P[s + "-upper-leg"], P[s + "-knee"], P[s + "-ankle"] = h, knee, foot_at
        P[s + "-toe"] = child(s + "-toe", s + "-ankle")
    finish(R, P)
    return Motion(fps, R, P, mask, dict(scale=scale))


def finish(R, P):
    """Spread forearm twist. Kept separate: hands may be re-solved for props."""
    for s in "lr":
        e, h = R[s + "-elbow"], R[s + "-hand"]
        rel = np.swapaxes(e, 1, 2) @ h
        axis = unit(np.array(J[s + "-hand"], float) - J[s + "-elbow"])
        q = Rot.from_matrix(rel).as_quat()
        q = q * np.where(q[:, 3:] < 0, -1, 1)
        angle = 2 * np.arctan2(q[:, :3] @ axis, q[:, 3])
        R[s + "-twist"] = e @ Rot.from_rotvec(axis * (0.8 * angle)[:, None]).as_matrix()
        P[s + "-twist"] = P[s + "-elbow"]


def place(motion, heading=0.0, at=(0, 0), frame=0, window=None):
    """Rigidly turn and move a take: travel direction (or facing) to `heading`
    degrees, position of `frame` to x, z."""
    p = motion.pos["pelvis"]
    if window:
        d = p[window[1]] - p[window[0]]
    else:
        d = motion.rot["pelvis"][frame] @ FWD
    q = Rot.from_rotvec((np.radians(heading) - np.arctan2(d[0], d[2])) * UP).as_matrix()
    base = p[frame] * [1, 0, 1]
    target = np.array([at[0], 0, at[1]], float)
    for k in motion.pos:
        motion.pos[k] = (motion.pos[k] - base) @ q.T + target
        motion.rot[k] = q @ motion.rot[k]
    for k in ("staff",):
        if k in motion.report:
            motion.report[k] = motion.report[k] @ q.T
    if "grip" in motion.report:
        motion.report["grip"] = (motion.report["grip"] - base) @ q.T + target
    return motion
