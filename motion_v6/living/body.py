"""A torso with bones for a man who exists only as one photograph.

V5 slid the whole portrait about: chest, shoulders and collar were one sheet of
paper. Here the picture is laid over a rounded body (depth from the outline), the
body hangs on a spine, and every joint has its own track:

    pelvis > waist > ribs > chest > left and right collarbone > arm
                                  > neck > skull

Bone lengths never change, because a joint can only turn. What turns it is a real
person standing (V4 recordings), the breath, the weight of the words, and what the
scene asks for; each arrives a little later than the joint below it. Cloth is
carried by the body and lags behind it where nothing holds it.

Units: metres, person's own axes: +x his left, +y up, +z where he faces."""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot

from . import VERSION  # noqa: F401  (puts V5 and V4 on the path)
from engine import act

FPS = 24
CHAIN = ("pelvis", "waist", "ribs", "chest", "neck", "skull")
PARENT = dict(waist="pelvis", ribs="waist", chest="ribs", neck="chest", skull="neck", l_clav="chest", r_clav="chest", l_arm="l_clav", r_arm="r_clav")
BONES = ("pelvis", "waist", "ribs", "chest", "l_clav", "r_clav", "l_arm", "r_arm", "neck", "skull")
# How far a joint may turn, degrees: forward/back, turning, sideways. Kapandji's
# ranges for standing adults, halved: nobody acts at the end stop of a joint.
LIMIT = dict(pelvis=(12, 25, 7), waist=(14, 6, 9), ribs=(12, 10, 9), chest=(9, 12, 8), neck=(26, 32, 16), skull=(14, 32, 9),
             l_clav=(9, 13, 17), r_clav=(9, 13, 17), l_arm=(40, 30, 40), r_arm=(40, 30, 40))
RECORDED = dict(pelvis="pelvis", waist="waist", ribs="ribs", chest="spine-3", l_clav="l-clavicle", r_clav="r-clavicle", l_arm="l-shoulder", r_arm="r-shoulder")


def pivots():
    from skeleton import PIVOT

    j = {k: PIVOT[v] for k, v in dict(RECORDED, neck="neck", skull="head").items()}
    return {k: np.asarray(v, float) for k, v in j.items()}


def recorded(n, seed=0, clip="100s-dung-tho", gain=1.0):
    """How a real person who stands still is never still: each joint against the
    one below it, degrees (n, 3) as forward, turn, sideways, and his weight going
    from foot to foot, metres."""
    from clips import PARENT as UP, load

    m = load(clip)
    rng = np.random.default_rng(seed)
    a = rng.uniform(0.4, max(0.5, m.seconds - n / FPS - 0.4))
    src, t = np.arange(len(m)) / m.fps, np.clip(a + np.arange(n) / FPS, 0, m.seconds - 1e-3)
    out = {}
    for k, name in RECORDED.items():
        r = m.rot[name]
        if name in UP:
            r = np.einsum("nji,njk->nik", m.rot[UP[name]], r)
        r = Rot.from_matrix(r)
        v = (r.mean().inv() * r).as_rotvec(degrees=True)
        v = np.stack([np.interp(t, src, gaussian_filter1d(v[:, i], 2.0)) for i in range(3)], 1)
        out[k] = (v - v.mean(0)) * gain
    p = m.pos["pelvis"] + np.einsum("nij,j->ni", m.rot["pelvis"], pivots()["pelvis"] * 0)
    r0 = m.rot["pelvis"][0]
    p = (p - p.mean(0)) @ r0  # into the axes of the man himself
    sway = np.stack([np.interp(t, src, gaussian_filter1d(p[:, i], 2.0)) for i in range(3)], 1)
    return out, (sway - sway.mean(0)) * gain


def late(x, seconds, soft=0.0):
    """The same track, later, and rounder if asked."""
    x = np.asarray(x, float)
    t = np.arange(len(x)) / FPS
    y = np.interp(t - seconds, t, x)
    return gaussian_filter1d(y, soft * FPS, mode="nearest") if soft else y


def settle(x, hz, damp):
    """Mass on a joint: follows, arrives, comes to rest. Critically damped at 1."""
    return act.spring(np.asarray(x, float), hz, damp)


def chain(n, perf, breath, mood, facing, seed=0, speech=None, beat=None, keys=None, clip="100s-dung-tho", energy=1.0, lift=0.0):
    """Tracks of every joint for one shot.

    perf: the head's performance (pitch, yaw, roll in degrees, as V5 acts it; yaw
    and roll counted to the right of the picture). breath 0..1. beat: stress of
    the words 0..1. keys: directed joints, {"chest.bow": [(second, degrees)...]}.
    lift: shoulders drawn up, degrees, all through the shot (worry, cold).
    -> {bone: (n, 3) degrees}, sway (n, 3) metres, log"""
    rec, sway = recorded(n, seed, clip, 1.5 * energy)
    j = {k: np.zeros((n, 3)) for k in BONES}
    for k, v in rec.items():
        j[k] += v
    key = lambda name: act.ease(keys[name], n) if keys and name in keys else np.zeros(n)
    # -- the head: it is the neck that carries it. Low neck first, skull after.
    pitch, yaw, roll = (np.asarray(perf[k], float) for k in ("pitch", "yaw", "roll"))
    yaw, roll = yaw * facing, roll * facing  # now: towards the camera, and over the near shoulder
    head = np.stack([pitch, -yaw * facing, -roll * facing], 1)  # a man who faces right turns to the camera over his ... own right
    j["neck"] += 0.58 * head
    j["skull"] += 0.42 * head
    # -- the bow travels down the back: neck, chest, ribs, waist, each later and less;
    # coming up it starts from below and settles.
    slow = gaussian_filter1d(pitch, 2.5)
    for k, share, wait, hz in (("chest", 0.11, 0.10, 1.9), ("ribs", 0.08, 0.17, 1.6), ("waist", 0.06, 0.23, 1.35), ("pelvis", -0.03, 0.27, 1.2)):
        j[k][:, 0] += settle(late(slow, wait, 0.05) * share, hz, 0.78)
    # -- a turn of the head pulls the far shoulder along
    for k, share, wait in (("chest", 0.16, 0.14), ("ribs", 0.10, 0.20), ("waist", 0.05, 0.26)):
        j[k][:, 1] += settle(late(head[:, 1], wait, 0.08) * share, 1.4, 0.8)
    # -- breath: ribs open, collarbones rise, the back straightens a little, the head is carried up
    b = breath - np.mean(breath)
    j["ribs"][:, 0] -= 1.5 * b
    j["chest"][:, 0] -= 1.1 * b
    j["neck"][:, 0] += 1.6 * late(b, 0.08)
    # One shoulder is never the other one's mirror. In nine stretches of three
    # recordings of people standing, the two collarbones differ by 42 to 95 % of
    # what they move at all.
    near, far = ("r", "l") if facing > 0 else ("l", "r")
    uneven = {near: (1.0, 0.03), far: (0.45, 0.26)}
    for s, k in ((near, 2.6), (far, 3.8)):  # and each goes its own way a little, as the recorded ones do
        j[s + "_clav"] += (k - 1) * rec[s + "_clav"]
    up = {"l": 1, "r": -1}  # raising: his left collarbone turns one way about +z, his right the other
    for s, (amp, wait) in uneven.items():
        rise = late(3.4 * b * amp, wait) + lift * (1.0 if s == near else 0.8)
        j[s + "_clav"][:, 2] += up[s] * rise
        j[s + "_clav"][:, 1] += up[s] * 1.6 * late(b, wait)  # and opens back
    # -- words: he leans into the line, the stressed ones go through him from the feet up
    if beat is not None:
        q = beat - beat.mean()
        push = settle(q, 1.5, 0.5)
        j["waist"][:, 0] += 1.5 * energy * late(push, 0.00)
        j["ribs"][:, 0] += 1.4 * energy * late(push, 0.05)
        j["chest"][:, 0] += 1.2 * energy * late(push, 0.09)
        j["chest"][:, 1] += -facing * 1.6 * energy * late(push, 0.10, 0.04)
        for s, (amp, wait) in uneven.items():
            j[s + "_clav"][:, 2] += up[s] * 3.0 * energy * amp * late(push, wait + 0.03)
            j[s + "_clav"][:, 1] -= up[s] * 2.4 * energy * amp * late(push, wait + 0.05)
    if speech:
        a, z = speech
        t = np.arange(n) / FPS
        into = gaussian_filter1d(((t > a - 0.28) & (t < z)).astype(float), 5.0, mode="nearest")
        for k, d in (("waist", 1.4), ("ribs", 1.1), ("chest", 0.5)):
            j[k][:, 0] += d * energy * into
        sway[:, 2] += 0.012 * energy * into  # weight onto the front foot
    # -- what the scene asks for
    for name in keys or ():
        if "." in name:
            bone, axis = name.split(".")
            v = key(name)
            if axis in ("up", "back"):
                s = up[bone[0]]
                j[bone][:, 2 if axis == "up" else 1] += s * v
            else:
                j[bone][:, dict(bow=0, turn=1, tilt=2)[axis]] += v
        elif name.startswith("weight"):
            sway[:, dict(weight_side=0, weight_down=1, weight_front=2)[name]] += key(name)
    # -- arms hang: they answer the shoulder late, like the heavy things they are
    for s in "lr":
        above = sum(j[k] for k in ("pelvis", "waist", "ribs", "chest"))
        for ax in (0, 2):
            j[s + "_arm"][:, ax] += settle(above[:, ax], 0.95, 0.35) - 1.75 * above[:, ax] + 0.75 * above[:, ax]
    log = {}
    for k in BONES:
        for ax in range(3):
            lim = LIMIT[k][ax]
            over = np.abs(j[k][:, ax]).max()
            if over > 0.8 * lim:  # a joint slows down before it stops
                j[k][:, ax] = lim * np.tanh(j[k][:, ax] / lim)
                log[f"{k}.{ax}"] = round(float(over), 1)
    return j, sway, log


def forward(j, sway, rest=None):
    """Joint angles -> where every bone is: {bone: (R (n,3,3), p (n,3))}, with p the
    joint itself. Lengths between joints are those of the skeleton, always."""
    P = rest or pivots()
    n = len(sway)
    out = {}
    for k in ("pelvis", "waist", "ribs", "chest", "l_clav", "r_clav", "l_arm", "r_arm", "neck", "skull"):
        L = Rot.from_rotvec(np.radians(j[k])).as_matrix()
        if k == "pelvis":
            out[k] = (L, P[k] + sway)
            continue
        R, p = out[PARENT[k]]
        out[k] = (R @ L, p + np.einsum("nij,j->ni", R, P[k] - P[PARENT[k]]))
    return out


def ramp(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


class Rig:
    """The photograph laid over that skeleton."""

    GRID = 6  # plate pixels between two points of the net

    def __init__(self, actor, facing, turned=38.0, distance=2.6, waist_at=None):
        """turned: how far he looks past the camera on the still, degrees.
        waist_at: row of the sash on the still, if it is seen: painted heroes have
        long bodies, and the joints must sit where theirs would."""
        self.actor, self.f, self.D = actor, facing, distance
        fh = actor.face_h
        self.ppm = fh / 0.150  # brow to chin of a grown man
        g = self.GRID
        self.gh, self.gw = actor.h // g + 2, actor.w // g + 2
        self.py, self.px = np.mgrid[0:self.gh, 0:self.gw].astype(np.float32) * g
        c, s = np.cos(np.radians(turned)), np.sin(np.radians(turned))
        self.B = np.array([[c, 0, facing * s], [0, 1, 0], [-facing * s, 0, c]])  # his axes -> the picture's (right, up, to the camera)
        P = pivots()
        # Where his neck joint is on the still: below and behind the jaw.
        chin = np.array([actor.p.pts[actor.p.pts[:, 1].argmax(), 0], actor.chin_y])
        self.neck = np.array([chin[0] - facing * 0.50 * fh, chin[1] + 0.24 * fh])
        X = (self.px - self.neck[0]) / self.ppm
        tall = 1.10 if waist_at is None else np.clip((waist_at - self.neck[1]) / self.ppm / 0.425, 0.9, 1.7)
        Y = -(self.py - self.neck[1]) / self.ppm
        self.tall = np.where(Y < 0, tall, 1.0)  # below the neck: metres on the still for one on the skeleton
        # Depth: he is as deep as he is wide, less at the chest, and round.
        a = actor.a > 0.5
        rows = np.arange(actor.h)
        lo = np.array([np.flatnonzero(r)[0] if r.any() else np.nan for r in a])
        hi = np.array([np.flatnonzero(r)[-1] if r.any() else np.nan for r in a])
        ok = np.isfinite(lo)
        lo, hi = (gaussian_filter1d(np.interp(rows, rows[ok], v[ok]), 8, mode="nearest") for v in (lo, hi))
        r = np.clip(self.py[:, 0], 0, actor.h - 1)
        mid, half = np.interp(r, rows, (lo + hi) / 2), np.maximum(np.interp(r, rows, (hi - lo) / 2), 8)
        u = np.clip((self.px - mid[:, None]) / half[:, None], -1, 1)
        deep = np.minimum(half / self.ppm * 0.62, 0.15)[:, None]
        Z = deep * np.sqrt(1 - 0.96 * u * u)
        q = np.stack([X, Y / self.tall, Z], -1)
        self.own = q @ self.B + P["neck"]  # every point of the net in his own axes
        self.P = P
        self.w = self._weights()
        x, y, z = np.moveaxis(self.own, -1, 0)
        # What breath does to the surface: the front of the ribs comes forward, the flanks go out.
        self.air = np.stack([0.20 * np.sign(x) * ramp(0.05, 0.16, abs(x)), 0.25 * np.ones_like(x), np.ones_like(x)], -1) * (np.exp(-((y - 1.16) / 0.12) ** 2))[..., None]
        cloth = ramp(1.40, 1.34, y)
        hold = np.maximum.reduce([np.exp(-((y - 1.38) / 0.045) ** 2), np.exp(-((y - 1.33) / 0.05) ** 2) * ramp(0.05, 0.12, abs(x)), np.exp(-((y - 0.95) / 0.05) ** 2)])  # collar, shoulders, sash
        self.loose = (cloth * (1 - 0.92 * hold)).astype(np.float32)

    def _weights(self):
        x, y, z = np.moveaxis(self.own, -1, 0)
        w = {}
        up = ramp(1.345, 1.440, y)  # into the neck
        body = 1 - up
        a, b, c = ramp(0.86, 0.99, y), ramp(0.97, 1.10, y), ramp(1.08, 1.22, y)
        w["pelvis"], w["waist"], w["ribs"], chest = body * (1 - a), body * a * (1 - b), body * b * (1 - c), body * c
        for s, sg in (("l", 1), ("r", -1)):
            arm = ramp(0.155, 0.250, sg * x) * ramp(1.37, 1.30, y)  # the sleeve hangs from the shoulder
            for k in ("pelvis", "waist", "ribs"):
                w[k + s] = w[k] * arm
                w[k] = w[k] - w[k + s]
            girdle = ramp(0.03, 0.15, sg * x) * ramp(1.10, 1.25, y)
            w[s + "_arm"] = sum(w.pop(k + s) for k in ("pelvis", "waist", "ribs")) + chest * arm
            chest = chest * (1 - arm)
            w[s + "_clav"] = chest * girdle
            chest = chest * (1 - girdle)
        w["chest"] = chest
        w["neck"] = up  # the skull is a picture of its own, in front of the collar: see skull()
        tot = sum(w.values())
        return {k: (v / tot).astype(np.float32) for k, v in w.items()}

    def skull(self, fk):
        """Where the head goes in every picture: plate pixels (n, 2) and how much
        nearer it comes (n,). Its turning is the face network's business."""
        P, n = self.P, len(fk["skull"][1])
        centre = P["skull"] + np.array([0, 0.075, 0.035])  # middle of the head
        R, p = fk["skull"]
        go = (np.einsum("nij,j->ni", R, centre - P["skull"]) + p - centre) @ self.B.T
        z0 = float((self.B @ (centre - P["neck"]))[2])
        size = (1 + (z0 + go[:, 2]) / self.D) / (1 + z0 / self.D)
        assert len(go) == n
        return go[:, :2] * [self.ppm, -self.ppm], size

    def moves(self, fk, breath, hz=1.5, damp=0.42):
        """Displacement of every net point of the body in every picture, plate
        pixels, (n, gh, gw, 2)."""
        n = len(breath)
        P, q0 = self.P, self.own
        flat = lambda q: q @ self.B.T
        rest = flat(q0 - P["neck"])
        s0 = 1 + rest[..., 2] / self.D
        out = np.empty((n, self.gh, self.gw, 2), np.float32)
        b = breath - np.mean(breath)
        for i in range(n):
            q = np.zeros_like(q0)
            for k, w in self.w.items():
                R, p = fk[k]
                q += w[..., None] * ((q0 - P[k]) @ R[i].T + p[i])
            q += 0.011 * b[i] * self.air
            v = flat(q - P["neck"])
            k = (1 + v[..., 2] / self.D) / s0
            out[i, ..., 0] = (v[..., 0] * k - rest[..., 0]) * self.ppm
            out[i, ..., 1] = -(v[..., 1] * k - rest[..., 1]) * self.ppm * self.tall
        # The still ends below the belt: there he must not be lifted into view.
        end = ramp(self.actor.h + 0.0, self.actor.h * 0.80, self.py)
        out[..., 1] = np.where(out[..., 1] < 0, out[..., 1] * end, out[..., 1])
        return self._cloth(out, hz, damp)

    def _cloth(self, d, hz, damp, sub=4):
        """Linen: held at collar, shoulder and sash, late everywhere else."""
        y, v = d[0].copy(), np.zeros_like(d[0])
        w, h = 2 * np.pi * hz, 1 / FPS / sub
        out = np.empty_like(d)
        for i in range(len(d)):
            a = d[max(0, i - 1)]
            for s in range(sub):
                x = a + (d[i] - a) * (s + 1) / sub
                v += (w * w * (x - y) - 2 * damp * w * v) * h
                y += v * h
            out[i] = d[i] + (y - d[i]) * self.loose[..., None]
        return out

    def back(self, d, qx, qy):
        """Picture -> still: for plate positions (qx, qy) where the moved man is seen,
        the place on the still that landed there. d: one picture of moves()."""
        import cv2

        g = self.GRID
        at = lambda x, y: cv2.remap(d, (x / g).astype(np.float32), (y / g).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        x, y = qx, qy
        for _ in range(6):
            s = at(x, y)
            x, y = qx - s[..., 0], qy - s[..., 1]
        return x.astype(np.float32), y.astype(np.float32)
