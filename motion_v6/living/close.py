"""Shot type "close" with a living body.

    1. V5's face networks play the head, on a green screen, exactly as before.
    2. body.Rig moves neck, collarbones, ribs, back and sleeves under it.
    3. The painter (FastWan2.2, Apache-2.0) sees that moving picture and paints the
       robe again, so that folds open and close with the body. He may do as he
       likes with the cloth, hardly anything with the hall, nothing with the head.
    4. Head and hall come back from step 2, sharp; only the cloth is his.
"""

import hashlib
import json
import time
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

from engine import act, qa, shot as S, walk
from engine.act import FPS

from . import VERSION, body, hand as hand_

W, H = 1280, 720
PH = 704  # the painter works in steps of 32
AO = Path(__file__).resolve().parents[1] / "cast"  # robes without heads, painted once: see cast/ve_ao.py


# A white inner collar beside a white beard: by its colour it is taken for hair and goes with
# the head. Where it runs on the still, and how wide it is.
LINING = {"lao-than-close": ([(348, 435), (400, 498), (430, 535), (462, 577), (496, 627)], 9),
          "lao-than-medium": ([(264, 177), (300, 218), (322, 247), (333, 264)], 5)}


TUCKED = {"hung-dao-medium"}  # stills on which a lock hangs loose in his neck


class Jaw:
    """From the lower lip down all is bone, and a long beard is rooted in it. The network moved
    his chin at every open vowel and left the beard below it where it was: pressed together to a
    grey band above, pulled out to smooth streaks below. V5 has a place where a part of the face
    is laid over the picture whole, made for the brows; the jaw goes there too."""

    def __init__(self, points):
        self.lip, chin = float(points[48:108, 1].max()), points[points[:, 1].argmax()]
        self.x, self.y = float(chin[0]), float(chin[1])
        self.yy, self.xx = np.mgrid[0:512, 0:512].astype(np.float32)

    def follow(self, grey, flow, sure):
        g, w = self.y - self.lip, 0.55 * (self.y - self.lip)
        v = np.zeros(2)
        for _ in range(4):  # how far the skin between lip and chin has gone: looked up where it is now
            r, c = self.lip + 0.25 * g + v[1], self.x + v[0]
            box = flow[int(np.clip(r, 0, 500)):int(np.clip(r + 0.6 * g, 8, 511)), int(np.clip(c - w, 0, 500)):int(np.clip(c + w, 8, 511))]
            v = -np.median(box.reshape(-1, 2), 0)
        down = np.clip((self.yy - v[1] - self.lip - 0.45 * g) / (0.55 * g), 0, 1)
        k = (down * down * (3 - 2 * down) * np.exp(-np.maximum(np.abs(self.xx - v[0] - self.x) / g - 1.3, 0) ** 2 / 0.35))[..., None].astype(np.float32)
        flow[:] = flow * (1 - k) - v.astype(np.float32) * k
        sure[:] = np.maximum(sure, k)


class Chin(Jaw):
    """A short beard is rooted in the chin and has no weight. Hair looks like hair everywhere:
    tracked by itself, tufts at its far side slid over one another and were combed into bent
    streaks when he leaned in. It goes as one piece, turning and growing with the face above it."""

    def follow(self, grey, flow, sure):
        g = self.y - self.lip
        v = -np.median(flow[int(self.lip + 0.25 * g):int(self.y), int(self.x - 0.55 * g):int(self.x + 0.55 * g)].reshape(-1, 2), 0)
        cx, cy = self.x + v[0], self.y + v[1]
        x, y = (self.xx - cx) / g, (self.yy - cy) / g
        # Learnt where there is skin between the hairs: from the lip to a little below the chin.
        at = (np.abs(x) < 1.1) & (y > -0.75) & (y < 0.35)
        A = np.stack([np.ones(int(at.sum()), np.float32), x[at], y[at]], 1)
        b, w = flow[at], np.ones(len(A), np.float32)
        for _ in range(6):
            q = np.linalg.solve(A.T @ (A * w[:, None]) + np.diag([0, 2.0, 2.0]) * len(A) * 0.01, A.T @ (b * w[:, None]))
            w = 1 / (1 + (np.linalg.norm(b - A @ q, axis=1) / 1.0) ** 2)
        whole = q[0] + x[..., None] * q[1] + y[..., None] * q[2]
        down = np.clip((y + 0.35) / 0.40, 0, 1)
        k = (down * down * (3 - 2 * down) * np.exp(-np.maximum(np.abs(x) - 1.5, 0) ** 2 / 0.35))[..., None].astype(np.float32)
        flow[:] = flow * (1 - k) + whole.astype(np.float32) * k
        sure[:] = np.maximum(sure, k)


class Actor(S.Actor):
    """V5's actor in two layers: a robe with a neck in it, and a head that hangs in
    front of the collar. Bowing, the beard now goes over the cloth."""

    def __init__(self, nets, plate):
        super().__init__(nets, plate)
        self.brows = brows(self)
        fh, still = self.face_h, plate["torso"].astype(np.float32) / 255
        still_ = still
        pale, tip = _pale(self)
        self.white = tip > 0
        self.tucked = plate.get("name") in TUCKED
        if self.tip - self.chin_y < 0.45 * fh and tip > self.tip + 0.2 * fh:  # a white beard which the still's own mask took for cloth
            still, self.tip = still * (1 - pale), tip
            keep = cv2.warpAffine(pale, self.Mk, (self.S, self.S), flags=cv2.INTER_LINEAR)
            self.torso = self.torso * (1 - np.clip(keep * 1.4, 0, 1))
        self.long = self.tip - self.chin_y > 0.45 * fh and (self.white or bearded(self))  # does the beard hang over the robe? Loose hair may, and is no beard
        if self.long:
            self.brows = [*self.brows, Jaw(self.p.lm)]
        elif bearded(self):
            self.brows = [*self.brows, Chin(self.p.lm)]
        t = _plate(self, self.torso, still if self.long else None)
        self.lining = np.zeros((self.h, self.w), np.float32)
        if plate.get("name") in LINING:
            line, wide = LINING[plate["name"]]
            cv2.polylines(self.lining, [np.int32([(self.w - 1 - x if plate.get("turned") else x, y) for x, y in line])], False, 1.0, wide, cv2.LINE_AA)
        self.beard = self.long or bearded(self)
        self.t = self.combed(np.maximum(t, self.lining).clip(0, 1))
        # A rim of lamplight along the collar is not hair: only what hangs together
        # with the skull in more than a thread belongs to the head.
        dot = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(d)) | 1, max(3, int(d)) | 1))
        on = ((1 - self.t) * self.a > 0.5).astype(np.uint8)
        core = cv2.morphologyEx(on, cv2.MORPH_OPEN, dot(0.10 * fh))
        k, lab, st, _ = cv2.connectedComponentsWithStats(core)
        core = (lab == 1 + int(st[1:, 4].argmax())).astype(np.uint8) if k > 1 else core
        if self.long:  # a beard thins out towards its tip, but all of it is his
            thin = cv2.morphologyEx(on, cv2.MORPH_OPEN, dot(0.02 * fh))
            thin[: int(self.chin_y)] = 0
            k, lab = cv2.connectedComponents(np.maximum(thin, core))
            core = np.isin(lab, np.unique(lab[core > 0])).astype(np.uint8) * np.maximum(thin, core)
        self.mine = cv2.GaussianBlur(cv2.dilate(core, dot(0.09 * fh)).astype(np.float32), (0, 0), 0.012 * fh).clip(0, 1)
        # Under jaw and beard, where the still shows nothing: neck in the shade, collar.
        rows = np.arange(self.h)
        gone = ((1 - self.t) * self.a * self.mine > 0.04).astype(np.uint8)
        gone = cv2.dilate(gone, np.ones((5, 5), np.uint8)) * (self.lining < 0.5).astype(np.uint8)
        high = np.clip((self.chin_y - 0.42 * fh - rows) / (0.10 * fh), 0, 1)[:, None].astype(np.float32)  # 1 where there is only head
        k = max(1, round(self.h / 700))
        few = lambda q, f=cv2.INTER_AREA: cv2.resize(q, (self.w // k, self.h // k), interpolation=f)
        # The hall's green must not be drawn in at the outline: fill from solid cloth and skin only.
        hole = np.maximum(gone, (self.a < 0.9).astype(np.uint8))
        solid = few(1 - hole.astype(np.float32))
        acc, have = few(self.rgb) * solid[..., None], solid.copy()
        for q in (2, 5, 12, 30, 80):
            v = cv2.GaussianBlur(solid, (0, 0), q)
            need = np.clip(1 - have, 0, 1) * (v > 2e-3)
            acc += cv2.GaussianBlur(few(self.rgb) * solid[..., None], (0, 0), q) / np.maximum(v, 2e-3)[..., None] * need[..., None]
            have = np.minimum(1, have + need)
        fill = cv2.resize(acc, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
        dark = 1 - 0.45 * np.clip((self.tip + 0.05 * fh - rows) / (0.35 * fh), 0, 1)[:, None, None]  # the jaw's shadow
        g = (cv2.GaussianBlur(gone.astype(np.float32), (0, 0), 1.5) * (1 - self.lining))[..., None]
        self.robe = (self.rgb * (1 - g) + fill * dark * g).astype(np.float32)
        # A neck is narrower than the jaw before it: filled in up to the outline of the
        # face, it peeped out as a dark strip as soon as he turned his head.
        deep = cv2.distanceTransform((self.a > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / fh
        chin = float(self.p.pts[self.p.pts[:, 1].argmax(), 0])
        ahead = 1.0 if chin > np.average(np.arange(self.w), weights=(self.mine * self.a).sum(0)) else -1.0
        front = np.clip(1 + ahead * (np.arange(self.w) - chin) / (0.35 * fh), 0, 1)[None]  # the nape stays: there hair hangs over it
        slim = (1 - np.clip((deep - 0.09) / 0.07, 0, 1)) * front
        # But where the far lapel comes out from behind the beard it goes on up to the neck: cut
        # off there it ended in a flat black stump under his chin, with the hall above it.
        far = ahead * (np.arange(self.w) - chin)
        lap = (self.t > 0.6) & (self.a > 0.6) & (gone == 0) & (far > 0)[None] & (far < 0.9 * fh)[None] & (rows > self.chin_y - 0.05 * fh)[:, None]
        lap = cv2.morphologyEx(lap.astype(np.uint8), cv2.MORPH_OPEN, dot(0.03 * fh)) > 0
        if lap.any():
            up = int(np.flatnonzero(lap.any(1))[0])
            edge = np.where(lap, far[None], -np.inf).max(1)
            line = np.where(rows < up, edge[min(self.h - 1, up + int(0.03 * fh))] - 1.3 * (up - rows), np.where(np.isfinite(edge), edge, 1e4))
            slim = slim * np.clip((far[None] - line[:, None]) / (0.03 * fh), 0, 1)
        # Behind him the collar ends the robe, and from its top the neck slants up to the hair.
        # What was filled in outside that line, where hair had hung, stuck out as a black flap
        # as soon as he bowed. Coming from behind, whatever is met before the first cloth is it.
        worn = (self.t > 0.6) & (self.a > 0.6) & (gone == 0) & (np.abs(np.arange(self.w) - chin)[None] < 0.9 * fh)
        worn = cv2.dilate(cv2.morphologyEx(worn.astype(np.uint8), cv2.MORPH_OPEN, dot(0.03 * fh)), dot(0.03 * fh))
        far = ahead * np.arange(self.w)
        back = np.where(worn > 0, far[None], np.inf).min(1)  # per row: how far back his cloth reaches
        top = int(np.flatnonzero(np.isfinite(back))[0]) if np.isfinite(back).any() else int(self.chin_y)
        for r in range(min(self.h - 2, top + int(0.18 * fh)), top - 1, -1):
            back[r] = min(back[r], back[r + 1] + 1.0)  # no step between collar and neck
        back[:top] = back[top] + 0.6 * (top - rows[:top])
        inside = (far[None] >= back[:, None]).astype(np.float32)
        nape = cv2.GaussianBlur(1 - inside, (0, 0), 0.008 * fh) * (1 - front)
        self.robe_a = (self.a * (1 - g[..., 0] * np.maximum.reduce([high * np.ones_like(slim), slim, nape]))).astype(np.float32)
        on = (self.robe_a > 0.4).astype(np.uint8)  # a sliver of neck left standing beside the ear
        thorn = cv2.dilate(on - cv2.morphologyEx(on, cv2.MORPH_OPEN, dot(0.05 * fh)), np.ones((3, 3), np.uint8)) * (rows < self.chin_y)[:, None]
        self.robe_a = self.robe_a * (1 - cv2.GaussianBlur(thorn.astype(np.float32), (0, 0), 0.8).clip(0, 1))
        flat = cv2.morphologyEx(self.robe_a, cv2.MORPH_CLOSE, np.ones((2 * max(2, round(0.02 * fh)) + 1, 1), np.uint8))  # and a slit as flat as a ruler beside his beard
        self.robe_a = np.where((rows > self.chin_y - 0.05 * fh)[:, None], np.maximum(self.robe_a, flat), self.robe_a).astype(np.float32)

        # The skin of the neck, seen or filled in: it is his own and no cloth. Left to the
        # painter it became a hole through which one saw the red hall.
        near = np.zeros((self.h, self.w), bool)
        near[int(self.chin_y - 0.45 * fh):int(self.chin_y + 0.75 * fh), max(0, int(chin - 0.75 * fh)):int(chin + 0.75 * fh)] = True
        lum = self.robe @ np.float32([0.3, 0.59, 0.11])
        warm = (self.robe[..., 0] - self.robe[..., 2]) / (lum + 0.02)
        m = cv2.morphologyEx((near & (cv2.GaussianBlur(warm, (0, 0), 1.5) > 0.98) & (self.robe_a > 0.3)).astype(np.uint8), cv2.MORPH_OPEN, dot(0.03 * fh))
        k, lab, st, _ = cv2.connectedComponentsWithStats(m)
        m = (lab == 1 + int(st[1:, 4].argmax())).astype(np.uint8) if k > 1 else m
        low = int(np.flatnonzero(m.any(1))[-1]) if m.any() else 0
        m = np.maximum(m, gone * near * (rows <= low)[:, None] * (self.robe_a > 0.3)).astype(np.uint8)  # and what lies in the shade of jaw and beard
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, dot(0.08 * fh))
        self.neck = cv2.GaussianBlur(cv2.erode(m, dot(0.012 * fh)).astype(np.float32), (0, 0), 0.006 * fh)

        # Hands and sash have colours of their own; everything else below the neck is linen.
        hand = np.clip(still_ - plate["cloth"].astype(np.float32) / 255, 0, 1) if "cloth" in plate else np.zeros_like(self.a)
        hand = hand * np.clip((rows - self.chin_y - 1.0 * fh) / (0.2 * fh), 0, 1)[:, None]
        rl = self.rgb @ np.float32([0.3, 0.59, 0.11])
        sash = (((self.rgb[..., 0] - self.rgb[..., 2]) / (rl + 0.02) > 1.25) & (self.a > 0.6) & (rows > self.chin_y + 1.0 * fh)[:, None]).astype(np.uint8)
        sash = cv2.morphologyEx(cv2.morphologyEx(sash, cv2.MORPH_OPEN, dot(0.04 * fh)), cv2.MORPH_CLOSE, dot(0.12 * fh))
        self.own = np.maximum((hand > 0.5).astype(np.float32), sash.astype(np.float32))
        self.hand = cv2.GaussianBlur(cv2.morphologyEx((hand > 0.4).astype(np.uint8), cv2.MORPH_OPEN, dot(0.05 * fh)).astype(np.float32), (0, 0), 0.8)
        seen = AO / f"{plate['name']}-ao.webp" if AO and plate.get("name") else None
        if seen is not None and seen.exists():
            # Neck and lapels behind the beard, as a painter laid them there once. Smoothed over
            # they were a brown patch with a straight edge as soon as he moved.
            ao = cv2.imread(str(seen))[..., ::-1].astype(np.float32) / 255
            if ao.shape != self.robe.shape:
                raise SystemExit(f"{seen.name} vẽ cho ảnh diễn viên cỡ khác. Chạy lại: python3 motion_v6/cast/ve_ao.py {plate['name']}")
            ao = ao[:, ::-1] if plate.get("turned") else ao
            # Where no hair is in the way the photograph itself is there to be seen: the painter
            # had laid a flat grey patch into the V of the collar.
            hidden = cv2.dilate(((1 - self.t) * self.a * self.mine).astype(np.float32), dot(0.02 * fh))
            hidden = cv2.GaussianBlur(np.clip((hidden - 0.12) / 0.2, 0, 1), (0, 0), 0.008 * fh)[..., None]
            self.robe = (unpit(ao, hidden[..., 0] > 0.3, 0.05 * fh) * hidden + self.robe * (1 - hidden)).astype(np.float32)
        lamp = (self.robe[..., 0] - self.robe[..., 2]) / (self.robe @ np.float32([0.3, 0.59, 0.11]) + 0.02)
        self.robe = _tame(self.robe, (self.robe_a > 0.5) & (self.own < 0.5) & (self.neck < 0.1) & (rows > self.chin_y)[:, None], fh)
        self.robe = unbeaded(self.robe, self.robe_a * (rows > self.chin_y)[:, None], lamp, fh)
        if self.long:
            self.robe = shaven(self.robe, self.neck, self.robe_a, fh, self.lining)
        if plate.get("name") in BARE_NECK:
            self.robe = underjaw(self.robe, ((1 - self.t) * self.a * self.mine).clip(0, 1), self.neck, self.robe_a, fh)

    def combed(self, t):
        """Where hair ends on cloth. The still's mask cuts: along the lapel a white beard had a
        straight edge, and the hair on his nape ended in teeth. A beard thins out strand by
        strand, light ones reaching further; the nape gets one smooth line and lies in the
        shade of itself there. t: 1 cloth, 0 head. -> the same, combed"""
        fh, chin = self.face_h, float(self.p.pts[self.p.pts[:, 1].argmax(), 0])
        rows, cols = np.arange(self.h, dtype=np.float32)[:, None], np.arange(self.w, dtype=np.float32)[None]
        hair = (1 - t) * self.a
        head = self.a[: int(self.chin_y)].sum(0)
        self.ahead = ahead = 1.0 if self.eyes[0] > np.average(np.arange(self.w), weights=head) else -1.0  # the back of a head is behind its eyes
        cloth = ((t > 0.5) & (self.a > 0.5)).astype(np.uint8)
        off = cv2.distanceTransform(1 - cloth, cv2.DIST_L2, 5) / fh  # how far from cloth
        near = np.clip((0.30 - ahead * (chin - cols) / fh) / 0.05, 0, 1)  # beard, not nape
        if self.beard:
            lum = (self.rgb @ np.float32([0.3, 0.59, 0.11])).astype(np.float32)
            broad = cv2.GaussianBlur(lum, (0, 0), 0.02 * fh)
            strand = ((lum - broad) / (0.35 * broad + 0.02)).clip(-1, 1)
            wide, start = (0.075, 0.10) if self.long else (0.045, 0.0)
            reach = np.clip(off / wide + 0.55 * strand - 0.15, 0, 1)
            low = np.clip((rows - self.chin_y - start * fh) / (0.10 * fh), 0, 1) * near
            t = 1 - (1 - t) * (1 - low * (1 - reach * reach * (3 - 2 * reach)))
        side = np.clip((ahead * (chin - cols) / fh - 0.38) / 0.08, 0, 1) * np.clip((rows - self.chin_y + 0.55 * fh) / (0.08 * fh), 0, 1)
        line = np.clip((cv2.GaussianBlur((1 - t).astype(np.float32), (0, 0), 0.028 * fh) - 0.5) / 0.22 + 0.45, 0, 1)
        t = t * (1 - side) + (1 - line) * side
        self.shy = (1 - 0.75 * side * np.exp(-((off / 0.075) ** 2)) * np.clip(hair * 2, 0, 1)).astype(np.float32)[..., None]
        return t.astype(np.float32)

    def layers(self, perf):
        """-> head (premultiplied by nothing), its own outline, chin shift."""
        fh, k = self.face_h, cv2.invertAffineTransform(self.Mk) * [[self.S / 512, self.S / 512, 1]]
        self.back = k
        lips = self.p.lm @ k[:, :2].T + k[:, 2]
        box = (*(lips.min(0) + lips.max(0)) / 2, float((lips.max(0) - lips.min(0)).max()) * 0.75)
        for rgb, al, d in self.frames(perf):
            now = self.p.n.landmarks((rgb.clip(0, 1) * 255).astype(np.uint8), box, 3)
            rgb = self.grizzled(self.lids(mouth(rgb, now, fh), now), d)
            # Below the chin, and that is where it is now: a jaw that opens wide is no neck.
            low = np.clip((np.arange(self.h, dtype=np.float32)[:, None] - self.chin_y - max(0.0, float(d[1])) + 0.04 * fh) / (0.06 * fh), 0, 1)
            # Whatever differs from the still is head; what does not, by the torso mask.
            new = np.clip((np.abs(rgb - self.rgb).max(2) - 0.05) / 0.06, 0, 1) * (self.t > 0.02)
            # But not the skin of his neck: that stays with the robe. It came along with the
            # chin as a brown knob below the beard, there in one picture and gone in the next.
            soft = cv2.GaussianBlur(rgb.astype(np.float32), (0, 0), 0.008 * fh)
            skin = np.clip(((soft[..., 0] - soft[..., 2]) / (soft @ np.float32([0.3, 0.59, 0.11]) + 0.02) - 0.85) / 0.25, 0, 1)
            new = new * (1 - skin * low)
            # Below the jaw it is beard or it is not. What was half of each, his old neck shining
            # through, hung under the beard as two brown spots on the lapel whenever he bowed.
            new = new * (1 - low) + np.clip((new - 0.75) / 0.20, 0, 1) * low
            new = cv2.GaussianBlur(cv2.morphologyEx(new.astype(np.float32), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), (0, 0), 0.8)
            m = np.maximum((1 - self.t) * self.mine, new * cv2.GaussianBlur(self.mine, (0, 0), 0.05 * self.face_h).clip(0, 1))
            m[int(min(self.h, self.tip + 0.45 * self.face_h)):] = 0
            yield (*self.rooted(*self.bearing(rgb * self.shy, self.shorn(al, d) * m, d), d), d)

    def shorn(self, al, d):
        """A short beard ends where his chin has gone. V5's outline stays behind when the chin draws
        back from the hall, and a strip of the still's own grey backdrop went along at the beard's
        edge, smooth and paler than any hair of it."""
        if self.long or not self.beard:
            return al
        back = float(np.clip(-d[0] * self.ahead / self.face_h / 0.012, 0, 1))  # turned the other way his cheek is wider than on the still
        if not back:
            return al
        if not hasattr(self, "edge"):
            fh, (x, y) = self.face_h, self.p.pts[self.p.pts[:, 1].argmax()]
            yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
            down = np.clip((yy - self.chin_y + 0.50 * fh) / (0.30 * fh), 0, 1)
            far = np.clip(((xx - x) * self.ahead / fh + 0.05) / 0.10, 0, 1)  # the side he looks to: behind him are neck and robe
            self.edge = xx, yy, (down * down * (3 - 2 * down)).astype(np.float32), far
        xx, yy, down, far = self.edge
        there = cv2.remap(self.a.astype(np.float32), xx - float(d[0]) * down, yy - float(d[1]) * down, cv2.INTER_LINEAR)
        return (al - np.maximum(al - there, 0) * far * down * back).astype(np.float32)

    def grizzled(self, rgb, d):
        """A beard keeps its colour. Grey while he stood upright, it turned straw-yellow whenever
        he bowed: the network shades what comes nearer in the colour of skin. How bright it is may
        change with the light, what colour it has is his."""
        if self.long or not self.beard:  # a long one is the still's own, all of it
            return rgb
        lum = np.float32([0.3, 0.59, 0.11])
        if not hasattr(self, "coat"):
            fh, rows, cols = self.face_h, np.arange(self.h, dtype=np.float32)[:, None], np.arange(self.w, dtype=np.float32)[None]
            chin = float(self.p.pts[self.p.pts[:, 1].argmax(), 0])
            w = ((1 - self.t) * self.a).astype(np.float32)[..., None]
            soft = lambda q: cv2.GaussianBlur(q.astype(np.float32), (0, 0), 0.025 * fh)
            low = soft(self.rgb * w)
            self.coat = low / (low @ lum + 1e-3)[..., None]
            hair = np.clip((self.rgb[..., 0] - self.rgb[..., 2]) / (self.rgb @ lum + 0.02), 0, 2)
            hair = np.clip((0.95 - soft(hair)) / 0.25, 0, 1)  # the skin between lip and beard stays skin
            near = np.clip((rows - self.chin_y + 0.22 * fh) / (0.08 * fh), 0, 1) * np.clip((0.62 - np.abs(cols - chin) / fh) / 0.12, 0, 1)
            self.fur = (cv2.GaussianBlur((w[..., 0] > 0.3).astype(np.float32), (0, 0), 0.01 * fh) * near * np.where(rows > self.chin_y, 1, hair)).astype(np.float32)
        go = np.float32([[1, 0, d[0]], [0, 1, d[1]]])
        way = lambda q, e: cv2.warpAffine(q, go, (self.w, self.h), flags=cv2.INTER_LINEAR, borderMode=e)
        k = 0.85 * way(self.fur, cv2.BORDER_CONSTANT)[..., None]
        return (rgb * (1 - k) + (rgb @ lum)[..., None] * way(self.coat, cv2.BORDER_REPLICATE) * k).clip(0, 1).astype(np.float32)

    def lids(self, rgb, points):
        """A lid that opens or closes is skin the network made up: smooth as wax and a little pink
        between a forehead and a cheek full of pores. It gets the pores of his forehead, only as
        much as is missing, and the colour his lids have on the still."""
        fh, lum = self.face_h, np.float32([0.3, 0.59, 0.11])
        if fh < 200:  # nobody sees pores in a medium shot
            return rgb
        broad = lambda q: cv2.GaussianBlur(q @ lum, (0, 0), 0.010 * fh)
        fine = lambda q: (q @ lum - broad(q)) / (broad(q) + 0.02)
        much = lambda q: np.sqrt(cv2.GaussianBlur(np.minimum(q * q, 0.0036), (0, 0), 0.014 * fh))  # a crease is no field of pores
        if not hasattr(self, "pores"):
            m, _ = lidded(self.p.lm @ self.back[:, :2].T + self.back[:, 2], (self.h, self.w), fh)
            x, y = np.asarray(self.eyes, float)
            y0, y1, x0, x1 = int(y - 0.42 * fh), int(y - 0.26 * fh), int(x - 0.16 * fh), int(x + 0.16 * fh)
            p = fine(self.rgb.astype(np.float32))[max(0, y0):y1, x0:x1].clip(-0.12, 0.12)
            p = np.vstack([np.hstack([p, p[:, ::-1]]), np.hstack([p[::-1], p[::-1, ::-1]])])  # turned over, so that it joins itself
            self.every, self.rough = p.shape[::-1], float(p.std())
            self.pores = np.tile(p, (self.h // len(p) + 2, self.w // p.shape[1] + 2)).astype(np.float32)
            c = self.rgb / (self.rgb @ lum + 0.02)[..., None]
            self.lid = np.median(c[m > 0.6], 0) if (m > 0.6).sum() > 50 else None
            self.shut = float(np.median((self.rgb @ lum)[m > 0.6])) if self.lid is not None else 1.0
        if self.lid is None:
            return rgb
        m, at = lidded(points, (self.h, self.w), fh)
        if m.max() <= 0:
            return rgb
        lack = np.clip(1 - much(fine(rgb)) / max(1e-4, self.rough), 0, 1) * m
        go = at.mean(0) % self.every  # they go where the eyes go
        grain = cv2.warpAffine(self.pores, np.float32([[1, 0, go[0] - self.every[0]], [0, 1, go[1] - self.every[1]]]), (self.w, self.h), flags=cv2.INTER_CUBIC)
        l = (rgb @ lum)[..., None]
        # On the still they lie in a fold, in the shade, and are redder for it. Shut under a lamp they are not.
        pull = 0.6 * np.clip(self.shut / np.maximum(l, 1e-3), 0, 1) ** 2
        rgb = rgb + pull * m[..., None] * (l * (self.lid / float(self.lid @ lum)) - rgb)
        return (rgb * (1 + (grain * lack)[..., None])).clip(0, 1).astype(np.float32)

    def rooted(self, rgb, a, d):
        """A long beard goes where the jaw goes, all of it. Where the square ends in which the
        network paints, V5 fades from the beard that has moved into the one that has not: seen
        twice, its hairs were smooth streaks. How it lags and swings is for compose()."""
        if not self.long:
            return rgb, a
        if not hasattr(self, "mane"):
            rows, cols = np.arange(self.h, dtype=np.float32)[:, None], np.arange(self.w, dtype=np.float32)[None]
            chin = float(self.p.pts[self.p.pts[:, 1].argmax(), 0])
            down = np.clip((rows - self.chin_y - 0.02 * self.face_h) / (0.12 * self.face_h), 0, 1)
            self.mane = (down * down * (3 - 2 * down) * np.clip((0.62 - np.abs(cols - chin) / self.face_h) / 0.12, 0, 1)).astype(np.float32)
            self.kept = ((1 - self.t) * self.a * self.mine).astype(np.float32)
            # What compose() has yet to move by itself: here nothing is left of it.
            self.led = np.maximum(self.led, np.clip((rows[:, 0] - self.chin_y) / (0.05 * self.face_h), 0, 1))
        go = np.float32([[1, 0, d[0]], [0, 1, d[1]]])
        way = lambda q, e: cv2.warpAffine(q, go, (self.w, self.h), flags=cv2.INTER_CUBIC, borderMode=e).clip(0, 1)
        k = way(self.mane, cv2.BORDER_REPLICATE)
        hair, ha = way((self.rgb * self.shy).astype(np.float32), cv2.BORDER_REPLICATE), way(self.kept, cv2.BORDER_CONSTANT)
        return rgb * (1 - k[..., None]) + hair * k[..., None], (a * (1 - k) + ha * k).astype(np.float32)

    def bearing(self, rgb, a, d):
        """A short beard goes where the chin goes. V5 keeps robe and neck as they are on the still,
        and with them the place where the beard ends: bowing, he lost half of it. The rest of it
        lies on his collar, from the still, moved with the chin; not all the way, for a beard that
        points at the camera is seen shorter."""
        bow = float(np.clip((d[1] / self.face_h - 0.01) / 0.04, 0, 1))
        if self.long or not self.beard or bow <= 0:
            return rgb, a
        if not hasattr(self, "tuft"):
            rows, cols = np.arange(self.h, dtype=np.float32)[:, None], np.arange(self.w, dtype=np.float32)[None]
            chin = float(self.p.pts[self.p.pts[:, 1].argmax(), 0])
            near = np.clip((0.62 - np.abs(cols - chin) / self.face_h) / 0.12, 0, 1) * np.clip((rows - self.chin_y + 0.40 * self.face_h) / (0.10 * self.face_h), 0, 1)
            self.tuft = ((1 - self.t) * self.a * self.mine * near).astype(np.float32)
            self.under = np.clip(2 * cv2.GaussianBlur((self.t * self.a).astype(np.float32), (0, 0), 0.02 * self.face_h), 0, 1)
        go = np.float32([[1, 0, d[0]], [0, 1, 0.65 * max(0.0, float(d[1]))]])
        way = lambda q: cv2.warpAffine(q, go, (self.w, self.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        # Where his head now ends, column by column: cut off along one row the beard left a wedge of
        # bare neck under the jaw, and he bowed with a goatee. Beside the jaw nothing: there the
        # beard of the still stood out behind the cheek he turned away, and he had two.
        rows, fh = np.arange(self.h, dtype=np.float32)[:, None], self.face_h
        on = a > 0.5
        low = np.where(on.any(0), self.h - 1 - on[::-1].argmax(0), 0).astype(np.float32)
        jaw = np.flatnonzero(on[int(max(0, self.chin_y + d[1] - 0.30 * fh)):int(self.chin_y + d[1])].any(0))
        if not len(jaw):
            return rgb, a
        cols = np.arange(self.w, dtype=np.float32)
        beside = np.clip(np.minimum(cols - jaw[0], jaw[-1] - cols) / (0.03 * fh) + 1, 0, 1)
        p = way(self.tuft) * bow * np.clip((rows - low[None] + 0.06 * fh) / (0.04 * fh), 0, 1) * beside[None]
        # And over cloth only, for that is what cut it off. Beside the robe, before the hall, his
        # beard is whole as the network has it; the piece laid there stood out past his jaw.
        p = p * self.under
        both = a + p * (1 - a)
        c = (rgb * a[..., None] + way(self.rgb.astype(np.float32)) * (p * (1 - a))[..., None]) / np.maximum(both, 1e-3)[..., None]
        return np.where(both[..., None] > 1e-3, c, rgb).astype(np.float32), both


def lidded(points, size, fh):
    """Where between brow and eye there is skin, 0..1, and the middle of each eye."""
    m, at = np.zeros(size, np.float32), []
    for eye in (points[:24], points[24:48]):
        brow = min((points[145:165], points[165:185]), key=lambda q: abs(q[:, 0].mean() - eye[:, 0].mean()))
        fill = lambda q: cv2.fillConvexPoly(np.zeros(size, np.uint8), np.round(cv2.convexHull(q.astype(np.float32)) * 8).astype(np.int32), 1, cv2.LINE_8, 3)
        r = max(1, round(0.012 * fh))
        fat = lambda q, n: cv2.dilate(q, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1)))
        m = np.maximum(m, fill(np.vstack([eye, brow])) * (1 - fat(fill(eye), r)) * (1 - fat(fill(brow), r)))
        at.append(eye.mean(0))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.014 * fh), np.array(at)


def mouth(rgb, points, fh):
    """The network lights whatever is behind his lips like a cheek: at every open vowel an old man
    had a grey lump in his mouth. Teeth and tongue are in the shade of the upper lip, darker than
    the lips and as warm. points: the 203 of the face; 84 to 107 go round the inside of the lips."""
    ring = points[84:108].astype(np.float32)
    lo, hi = ring.min(0), ring.max(0)
    wide = float(np.clip(((points[102] - points[90])[1] / fh - 0.015) / 0.025, 0, 1))
    if wide <= 0:
        return rgb
    m = np.zeros(rgb.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(ring * 8).astype(np.int32)], 1, cv2.LINE_8, 3)
    r = max(1, round(0.012 * fh))
    lip = cv2.dilate(m, np.ones((6 * r + 1, 6 * r + 1), np.uint8)) - cv2.dilate(m, np.ones((2 * r + 1, 2 * r + 1), np.uint8))
    ly = rgb @ np.float32([0.3, 0.59, 0.11])
    # How much light falls on his lips: on the lower one, for round the upper one there may be a black moustache.
    low = lip * (np.arange(m.shape[0])[:, None] > ring[:, 1].mean())
    light = float(np.percentile(ly[lip > 0], 50)) if low.sum() < 20 else float(np.percentile(ly[low > 0], 60))
    # All one brown it was a hole. The tongue lies in it: a soft mound on the floor of the mouth,
    # out of the lip's shade, darker to the corners.
    down = np.clip((np.arange(m.shape[0], dtype=np.float32)[:, None] - lo[1]) / max(1.0, float(hi[1] - lo[1])), 0, 1)
    side = (np.arange(m.shape[1], dtype=np.float32)[None] - (lo[0] + hi[0]) / 2) / max(1.0, float(hi[0] - lo[0]) / 2)
    rise = np.clip((down - 0.42 - 0.35 * side ** 2) / 0.50, 0, 1)
    tongue = rise * rise * (3 - 2 * rise) * np.clip((1 - np.abs(side)) / 0.35, 0, 1)
    dim = light * (0.15 + 0.38 * tongue) * (0.75 + 0.25 * np.tanh(ly / light))
    # And above it the edge of his upper teeth, in the shade of the lip: without them every wide
    # vowel was a hole. They hang from the lip, seldom more than a third of the way down.
    xs, order = np.arange(m.shape[1], dtype=np.float32), np.argsort(ring[:, 0])
    top = np.array([ring[np.abs(ring[:, 0] - x) <= 0.12 * (hi[0] - lo[0]) + 1, 1].min() for x in ring[order, 0]])
    top = np.interp(xs, ring[order, 0], cv2.GaussianBlur(top[None].astype(np.float32), (0, 0), 1.2)[0])[None]
    rows, mid = np.arange(m.shape[0], dtype=np.float32)[:, None], float(points[90, 0])
    tall = min(0.045 * fh, 0.36 * float((points[102] - points[90])[1]))
    turn = np.clip((xs - mid)[None] / max(1.0, 0.55 * float(hi[0] - lo[0])), -1, 1)
    bow = tall * (1 - 0.45 * turn ** 2)  # shorter to the sides, where they go round the corner
    teeth = np.clip((top + bow - rows) / max(1.0, 0.010 * fh) + 0.5, 0, 1) * np.clip((0.80 - np.abs(side)) / 0.30, 0, 1)
    each = np.arcsin(np.clip(turn, -0.98, 0.98)) / 0.34  # one tooth after the other, narrower as they turn away
    gap = np.exp(-(((each - np.round(each)) / 0.09) ** 2))
    lit = (0.26 + 0.27 * np.clip((rows - top) / max(1.0, tall), 0, 1)) * (1 - 0.18 * gap)
    dim = dim * (1 - teeth) + light * lit * teeth
    # In the colour of his own lips, whatever lamp he stands under: one fixed red was mauve by candlelight.
    tone = np.median(rgb[(low if low.sum() >= 20 else lip) > 0], 0) / max(light, 1e-3)
    tone = tone / float(tone @ np.float32([0.3, 0.59, 0.11]))
    warm = tone * (np.float32([1.04, 0.97, 0.96]) + tongue[..., None] * np.float32([0.03, -0.03, 0.02]))
    bone = tone ** 0.45  # teeth have the colour of the light, and little of the lips'
    warm = warm * (1 - teeth[..., None]) + bone / float(bone @ np.float32([0.3, 0.59, 0.11])) * teeth[..., None]
    k = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(0.7, 0.005 * fh)) * wide)[..., None]
    return (rgb * (1 - k) + dim[..., None] * warm * k).astype(np.float32)


def shaven(robe, neck, robe_a, fh, lining=None):
    """Hairs of a long beard that the still has over his neck stayed there when the beard moved: a
    pale Y stuck to the skin. What is lighter there than the skin round it is no skin."""
    lum = robe @ np.float32([0.3, 0.59, 0.11])
    soft = lambda q, d: cv2.GaussianBlur(q.astype(np.float32), (0, 0), d * fh)
    warm = soft((robe[..., 0] - robe[..., 2]) / (lum + 0.02), 0.012)
    bare = ((warm > 0.80) & (robe_a > 0.5) | (neck > 0.5)).astype(np.uint8)
    # Where the hairs lie thick they are too pale to pass for skin, and that hole was left alone.
    r = max(3, round(0.08 * fh)) | 1
    whole = cv2.morphologyEx(bare, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)))
    bare = whole * (robe_a > 0.5) * (1 if lining is None else lining < 0.3) | bare
    bare[int(np.flatnonzero((neck > 0.5).any(1)).max(initial=0) + 0.55 * fh):] = 0  # his neck goes on down to where the lapels meet
    k, lab = cv2.connectedComponents(cv2.morphologyEx(bare, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
    bare = np.isin(lab, np.setdiff1d(np.unique(lab[neck > 0.5]), [0]))
    dot = max(3, int(0.13 * fh)) | 1
    # Cloth and hall beside it are no skin to go by: there his neck is taken to be as light as it is.
    known = np.where(bare, lum, lum.max())
    skin = np.minimum(soft(cv2.morphologyEx(known.astype(np.float32), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dot, dot))), 0.012), lum.max())
    hair = np.clip((lum / (skin + 0.01) - 1.12) / 0.12, 0, 1) * soft(bare, 0.006)
    hair = cv2.GaussianBlur(cv2.dilate(hair.astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 0.8)
    good = (bare * (1 - hair)).astype(np.float32)
    clean = soft(robe * good[..., None], 0.04) / np.maximum(soft(good, 0.04), 1e-3)[..., None]
    return (robe * (1 - hair[..., None]) + clean * hair[..., None]).astype(np.float32)


def unbeaded(robe, a, lamp, fh):
    """Along shoulder and sleeve the still has a rim of white dots, left where he was cut out.
    A rim of warm lamplight stays; a grey one is let down to what the cloth beside it has.
    lamp: how warm the light was in the still, 0 grey, 1 a lamp."""
    deep = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    inner, band = (deep > 0.030 * fh).astype(np.float32), (deep < 0.030 * fh) & (a > 0.02)
    y, s = robe @ np.float32([0.3, 0.59, 0.11]), 0.035 * fh
    n = cv2.GaussianBlur(inner, (0, 0), s)
    near = np.stack([cv2.GaussianBlur(robe[..., k] * inner, (0, 0), s) for k in range(3)], 2) / np.maximum(n, 1e-3)[..., None]
    ln = near @ np.float32([0.3, 0.59, 0.11])
    soft = lambda q: cv2.GaussianBlur(q.astype(np.float32), (0, 0), 0.006 * fh)
    cold = np.clip((0.55 - soft(lamp * y * a) / (soft(y * a) + 1e-3)) / 0.25, 0, 1)  # asked of what is bright there
    over = np.clip((y - 1.25 * ln - 0.01) / (0.5 * ln + 0.01), 0, 1) * cold * band * (n > 0.02)
    over = cv2.GaussianBlur(cv2.dilate(over.astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 0.8)[..., None].clip(0, 1)
    less = (1.15 * ln + 0.12 * np.maximum(y - 1.15 * ln, 0))[..., None] * near / (ln + 1e-3)[..., None]
    return (robe * (1 - over) + less * over).astype(np.float32)


BARE_NECK = {"lao-than-medium"}  # stills whose neck stops at a sharp edge where the head had covered it


def underjaw(robe, hidden, neck, robe_a, fh):
    """Under the head the neck was one flat brown. When he turned further than on the still a
    strip of it came out between jaw and lit neck, dark and as sharp as a cord round his throat.
    So the skin that is seen goes on up under the jaw and only by degrees into the shade."""
    lum = robe @ np.float32([0.3, 0.59, 0.11])
    dot = max(3, int(0.05 * fh)) | 1
    lit = ((hidden < 0.05) & (neck > 0.7) & (robe_a > 0.6)).astype(np.uint8)
    lit = cv2.morphologyEx(lit, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dot, dot)))
    if lit.sum() < (0.05 * fh) ** 2:
        return robe
    lit = (lit & (lum > 0.88 * np.median(lum[lit > 0]))).astype(np.uint8)
    far, lab = cv2.distanceTransformWithLabels(1 - lit, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    far, (ys, xs) = far / fh, np.nonzero(lit)
    row = np.zeros(lab.max() + 1, np.float32)
    row[lab[ys, xs]] = ys
    up = np.clip((row[lab] - np.arange(robe.shape[0])[:, None]) / (0.05 * fh) + 1, 0, 1)  # below it is his collar
    blur = lambda q, d: cv2.GaussianBlur(q.astype(np.float32), (0, 0), d * fh)
    skin = blur(robe * lit[..., None], 0.10) / np.maximum(blur(lit, 0.10), 1e-3)[..., None]
    k = np.clip(far / 0.30, 0, 1)
    shade = 1 - 0.55 * k * k * (3 - 2 * k)
    w = (np.clip((0.40 - far) / 0.20, 0, 1) * blur(up * (robe_a > 0.3), 0.01) * (far > 0))[..., None]
    out = robe * (1 - w) + np.maximum(robe, skin * shade[..., None]) * w
    seam = blur(cv2.morphologyEx(lit, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)), 0.01)
    seam = np.clip(seam / max(1e-3, float(seam.max())) * 1.5, 0, 1)[..., None] * blur(up, 0.01)[..., None]
    return (out * (1 - seam) + blur(out, 0.018) * seam).astype(np.float32)


def unpit(ao, hidden, least):
    """The painter left a black pit between neck and lapel where nobody had looked. Shade there
    is brown, not black: a pit wider than `least` pixels takes the colour of what is round it."""
    pit = ((ao @ np.float32([0.3, 0.59, 0.11]) < 0.045) & hidden).astype(np.uint8)
    d = max(3, int(least))
    pit = cv2.dilate(cv2.morphologyEx(pit, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))), np.ones((7, 7), np.uint8))
    if not pit.any():
        return ao
    full = cv2.inpaint((ao * 255).astype(np.uint8), pit, 7, cv2.INPAINT_TELEA).astype(np.float32) / 255
    k = cv2.GaussianBlur(pit.astype(np.float32), (0, 0), 1.5)[..., None]
    return ao * (1 - k) + full * 0.85 * k


def sewn(hd, ra, big):
    """No hole where head and robe meet. Head and collar move apart by a few pixels as he
    turns; a gap shut in on all sides between them is neck, never hall. big: how large a
    gap may be, pixels across; an arm held away from the body leaves a larger one, and
    through that the hall is really seen."""
    gap = ((hd + ra * (1 - hd)) < 0.92).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(gap, connectivity=8)
    near = cv2.dilate((hd > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    H_, W_ = gap.shape
    shut = [j for j in range(1, k) if st[j, 0] > 0 and st[j, 1] > 0 and st[j, 0] + st[j, 2] < W_ and st[j, 1] + st[j, 3] < H_
            and 40 < st[j, 4] < big * big and near[lab == j].any()]
    m = np.isin(lab, shut)
    if not m.any():
        return ra
    m = cv2.dilate(m.astype(np.float32), np.ones((5, 5), np.uint8))
    return np.maximum(ra, cv2.GaussianBlur(m, (0, 0), 0.8))


def nape(hd, ra, ahead, big, x, y):
    """Behind his ear, between the hair that hangs there and the collar, is neck. When he raised
    his head the two came apart and a strip of the red hall stood in between. Row by row: hair on
    the outer side, collar or head on the inner one, less than `big` pixels apart.
    ahead: 1 if he looks to the right of the picture; x, y: his eyes in it."""
    if ahead < 0:
        return nape(hd[:, ::-1], ra[:, ::-1], 1.0, big, hd.shape[1] - 1 - x, y)[:, ::-1]
    n, at = hd.shape[1], np.arange(hd.shape[1], dtype=np.float32)[None]
    full = hd + ra * (1 - hd)
    left = np.maximum.accumulate(np.where(hd > 0.5, at, -1e6), axis=1)
    right = np.minimum.accumulate(np.where(full > 0.92, at, 1e6)[:, ::-1], axis=1)[:, ::-1]
    hair = np.maximum.accumulate(hd, axis=1)  # the most solid hair on the outer side
    m = (full < 0.92) & (right - left < big) & (at < x) & (hair - full > 0.05)
    m[: max(0, int(y))] = False
    # The soft rim of his hair is no gap: in one, the hall is really seen. How much of it is seen
    # says how far the gap is filled; a yes or no from a few pixels blinked, a dark block with a
    # straight edge, there in one picture and gone in the next.
    # A narrow gap is half rim, though, and stood there half filled: the rim is left out.
    k, lab = cv2.connectedComponents(m.astype(np.uint8))
    core = m & (cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 3) > 2.0)
    seen = np.clip((0.75 - full) / 0.35, 0, 1) * m  # by degrees: a gap that opens is closed as it opens
    size, open_ = np.bincount(lab[core], minlength=k), np.bincount(lab.ravel(), seen.ravel(), minlength=k)
    w = np.clip((open_ / np.maximum(size, 1) - 0.30) / 0.25, 0, 1) * np.clip(open_ / (0.12 * big) ** 2 - 0.5, 0, 1)
    w[0] = 0
    real = w[lab].astype(np.float32)
    m &= real > 0
    if not m.any():
        return ra
    # Where the hair ends, the last rows of the gap have none beside them: from above to the cloth below.
    down, solid = np.arange(hd.shape[0], dtype=np.float32)[:, None], (full > 0.92) | m
    above = np.maximum.accumulate(np.where(solid, down, -1e6), axis=0)
    below = np.minimum.accumulate(np.where(solid, down, 1e6)[::-1], axis=0)[::-1]
    slit = ~solid & (below - above < 0.3 * big) & (at < x) & (down > y)
    low = np.clip((0.3 * big - (below - above)) / (0.1 * big), 0, 1) * slit
    m |= slit & (cv2.dilate(m.astype(np.uint8), np.ones((2 * int(0.2 * big) + 3, 5), np.uint8)) > 0)
    m_ = m
    far = cv2.dilate(real, np.ones((2 * int(0.2 * big) + 3, 5), np.uint8))  # how sure, carried on to the slit
    m = cv2.dilate(np.where(slit, low, 1).astype(np.float32) * m, np.ones((3, 5), np.uint8)) * far
    # Only what lies behind some hair is filled, not the soft outer edge of that hair itself.
    behind = np.clip((hair - full) / 0.15, 0, 1)
    behind = np.maximum(behind, cv2.dilate((slit & m_).astype(np.float32) * low.astype(np.float32), np.ones((3, 5), np.uint8)))
    return np.maximum(ra, cv2.GaussianBlur(m, (0, 0), 0.8) * behind)


def ungreen(c, white=False):
    """Loose hair against the light took some green from the garden behind him on the still:
    a tuft of moss in his nape. Lamplight in hair is gold, and gold has less green than red.
    white: white hair in that light is ivory; his brows were two flat patches of blue grey."""
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    k = np.clip((0.66 - b / (r + 0.02)) / 0.15, 0, 1) * np.clip((r - 0.03) / 0.03, 0, 1)
    out = c.copy()
    out[..., 1] = g - k * np.maximum(g - 0.74 * r, 0)
    if white:
        out[..., 1], out[..., 2] = np.minimum(out[..., 1], 0.86 * r + 0.008), np.minimum(b, 0.68 * r + 0.012)
    return out


def shaded(c, back, low):
    """The wisps under his bun caught the light of the still's garden, a yellow tuft on his collar.
    Here they hang in the shade of the bun. back, low: behind and below his eyes, in faces."""
    k = (np.clip((back - 0.62) / 0.06, 0, 1) * np.clip((low - 0.47) / 0.08, 0, 1)).astype(np.float32)[..., None]
    grey = (c @ np.float32([0.3, 0.59, 0.11]))[..., None]
    return c * (1 - k) + (0.35 * c + 0.65 * grey * np.float32([1.12, 0.98, 0.84])) * 0.52 * k


def lead_in(n):
    """Pictures painted before a shot of n begins: four, but a shot of five seconds gets what
    is left of the 121 he paints at once. One more and its last three pictures would be
    painted apart, with folds of their own."""
    return 121 - n if 117 < n < 121 else 4


def lead(v):
    """The painter copies the first picture he is given and paints from the second on. So he
    is given a few before the shot, or its cloth would change from picture one to two."""
    return np.concatenate([v[lead_in(len(v)):0:-1], v])


def longer(q, share=0.16):
    """The robe goes on below the still, or a deep breath lifts it off the lower edge of the
    picture and shows the hall under it. A mirror does: a finger's breadth is ever seen."""
    return np.concatenate([q, q[-2:-2 - round(share * len(q)):-1]])


def compose(actor, rig, a, track, back, frame, camera, air, look=None, arm=None):
    """Like V5's shot.close, but the body is a rig. Yields for every picture:
    picture before the grade, outline, head and neck (both 0..1), hall behind him."""
    n = len(a["perf"]["pitch"])
    look = dict(blur=11, wrap=0.35, set_gain=0.80, smoke=0.16) | (look or {})
    push = np.linspace(0, 1, n)
    push = push * push * (3 - 2 * push) * 0.35 + push * 0.65
    rng = np.random.default_rng(look.get("seed", 3))
    hand = gaussian_filter1d(rng.normal(0, 1, (n + 60, 2)), 9, axis=0)[30:30 + n]
    hand = hand / hand.std(0) * [1.3, 0.9] * (0 if camera.get("tripod") else 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    buf, chins = [], []
    for rgb, al, d in actor.layers(a["perf"]):
        buf.append(((rgb.clip(0, 1) * 65535).astype(np.uint16), (al.clip(0, 1) * 255).astype(np.uint8))), chins.append(d)  # over 1 it starts again at 0: black dots in the brightest skin
    chins = np.array(chins)
    j, sway, log = track
    fk = body.forward(j, sway)
    d = rig.moves(fk, a["breath"])
    go, size = rig.skull(fk)
    fh, ex, chin, f = actor.face_h, actor.eyes[0], actor.chin_y, a["facing"]
    # A beard hangs from the jaw: late, and more so towards its tip. Sideways it swings; along
    # its own length hair neither stretches nor folds, and goes with the jaw nearly at once.
    # Late there too, it was pressed into a grey band under his chin at every open vowel.
    jaw = chins + go
    long = float(np.clip(((actor.tip - chin) / fh - 0.10) / 0.60, 0.25, 1))
    slow = np.stack([act.spring(gaussian_filter1d(jaw[:, q], s), hz, damp) for q, s, hz, damp in ((0, 0.8, 2.0 - 0.7 * long, 0.42), (1, 0.5, 6.0 - 2.0 * long, 0.80))], 1)  # the longer, the later
    pivot = actor.eyes + [0, 0.35 * fh]
    if arm:
        arm.solve(fk)
    robe_, robe_a = longer(actor.robe), longer(actor.robe_a)
    arm_, arm_a = (longer(arm.rgb), longer(arm.a)) if arm else (None, None)
    for i in range(n):
        rgb, al = buf[i]
        buf[i] = None
        z = 1 + camera.get("push", 0.03) * push[i]
        cx, cy = camera.get("slide", 0) * push[i] + hand[i, 0], camera.get("rise", 0) * push[i] + hand[i, 1]
        ox, oy = frame.o + actor.eyes * frame.s
        qx = ((xx - ox - cx) / z + ox - frame.o[0]) / frame.s
        qy = ((yy - oy - cy) / z + oy - frame.o[1]) / frame.s
        look_ = lambda q, u, v, e, to: cv2.remap(q, u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC, borderMode=e).astype(np.float32) / to
        # The robe, moved by the bones.
        u, v = rig.back(d[i], qx, qy)
        robe, ra = look_(robe_, u, v, cv2.BORDER_REPLICATE, 1.0).clip(0, 1), look_(robe_a, u, v, cv2.BORDER_CONSTANT, 1.0).clip(0, 1)
        neck = look_(actor.neck, u, v, cv2.BORDER_CONSTANT, 1.0).clip(0, 1)
        own = look_(actor.own, u, v, cv2.BORDER_CONSTANT, 1.0).clip(0, 1)
        palm = look_(actor.hand, u, v, cv2.BORDER_CONSTANT, 1.0).clip(0, 1)
        zone = np.zeros((H, W), np.float32)
        if arm and arm.on[i] > 0:
            o = float(arm.on[i])
            was, wa, wp, wo = robe, ra, palm, own
            robe, ra = look_(arm_, u, v, cv2.BORDER_REPLICATE, 1.0).clip(0, 1), look_(arm_a, u, v, cv2.BORDER_CONSTANT, 1.0).clip(0, 1)
            seen = lambda px, py: ((px * frame.s + frame.o[0] - ox) * z + ox + cx, (py * frame.s + frame.o[1] - oy) * z + oy + cy)
            pic, aa, palm, down = arm.draw(i, seen)
            pic, aa = hand_.joined(pic, aa, palm, down, ra)
            fall = cv2.GaussianBlur(np.roll(aa, (round(0.10 * fh * frame.s), round(-0.05 * fh * frame.s * f)), (0, 1)), (0, 0), 0.09 * fh * frame.s)
            robe = robe * (1 - 0.40 * fall)[..., None]  # its shadow on chest and belt
            left = look_(arm.gone, u, v, cv2.BORDER_CONSTANT, 1.0).clip(0, 1)  # the belt his hand has left
            bare, ba = robe, ra
            turn, root, home, to = arm.way(i, seen)
            gone = np.clip(np.hypot(*(to - home)) / (0.75 * fh * frame.s * z), 0, 1)
            dim = hand_.shaded(aa * (palm < 0.1), ra, to[1], 1 - gone * gone * (3 - 2 * gone))
            ra, robe = np.maximum(ra, dim * (1 - aa)), np.where((dim > ra)[..., None], arm.linen.astype(np.float32) * 0.22, robe)
            own = np.maximum(own * (1 - np.maximum(aa, left * (robe[..., 0] - robe[..., 2] < 0.10))), palm).astype(np.float32)
            zone = np.maximum(aa, left) * o
            both = aa + ra * (1 - aa)
            # Where neither is, the cloth keeps its colour: nape() may still need it there.
            robe, ra = np.where(both[..., None] > 0.02, (pic + robe * (ra * (1 - aa))[..., None]) / np.maximum(both, 1e-3)[..., None], robe).astype(np.float32), both
            if o < 1:  # one arm turns into the other on the way; the hall is never seen through either
                at = np.array([(np.arange(k) * wp.sum(1 - q)).sum() for q, k in ((1, W), (0, H))]) / max(1e-3, wp.sum())
                k = min(1.0, 2 * o)  # both hands are in one place, or he would have two
                (was, wo, wp), off = hand_.carried((was, wo, wp), left * wa, at, at + k * (to - at), k * turn, root)
                off = np.clip(off / 0.6, 0, 1)
                wa = off + ba * (1 - off)
                was = was * off[..., None] + bare * (1 - off)[..., None]
                ma = hand_.morph(wa, ra, o)
                o = hand_.bared(palm, wp, o, 0.45 * fh * frame.s)
                k0, k1 = ((1 - o) * wa)[..., None], (o * ra)[..., None]
                robe = np.where(k0 + k1 > 0.02, (was * k0 + robe * k1) / np.maximum(k0 + k1, 1e-3), was).astype(np.float32)
                ra, palm, own = ma, (wp * (1 - o) + palm * o).astype(np.float32), (wo * (1 - o) + own * o).astype(np.float32)
        # The head, carried by the neck.
        mx, my = (qx - pivot[0] - go[i, 0]) / size[i] + pivot[0], (qy - pivot[1] - go[i, 1]) / size[i] + pivot[1]
        reach = np.clip((my - chin) / max(1.0, actor.tip - chin), 0, 1)
        hang = np.clip((my - chin + 0.10 * fh) / (0.30 * fh), 0, 1) ** 1.3 * np.exp(-((mx - ex - 0.10 * fh * f) / (0.28 * fh)) ** 2)
        led = np.interp(my, np.arange(actor.h), actor.led)
        swing = [hang * long * ((slow[i, q] - jaw[i, q]) * (0.15 + 1.15 * reach ** 1.3) + chins[i, q] * (1 - led) * (1 - (0.35, 0.05)[q] * reach)) for q in (0, 1)]
        mx, my = mx - swing[0], my - swing[1]
        c, hd = ungreen(look_(rgb, mx, my, cv2.BORDER_REPLICATE, 65535), actor.white), look_(al, mx, my, cv2.BORDER_CONSTANT, 255).clip(0, 1)
        if actor.white:
            c = shaded(c, (actor.eyes[0] - mx) * actor.ahead / fh, (my - actor.eyes[1]) / fh)
        if actor.tucked:  # when he bows, the hair on his neck goes into the collar and not over it
            back_, low = (actor.eyes[0] - mx) * actor.ahead, my - actor.eyes[1]
            tail = np.clip((back_ / fh - 0.70) / 0.08, 0, 1) * np.clip((low / fh - 0.52) / 0.10, 0, 1)
            hd = (hd * (1 - tail * np.clip((ra * (1 - neck) - 0.3) / 0.6, 0, 1))).astype(np.float32)
        ra = nape(hd, sewn(hd, ra, 0.22 * fh * frame.s), actor.ahead, 0.40 * fh * frame.s, ox + cx, oy + cy)
        shade = 1 - 0.38 * np.clip(cv2.GaussianBlur(np.roll(hd, round(0.10 * fh * frame.s), 0), (0, 0), 0.05 * fh * frame.s) - hd, 0, 1)  # the jaw's shadow falls on the collar and goes with it
        al = hd + ra * (1 - hd)
        c = (c * hd[..., None] + robe * (shade * ra * (1 - hd))[..., None]) / np.maximum(al, 1e-3)[..., None]
        bg = S.bokeh(air.lamps(back(i), i), look["blur"])
        bg = air.haze(bg * look["set_gain"], i, look["smoke"], 1.6)
        inner = np.clip(1 - S._blur(al, 9), 0, 1)[..., None] * al[..., None]
        c = 1 - (1 - c) * (1 - S._blur(bg, 22) * inner * look["wrap"] * 1.6)
        c = c * (1 + 0.45 * float(air.fire[i].mean()) + 0.25 * float(air.fire[i, 2, 2]))
        yield c * al[..., None] + bg * (1 - al[..., None]), al, np.maximum(hd, neck * al), bg, (cx, cy), zone, own * al, palm * (1 - hd) * al


def _plate(actor, x, beard=None):
    """From the animated square back to the whole still; outside it: torso below, head
    above. beard: the still's own torso mask, for a beard that hangs out of the square."""
    inv = cv2.invertAffineTransform(actor.Mk)
    inside = cv2.warpAffine(np.ones_like(x, np.float32), inv, (actor.w, actor.h))
    y = cv2.warpAffine(x.astype(np.float32), inv, (actor.w, actor.h), flags=cv2.INTER_LINEAR)
    low = (np.arange(actor.h)[:, None] > actor.chin_y).astype(np.float32)
    if beard is not None:
        mid = float(actor.p.pts[actor.p.pts[:, 1].argmax(), 0])
        side = np.clip((np.abs(np.arange(actor.w) - mid) / actor.face_h - 0.30) / 0.08, 0, 1)[None].astype(np.float32)
        low = low * np.maximum(beard, side)
    t = y + low * (1 - inside)  # y is weighted by `inside` already
    # Along the seam of the square both are a little less than one: a slit in his robe, one
    # pixel high, that cut the beard off with a ruler.
    seam = cv2.dilate(((inside > 0.01) & (inside < 0.99)).astype(np.uint8), np.ones((5, 5), np.uint8)) * low
    return np.maximum(t, cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) * seam).astype(np.float32)


def plate(c, size="close", facing=1):
    """V5's still, and with it where on it there is cloth."""
    from PIL import Image

    from engine import worker as K

    p = c["plates"][size]
    cloth = np.asarray(Image.open(K.HERE / "cast" / f"{p['file']}.parts.webp").convert("RGB"))[..., 1]
    turned = facing != p.get("faces", 1)
    return dict(K._plate(c, size, facing), cloth=cloth[:, ::-1].copy() if turned else cloth, name=p["file"], turned=turned)


def _tame(robe, cloth, fh):
    """A lamp in the still lights the crook of his arm orange. Where it stood nobody
    knows; moved about, the patch looked like another cloth. It stays a light, of the
    robe's own colour and not much brighter than his folds."""
    if cloth.sum() < 1000:
        return robe
    y = robe @ np.float32([0.3, 0.59, 0.11])
    hue = np.median(robe[cloth] / (y[cloth] + 0.02)[:, None], 0)
    top = np.percentile(y[cloth], 90)
    lit = np.clip(((robe[..., 0] - robe[..., 2]) / (y + 0.02) - (hue[0] - hue[2]) - 0.35) / 0.5, 0, 1) * np.clip((y / top - 0.6) / 0.6, 0, 1)
    lit = cv2.GaussianBlur((lit * cloth).astype(np.float32), (0, 0), 0.012 * fh)[..., None]
    calm = np.where(y > top, top + 0.35 * (y - top), y)
    wide = cv2.GaussianBlur(calm.astype(np.float32), (0, 0), 0.010 * fh) + 0.004  # lit from the side every thread throws a shadow; toned down that looked embossed
    calm = wide * (np.maximum(calm, 1e-4) / wide) ** 0.45
    mild = (y + 0.02)[..., None] * hue
    out = (robe * 0.35 + mild * 0.65) * (calm / (y + 1e-4))[..., None]
    return (robe * (1 - lit) + out * lit).clip(0, 1).astype(np.float32)


class Brow:
    """V5 looks for a white brow by its brightness, and loses it as soon as it is lifted: then
    the hairs of the still lie on one place and the network's soft brow on another. The points
    of the face say where it went, so the brow with its hairs is carried there."""

    def __init__(self, face, points, still):
        self.old, self.face, self.q = S.Brow(face.lm[points], still), face, points

    def follow(self, grey, flow, sure):
        now, then = self.face.now(grey)[self.q], self.face.then[self.q]
        # Lifted, turned, a little stretched: least squares, held near "only moved" by a small weight.
        c = now.mean(0)
        x = np.c_[now - c, np.ones(len(now))]
        hold = np.diag([1.0, 1.0, 0.0]) * 0.25 * ((now - c) ** 2).sum() / 2
        m = np.linalg.solve(x.T @ x + hold, x.T @ then + hold @ np.float64([[1, 0], [0, 1], [0, 0]])).T
        m[:, 2] -= m[:, :2] @ c
        # V5's window begins at `at`, and its numbers count from there.
        y, x = self.old.at[0].start, self.old.at[1].start
        m[:, 2] += m[:, :2] @ [x, y] - [x, y]
        o, yy, xx = self.old, self.old.yy, self.old.xx
        there = cv2.remap(o.hull, (m[0, 0] * xx + m[0, 1] * yy + m[0, 2]).astype(np.float32), (m[1, 0] * xx + m[1, 1] * yy + m[1, 2]).astype(np.float32), cv2.INTER_LINEAR)
        k = cv2.GaussianBlur(there.astype(np.float32) / 255, (0, 0), 4)[..., None]
        go = np.dstack([(m[0, 0] - 1) * xx + m[0, 1] * yy + m[0, 2], m[1, 0] * xx + (m[1, 1] - 1) * yy + m[1, 2]]).astype(np.float32)
        flow[o.at] = flow[o.at] * (1 - k) + go * k
        sure[o.at] = np.maximum(sure[o.at], k)


class Points:
    """The points of the face the network has drawn, found once per picture."""

    def __init__(self, nets, lm, still):
        self.nets, self.lm, self.last = nets, lm, (None, None)
        lo, hi = lm.min(0), lm.max(0)
        self.box = (*(lo + hi) / 2, float((hi - lo).max()) * 0.75)
        self.then = self.now(still)

    def now(self, grey):
        if self.last[0] is not grey:
            self.last = grey, self.nets.landmarks(np.dstack([grey] * 3), self.box, 3)
        return self.last[1]


def brows(actor):
    if not actor.brows:
        return []
    f = Points(actor.p.n, actor.p.lm, actor.g0)
    return [Brow(f, q, actor.g0) for q in (slice(145, 165), slice(165, 185))]


SKIN = 0.95  # below the chin against the cheek: his beard 0.62 to 0.68, the necks of four people without one 1.35 to 1.51


def bearded(actor):
    """Is it hair that he has on his chin? Skin there is as red as his cheek."""
    fh, y0, eyes = actor.face_h, actor.chin_y, float(np.asarray(actor.eyes, float)[1])
    chin = float(actor.p.pts[actor.p.pts[:, 1].argmax(), 0])
    red = (actor.rgb[..., 0] - actor.rgb[..., 2]) / (actor.rgb @ np.float32([0.3, 0.59, 0.11]) + 0.02)
    mid = lambda y1, y2, w: float(np.median(red[int(y1):int(y2), max(0, int(chin - w * fh)):int(chin + w * fh)]))
    return mid(y0 - 0.12 * fh, y0 + 0.02 * fh, 0.12) < 0.80 * mid(eyes + 0.10 * fh, eyes + 0.30 * fh, 0.22)


def _pale(actor):
    """A white beard over darker cloth, told from it by its colour. -> mask, its lowest row."""
    fh, chin, y0 = actor.face_h, float(actor.p.pts[actor.p.pts[:, 1].argmax(), 0]), int(actor.chin_y)
    none = np.zeros((actor.h, actor.w), np.float32)
    y1 = min(actor.h, int(y0 + 0.85 * fh))
    lum = actor.rgb @ np.float32([0.3, 0.59, 0.11])
    yy, xx = np.mgrid[0:actor.h, 0:actor.w].astype(np.float32)
    far = np.abs(xx - chin) / fh
    robe = np.median(lum[y0 + int(0.5 * fh):y1][(far[y0 + int(0.5 * fh):y1] > 0.45) & (far[y0 + int(0.5 * fh):y1] < 1.0) & (actor.a[y0 + int(0.5 * fh):y1] > 0.9)])
    beard = np.median(lum[y0 - int(0.10 * fh):y0 + 1][far[y0 - int(0.10 * fh):y0 + 1] < 0.12])
    if beard < 1.7 * robe:
        return none, 0.0  # a dark beard is not told by its brightness
    red = (actor.rgb[..., 0] - actor.rgb[..., 2]) / (lum + 0.02)  # skin is redder than white hair
    eyes = np.asarray(actor.eyes, float)[1]
    skin, below = slice(int(eyes + 0.10 * fh), int(eyes + 0.30 * fh)), slice(y0 + int(0.08 * fh), y0 + int(0.28 * fh))
    if np.median(red[below][far[below] < 0.12]) > SKIN * np.median(red[skin][far[skin] < 0.22]):
        return none, 0.0  # as red as his own cheek: the bare neck of a fair man, not a beard
    u = np.clip((yy - y0) / fh, -0.2, 1.1)
    room = np.clip((0.30 - 0.26 * u - far) / 0.05, 0, 1) * (yy < y1) * (yy > y0 - 0.1 * fh)
    k = max(3, int(0.05 * fh) | 1)
    near = cv2.GaussianBlur(cv2.dilate(lum, np.ones((3, 3), np.uint8)), (0, 0), 0.012 * fh)
    m = np.clip((near - 1.6 * robe) / (0.5 * robe), 0, 1) * np.clip((1.05 - red) / 0.2, 0, 1) * room
    m = cv2.morphologyEx(m.astype(np.float32), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    n, lab = cv2.connectedComponents((m > 0.35).astype(np.uint8))
    top = np.unique(lab[y0 - int(0.05 * fh):y0 + int(0.12 * fh)])
    on = np.isin(lab, top[top > 0])
    if not on.any():
        return none, 0.0
    wide = on.sum(1) > 0.03 * fh
    m = m * cv2.dilate(on.astype(np.uint8), np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.6), float(np.flatnonzero(wide)[-1])


def over(im, i, bg, move, air, look):
    """What is nearer than the actor, and the air between."""
    if look.get("front"):
        near = look["front"](i, move)
        im = im * (1 - near[..., 3:]) + near[..., :3]
    return air.motes(air.haze(im, i, look["smoke"] * 0.22, 2.6, bg), i).astype(np.float32)


def freedom(alpha, head, cloth=0.80, hall=0.12, skin=0.0, more=None, hands=None, hand=0.35):
    """How far the painter may go, for each of his tokens (32 x 32 pixels, four
    pictures): cloth much, hall little, head not at all. more: (mask, value)
    places that must be made up from nothing, like the sleeve of an arm that rises.
    hands: where they are. Set free there he gave a moving hand no fingers at all, so it
    stays the one that was staged, and he only paints the cloth around it to fit."""
    from engine import video

    n = len(alpha)
    fit = lambda x: np.stack([cv2.resize(q, (W, PH), interpolation=cv2.INTER_AREA) for q in [*x] + [x[-1]] * ((-(n - 1)) % 4)])  # 4k+1 pictures, as paint() makes them
    a, h = fit(alpha), fit(head)
    ring = np.stack([cv2.dilate(q, np.ones((41, 41), np.uint8)) for q in a])
    body_ = video.tokens(ring, 0.10)
    face = video.tokens(h, 0.35)
    cap = np.where(body_, cloth, hall).astype(np.float32)
    if more is not None:
        m, v = more
        cap = np.where(video.tokens(fit(m), 0.05), np.maximum(cap, v), cap)
    if hands is not None:
        cap = np.where(video.tokens(fit(hands), 0.20), np.minimum(cap, hand), cap)
    return np.where(face, skin, cap).astype(np.float32)


def window(cap, hall, pad=2, least=(12, 14)):
    """The smallest window (tokens: top, bottom, left, right) that holds everything
    the painter may change, with some of the hall around it to go by. Outside it he
    would only copy, and copying costs as much as painting."""
    f, h, w = cap.shape
    on = (cap > hall + 1e-6).any(0)
    ys, xs = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
    def fit(a, b, n, m):
        a, b = max(0, a - pad), min(n, b + 1 + pad)
        while b - a < min(m, n):
            a, b = max(0, a - 1), min(n, b + 1)
        return int(a), int(b)
    return (*fit(ys[0], ys[-1], h, least[0]), *fit(xs[0], xs[-1], w, least[1]))


def sample(painter, text, z, look, cap, seed, steps, log, hall=0.0, span=31):
    """The painter at work in that window; the rest of the latent is the guide's own."""
    import torch

    t, b, l, r = window(cap, hall)
    at = (Ellipsis, slice(2 * t, 2 * b), slice(2 * l, 2 * r))
    log(f"  cửa sổ {32 * (r - l)}x{32 * (b - t)} trong {32 * cap.shape[2]}x{32 * cap.shape[1]}")
    out, small, first, limit = z.clone(), z[at], look[at], cap[:, t:b, l:r]
    parts, k = [], 0
    while k < small.shape[2] - 1:
        g = small[:, :, k:k + span]
        parts.append(painter.sample(text, g.shape[2:], seed, first=first if k == 0 else parts[-1][:, :, -1:], guide=g, strength=steps[0] / 1000, steps=steps, cap=limit[k:k + span], log=log))
        k += g.shape[2] - 1
    out[at] = torch.cat([parts[0]] + [p[:, :, 1:] for p in parts[1:]], 2)
    return out


def paint(models, guide, first, cap, text, seed, steps, kept, log=print, hall=0.0):
    """guide: (n, 720, 1280, 3) uint8. The slowest step by far, so it is kept."""
    import torch

    from engine import video

    n = len(guide)
    pad = (-(n - 1)) % 4
    full = np.concatenate([guide] + [guide[-1:]] * pad)
    small = np.stack([cv2.resize(q, (W, PH), interpolation=cv2.INTER_AREA) for q in full])
    light = video.Light(models)
    if not Path(kept).exists():
        z = light.encode(small)
        look = light.encode(small[:1] if first is None else cv2.resize(first, (W, PH), interpolation=cv2.INTER_AREA)[None])
        del small
        painter = video.Painter(models)
        x = sample(painter, text, z, look, cap, seed, steps, log, hall)
        Path(kept).parent.mkdir(parents=True, exist_ok=True)
        torch.save(x, str(kept) + ".part")
        Path(str(kept) + ".part").replace(kept)
        del painter
    film = light.decode(torch.load(kept, weights_only=True))[:n]
    return film


def painter_is(models):
    """What makes this painter this painter: his weights and the code that leads his
    hand. Not the whole of this file, or a new grade would paint everything again."""
    import inspect

    from engine import video

    w = sorted(f for d in ("fw/transformer", "fw/vae", "tae") for f in (Path(models) / d).rglob("*.safetensors"))
    return [[str(f.relative_to(models)), f.stat().st_size] for f in w] + [inspect.getsource(f) for f in (window, sample, paint)] + [Path(video.__file__).read_text()]


def key(models, *what):
    h = hashlib.sha256(VERSION.encode())
    for w in (painter_is(models), *what):
        h.update(w.tobytes() if isinstance(w, np.ndarray) else w.read_bytes() if isinstance(w, Path) else json.dumps(w, sort_keys=True, default=str).encode())
    return h.hexdigest()[:16]


def dye(y, x, w, hold=0.85, warm=0.35, bite=1.15, own=None, hands=None):
    """The painter may fold the cloth anew; he may not dye it. Folds, their light and
    shade are his, the broad colour and most of the broad light are the photograph's.
    `w`: where there is cloth. own: where hands and sash are, hands: only those. bite: how much deeper his folds may be than those of
    the photograph; left to himself he makes satin of linen."""
    few = lambda q: cv2.resize(q, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    thin = lambda q: cv2.erode(few(q), np.ones((3, 3), np.uint8)) + 1e-3

    def low(q, ws):
        r = cv2.GaussianBlur(few(q) * ws[..., None], (0, 0), 7) / cv2.GaussianBlur(ws, (0, 0), 7)[..., None]
        return cv2.resize(r, (W, H), interpolation=cv2.INTER_LINEAR) + 4e-3

    lum = np.float32([0.3, 0.59, 0.11])
    if hands is not None:  # a hand is no cloth: its brown ran into the cuff beside it
        w = w * (1 - cv2.dilate(hands, np.ones((7, 7), np.uint8)))
    ly, lx = (y @ lum).clip(1e-3), (x @ lum).clip(1e-3)
    if own is None:
        ws = thin(w)
        by, bx = low(y, ws), low(x, ws)
    else:  # linen and sash each have a colour of their own, so each is measured by itself
        red = cv2.dilate((own > 0.5).astype(np.float32), np.ones((5, 5), np.uint8))
        a, b = thin(w * (1 - red)), thin(w * (own > 0.5))
        k = cv2.GaussianBlur(cv2.dilate(red, np.ones((9, 9), np.uint8)), (0, 0), 3) * np.clip(((y[..., 0] - y[..., 2]) / (ly + 0.02) - 0.35) / 0.35, 0, 1)
        k = (k * (cv2.resize(cv2.GaussianBlur(b, (0, 0), 7), (W, H)) > 0.02))[..., None]
        by, bx = (low(q, a) * (1 - k) + low(q, b) * k for q in (y, x))
    sy, sx = by @ lum, bx @ lum
    lx = lx * w + sx * (1 - w)  # beyond his outline the photograph shows the hall, which says nothing about cloth
    deep = lambda l, b: float(np.sqrt((np.log(l / b).clip(-1.5, 1.5) ** 2 * w).sum() / (w.sum() + 1)))
    k = float(np.clip(bite * deep(lx, sx) / (deep(ly, sy) + 1e-6), 0.45, 1.0))
    L = sy * np.clip(ly / sy, 0.05, 20) ** k * np.clip(sx / sy, 0.35, 2.8) ** hold
    # The lit side of a fold in linen is broad and dull. His is narrow and bright, which is satin.
    lit = L / sx
    L = np.where(lit > 1, sx * lit ** 0.72, L)
    # No fold shines brighter than the photograph does thereabouts: a rim of lamplight
    # that left the outline lay on his shoulder in broken streaks.
    top = cv2.GaussianBlur(cv2.dilate(lx, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))), (0, 0), 3) * 1.08 + 0.01
    L = np.where(L > 0.7 * top, 0.7 * top + 0.3 * top * (1 - np.exp(-(L - 0.7 * top) / (0.3 * top))), L)
    # Nor does linen turn into a hole: shade is as deep as the photograph's there, or a little deeper.
    least = cv2.GaussianBlur(cv2.erode(lx, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))), (0, 0), 3) * 0.62
    L = np.where(L < 1.6 * least, least + 0.6 * least * np.exp(np.minimum(L - 1.6 * least, 0) / (0.6 * least + 1e-4)), L)
    tint = bx / sx[..., None]
    his = np.clip((y + 4e-3) / (ly + 4e-3)[..., None] / (by / sy[..., None]), 0.6, 1.6)  # how a fold differs in hue from the cloth around it
    # Hand and sash keep colours of their own: near where the photograph has them, and
    # only where he painted something warm there. A cuff beside the hand stays linen.
    red = (x[..., 0] - x[..., 2]) / (lx + 0.02)
    other = (own > 0.5).astype(np.uint8) if own is not None else cv2.morphologyEx(((red > 0.75) & (w > 0.5) & (lx > 0.03)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    near = cv2.GaussianBlur(cv2.dilate(other, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31) if own is None else (17, 17))).astype(np.float32), (0, 0), 4)
    two = near * np.clip(((y[..., 0] - y[..., 2]) / (ly + 0.02) - 0.35) / 0.35, 0, 1)
    c = tint * his ** (warm + (1 - warm) * two)[..., None]
    # A bright edge is lamplight on linen, not bluer linen.
    lamp = (np.clip((L / (sx + 0.01) - 2.2) / 2.5, 0, 1) * (1 - two))[..., None]
    c = c * (1 - lamp) + np.float32([1.12, 0.98, 0.80]) * lamp
    c = c / (c @ lum)[..., None]
    return (L[..., None] * c).clip(0, 1)


def outlines(film, g, models):
    """Where the painted man really is, found on the painting itself."""
    from engine.cutout import Cutter

    from engine import worker as K

    big = np.stack([cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC) for q in film])
    keep, K._firm = K._firm, lambda a, y, m: a  # that one knows about boots, not about sleeves
    try:
        who = K._who(big, np.maximum(g["al"], g["ar"]), Cutter(models))
    finally:
        K._firm = keep
    # Linen ends sharply and nobody sees through it.
    return np.clip((who - 0.25) / 0.55, 0, 1).astype(np.float32)


def weave(y, x, w, fine=2.4, most=0.32):
    """His folds, the photograph's linen. What is broader than a few threads comes from the
    painter, the threads themselves and their colour from the photograph: painted by him
    coarse linen turned into brushwork, bluer than the face above it and without the rim of
    lamplight. y: dyed painting, x: staged picture, w: where there is cloth."""
    lum = np.float32([0.3, 0.59, 0.11])
    ws = np.maximum(w, 1e-3).astype(np.float32)
    n = cv2.GaussianBlur(ws, (0, 0), fine)
    soft = lambda q: cv2.GaussianBlur(q * (ws if q.ndim == 2 else ws[..., None]), (0, 0), fine) / (n if q.ndim == 2 else n[..., None])
    ly, lx = (np.log((q @ lum).clip(0, 1) + 0.012).astype(np.float32) for q in (y, x))
    # How much darker or lighter than the photograph a fold of his may be: where he was unsure
    # he dissolved a shoulder into dark smoke and rings.
    fold = most * np.tanh((soft(ly) - soft(lx)) / most)
    L = np.exp(fold + lx.clip(soft(lx) - 1.2, soft(lx) + 1.2)) - 0.012
    c = soft(x) + 3e-3
    return (L.clip(0, 1)[..., None] * c / (c @ lum)[..., None]).clip(0, 1).astype(np.float32)


def unite(film, g, k, who=None):
    """The painter's folds on the photograph's cloth, the photograph's head and the hall, in
    one light. He ends where he was staged: the outline of a photograph is smooth and lit,
    a painted one was ragged and full of bright crumbs. who: outlines(), to know where the
    painter put hall inside that outline; there the staged cloth stays."""
    air, look = k["air"], k["look"]
    big = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)
    dot = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
    lum = np.float32([0.3, 0.59, 0.11])
    for i in range(len(film)):
        x, bg = (g[q][i].astype(np.float32) / 255 for q in ("im", "bg"))
        al, hd = g["al"][i].astype(np.float32) / 255, g["hd"][i].astype(np.float32) / 255
        y, pm, ow = big(film[i]).astype(np.float32) / 255, g["pm"][i].astype(np.float32) / 255, g["ow"][i].astype(np.float32) / 255
        his = al if who is None else np.clip(cv2.resize(np.asarray(who[i], np.float32), (W, H), interpolation=cv2.INTER_LINEAR), 0, 1)
        sure = cv2.morphologyEx(((y.max(2) < 0.13) & (abs(y - bg).max(2) > 0.04)).astype(np.uint8), cv2.MORPH_CLOSE, dot(13))
        his = np.maximum(his, sure)  # however dark the inside of a sleeve, nobody sees the hall there
        arm = np.maximum(g["ar"][i], g["pm"][i]).astype(np.float32) / 255
        moves = cv2.GaussianBlur(cv2.dilate((arm > 0.3).astype(np.float32), dot(81)), (0, 0), 9) if arm.max() > 0.5 else np.zeros_like(al)
        # Where the painter may be seen: well inside the outline, on cloth, away from head and beard.
        ly = y @ lum
        good = his > 0.85
        if moves.max() > 0:  # beside an arm that moves he paints a second hand now and then
            good &= (((y[..., 0] - y[..., 2]) / (ly + 0.02) < 0.05) | (ly < 0.035) | (ow > 0.5)) | (moves < 0.02)
        good = cv2.morphologyEx(good.astype(np.uint8), cv2.MORPH_OPEN, dot(9))
        good = np.minimum(good, (np.maximum(hd, pm) < 0.15).astype(np.uint8))
        good[:, 0], good[:, -1], good[-1] = good[:, 1], good[:, -2], good[-2]
        deep = cv2.distanceTransform(cv2.copyMakeBorder(np.minimum(good, (al > 0.9).astype(np.uint8)), 0, 40, 40, 40, cv2.BORDER_REPLICATE), cv2.DIST_L2, 5)[:H, 40:-40]
        use = np.clip((deep - 3) / 16, 0, 1)
        use = cv2.GaussianBlur(use * use * (3 - 2 * use), (0, 0), 2.0)
        cloth = np.clip(al * (1 - hd), 0, 1)
        d = dye(y, x, np.minimum(cv2.erode(np.minimum(his, al), np.ones((5, 5), np.uint8)), 1 - hd), own=ow, hands=pm)
        d = weave(d, x, cloth)
        y = x * (1 - use[..., None]) + d * use[..., None]
        out = y + 0.22 * (y - cv2.GaussianBlur(y, (0, 0), 1.5)) * cloth[..., None]
        # Outside the outline and on the head the staged picture is the film.
        keep = np.clip(cv2.GaussianBlur((al > 0.98).astype(np.float32), (0, 0), 1.0) * (1 - pm), 0, 1)[..., None]
        im = x * (1 - keep) + out * keep
        yield over(im.clip(0, 1), i, bg, tuple(g["mv"][i]), air, look)
