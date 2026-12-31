"""Shot type "walk": V5's walking figure, on V6 feet and with looser cloth.

V5's own functions do the drawing, painting and grading. What changes: the
recording may be joined from two and set down again (gait.py), the camera may
stand still, contact comes from heel and ball, and the hall is one that was painted once
(hall.py) and goes with the boots the painter gave him (ground.py)."""

import inspect
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import median_filter, gaussian_filter, gaussian_filter1d

from engine import act, qa, walk, worker as K
from engine.act import FPS

from . import boots, gait, ground, measure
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
        foot he stands on cannot turn with him; and his arms swing a little
        less than the recorded man's, who wore no robe."""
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

    SWING = (0.90, 0.85)  # what is left of the recorded swing: shoulder, elbow

    lock = None  # per foot: how far, at each moment, the ankle must go to stand still

    def dress(self, *a, **k):
        """First walk without a robe and see how each boot slides; then dress him."""
        self.lock, self.path = None, None
        for _ in range(2):
            self.anchor()
        frames = super().dress(*a, **k)
        for fr in self.frames if frames is None else frames:
            for s in "lr":
                fr[s] = self.hem(fr[s])
        return frames

    CUFF = 0.92  # how much of V5's sleeve is left

    def hem(self, q):
        """V5's sleeve ends beyond the wrist and only the tips of his fingers look out of it;
        from those the painter makes a small fist or nothing. Taken up, it shows him a hand."""
        q = np.asarray(q)
        x = q.reshape(18, -1, 3)
        at = np.linspace(0, 17 * self.CUFF, 18)
        i = np.minimum(at.astype(int), 16)
        t = (at - i)[:, None, None].astype(x.dtype)
        return (x[i] * (1 - t) + x[i + 1] * t).reshape(q.shape)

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
        cam = walk.camera(w, 4.3, 4.45, side=0.80 * side, seed=sp["seed"])
        st.origin = cam[0] - np.array([0.48 * side, 1.30, 0.95])
        if halls.ready(sp["set"], side):
            st.hall, st.soft = halls.load(st.hall, sp["set"], side), 1.4  # sharp by itself, so less lens on it
    st.pal = dict(st.pal, skin=tuple(1.6 * q for q in st.pal["skin"]))  # V5 kept his hands in the dark of the sleeve; nobody could see them there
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


def tidy(film, plan, marks, who=None, skin=None):
    """What the painter likes too much: boots like mirrors, folds as black as holes. The
    first shine only as far as old leather does, the second stay cloth in the shade."""
    lum = np.float32([0.3, 0.59, 0.11])
    v = np.arange(film.shape[1], dtype=np.float32)[:, None] / film.shape[1]
    out = np.empty_like(film)
    for i, (f, g) in enumerate(zip(film, plan)):
        y = f.astype(np.float32) / 255
        # who: his outline as painted, when he has been cut out. It is not quite the staged one: the
        # corner of a skirt beyond that stayed pale, and between waist and sleeve the hall is seen.
        near_him = cv2.GaussianBlur(cv2.dilate(np.asarray(g[..., 3]), np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 2)
        him = near_him if who is None else ground.large(who[i], f.shape[1::-1]).clip(0, 1)
        hem = np.clip((v - marks[i][3] + 0.005) / 0.015, 0, 1)
        l = y @ lum
        dull = np.where(l > 0.12, 0.12 + 0.12 * np.tanh((l - 0.12) / 0.26), l)
        boots = (him * hem)[..., None]
        leather = dull[..., None] * (0.6 * np.float32([1.04, 1.0, 0.95]) + 0.4 * y / np.maximum(l, 0.01)[..., None])
        y = y * (1 - boots) + leather * boots
        if who is not None:
            # Between two boots the carpet lies in their shade. A sliver of light he left there, white
            # and as sharp as a cut, looked like the paper behind a cut-out.
            m = (him > 0.5).astype(np.uint8)
            slit = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((1, 27), np.uint8)) * (1 - m)
            slit = cv2.GaussianBlur(cv2.dilate(slit, np.ones((3, 5), np.uint8)).astype(np.float32), (0, 0), 1.0) * hem
            l = y @ lum
            shade = np.where(l > 0.10, 0.10 + 0.10 * np.tanh((l - 0.10) / 0.30), l) / np.maximum(l, 1e-3)
            y = y * (1 - slit * (1 - shade))[..., None]
        robe = him * (1 - hem) * np.clip((v - marks[i][0]) / 0.02, 0, 1) * (np.asarray(g[..., 6]) < 60)
        # What he was staged in there. Where the sash was staged and a sleeve painted over it, the
        # cloth beside it counts, or the shade under his arm glows red.
        q = np.asarray(g[..., :3]).astype(np.float32) / 255
        red = lambda c: np.clip(((c[..., 0] - c[..., 2]) / (c @ lum + 0.03) - 0.25) / 0.35, 0, 1)
        w = ((1 - red(q)) * (np.asarray(g[..., 3]) > 128)).astype(np.float32)
        near_ = [cv2.GaussianBlur(v, (0, 0), 6) for v in (q * w[..., None], w)]
        size = y.shape[1::-1]
        far_ = [cv2.resize(cv2.GaussianBlur(cv2.resize(v, (size[0] // 8, size[1] // 8), interpolation=cv2.INTER_AREA), (0, 0), 5), size) for v in (q * w[..., None], w)]
        cloth = (near_[0] + 0.03 * far_[0] + 1e-6) / (near_[1] + 0.03 * far_[1] + 1e-6)[..., None]
        sash = cv2.GaussianBlur(red(y), (0, 0), 1.5)[..., None]
        near = cv2.GaussianBlur(q, (0, 0), 6) * sash + cloth * (1 - sash)
        blue = cv2.GaussianBlur((y[..., 0] - y[..., 2] < 0.35 * l + 0.02).astype(np.float32), (0, 0), 1)  # the sash has its own keeper; what is black has no colour
        if who is not None:
            y = under_the_arm(y, him, near_him, hem)
        y = wool(y, near, robe * blue)
        # A hand may be missing from his outline, but it is not looked for down where the carpet is warm.
        arm = v < marks[i][2] + 0.6 * (marks[i][3] - marks[i][2])
        y, k = tanned(y, np.maximum(him, near_him * arm) * (1 - hem) * np.clip((v - marks[i][2] - 0.02) / 0.02, 0, 1))
        if skin is not None:
            skin.append((k[..., 0] * 255 + 0.5).astype(np.uint8))
        out[i] = (y.clip(0, 1) * 255 + 0.5).astype(np.uint8)
    return out


def wool(y, near, robe, less=0.50, crease=0.012):
    """Folds of wool in a hall of lamps are neither black holes nor wet silk. near: the cloth as it
    was staged. The whole range of the painter's light, from the blackest fold to the brightest, is
    drawn together as one, in steps as the eye sees them. Lifted off black and held below white, as
    it was at first, only the steep middle of a soft shadow was left between two flat tones: a
    patch with a cut edge, that crept over his skirt like ink. And where a shade ends as if it were
    cut, it is given a slope; the small creases under the sash are not that high, and stay."""
    lum = np.float32([0.3, 0.59, 0.11])
    l, n = np.maximum(y @ lum, 0), near @ lum
    on = robe[::4, ::4] > 0.8
    if on.sum() < 50:
        return y
    eye = lambda q: np.cbrt(q + 0.002)
    v = eye(l)
    fold = cv2.GaussianBlur(v, (0, 0), 1.2)  # the thread of the cloth is not touched
    w = robe.astype(np.float32)
    soft = lambda q, s: cv2.GaussianBlur(q * w, (0, 0), s) / (cv2.GaussianBlur(w, (0, 0), s) + 1e-3)
    broad = soft(fold, 8)
    fine = less * 1.5 * (fold - broad)
    mid = float(np.median(broad[::4, ::4][on]))
    d = less * (broad - mid)
    d = np.where(d < 0, 0.16 * np.tanh(d / 0.16), 0.24 * np.tanh(d / 0.24))  # and however black, a third of the light around it
    want = float(eye(0.9 * np.median(n[::4, ::4][on]))) + d + crease * np.tanh(fine / crease) + 0.008 * np.tanh(0.6 * (v - fold) / 0.008)
    want = np.maximum(np.maximum(want, 0) ** 3 - 0.002, 0.004)
    up = np.maximum(want - l, 0)[..., None] * near / (n + 1e-3)[..., None]
    return y + (y * (np.minimum(want / np.maximum(l, 1e-3), 1) - 1)[..., None] + up) * robe[..., None]


def under_the_arm(y, him, near_him, hem, wide=61):
    """Between his waist and his sleeve the hall is seen, and it lies in his shade there. The
    painter left it paler than the hall beside him: the paper behind a cut-out."""
    lum = np.float32([0.3, 0.59, 0.11])
    few = lambda q: cv2.resize(q, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    m = (him > 0.5).astype(np.uint8)
    slit = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((1, wide), np.uint8)) * (1 - m)
    if not slit.any():
        return y
    slit = cv2.GaussianBlur(cv2.dilate(slit, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0) * (1 - hem) * (1 - him)
    free = 1 - few(cv2.dilate(np.maximum(near_him, him), np.ones((17, 17), np.uint8)))
    size, soft = y.shape[1::-1], lambda q: cv2.GaussianBlur(q, (0, 0), sigmaX=16, sigmaY=2)
    beside = cv2.resize(soft(few(y) * free[..., None]) / (soft(free) + 1e-3)[..., None], size)
    l, b = cv2.GaussianBlur(y @ lum, (0, 0), 2), beside @ lum
    k = np.minimum(1, 0.62 * b / np.maximum(l, 1e-3))[..., None]
    shaded = y * k * 0.5 + 0.5 * (y @ lum)[..., None] * k * beside / (b + 1e-3)[..., None]
    return y + (shaded - y) * (slit * (b > 0.01))[..., None]


def tanned(y, below):
    """His hands have one colour. Beside a red pillar the painter let the left one glow red. And
    a hand is whole: its palm, in the shade, is skin too. Gives back the picture and the hands."""
    lum = np.float32([0.3, 0.59, 0.11])
    l = cv2.GaussianBlur(y, (0, 0), 1.0)
    warm = np.clip(((l[..., 0] - l[..., 2]) / (l @ lum + 0.03) - 0.30) / 0.15, 0, 1) * (below > 0.5)
    dot = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
    hand = cv2.morphologyEx((warm > 0.5).astype(np.uint8), cv2.MORPH_OPEN, dot(7))
    whole = cv2.morphologyEx(hand, cv2.MORPH_CLOSE, dot(15))
    whole = np.maximum(hand, whole * (cv2.GaussianBlur(warm, (0, 0), 3) > 0.25)).astype(np.uint8)
    k = (cv2.GaussianBlur(cv2.dilate(whole, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.2) * np.maximum(warm, whole))[..., None]
    l = y @ lum
    w = cv2.GaussianBlur(whole.astype(np.float32), (0, 0), 6)
    mean = cv2.GaussianBlur(l * whole, (0, 0), 6) / (w + 1e-3)
    l = 0.22 * (np.maximum(l, 0.01) / (mean + 0.03)) ** 0.75  # one light for the whole hand; what parts the fingers stays
    return y * (1 - k) + 0.32 * np.tanh(l / 0.32)[..., None] * SKIN * k, k


def steady(film, plan, marks, who=None, slow=3.6):
    """The light on the sash may come and go with his arm, but not like a lamp. The painter
    laid the arm's shadow over half of it and took it away again within two pictures. Followed
    along the belt from picture to picture, its broad light is slowed; folds stay his."""
    lum, N, M = np.float32([0.3, 0.59, 0.11]), 24, 6
    n, h, w = film.shape[:3]
    light, have, box = np.zeros((n, M, N), np.float32), np.zeros((n, M, N), np.float32), []
    red = []
    for i, (f, g) in enumerate(zip(film, plan)):
        y0, y1 = max(0, int(marks[i][1] * h) - 4), min(h, int(marks[i][2] * h) + 5)
        # The steps of the throne, seen between his waist and his sleeve, are pale and warm too.
        him_ = 1.0 if who is None else ground.large(who[i], (w, h))[y0:y1].clip(0, 1)
        # Red where it was staged or where he painted it: its ends are not quite in the same place.
        red_ = lambda q: (q[..., 0] - q[..., 2]) > 0.6 * (q @ lum) + 0.02
        on = red_(np.asarray(g[y0:y1, :, :3], np.float32) / 255) | red_(f[y0:y1].astype(np.float32) / 255)
        on &= (np.asarray(g[y0:y1, :, 3]) > 128) & (np.asarray(g[y0:y1, :, 6]) < 25) & (np.asarray(him_) > 0.5)
        him = np.flatnonzero((np.asarray(g[y0:y1, :, 3]) > 128).any(0)) if y1 - y0 > 8 else []
        if len(him) < 20 or on.sum() < 60:
            box.append(None), red.append(None)
            continue
        x0, x1 = int(him[0]), int(him[-1]) + 1
        y = f[y0:y1, x0:x1].astype(np.float32) / 255
        # Where he painted a sleeve over it there is no sash, however dark the sleeve is.
        # But a corner of it in the light is so pale that it is hardly red any more: bright, as warm
        # as his linen never is, and next to what is red.
        dyed = np.clip(((y[..., 0] - y[..., 2]) / (y @ lum + 0.03) - 0.25) / 0.35, 0, 1)
        beside = cv2.dilate(cv2.morphologyEx((on[:, x0:x1] & (dyed > 0.5)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 9), np.uint8)), np.ones((3, 25), np.uint8))
        pale = np.clip(((y @ lum) - 0.16) / 0.06, 0, 1) * np.clip(((y[..., 0] - y[..., 2]) / (y @ lum + 0.03) - 0.05) / 0.10, 0, 1) * beside * (him_ if who is None else him_[:, x0:x1])
        s = cv2.GaussianBlur(np.maximum(dyed * on[:, x0:x1], pale).astype(np.float32), (0, 0), 0.8)
        few = lambda z: cv2.resize(z, (N, M), interpolation=cv2.INTER_AREA)
        have[i] = few(s)
        light[i] = few(np.log(y @ lum + 0.012) * s) / np.maximum(have[i], 1e-3)
        box.append((y0, y1, x0, x1)), red.append(s)
    ws = gaussian_filter1d(have, slow, axis=0, mode="nearest")
    calm = gaussian_filter1d(light * have, slow, axis=0, mode="nearest") / np.maximum(ws, 1e-4)
    # Nor does an end of it light up as it comes out from under the sleeve.
    seen = have > 0.3
    most = float(np.median(calm[seen])) + 0.25 if seen.any() else np.inf
    calm = np.where(calm > most, most + 0.3 * np.tanh((calm - most) / 0.3), calm)
    out = film.copy()
    for i, b in enumerate(box):
        if b is None:
            continue
        y0, y1, x0, x1 = b
        gain = np.where(have[i] > 0.02, calm[i] - light[i], 0).clip(-0.9, 0.9)
        gain = cv2.GaussianBlur(gain * have[i], (0, 0), 0.8) / (cv2.GaussianBlur(have[i], (0, 0), 0.8) + 1e-3)
        k = np.exp(cv2.resize(gain, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)) - 1
        k = 1 + k * cv2.GaussianBlur(red[i], (0, 0), 1.2)
        y = film[i, y0:y1, x0:x1].astype(np.float32)
        dyed = (y * red[i][..., None]).sum((0, 1))
        dyed = dyed / max(float(dyed @ lum), 1e-3)  # a highlight made darker is red cloth again, not grey
        less = (1.6 * (1 - k)).clip(0, 0.85)[..., None]
        y = y * k[..., None]
        l = y @ lum  # and what still shines at its very edge is silk, not a lamp
        cap = 255 * 1.2 * np.exp(most)
        shine = np.where(l > cap, (cap + 0.3 * cap * np.tanh((l - cap) / (0.6 * cap))) / np.maximum(l, 1), 1)
        y, less = y * (1 + (shine - 1) * red[i])[..., None], np.maximum(less, (2.5 * (1 - shine) * red[i]).clip(0, 0.9)[..., None])
        out[i, y0:y1, x0:x1] = (y * (1 - less) + (y @ lum)[..., None] * dyed * less + 0.5).clip(0, 255).astype(np.uint8)
    return out


def walking(sp, out):
    """V5's worker.walking with the parts above put in, then put back: once to see where the
    painter sets the boots down, and once more in a hall that goes with them (ground.py). On a
    tripod the floor stands still and once is enough."""
    out = Path(out)
    road, first = None, {}
    if sp.get("tripod") is None:
        known = out.with_suffix(".road.json")  # the file is named after all that goes into the shot
        if not known.exists():
            first = _paint(sp, out.with_name(out.stem + ".luot1.mkv"), None)
            out.with_name(out.stem + ".luot1.mkv").unlink()
            K._free()
            known.with_suffix(".part").write_text(json.dumps(first | dict(road=np.asarray(first["road"]).tolist())))
            known.with_suffix(".part").replace(known)
        first = json.loads(known.read_text())
        road = np.array(first.pop("road"))
    m = _paint(sp, out, road)
    m["ground"] |= first
    feet = json.loads(out.with_suffix(".feet.json").read_text())
    # A footstep is heard when the heel meets the floor in the picture.
    m["steps"] = sorted([t, s, 1.0] for s in "lr" for t in feet[s]["lands"])
    m["slip_mm"] = max([q[2] for s in "lr" for q in feet[s]["slip_mm"]] or [0.0])
    return m


def shoulders(me, man, t):
    """Per column the row where his robe begins beside the neck. me: his outline as painted, man
    and t: as staged, all of him and the head. Close to the neck the painted outline is hair and
    collar in one; a hand's breadth away it is the shoulder and nothing else, and from there cloth
    slopes up to the neck."""
    h, w = me.shape
    cols = np.flatnonzero((t > 0.5).sum(0) > 6)
    neck = int(np.flatnonzero(((man > 0.5) & (t < 0.3)).sum(1) > 24)[:1].sum()) or h - 1
    line, at = np.full(w, float(neck - 6)), np.arange(w)
    for edge, side in ((cols[0], -1), (cols[-1], 1)):
        x = edge + side * np.arange(30, 40)
        x = x[(x >= 0) & (x < w)]
        if not len(x):
            continue
        part = me[max(0, neck - 45):neck + 45, x] > 0.15  # where he begins to be seen, not where he is solid
        top = np.where(part.any(0), part.argmax(0) + max(0, neck - 45), neck)
        far = side * (at - edge)
        line = np.where(far > 0, float(np.median(top)) - 12 + 7 * np.clip(far / 34, 0, 1) ** 1.5, line)  # never into the cloth itself
    inside = (at >= cols[0]) & (at <= cols[-1])
    line[inside] = np.interp(at[inside], [cols[0] - 1, cols[-1] + 1], [line[max(0, cols[0] - 1)], line[min(w - 1, cols[-1] + 1)]])
    return line.astype(np.float32)


def sway(plan):
    """How far the end of his loose hair is behind his head, in every picture, in pixels."""
    at = np.full(len(plan), np.nan)
    for i, g in enumerate(plan):
        m = np.asarray(g[..., 8])[::2, ::2] > 128
        if m.any():
            at[i] = 2 * np.flatnonzero(m.any(0)).mean()
    ok = np.isfinite(at)
    if ok.sum() < 3:
        return np.zeros(len(plan))
    at = np.interp(np.arange(len(at)), np.flatnonzero(ok), at[ok])
    return 6 * np.tanh(gaussian_filter1d(act.spring(gaussian_filter1d(at, 1.0), 2.0, 0.45) - at, 1.2) / 6)


def combed(q, t, cloth, lag, me=None, rng_=np.random.default_rng(5).normal(0, 1, (90, 160))):
    """Hair under the headcloth: q his staged picture, t his head in it, cloth the headcloth.
    A head is sixty pixels wide here. The strands of the still had melted into one grey, and with the
    painter's evening light on them into a black hood. They hang from the headcloth, go with the
    head and swing late, most at their ends. -> picture, head, how much lighter a strand is."""
    h, w = t.shape
    hair = np.clip(t - cloth, 0, 1)
    rows = np.flatnonzero((hair > 0.5).sum(1) > 8)
    if len(rows) < 12:
        return q, t, np.ones((h, w), np.float32)
    y0, y1 = int(rows[0]), int(rows[-1])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    down = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)
    u = (xx - float(lag) * down ** 1.6).astype(np.float32)
    q, t = (cv2.remap(z.astype(np.float32), u, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for z in (q, t))
    on = t > 0.5
    left, right = np.where(on.any(1), on.argmax(1), np.nan), np.where(on.any(1), w - on[:, ::-1].argmax(1), np.nan)
    ok = np.isfinite(left)
    left, right = (gaussian_filter1d(np.interp(np.arange(h), np.flatnonzero(ok), z[ok]), 3) for z in (left, right))
    across = (xx - left[:, None]) / np.maximum(right - left, 8)[:, None]  # 0 at one side of his hair, 1 at the other
    # locks and the strands in them, none of them thinner than a pixel, or they would glitter
    comb = sum(k * z / z.std() for k, z in ((0.55, gaussian_filter(rng_, (12, 0.8))), (0.75, gaussian_filter(rng_[::-1, ::-1], (16, 2.6)))))
    lean = 2.5 * np.sin(2.2 * down + 5 * across)  # and they do not hang like the teeth of a comb
    strand = cv2.remap(np.float32(comb).clip(-1.8, 1.8), (12 + across.clip(0, 1) * 62 + lean).astype(np.float32), (8 + down * 70).astype(np.float32), cv2.INTER_LINEAR)
    # its end is no cut edge: one strand is longer than the next. Only where it lies on him (me: his
    # outline as painted): beside the neck the hall would be seen through it.
    tip = np.clip((1.0 - 0.16 * (strand + 1.0).clip(0, 2) - down) / 0.06 + 0.5, 0, 1)
    t = np.where((down > 0.7) & (yy >= y0) & (True if me is None else me > 0.5), np.minimum(t, np.maximum(tip, cloth)), t)
    return q, t, strand


def second_head(who, plan):
    """How much of a head the painter has put beside the one that was staged, in every picture: his
    outline above the shoulders where no head was staged, as a part of a head. crown() takes away
    what is close by; what is further off stays in the film, and then he has two."""
    out = []
    for a, g in zip(who, plan):
        t = np.maximum(np.asarray(g[..., 6]), np.asarray(g[..., 8]))[::2, ::2] > 128
        if t.sum() < 100:
            out.append(0.0)
            continue
        me, body = ground.large(a, t.shape[::-1]) > 0.5, (np.asarray(g[..., 3])[::2, ::2] > 128) & ~t
        rows = np.flatnonzero(t.any(1))
        high = rows[-1] - rows[0]
        neck = int(np.flatnonzero(body.sum(1) > 12)[:1].sum()) or rows[-1]
        at = np.flatnonzero(t.any(0))
        me[max(0, int(neck - 0.12 * high)):] = False
        me[:, : max(0, at[0] - 2 * high)] = me[:, at[-1] + 2 * high:] = False
        d = int(0.16 * high) | 1
        out.append(float((me & ~(cv2.dilate(t.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * d + 1, 2 * d + 1))) > 0)).sum() / t[:neck].sum()))
    return np.array(out)


def seat(who, plan, reach=(18, 12)):
    """Where the painter has put the head: how far right and down of the staged one, in pixels, for
    every picture. Of a man who stands before a camera on a tripod he keeps the build but not the
    place; with the head where it was staged he had two, or one beside his neck. The place is right where the
    head covers his outline above the shoulders, no less of it and no more."""
    at = np.zeros((len(plan), 2))
    seen = np.zeros(len(plan), bool)
    for i, (a, g) in enumerate(zip(who, plan)):
        less = lambda q: cv2.resize(np.asarray(q), (320, 176), interpolation=cv2.INTER_AREA).astype(np.float32) / 255  # a quarter
        t, man = np.maximum(less(g[..., 6]), less(g[..., 8])), less(g[..., 3])
        ys, xs = np.nonzero(t > 0.5)
        if len(ys) < 30:
            continue
        me = (cv2.resize(np.asarray(a, np.float32), (320, 176), interpolation=cv2.INTER_AREA) > 0.4).astype(np.float32)
        neck = int(np.flatnonzero(((man > 0.5) & (t < 0.3)).sum(1) > 6)[:1].sum()) or int(ys.max())
        wide = int(np.ptp(xs)) + 1
        X, Y = reach
        pad = lambda q: np.pad(q, ((Y + 1, Y + 1), (X + 1, X + 1)))
        l, r, up = max(0, xs.min() - wide), min(320, xs.max() + wide), max(0, ys.min() - 2 * Y)
        T, M, best = pad(t), pad(me), (np.inf, 0, 0)
        for dy in range(-Y, Y + 1):
            low = neck + dy
            if low - up < 4:
                continue
            for dx in range(-X, X + 1):
                h = T[Y + 1 + up - dy:Y + 1 + low - dy, X + 1 + l - dx:X + 1 + r - dx]
                m = M[Y + 1 + up:Y + 1 + low, X + 1 + l:X + 1 + r]
                cost = float(np.abs(h - m).sum()) + 0.02 * (dx * dx + dy * dy)
                if cost < best[0]:
                    best = cost, dx, dy
        at[i], seen[i] = (4 * best[1], 4 * best[2]), True
    if not seen.any():
        return at
    for k in (0, 1):
        q = np.interp(np.arange(len(at)), np.flatnonzero(seen), at[seen, k])
        at[:, k] = gaussian_filter1d(median_filter(q, 5, mode="nearest"), 2.0, mode="nearest")
    return at


def bare(film, who, rows):
    """The painted hall without him, down to that row: before a camera that does not move, what he
    hides now is to be seen in other pictures. What is never seen is filled from beside it."""
    small = np.stack([cv2.dilate(cv2.resize(np.asarray(a, np.float32), (film.shape[2] // 4, film.shape[1] // 4), interpolation=cv2.INTER_AREA), np.ones((9, 9), np.uint8)) for a in who])
    out, never = np.zeros((rows, film.shape[2], 3), np.float32), np.ones((rows, film.shape[2]), np.uint8)
    for x in range(0, film.shape[2], 64):  # strip by strip, it is a lot of film
        v = np.asarray(film[:, :rows, x:x + 64])
        free = np.repeat(np.repeat(small[:, : -(-rows // 4), x // 4:x // 4 + 16], 4, 1), 4, 2)[:, :rows, : v.shape[2]] < 0.05
        q = np.ma.median(np.ma.array(v, mask=~np.repeat(free[..., None], 3, 3)), 0)
        out[:, x:x + 64], never[:, x:x + 64] = q.filled(0), ~free.any(0)
    if never.any():
        out = cv2.inpaint(out.clip(0, 255).astype(np.uint8), never, 5, cv2.INPAINT_TELEA)
    return np.asarray(out, np.float32).clip(0, 255).astype(np.uint8)


class Seated:
    """The staging as crown() should see it on a tripod: his head where the painter has it, and
    behind it the hall the painter made."""

    def __init__(self, film, who, plan, marks):
        self.plan, self.at = plan, seat(who, plan)
        self.rows = min(plan.shape[1], int(max(m[1] for m in marks) * plan.shape[1]))  # down to the sash
        self.hall = bare(film, who, self.rows)

    def __len__(self):
        return len(self.plan)

    def __iter__(self):
        for i in range(len(self.plan)):
            yield self[i]

    def __getitem__(self, i):
        g, (dx, dy) = np.array(self.plan[i]), self.at[i]
        moved = lambda q: cv2.warpAffine(q, np.float32([[1, 0, dx], [0, 1, dy]]), q.shape[1::-1], flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        low = self.rows
        rgb = moved(g[..., :3])
        for c in (6, 8):
            g[..., c] = moved(np.ascontiguousarray(g[..., c]))
        t = np.maximum(g[:low, :, 6], g[:low, :, 8]).astype(np.float32)[..., None] / 255
        g[:low, :, :3] = rgb[:low] * t + self.hall * (1 - t) + 0.5
        g[:low, :, 3] = moved(np.ascontiguousarray(g[..., 3]))[:low]
        return g


def crown(take, who, plan):
    """His own head from the still: headcloth and bun as in V5, and with them hair, ear and neck.
    The painter gives him a taller bun that thins out before a lamp and blurs with every step,
    and under the headcloth a neck narrower than the cloth and never twice in the same place:
    the hall was seen through his nape, and his hair was smoke. V5 filled the place around it from
    the pictures around, which left a smear of lamplight; here the staged hall is behind it, led
    to the light and colour the painter gave the same hall."""
    lum, soft = np.float32([0.3, 0.59, 0.11]), lambda q, s: cv2.GaussianBlur(q, (0, 0), s)
    disc = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
    was, late = None, sway(plan)
    for y, a, g, lag in zip(take, who, plan, late):
        a, g = ground.large(a, y.shape[1::-1]).clip(0, 1), np.asarray(g)
        if g[..., 8].max() < 128:
            yield y, a
            continue
        ys, xs = np.nonzero(np.maximum(g[..., 6], g[..., 8]) > 8)
        box = slice(max(0, ys.min() - 70), ys.max() + 40), slice(max(0, xs.min() - 70), xs.max() + 70)
        v, me = y[box], a[box]
        q, man, t, cloth = (g[box][..., c].astype(np.float32) / 255 for c in (slice(0, 3), 3, 6, 8))
        t = np.maximum(t, cloth)
        q, t, strand = combed(q, t, cloth, lag, me)
        slope = shoulders(me, man, t)  # above it whatever is not his head is hall, below it his robe is as painted
        # the staged hall in the painter's light: one curve for each colour, learnt on the whole upper
        # hall so that the lamps are in it, then what is left of the difference nearby
        Q, V = g[:ys.max(), :, :3][::3, ::3].astype(np.float32) / 255, y[:ys.max()][::3, ::3]
        out_ = (cv2.dilate(a, disc(41))[:ys.max()][::3, ::3] < 0.05) & (g[:ys.max(), :, 3][::3, ::3] < 5)
        bend = lambda c, k: np.polyval(k, np.log(c + 0.02))
        hall, free = q.copy(), ((cv2.dilate(me, disc(25)) < 0.05) & (man < 0.02)).astype(np.float32)
        for c in range(3):
            k = np.polyfit(np.log(Q[..., c][out_] + 0.02), np.log(V[..., c][out_] + 0.02), 2)
            hall[..., c] = np.exp(bend(q[..., c], k)) - 0.02
        near_ = soft(free, 14)[..., None]
        hall = (hall + np.clip(soft((v - hall) * free[..., None], 14) / (near_ + 0.05), -0.06, 0.06)).clip(0, 1)
        # what he has around the head that is not the head: his outline, and close to it what is darker
        # than the hall or, an ear he was given twice, has the colour of skin
        ring = cv2.dilate((t > 0.3).astype(np.uint8), disc(61)).astype(np.float32)
        ring *= np.clip((slope[None] - np.arange(len(ring), dtype=np.float32)[:, None]) / 3 + 0.5, 0, 1)
        apart = np.clip((np.abs((hall - v) @ lum) - 0.04) / 0.08, 0, 1) * (cv2.dilate(me, disc(17)) > 0.10)
        gone = cv2.dilate(((np.maximum(me, apart) > 0.10) & (ring > 0) & (man < 0.5)).astype(np.uint8), disc(7)).astype(np.float32)
        gone = soft(gone * np.minimum(1, 2 * ring), 1.8) * (1 - np.clip((man - t) * 4, 0, 1))
        clean = v * (1 - gone[..., None]) + hall * gone[..., None]
        light = lambda c: float((c @ lum * cloth).sum() / (cloth.sum() + 1e-3))
        now = np.clip(light(v) / max(light(q), 1e-3), 0.5, 1.1) ** 0.6 * 0.80  # V5: the still was lit from the front
        was = now if was is None else was + 0.25 * (now - was)  # and one light on all of him, that does not flicker
        fine = q @ lum
        broad = soft(fine * t, 5) / (soft(t, 5) + 1e-3)
        tone = (broad + 0.55 * (fine - broad)) * was
        # An ear is skin, also where the light on it is pale; and no brighter than his hands.
        warm = (q[..., 0] - q[..., 2]) / (fine + 0.03)
        skin = soft(np.maximum(np.clip((warm - 0.45) / 0.25, 0, 1), np.clip((warm - 0.08) / 0.10, 0, 1) * np.clip((soft(fine, 1) - 0.24) / 0.08, 0, 1)) * (1 - cloth), 0.8)[..., None]
        loose = soft(np.clip(t - cloth, 0, 1), 1.0) * (1 - skin[..., 0])
        tone = tone * (1 + loose * (0.22 + 0.34 * strand))
        tone = tone[..., None] * np.float32([1.03, 1.0, 0.98]) * (1 - skin) + 0.24 * np.tanh(tone / 0.24)[..., None] * np.float32([1.50, 0.88, 0.62]) * skin
        m = soft(t, 0.7)
        y = y.copy()
        y[box] = clean * (1 - m[..., None]) + tone.clip(0, 1) * m[..., None]
        a[box] = np.maximum(me * (1 - gone), t)
        yield y, a


def ours(match, room):
    """V5's match and room as this painting needs them, and the headcloth above. The painter's
    light on hall and floor is better than the photograph's, so it is led back less than V5 did;
    but his robe has to be the one of the close shots."""
    return lambda film, guide: match(film, guide, 0.20), lambda take, who, plan: room(take, who, plan, 0.50), crown


def dyed(robe, skin=None):
    """V5's robe() without the ring it left undyed around loose hair. That kept the painter's hair
    black; now it is the actor's own that lies there, and the ring was a brown kerchief under it.
    skin: his hands, as tanned() found them. What lay in the shade of a palm was dyed with the
    cloth: a black hole in a hand that he had painted well."""
    def made(take, who, marks, cloth, sash=None, threads=None, hair=None):
        now = [None]

        def seen():
            for now[0] in take():
                yield now[0]

        for i, out in enumerate(robe(seen, who, marks, cloth, sash, threads)):
            if skin and skin[i].any():
                k = cv2.resize(skin[i], out.shape[1::-1], interpolation=cv2.INTER_LINEAR)[..., None].astype(np.float32) / 255
                l = (now[0] @ np.float32([0.3, 0.59, 0.11]))[..., None]
                out = out * (1 - k) + 0.32 * np.tanh(l / 0.32) * SKIN * k
            yield out

    return made


LEAD = 8
SKIN = np.float32([1.50, 0.88, 0.62])  # tanned, in the light of lamps


def led_in():
    """V5's worker.walking, with eight pictures painted before the shot begins and not four. It
    takes the painter that long to get from the photograph he is given to his own hand: the
    first four pictures of the shot had a brighter sash and other folds on the back."""
    src, a = inspect.getsource(K.walking), "    lead = 4  #"
    if src.count(a) != 1:
        raise SystemExit("motion_v5/engine/worker.py đã đổi: không còn thấy số khung mồi trong walking()")
    made = {}
    exec(compile(src.replace(a, f"    lead = {LEAD}  #"), "walking", "exec"), K.__dict__, made)
    return made["walking"]


SPAN = 31  # pictures of the painter's memory in one go: 121 of the film


def carried_on(z, last, k):
    """What the painter starts from when he takes up the brush again and the camera has not moved:
    his own last picture, and in it only what was staged differently since then."""
    g = z[:, :, k:k + SPAN]
    return last + (g - g[:, :, :1])


def freedom(z, k, man):
    """How far the painter may go with the man when he takes up the brush again, per picture of his
    memory. In the staging a man who stands moves by 0.08, one who walks by 0.33. Asked to paint a man
    who stands there he made him anew, his legs a hand longer from one picture to the next, and at
    half the freedom still by twelve pixels; so nothing of a man who stands is painted twice."""
    import torch

    g = z[:, :, k:k + SPAN]
    d = torch.nn.functional.avg_pool2d((g - g[:, :, :1]).abs().mean(1)[0][:, None], 2)[:, 0].numpy()
    move = [float(q[m].mean()) if m.any() else 0.0 for q, m in zip(d, man[k:k + SPAN])]
    return np.interp(move, [0.12, 0.28], [0.0, 1.0]).astype(np.float32)


def painted(sp, video, z, kept, look=None, cap=None, man=None):
    """V5's _paint for a camera on a tripod. A shot of more than five seconds is painted in two
    goes, and V5 gives the second one the staging again: the painter kept the man, but before a
    hall of his own that had another carpet. Here he goes on from his own last picture, and in the
    hall there is next to nothing he may change. man: per picture of his memory, where the man is."""
    import torch

    parts, k, painter = [], 0, None
    while k < z.shape[2] - 1 or k == 0:
        box = kept.with_suffix(f".{len(parts)}")  # done once, it is not painted again when the machine stops
        g, c = z[:, :, k:k + SPAN], None if cap is None else cap[k:k + SPAN]
        if box.exists():
            x = torch.load(box)
        else:
            first = look
            far = None
            if k:
                first = parts[-1][:, :, -1:]
                g, far = carried_on(z, first, k), freedom(z, k, man)
                c = np.where(man[k:k + SPAN], np.maximum(far[:, None, None], HALL) if c is None else np.minimum(c, np.maximum(far[:, None, None], HALL)), HALL).astype(np.float32)
            if far is not None and not far.any():
                x = g  # he stands, and there is nothing left to paint
            else:
                painter = painter or video.Painter(sp["models"])
                x = painter.sample(np.load(sp["text"]), g.shape[2:], sp["seed"], first=first, guide=g, strength=sp["strength"], steps=sp["paint_steps"], cap=c, log=lambda q: print(q, flush=True))
            torch.save(x, box.with_suffix(".tmp"))
            box.with_suffix(".tmp").replace(box)
        parts.append(x)
        k += g.shape[2] - 1
        if g.shape[2] == 1:
            break
    x = torch.cat([parts[0]] + [p[:, :, 1:] for p in parts[1:]], 2)
    torch.save(x, kept.with_suffix(".part"))
    kept.with_suffix(".part").replace(kept)
    for i in range(len(parts)):
        kept.with_suffix(f".{i}").unlink(missing_ok=True)


HALL = 0.15  # how far the painter may go in the hall, the second time


def tokens(mattes):
    """(4k+1 outlines, any size) -> per picture of the painter's memory and field of his net: is the
    man in it, or right beside it?"""
    small = np.stack([cv2.resize(np.asarray(m), (40, 22), interpolation=cv2.INTER_AREA) for m in mattes]) > 6
    each = np.concatenate([small[:1], small[1:].reshape(-1, 4, 22, 40).any(1)])
    return np.stack([cv2.dilate(q.astype(np.uint8), np.ones((3, 3), np.uint8)) for q in each]) > 0


def _paint(sp, out, road):
    """One painting. road: the way of the camera through the hall, for the pictures of the shot;
    None on a tripod, or to find it out, and then that is all that comes back."""
    keep = K.staged, K.finish, K.crown, K._who, K.match, K.room, K.robe, K._paint
    find = road is None and sp.get("tripod") is None
    found, skin = {}, []

    def staged_(sp_, total, lead):
        w, st, cam = staged(sp_, total, lead)
        if road is not None:
            st.hall = ground.Road(st.hall, cam, ground.onward(road, lead, total), st.origin)
        if sp.get("tripod") is not None and total > 4 * SPAN - 3:
            frame, him = st.frame, []

            def seen(walker, i, cam_, empty=False):
                q = frame(walker, i, cam_, empty)
                if not empty:
                    him[i:] = [cv2.resize(st.matte, (320, 176), interpolation=cv2.INTER_AREA)]
                return q

            st.frame = seen
            sp_["paint_steps"] = tuple(sp_["paint_steps"])  # another name in the store than V5's painting of the same staging
            K._paint = lambda *a: painted(*a, man=tokens(him))
        return w, st, cam

    def finish(film, plan, who, marks, sp_):
        f = Path(sp["out"]).with_suffix(".feet.json")  # staged() wrote it there, in either round
        note = json.loads(f.read_text())
        if find:
            go, agree = ground.path(film, who, note, [int(q[3] * film.shape[1]) for q in marks])
            fast = float(np.median(np.diff(go[:, 2]) / np.diff(np.array(note["camera"])[:, 2])))
            found.update(road=go, floor_goes=round(fast, 3), boots_agree=round(float(np.nanmedian(agree)), 2))
            yield from np.zeros((len(film), K.H, K.W, 3), np.uint8)  # nobody looks at these
            return
        small = lambda q: cv2.resize(np.asarray(q), (640, 360), interpolation=cv2.INTER_AREA)
        was = [(small(g[..., :3]), small(g[..., 3])) for g in plan]
        if sp.get("tripod") is not None:
            found["settled"] = ground.stands(film, who, note, [int(q[3] * film.shape[1]) for q in marks])
        film, who, note, more = ground.hold(film, who, plan, marks, note, np.array(note["camera"], float) if road is None else road)
        seen = plan
        if sp.get("tripod") is not None:
            seen = Seated(film, who, plan, marks)
            K.crown = lambda take, who_, plan_: crown(take, who_, seen)
            found["head_moved"] = [round(float(q), 1) for q in np.abs(seen.at).max(0)]
        note["second_head"] = [round(float(q), 3) for q in second_head(who, seen)]
        f.write_text(json.dumps(note))
        found.update(more)
        top = min(int(q[3] * who.shape[1]) for q in marks)
        np.savez_compressed(out.with_suffix(".who.npz"), who=(who[:, top:] * 255).round().astype(np.uint8), top=top)  # his boots, for the check
        made = []
        for f in keep[1](steady(tidy(film, plan, marks, who, skin), plan, marks, who), plan, who, marks, sp_):
            made.append(small(f))
            yield f
        found["follows"] = qa.follows([a for a, _ in was], made, [b for _, b in was])

    K.staged, K.finish = staged_, finish
    K.match, K.room, K.crown = ours(keep[4], keep[5])
    K.robe = dyed(keep[6], skin)
    K._who = lambda film, mattes, cutter: ground.outline(film, mattes, cutter, K, keep[3])
    try:
        m = led_in()(sp, out)
    finally:
        K.staged, K.finish, K.crown, K._who, K.match, K.room, K.robe, K._paint = keep
    if find:
        return found | dict(first_paint_s=m["paint_s"])
    m["follows"] = found.pop("follows")
    m["ground"] = found
    return m
