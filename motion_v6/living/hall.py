"""The place he walks through, painted once and then only looked at.

V5 let the painter do the hall anew in every picture. It came out crisp and it swam: it
ran ahead of the camera, and a boot locked to the floor of the staging slid on the floor
one saw. Kept to the staging, the boots stood, but the hall was the staging: a photograph
with its furniture cleared away, whose floor is a smear. So the empty hall is painted once,
as one still, looked at, and hung back into the same box of floor, walls and roof, with
columns and railing at depths of their own and a floor that mirrors what stands on it.
Whatever the camera does after that, floor and boots move as one."""

import copy
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter

from engine import walk

W, H = walk.W, walk.H


def rays(size, yaw, focal, centre):
    u0, v0 = centre
    x, y = np.meshgrid((np.arange(size[0], dtype=np.float32) - u0) / focal, (v0 - np.arange(size[1], dtype=np.float32)) / focal)
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    z = c - x * s
    return (x * c + s) / z, y / z


class Painted:
    """Looks like V5's Set3D to whoever asks for a view. Not everything lies flat on the
    box: columns and railing stand at a depth of their own (`stands`: x, z, half width of shaft and foot, height of the foot, height
    of the whole, and how far off to look for more of the wall behind), and what a wet floor
    mirrors moves like the thing mirrored, upside down below the floor, not like the stone."""

    def __init__(self, place, still, cam, yaw, focal, centre, stands=None, outline=None):
        self.place, self.still, self.stands = place, still.astype(np.float32), stands or {}
        self.k = still.shape[1] / W  # it may be painted larger than the view it stands for
        self.at = np.asarray(cam, float), float(yaw), float(focal), tuple(centre)
        self.outline = None if outline is None else outline.astype(np.float32) / 255
        # Towards the rim of the still the photograph takes over, softly.
        m = np.zeros(still.shape[:2], np.float32)
        m[10:-10, 10:-10] = 1
        self.rim = cv2.GaussianBlur(m, (0, 0), 4)
        h, w = still.shape[:2]
        what = self.first(cam, yaw, focal, centre, (W, H))[3]
        self.behind = self.without(self.still, cv2.resize(np.maximum(what, 1) - 1, (w, h), interpolation=cv2.INTER_NEAREST))
        r = np.random.default_rng(11)
        self.grain = [gaussian_filter(r.normal(0, 1, (512, 512)).astype(np.float32), q, mode="wrap") for q in (1.2, 5.0)]
        self.grain = [q / q.std() for q in self.grain]
        self.tile = r.normal(0, 1, (64, 64)).astype(np.float32)

    def closer(self, by):
        """The same hall, its columns cut `by` pixels closer. In the guide a thin line of lit
        floor around a foot does not matter, he paints over it; in the film it is a halo."""
        c = copy.copy(self)
        c.outline = cv2.erode(self.outline, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * by + 1,) * 2))
        return c

    def __getattr__(self, k):
        if k.startswith("__") or "place" not in self.__dict__:  # while it is being copied
            raise AttributeError(k)
        return getattr(self.place, k)

    def bare(self, X, Y, Z, what):
        (a, da), (b, db) = self.stands.get("runner", ((0, 0), (0, 0)))  # its edges, and how they lean with Z
        return (what == 0) & (Y < 0.02) & ~((X > a + da * Z) & (X < b + db * Z))

    def without(self, im, gone):
        """What a column hid: more of the wall to its right, `next` pixels of the view away."""
        out, n = im.copy(), im.shape[1]
        for who in range(1, gone.max() + 1):
            soft = cv2.GaussianBlur(cv2.dilate((gone == who).astype(np.uint8), np.ones((5, 7), np.uint8)).astype(np.float32), (0, 0), 1.5)
            y, x = np.nonzero(soft > 0.004)
            m = soft[y, x][:, None]
            out[y, x] = out[y, x] * (1 - m) + im[y, np.minimum(x + round(self.stands["columns"][who - 1][6] * self.k), n - 1)] * m
        return out

    def stone(self, X, Z, far):
        """Worn flagstones: how dark, and how well they mirror. World metres in, so they lie still."""
        across, along = Z / 0.72, X / 0.95 + 0.5 * (np.floor(Z / 0.72) % 2)
        near = lambda q, size: (0.5 - np.abs(q - np.floor(q) - 0.5)) * size  # metres to the next joint
        wide = 0.007 + far * 0.0011  # a joint is never thinner than a pixel or so
        joint = np.maximum(np.exp(-(near(across, 0.72) / (wide * np.maximum(1, far / 3.0))) ** 2), np.exp(-(near(along, 0.95) / wide) ** 2))
        joint = joint * (0.007 / wide) ** 0.7
        t = self.tile[np.floor(across).astype(int) % 64, np.floor(along).astype(int) % 64]
        at = lambda q, m: cv2.remap(q, ((X * 512 / m) % 511).astype(np.float32), ((Z * 512 / m) % 511).astype(np.float32), cv2.INTER_LINEAR)
        fine, broad = at(self.grain[0], 3.1), at(self.grain[1], 7.3)
        return joint.clip(0, 1), t, fine * np.clip(1.4 - far / 7, 0, 1), broad

    def first(self, cam, yaw, focal, centre, size, mirror=False):
        """What each pixel of that view meets first, in metres. what: 0 box, 1 railing,
        2 and up: the columns. mirror: as if there were no floor and all of it hung on below."""
        rx, ry = rays(size, yaw, focal, centre)
        cx, cy, cz = cam
        p = self.place
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.minimum.reduce([
                np.where(ry < 0, -cy / ry, np.inf) if not mirror else np.full_like(rx, np.inf), np.where(ry > 0, (p.roof - cy) / ry, np.inf),
                np.where(rx > 0, (p.half - cx) / rx, np.inf), np.where(rx < 0, (-p.half - cx) / rx, np.inf), np.full_like(rx, p.depth - cz)])
            what = np.zeros(rx.shape, np.uint8)
            for (x0, z0), (x1, z1), high in self.stands.get("rails", ()):
                nx, nz = z1 - z0, x0 - x1
                q = (nx * (x0 - cx) + nz * (z0 - cz)) / (nx * rx + nz)
                Y, Z = np.abs(cy + ry * q), cz + q
                on = (q > 0) & (q < t) & (Y < high) & (Z > min(z0, z1) - 2) & (Z < max(z0, z1) + 0.6)
                t, what = np.where(on, q, t), np.where(on, 1, what).astype(np.uint8)
            for i, (x0, z0, shaft, foot, high, top, _) in enumerate(self.stands.get("columns", ())):
                q = np.full_like(rx, z0 - cz)
                X, Y = np.abs(cx + rx * q - x0), np.abs(cy + ry * q)
                on = (q > 0) & (q < t + 0.05) & (X < np.where(Y < high, foot, shaft)) & (Y < top)
                if self.outline is not None and on.any():
                    on &= cv2.remap(self.outline, *self.seen(cx + rx * q, Y, cz + q), cv2.INTER_LINEAR) > 0.5
                t, what = np.where(on, q, t), np.where(on, 2 + i, what).astype(np.uint8)
        return (cx + rx * t).astype(np.float32), (cy + ry * t).astype(np.float32), (cz + t).astype(np.float32), what

    def seen(self, X, Y, Z):
        """Where in the still a spot of the world is."""
        (x0, y0, z0), yaw0, f0, (u0, v0) = self.at
        c, s = np.cos(np.radians(yaw0)), np.sin(np.radians(yaw0))
        dx, dz = X - x0, Z - z0
        ahead = dx * s + dz * c
        u = u0 + f0 * (dx * c - dz * s) / np.maximum(ahead, 0.05)
        v = v0 - f0 * (Y - y0) / np.maximum(ahead, 0.05)
        k = self.k
        return (np.where(ahead > 0.05, u, -1e4) * k + (k - 1) / 2).astype(np.float32), (v * k + (k - 1) / 2).astype(np.float32)

    def things(self, at, what, soft):
        get = lambda im: cv2.remap(im, *at, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        own = cv2.GaussianBlur((what >= 2).astype(np.float32), (0, 0), soft)[..., None]
        return get(self.still) * own + get(self.behind) * (1 - own)

    def mirrored(self, im, wet, cam, yaw, focal, centre, size, X, Z):
        """The bare floor: dark stone, and in it the hall upside down, worked out for this
        very camera. A reflection cut out of the painting stayed on the stone like a rug."""
        U, V, Q, whose = self.first(cam, yaw, focal, centre, size, True)
        up = self.things(self.seen(U, np.abs(V), Q), whose, 2.0)
        far = np.maximum(self.place.far, 0.5)
        joint, tile, fine, broad = self.stone(X, Z, far)
        dx = ((fine * 0.8 + broad * 2.2) * np.clip(6 / far, 0.5, 2)).astype(np.float32)
        x, y = np.meshgrid(np.arange(size[0], dtype=np.float32), np.arange(size[1], dtype=np.float32))
        up = cv2.GaussianBlur(up, (0, 0), sigmaX=2.2, sigmaY=13.0) * 0.75 + cv2.GaussianBlur(up, (0, 0), sigmaX=9, sigmaY=40.0) * 0.25
        up = cv2.remap(up, x + dx, y + dx * 3, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        sees = (0.26 + 0.44 * np.clip((far - 1.5) / 8, 0, 1)) * (1 + 0.10 * tile + 0.12 * broad + 0.05 * fine) * (1 - 0.45 * joint)
        stone = (0.085 * (1 + 0.08 * tile + 0.10 * broad + 0.09 * fine) * (1 - 0.45 * joint))[..., None] * np.float32([0.98, 1.0, 1.03])
        floor = stone + up * sees[..., None]
        m = cv2.GaussianBlur(cv2.erode(wet.astype(np.float32), np.ones((3, 3))), (0, 0), 1.2)[..., None]
        return im * (1 - m) + floor.astype(np.float32) * m

    def view(self, cam, yaw=0.0, focal=None, size=(W, H), centre=None):
        focal, centre = focal or self.place.f, centre or (size[0] / 2, size[1] * 0.5)
        base = self.place.view(cam, yaw, focal, size, centre)
        far = self.place.far
        X, Y, Z, what = self.first(cam, yaw, focal, centre, size)
        at = self.seen(X, Y, Z)
        im = self.things(at, what, 1.0)
        wet = self.bare(X, Y, Z, what)
        if wet.any() and self.stands:
            im = self.mirrored(im, wet, cam, yaw, focal, centre, size, X, Z)
        k = cv2.remap(self.rim, *at, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)[..., None]
        self.place.far = np.where(what > 0, Z - cam[2], far).astype(np.float32)
        return base * (1 - k) + im * k


HERE = Path(__file__).resolve().parents[1] / "sets"


def file(place, side):
    return HERE / f"{place}-{'trai' if side > 0 else 'phai'}.webp"


def ready(place, side):
    return all(file(place, side).with_suffix(q).exists() for q in (".webp", ".png", ".json"))


def load(box, place, side):
    """The painted hall of that place for a walker who faces that way, or the box itself.
    Made once by sets/ve_san.py, looked at, and kept in the repository."""
    f = file(place, side)
    if not ready(place, side):
        return box
    im, d = cv2.imread(str(f)), json.loads(f.with_suffix(".json").read_text())
    outline = cv2.imread(str(f.with_suffix(".png")), 0)  # of the columns; webp forgets colours under a mask of its own
    outline = cv2.erode(outline, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))  # a line of lit floor came along with every foot
    return Painted(box, im[..., ::-1].astype(np.float32) / 255, d["cam"], d["yaw"], d["focal"], d["centre"], d["stands"], outline)
