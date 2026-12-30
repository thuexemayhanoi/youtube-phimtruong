"""Shot type "walk": V5's walking figure, on V6 feet and with looser cloth.

V5's own functions do the drawing, painting and grading. What changes: the
recording may be joined from two and set down again (gait.py), the camera may
stand still, contact comes from heel and ball, and the painter's freedom is given
place by place: robe much, hall little, head and hands hardly."""

import json
from pathlib import Path

import numpy as np

from engine import walk, worker as K
from engine.act import FPS

from . import gait, measure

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

    def feet(self):
        """Heel and ball of the dressed, broadened man in every picture."""
        PV = self.PIVOT
        out = {}
        for s in "lr":
            heel, ball = np.array([PV[s + "-ankle"][0], 0.0, PV[s + "-ankle"][2] * 0 - 0.045]), PV[s + "-toe"] * [1, 0, 1]
            out[s] = tuple(np.array([self.boot(f, s, q) for f in self.frames]) for q in (heel, ball))
        return out


def staged(sp, total, lead):
    """V5's staging, with a walker of ours and, if asked, a camera on a tripod."""
    from PIL import Image

    c, side = sp["cast_spec"], sp["facing"]
    back = c["plates"]["back"]
    back = dict(back, rgba=np.asarray(Image.open(K.HERE / "cast" / f"{back['file']}.webp").convert("RGBA")))
    made = sp["clip"] in MADE
    begin = 0.0 if made else walk.passing(sp["clip"], max(0.0, sp.get("clip_start", 0.0) - lead / FPS))
    glance = lambda t: side * float(np.interp(t, *zip(*sp.get("glance", [(0, 0)]))))
    turn = [side * v for v in sp["turn"]] if sp.get("turn") else None
    w = Walker(sp["clip"], total / FPS, FPS, start=begin, shift=sp.get("shift", 1.12), twist=sp.get("twist", 1.12), turn=turn, stout=c.get("stout", 1.2), glance=glance)
    w.n = total
    w.dress(seed=sp["seed"] % 97)
    st = walk.Stage(K._set(sp, sp["set_spec"].get("haze", 0), walked=True), dict(robe=c["robe"], sash=c["sash"]), lens=1230.0, yaw=-13.0 * side, eye=222.0, light=0.80, soft=3.2, tail=False)
    if sp.get("tripod"):  # a camera that never moves: whatever slips now, slips on the floor
        hips = w.hips(w.frames[0])
        cam = np.repeat(np.array([[hips[0] + 0.80 * side, 1.30, hips[2] - sp["tripod"]]]), total, 0)
    else:
        cam = walk.camera(w, 4.05, 4.2, side=0.80 * side, seed=sp["seed"])
    st.origin = cam[0] - np.array([0.48 * side, 1.30, 0.95])
    st.wear(w, cam[0], back, flip=side != back.get("faces", 1))
    contact(sp, w, st, cam, lead)
    return w, st, cam


def contact(sp, w, st, cam, lead):
    """Write down where every boot stands and when, for sound and for the checks."""
    n, note = sp["frames"], {}
    for s, (heel, ball) in w.feet().items():
        heel, ball = heel[lead:lead + n], ball[lead:lead + n]
        c = measure.phases(heel, ball, FPS)
        see = lambda p: [[round(float(v), 2) for v in st.pixel(q, cam[lead + i])[:2]] for i, q in enumerate(p)]
        note[s] = dict(heel_on=c["heel"].tolist(), ball_on=c["toe"].tolist(), heel_px=see(heel), ball_px=see(ball),
                       slip_mm=[[a, b, round(1000 * d, 2)] for part, on in ((heel, c["heel"]), (ball, c["toe"])) for a, b, d in measure.slip(part[:, [0, 2]], on)],
                       lands=[round(a / FPS, 3) for a, b in measure.runs(c["any"]) if a > 0])
    note["camera"] = [[round(float(v), 5) for v in q] for q in cam[lead:lead + n]]
    note["lens"] = dict(f=st.f, u0=st.u0, v0=st.v0, turn=list(st.cs), size=[walk.W, walk.H])
    Path(sp["out"]).with_suffix(".feet.json").write_text(json.dumps(note))


def walking(sp, out):
    """V5's worker.walking with the parts above put in, then put back."""
    from engine import video

    keep = K.staged, K._paint
    free = sp.get("free")

    def paint(sp_, video_, z, kept, look=None, cap=None):
        if free is not None and cap is not None:  # cap came in as: head = hold, everything else = 1
            g = np.load(Path(out).with_suffix(".tmp.npy"), mmap_mode="r")
            import cv2

            around = np.stack([cv2.dilate(np.asarray(q), np.ones((25, 25), np.uint8)) for q in g[..., 3]])
            him = video.tokens(around, 0.10)
            cap = np.where(cap < 1, cap, np.where(him, free["cloth"], free["hall"])).astype(np.float32)
        return keep[1](sp_, video_, z, kept, look, cap)

    K.staged, K._paint = staged, paint
    try:
        m = K.walking(sp, out)
    finally:
        K.staged, K._paint = keep
    feet = json.loads(Path(out).with_suffix(".feet.json").read_text())
    # A footstep is heard when the heel meets the floor in the picture.
    m["steps"] = sorted([t, s, 1.0] for s in "lr" for t in feet[s]["lands"])
    m["slip_mm"] = max([q[2] for s in "lr" for q in feet[s]["slip_mm"]] or [0.0])
    return m
