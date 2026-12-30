"""Shot type "walk": V5's walking figure, on V6 feet and with looser cloth.

V5's own functions do the drawing, painting and grading. What changes: the
recording may be joined from two and set down again (gait.py), the camera may
stand still, contact comes from heel and ball, and the painter's freedom is given
place by place: robe much, hall little, head and hands hardly."""

import inspect
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

from engine import walk, worker as K
from engine.act import FPS

from . import boots, gait, measure
from . import hall as halls

MADE = {"v6:ba-buoc-roi-dung": gait.step_and_stop}


class Walker(walk.Walker):
    """A V5 walker whose recording is set on its feet again before he dresses."""

    def __init__(self, clip, seconds, fps=24, start=0.0, shift=1.0, twist=1.0, **k):
        made = clip in MADE
        super().__init__("st-di-rung" if made else clip, min(seconds, 3.0) if made else seconds, fps, 0.0 if made else start, **k)
        if made:
            self.m, self.start = MADE[clip](seconds + 0.5), 0.0
            p = self.m.pos["pelvis"]
            yaw = np.arctan2(*(p[-1] - p[0])[[0, 2]])
            c, s = np.cos(-yaw), np.sin(-yaw)
            self.turn, self.origin = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), np.array([p[0][0], 0, p[0][2]])
            self.n = round(seconds * fps)
        else:
            self.m = gait.stand(self.m, shift, twist)

    UPPER = ("ribs", "spine", "l-clavicle", "r-clavicle", "l-shoulder", "r-shoulder", "l-elbow", "r-elbow", "l-twist", "r-twist", "l-hand", "r-hand", "l-finger", "r-finger", "neck", "head")

    def pose(self, t):
        """V5's pose, but: he finishes turning away with chest and head only, for the
        foot he stands on cannot turn with him; and his arms swing like those of an
        older man in a heavy robe, from the shoulder, with the elbow nearly quiet."""
        late, self.late = self.late, None
        try:
            p = super().pose(t)
        finally:
            self.late = late
        PV = self.PIVOT
        at = lambda k: p[k][0] @ PV[k] + p[k][1]

        def turn(keys, q, c):
            for k in p:
                if k.startswith(keys):
                    p[k] = q @ p[k][0], q @ (p[k][1] - c) + c

        C = p["spine-3"][0]
        for s in "lr":
            arm = tuple(f"{s}-{k}" for k in ("shoulder", "elbow", "twist", "hand", "finger"))
            a, e, h = at(s + "-shoulder"), at(s + "-elbow"), at(s + "-hand")
            u, f = (e - a) / np.linalg.norm(e - a), (h - e) / np.linalg.norm(h - e)
            swing = np.degrees(np.arctan2(u @ C[:, 2], -u @ C[:, 1]))
            axis = np.cross(u, f)
            bend = np.degrees(np.arctan2(np.linalg.norm(axis), u @ f))
            if bend > 1:
                turn(arm[1:], walk.Rot.from_rotvec(-np.radians((1 - self.SWING[1]) * bend) * axis / np.linalg.norm(axis)).as_matrix(), e)
            turn(arm, walk.Rot.from_rotvec(np.radians((1 - self.SWING[0]) * (swing - 4)) * C[:, 0]).as_matrix(), a)
        if self.late and t < 1.3:
            chest, head = self.late
            turn(self.UPPER, walk._about(chest * (1 - walk._soft(t / 1.1))), at("ribs"))
            turn(("head",), walk._about((head - chest) * (1 - walk._soft((t - 0.1) / 1.1))), at("neck") if "neck" in p else at("head"))
        return self.reach(p, t) if self.lock else p

    SWING = (0.55, 0.60)  # what is left of the recorded swing: shoulder, elbow

    lock = None  # per foot: how far, at each moment, the ankle must go to stand still

    def dress(self, *a, **k):
        """First walk without a robe and see how each boot slides; then dress him."""
        self.lock, self.path = None, None
        for _ in range(2):
            self.anchor()
        return super().dress(*a, **k)

    def anchor(self):
        """One path for the whole man, by the lowest point of the soles he stands on,
        and for each leg what that path cannot settle: two feet on the floor never
        slide by the same amount. Hip and knee take that up (see `reach`)."""
        PV, n = self.PIVOT, self.n
        wide = np.array([self.stout, 1.0, 0.4 + 0.6 * self.stout])  # as `broaden` will do
        track = {s: ([], []) for s in "lr"}
        for i in range(n):
            p = self.pose(i / self.fps)
            for s, (heel, ball) in track.items():
                r, o = p[s + "-ankle"]
                heel.append((r @ [PV[s + "-ankle"][0], 0.0, -0.045] + o) * wide)
                ball.append((r @ (PV[s + "-toe"] * [1, 0, 1]) + o) * wide)
        drift, on, own = np.zeros((n, 3)), np.full(n, 1e-3), {}
        for s, (heel, ball) in track.items():
            heel, ball = np.array(heel), np.array(ball)
            c = measure.phases(heel, ball, self.fps)["any"]
            v = measure.sole_speed(heel, ball)
            both = (c & np.roll(c, 1)).astype(float)
            both[0] = 0
            own[s] = v, measure.runs(c)
            drift += v * both[:, None]
            on += both
        go = -gaussian_filter1d(drift / on[:, None], 0.8, axis=0) * [1, 0, 1]
        self.path = np.cumsum(go, axis=0)
        lock = {}
        for s, (v, runs) in own.items():
            fix, known = np.zeros((n, 3)), np.zeros(n, bool)
            for a, b in runs:
                e = np.cumsum(np.vstack([np.zeros(3), (v + go)[a + 1:b]]), 0) * [1, 0, 1]
                fix[a:b], known[a:b] = np.median(e, 0) - e, True
            at = np.flatnonzero(known)
            if len(at):
                for i in np.flatnonzero(~known):  # in the air: softly from one stand to the next
                    k = np.searchsorted(at, i)
                    lo, hi = at[max(0, k - 1)], at[min(k, len(at) - 1)]
                    u = 0.0 if hi <= lo else np.clip((i - lo) / (hi - lo), 0, 1)
                    fix[i] = fix[lo] + (fix[hi] - fix[lo]) * u * u * (3 - 2 * u)
            lock[s] = fix / wide + (self.lock[s] if self.lock else 0)
        self.lock = lock

    def reach(self, p, t):
        """Put each ankle where `lock` wants it: the leg swings at the hip and bends at
        the knee, in the plane it bends in anyway; the foot keeps its direction."""
        PV, at = self.PIVOT, lambda k: p[k][0] @ PV[k] + p[k][1]
        i = np.clip(t * self.fps, 0, self.n - 1)
        for s in "lr":
            by = np.array([np.interp(i, np.arange(self.n), q) for q in self.lock[s].T])
            hip, knee, ankle = (at(s + k) for k in ("-upper-leg", "-knee", "-ankle"))
            a, b = np.linalg.norm(knee - hip), np.linalg.norm(ankle - knee)
            old, new = ankle - hip, ankle + by - hip
            far = min(np.linalg.norm(new), 0.9995 * (a + b))
            ahead = new / np.linalg.norm(new)
            side = knee - hip - (knee - hip) @ old / (old @ old) * old
            side = side - side @ ahead * ahead
            side = side / (np.linalg.norm(side) + 1e-9)
            c = np.clip((a * a + far * far - b * b) / (2 * a * far), -1, 1)
            bend = hip + a * (c * ahead + np.sqrt(1 - c * c) * side)
            end = hip + far * ahead

            def swing(u, v):  # the shortest turn from u to v
                x = np.cross(u, v)
                d = np.linalg.norm(x)
                return walk.Rot.from_rotvec(x / (d + 1e-12) * np.arctan2(d, u @ v)).as_matrix()

            q1, q2 = swing(knee - hip, bend - hip), swing(ankle - knee, end - bend)
            for k in p:
                r, o = p[k]
                if k.startswith((s + "-upper-leg", s + "-hip")):
                    p[k] = q1 @ r, q1 @ (o - hip) + hip
                elif k.startswith((s + "-knee", s + "-lower-leg")):
                    p[k] = q2 @ r, q2 @ (o - knee) + bend
                elif k.startswith((s + "-ankle", s + "-toe", s + "-foot")):
                    p[k] = r, o + (end - ankle)
        return p

    def plant(self):
        """V5 moved the whole man so that the ball of the foot stands still, also while
        he lands on the heel and the ball is still on its way down. Here the point he
        stands on is the lowest one of the sole, heel first, ball last."""
        for f, by in zip(self.frames, self.path):
            for k in f.keys() - {"pose"}:
                f[k] = (f[k] + by).astype("f4")
            f["pose"] = {k: (r, o + by) for k, (r, o) in f["pose"].items()}

    def feet(self):
        """Heel and ball of the dressed, broadened man in every picture."""
        PV = self.PIVOT
        out = {}
        for s in "lr":
            heel, ball = np.array([PV[s + "-ankle"][0], 0.0, -0.045]), PV[s + "-toe"] * [1, 0, 1]
            out[s] = tuple(np.array([self.boot(f, s, q) for f in self.frames]) for q in (heel, ball))
        return out


class Stage(walk.Stage):
    """V5's stage, with the shadow that ties a boot to the floor: tight and dark
    under the part that carries, gone as soon as that part leaves the ground."""

    under = None  # per picture: [(world point, weight 0..1)]
    size, pair, shoes = (walk.W, walk.H), None, {}

    def draw(self, walker, fr, cam):
        """V5's figure without his bare feet, and boots in their place."""
        x, y, _ = walker.V.T
        foot = (y < 0.44) & (abs(x) < 0.36)
        body = fr["body"].copy()
        for s, side in (("l", 1), ("r", -1)):  # each foot folded up into one point inside its boot
            body[foot & (x * side > 0)] = walker.boot(fr, s, self.PIVOT_(walker, s))
        bare = super().draw(walker, dict(fr, body=body), cam)
        self.pair = self.pair or boots.Pair(self.ctx, self.gl)
        self.pair.draw(self, walker, fr, cam)
        a = self._read()
        self.shoe = (a[..., 3] * (np.abs(a - bare).max(2) > 0.004) * 255).astype(np.uint8)  # what is seen of them
        return a

    @staticmethod
    def PIVOT_(walker, s):
        return walker.PIVOT[s + "-ankle"]

    def frame(self, walker, i, cam, empty=False):
        out = super().frame(walker, i, cam, empty)
        if not empty:
            self.shoes[i] = self.shoe
        if self.under is None or empty:
            return out
        lay = np.zeros((walk.H, walk.W), np.float32)
        for q, much in self.under[i]:
            u, v, z = self.pixel([q[0], 0, q[2]], cam)
            k = self.f / z
            one = np.zeros_like(lay)
            cv2.ellipse(one, (int(u * 8), int(v * 8)), (int(0.082 * k * 8), int(0.026 * k * 8)), 0, 0, 360, float(much), -1, cv2.LINE_AA, 3)
            lay = np.maximum(lay, one)
        near = cv2.GaussianBlur(lay, (0, 0), 3.0)
        self.shade = np.maximum(self.shade, near)
        free = 1 - self.matte.astype(np.float32) / 255
        return out * (1 - 0.72 * near * free)[..., None]


def length(clip):
    from clips import load

    return load(clip).seconds


def staged(sp, total, lead):
    """V5's staging, with a walker of ours and, if asked, a camera on a tripod."""
    from PIL import Image

    c, side = sp["cast_spec"], sp["facing"]
    back = c["plates"]["back"]
    back = dict(back, rgba=np.asarray(Image.open(K.HERE / "cast" / f"{back['file']}.webp").convert("RGBA")))
    made = sp["clip"] in MADE
    begin = 0.0 if made else walk.passing(sp["clip"], max(0.0, sp.get("clip_start", 0.0) - lead / FPS))
    if not made:  # a recording that ends before the shot does would leave him standing in mid-step
        begin = float(np.clip(begin, 0.0, max(0.0, length(sp["clip"]) - total / FPS)))
    glance = lambda t: side * float(np.interp(t, *zip(*sp.get("glance", [(0, 0)]))))
    turn = [side * v for v in sp["turn"]] if sp.get("turn") else None
    w = Walker(sp["clip"], total / FPS, FPS, start=begin, shift=sp.get("shift", 1.12), twist=sp.get("twist", 1.12), turn=turn, stout=c.get("stout", 1.2), glance=glance)
    w.n = total
    w.dress(seed=sp["seed"] % 97)
    if sp.get("tripod") is not None:
        # A camera that never moves: whatever slips now, slips on the floor. It stands where
        # the hall was photographed from, so the floor needs no clearing: nothing hides it.
        t = dict(far=4.6, aside=0.35, lens=1300.0, eye=305.0) | sp["tripod"]
        place = sp["set_spec"]
        hall = walk.Set3D(K.HERE.parent / t["photo"], place["horizon"], place["vanish"], haze=0.12) if t.get("photo") else K._set(sp, 0.12)
        st = Stage(hall, dict(robe=c["robe"], sash=c["sash"]), lens=t["lens"], yaw=0.0, eye=t["eye"], light=0.80, soft=3.2, tail=False)
        st.u0 = walk.W / 2 + (hall.cx - 640) * t["lens"] / hall.f
        hips = w.hips(w.frames[0])
        cam = np.repeat(np.array([[hips[0] + t["aside"] * side, hall.eye, hips[2] - t["far"]]]), total, 0)
        st.origin = cam[0] - np.array([0, hall.eye, 0])
    else:
        st = Stage(K._set(sp, sp["set_spec"].get("haze", 0), walked=True), dict(robe=c["robe"], sash=c["sash"]), lens=1230.0, yaw=-13.0 * side, eye=222.0, light=0.80, soft=3.2, tail=False)
        cam = walk.camera(w, 4.05, 4.2, side=0.80 * side, seed=sp["seed"])
        st.origin = cam[0] - np.array([0.48 * side, 1.30, 0.95])
        if halls.ready(sp["set"], side):
            st.hall, st.soft = halls.load(st.hall, sp["set"], side), 1.4  # sharp by itself, so less lens on it
    st.wear(w, cam[0], back, flip=side != back.get("faces", 1))
    st.under = [[] for _ in range(total)]
    for heel, ball in w.feet().values():
        c = measure.phases(heel, ball, FPS)
        for p, on, k in ((heel, c["heel"], 0.95), (ball, c["toe"], 1.0)):
            soft = gaussian_filter1d(on.astype(float), 0.7)  # weight comes and goes within two pictures
            for i in range(total):
                st.under[i].append((p[i], k * soft[i] * float(np.clip(1 - p[i, 1] / 0.05, 0, 1))))
    contact(sp, w, st, cam, lead)
    return w, st, cam


def contact(sp, w, st, cam, lead):
    """Write down where every boot stands and when, for sound and for the checks."""
    n, note = sp["frames"], {}

    def hem(i, q):  # the row where his robe ends, over a point of a boot
        u, v, _ = st.pixel(np.asarray(w.frames[i]["skirt"], float).T, np.asarray(cam[i])[:, None])
        near = abs(u - st.pixel(q, cam[i])[0]) < 14
        return round(float(v[near].max()), 1) if near.any() else 0.0

    for s, (heel, ball) in w.feet().items():
        # Contact is read from the whole walk, also from what comes before the cut: a foot
        # that is just leaving in the first pictures cannot be told from those alone.
        c = {k: v[lead:lead + n] for k, v in measure.phases(heel, ball, FPS).items()}
        heel, ball = heel[lead:lead + n], ball[lead:lead + n]
        see = lambda p: [[round(float(v), 2) for v in st.pixel(q, cam[lead + i])[:2]] for i, q in enumerate(p)]
        note[s] = dict(heel_on=c["heel"].astype(int).tolist(), ball_on=c["toe"].astype(int).tolist(), heel_px=see(heel), ball_px=see(ball),
                       slip_mm=[[int(a), int(b), round(1000 * float(d), 2)] for a, b, d in measure.skid(heel, ball, FPS, c["any"])],
                       hem_px=[hem(lead + i, (heel if c["heel"][i] and not c["toe"][i] else ball)[i]) for i in range(n)],
                       lands=[round(float(a) / FPS, 3) for a, b in measure.runs(c["any"]) if a > 0])
    # Where the sash is: the check looks there and nowhere else.
    note["belt"] = []
    for i in range(lead, lead + n):
        m, hips = st.marks(w, i, cam[i]), w.hips(w.frames[i])
        a, b = sorted(float(st.pixel(np.asarray(hips) + [d, 0, 0], cam[i])[0]) for d in (-0.13, 0.13))
        note["belt"].append([round(q, 1) for q in (a, m[1] * walk.H, b, m[2] * walk.H)])
    note["camera"] = [[round(float(v), 5) for v in q] for q in cam[lead:lead + n]]
    note["lens"] = dict(f=st.f, u0=st.u0, v0=st.v0, turn=list(st.cs), size=[walk.W, walk.H])
    Path(sp["out"]).with_suffix(".feet.json").write_text(json.dumps(note))


LEAD = 4  # V5 drops that many pictures at the start


def leash(outline, size, free, head):
    """How far the painter may go, for every token (32 pixels, 4 pictures).

    outline: (n, H, W) where the staged man is. free: cloth, foot, hall, each 0..1.
    head: tokens where his head is, with their own limit; others 1. With all of the man
    and a hand's breadth around him set free, legs grew 65 pixels longer than staged and
    the boots stood nowhere near the spots they are locked to. So there is room for a
    swinging sleeve at the sides and above, none below the soles, and little at the feet."""
    from engine import video

    n = len(outline)
    fit = lambda q: cv2.resize(q, tuple(size), interpolation=cv2.INTER_AREA)
    him, feet = [], []
    for q in outline:
        q = np.asarray(q)
        q = cv2.dilate(cv2.dilate(q, np.ones((1, 51), np.uint8)), np.ones((25, 1), np.uint8), anchor=(0, 0))
        rows = np.flatnonzero((q > 127).any(1))
        f = np.zeros_like(q)
        if len(rows):
            f[int(rows[-1] - 0.085 * np.ptp(rows)):rows[-1] + 1] = 255
        him.append(fit(q)), feet.append(fit(np.minimum(q, f)))
    him, feet = video.tokens(np.stack(him), 0.10), video.tokens(np.stack(feet), 0.03)
    cap = np.where(feet, free["foot"], np.where(him, free["cloth"], free["hall"]))
    return np.where(head < 1, np.minimum(head, cap), cap).astype(np.float32)


def tidy(film, plan, marks):
    """What the painter likes too much: boots like mirrors, folds as black as holes. The
    first shine only as far as old leather does, the second stay cloth in the shade."""
    lum = np.float32([0.3, 0.59, 0.11])
    v = np.arange(film.shape[1], dtype=np.float32)[:, None] / film.shape[1]
    out = np.empty_like(film)
    for i, (f, g) in enumerate(zip(film, plan)):
        y = f.astype(np.float32) / 255
        him = cv2.GaussianBlur(cv2.dilate(np.asarray(g[..., 3]), np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 2)
        hem = np.clip((v - marks[i][3] + 0.005) / 0.015, 0, 1)
        l = y @ lum
        dull = np.where(l > 0.09, 0.09 + 0.09 * np.tanh((l - 0.09) / 0.22), l)
        boots = (him * hem)[..., None]
        leather = dull[..., None] * (0.6 * np.float32([1.04, 1.0, 0.95]) + 0.4 * y / np.maximum(l, 0.01)[..., None])
        y = y * (1 - boots) + leather * boots
        robe = him * (1 - hem) * np.clip((v - marks[i][0]) / 0.02, 0, 1) * (np.asarray(g[..., 6]) < 60)
        least = 0.55 * cv2.GaussianBlur(np.asarray(g[..., :3]).astype(np.float32) / 255 @ lum, (0, 0), 6)
        lift = np.where(l < 1.6 * least, least + 0.6 * least * np.exp(np.minimum(l - 1.6 * least, 0) / (0.6 * least + 1e-4)), l)
        hue = cv2.GaussianBlur(np.asarray(g[..., :3]).astype(np.float32) / 255, (0, 0), 6)
        hue = hue / (hue @ lum + 1e-3)[..., None]
        y = y + ((lift - l) * robe)[..., None] * hue
        out[i] = (y.clip(0, 1) * 255 + 0.5).astype(np.uint8)
    return out


def burr(m, crown_, size=19):
    """What sticks out of his shoulders beside the hair, thinner than `size` pixels: a corner of
    the collar, bent outward by the staging, on which the painter then built a black lump."""
    on = crown_ > 0.5
    if not on.any():
        return np.zeros(m.shape, np.uint8)
    end = np.flatnonzero(on.any(1))[-1]
    body = np.maximum(m, crown_) > 0.5
    smooth = cv2.morphologyEx(body.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size)))
    q = (body & (smooth == 0) & ~on).astype(np.uint8)
    x = np.flatnonzero(on.any(0))  # beside the hair only: the round of his shoulders is his
    near = int(0.6 * (x[-1] - x[0] + 1))
    q[end:], q[:, : max(0, x[0] - near)], q[:, x[-1] + near:] = 0, 0, 0
    k, lab, st, _ = cv2.connectedComponentsWithStats(q)
    return np.isin(lab, [j for j in range(1, k) if st[j, 4] > 5]).astype(np.uint8)


def within(film, plan, who):
    """The painted man in the staged outline. -> film, who.

    His own edge was never quite there: a bluish haze beside the shoulder, a flap of the
    staged robe where he had made him narrower, crumbs along the hem. The staged edge is
    one line that moves as the body does. What the painter left empty within it is filled
    with his own cloth from right beside it. Hair stays as soft as he painted it."""
    dot = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
    lum = np.float32([0.3, 0.59, 0.11])
    out, outline = np.empty_like(film), np.empty_like(who)
    for i, (f, g, a) in enumerate(zip(film, plan, who)):
        h, w = f.shape[:2]
        y, a = f.astype(np.float32) / 255, cv2.resize(np.asarray(a, np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
        m = np.asarray(g[..., 3], np.float32) / 255
        crown_ = cv2.dilate(np.asarray(g[..., 6]), dot(5)).astype(np.float32) / 255  # head and hair: both outlines may count
        m = np.clip((cv2.GaussianBlur(m, (0, 0), 1.8) - 0.5) * 2.2 + 0.5, 0, 1)  # the steps of a mesh
        gone = burr(m, crown_)
        if gone.any():
            gone = cv2.dilate(gone, dot(11)) * (crown_ < 0.1) * (cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_OPEN, dot(19)) == 0)
            u, v, a_, b_ = cv2.boundingRect(gone)
            at = slice(max(0, v - 24), v + b_ + 24), slice(max(0, u - 24), u + a_ + 24)
            # The hall behind it, from the staged hall beside it: next to him the painter's has his blue in it.
            clean = np.asarray(g[..., :3][at], np.float32) / 255
            hall = ((m[at] < 0.05) & (gone[at] == 0)).astype(np.float32)
            near = lambda z, s: cv2.GaussianBlur(z, (0, 0), s)
            fill = near(clean * hall[..., None], 5) / np.maximum(near(hall, 5), 1e-3)[..., None]
            k = near(gone[at].astype(np.float32), 0.8)[..., None]
            y[at] = y[at] * (1 - k) + fill * k
            m = m * (1 - gone)
        q, l = np.asarray(g[..., :3], np.float32) / 255, y @ lum
        sash = ((q[..., 0] - q[..., 2]) > 0.6 * (q @ lum) + 0.02) & (m > 0.5) & (crown_ < 0.1)
        cloth = ((y[..., 0] - y[..., 2]) < 0.10 * (l + 0.05)) | (l < 0.03) | (cv2.dilate(sash.astype(np.uint8), dot(15)) > 0)
        inside = cv2.distanceTransform((m > 0.9).astype(np.uint8), cv2.DIST_L2, 5)
        sure = cv2.erode((((a > 0.7) & cloth & (inside > 0)) | (inside > 16)).astype(np.uint8), dot(9))  # hall shows through at his edge only
        k, lab, st, _ = cv2.connectedComponentsWithStats(sure)
        if k > 1:
            sure = np.isin(lab, 1 + np.flatnonzero(st[1:, 4] > 150)).astype(np.uint8)
        s = sure.astype(np.float32)
        acc, have = y * s[..., None], s.copy()
        for q in (3, 7, 15, 31):
            v = cv2.GaussianBlur(s, (0, 0), q)
            need = np.clip(1 - have, 0, 1) * (v > 4e-3)
            acc += cv2.GaussianBlur(y * s[..., None], (0, 0), q) / np.maximum(v, 4e-3)[..., None] * need[..., None]
            have = np.minimum(1, have + need)
        far = cv2.distanceTransform(1 - sure, cv2.DIST_L2, 5)
        z = np.clip((far - 1) / 5, 0, 1) * np.clip(m * 1.5, 0, 1) * (1 - crown_) * (have > 0.5)
        y = y * (1 - z[..., None]) + acc * z[..., None]
        out[i] = (y.clip(0, 1) * 255 + 0.5).astype(np.uint8)
        outline[i] = cv2.resize(m * (1 - crown_) + np.maximum(np.minimum(a, cv2.dilate(m, dot(5))), m) * crown_, outline.shape[2:0:-1], interpolation=cv2.INTER_AREA)
    return out, outline


def beside(film, plan, who):
    """Away from him the staged picture itself: it moves with the camera and with nothing else."""
    out = np.empty_like(film)
    for i, (f, g, a) in enumerate(zip(film, plan, who)):
        a = cv2.resize(np.asarray(a, np.float32), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR)
        a = np.maximum(a, np.asarray(g[..., 3], np.float32) / 255)
        m = cv2.GaussianBlur(cv2.dilate(a, np.ones((3, 3), np.uint8)).clip(0, 1), (0, 0), 0.8)[..., None]
        out[i] = (f * m + np.asarray(g[..., :3], np.float32) * (1 - m) + 0.5).clip(0, 255).astype(np.uint8)
    return out


def floor(take, plan, shoes, marks):
    """From the hem down the staged picture counts: boots, their shadow and the carpet they
    stand on. The painter's own boots were a smear a few pixels off. He keeps the robe: where
    his hem hangs lower than the staged one it is cut there, where it ends higher the staged
    cloth shows until it is reached."""
    H_, W_ = plan.shape[1:3]
    rows = np.arange(H_, dtype=np.float32)[:, None]
    lum = np.float32([0.3, 0.59, 0.11])
    for (y, a), g, shoe, at in zip(take, plan, shoes, marks):
        him = np.asarray(g[..., 3])
        skirt = (him > 127) & (shoe < 64) & (rows > (at[2] + 0.3 * (at[3] - at[2])) * H_)
        shoe = cv2.morphologyEx(shoe, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))  # hairlines along his outline are no boot
        cols = skirt.any(0)
        if cols.any():
            hem = np.full(W_, -1.0, np.float32)
            hem[cols] = H_ - 1 - skirt[::-1, cols].argmax(0)
            # Beside the hem the edge of the robe leans: a column that ends up there, steeply above
            # its neighbours, ends in the edge and not in the hem.
            at_ = np.flatnonzero(cols & (hem > np.median(hem[cols]) - 50))
            i, j = 0, len(at_)
            while i + 6 < j and hem[at_[i + 6]] - hem[at_[i]] > 12:
                i += 1
            while j - 7 > i and hem[at_[j - 7]] - hem[at_[j - 1]] > 12:
                j -= 1
            at_ = at_[i:j]
            cols = np.isin(np.arange(W_), at_)
            wide = (np.arange(W_) > at_[0] - 60) & (np.arange(W_) < at_[-1] + 60)
            hem = np.interp(np.arange(W_), at_, hem[cols]).astype(np.float32)
            hem = np.maximum(hem, cv2.GaussianBlur(hem[None], (0, 0), 5)[0] + 1)  # folds of a mesh end in steps, linen does not
            sole = np.flatnonzero((shoe > 64).any(1))
            low = (sole[-1] if len(sole) else hem.max()) + 30
            l = y @ lum
            blue = cv2.GaussianBlur(((y[..., 2] - y[..., 0]) / (l + 0.02)).astype(np.float32), (0, 0), 1.0)
            under = (rows > hem[None]) & (rows < low)
            # No cloth of his: hall, or something black that is not his blue. Lamplight on
            # the edge of the robe is grey, and it is cloth.
            none = (a < 0.5) | ((l < 0.05) & (blue < 0.10))
            gap = (rows <= hem[None]) & (rows > hem[None] - 40) & none & cols[None]
            gap = cv2.morphologyEx(gap.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
            z = (under & wide[None]) | gap | (cv2.dilate(shoe, np.ones((9, 9), np.uint8)) > 64) & (rows > hem[None] - 12) & ~(skirt & ~none)
            z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 1.2) * np.clip((low - rows) / 20, 0, 1)
            q = np.asarray(g[..., :3]).astype(np.float32) / 255
            on, b = shoe > 200, q @ lum
            if on.sum() > 50:  # the haze of the hall lay on his boots and made them mud: leather has a light and a dark side
                k = np.clip(b / np.percentile(b[on], 85), 0.25, 1.4) ** 1.1
                q = q * (1 + (1.1 * k - 1) * cv2.GaussianBlur(shoe.astype(np.float32) / 255, (0, 0), 0.7))[..., None]
            y = y * (1 - z[..., None]) + q * z[..., None]
            a = a * (1 - z) + him.astype(np.float32) / 255 * z
        yield y, a


def locks(take, plan):
    """The loose hair on his neck, from the still too. Left to the painter it was thin
    enough to see the hall through, and looked like a beard put on from behind."""
    lum = np.float32([0.3, 0.59, 0.11])
    for (y, a), g in zip(take, plan):
        t = (np.asarray(g[..., 6]).astype(np.float32) - np.asarray(g[..., 8]).astype(np.float32)).clip(0, 255) / 255
        if t.max() > 0.5:
            q = np.asarray(g[..., :3]).astype(np.float32) / 255
            hair = np.clip((0.17 - q @ lum) / 0.05, 0, 1) * np.clip((0.07 - (q[..., 0] - q[..., 2])) / 0.03, 0, 1)  # not the ear, not the cheek
            m = cv2.GaussianBlur(t * hair, (0, 0), 0.7)
            y = y * (1 - m[..., None]) + (q * 0.85) * m[..., None]
            a = np.maximum(a, m)
        yield y, a


def walking(sp, out):
    """V5's worker.walking with the parts above put in, then put back."""
    from engine import video

    keep = K.staged, K._paint, K.finish, K.crown
    shoes = {}  # per picture of the staging: what is seen of his boots

    def staged_(sp_, total, lead):
        w, st, cam = staged(sp_, total, lead)
        st.shoes = shoes
        return w, st, cam

    def crown(take, who, plan):
        return floor(locks(keep[3](take, who, plan), plan), plan, [shoes[LEAD + i] for i in range(len(plan))], crown.marks)
    free = sp.get("free")

    def paint(sp_, video_, z, kept, look=None, cap=None):
        if free is not None and cap is not None:  # cap came in as: head = hold, everything else = 1
            g = np.load(Path(out).with_suffix(".tmp.npy"), mmap_mode="r")
            cap = leash(g[..., 3], sp_["paint_size"], free, cap)
        import torch

        from . import close as C

        painter = video.Painter(sp_["models"])
        x = C.sample(painter, np.load(sp_["text"]), z, look, cap, sp_["seed"], sp_["paint_steps"], lambda q: print(q, flush=True), free["hall"] if free else 0.0)
        torch.save(x, kept.with_suffix(".part"))
        kept.with_suffix(".part").replace(kept)

    def finish(film, plan, who, marks, sp_):
        # The staged walk is kept beside the shot: check.py lays the finished feet over it.
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{walk.W}x{walk.H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                              str(Path(out).with_suffix(".guide.mp4"))], stdin=subprocess.PIPE)
        for q in plan:
            p.stdin.write(np.ascontiguousarray(q[..., :3]).tobytes())
        p.stdin.close()
        p.wait()
        crown.marks = marks
        film, who = within(film, plan, who)
        if sp_.get("tripod") is not None or halls.ready(sp_["set"], sp_["facing"]):  # a photograph or a hall painted once
            film = beside(film, plan, who)
        yield from keep[2](tidy(film, plan, marks), plan, who, marks, sp_)

    K.staged, K._paint, K.finish, K.crown = staged_, paint if free else keep[1], finish, crown
    try:
        # V5 names the painting it keeps after guide, prompt and seed. What V6 lets the
        # painter do has to be in that name too; the prompt is used for nothing else there.
        from . import close as C

        m = K.walking(dict(sp, prompt=sp["prompt"] + C.key(sp["models"], free, inspect.getsource(leash))) if free is not None else sp, out)
    finally:
        K.staged, K._paint, K.finish, K.crown = keep
    feet = json.loads(Path(out).with_suffix(".feet.json").read_text())
    # A footstep is heard when the heel meets the floor in the picture.
    m["steps"] = sorted([t, s, 1.0] for s in "lr" for t in feet[s]["lands"])
    m["slip_mm"] = max([q[2] for s in "lr" for q in feet[s]["slip_mm"]] or [0.0])
    return m
