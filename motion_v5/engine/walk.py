"""Shot type "walk": a V4 motion capture, dressed in simulated cloth, staged in
a P01 set with a camera that tracks behind. The picture this module draws is
not the final image: it is the guide that the neural painter paints over, so
the stance, the step timing and the cloth come from recordings and physics."""

import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot

ROOT = Path(__file__).resolve().parents[2]
for p in ("motion_v2", "motion_v4"):
    if str(ROOT / p) not in sys.path:
        sys.path.append(str(ROOT / p))

W, H = 1280, 704


class Set3D:
    """One picture of a hall, opened into a box so a camera can move into it."""

    def __init__(self, image, horizon, vanish, focal=1000.0, eye=1.25, half=6.5, roof=5.5, depth=13.5, haze=0.0):
        im = cv2.cvtColor(cv2.imread(str(image)), cv2.COLOR_BGR2RGB) if not isinstance(image, np.ndarray) else image
        im = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA)
        self.im = im[8:712].astype(np.float32) / 255
        self.f, self.eye = focal, eye
        self.cx, self.cy = float(vanish), float(horizon) - 8
        self.half, self.roof, self.depth, self.haze = half, roof, depth, haze
        x, y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        self.rx, self.ry = (x - self.cx) / focal, (self.cy - y) / focal

    def view(self, cam, yaw=0.0, focal=None, size=(W, H), centre=None):
        """cam = (x, height, forward), yaw in degrees to the right. Longer `focal`
        = tighter lens. Per pixel: a ray, the first wall it meets, its colour."""
        if yaw or focal or size != (W, H):
            f = focal or self.f
            u0, v0 = centre or (size[0] / 2, size[1] * 0.5)
            x, y = np.meshgrid((np.arange(size[0], dtype=np.float32) - u0) / f, (v0 - np.arange(size[1], dtype=np.float32)) / f)
            c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
            z = c - x * s
            rx, ry = (x * c + s) / z, y / z
        else:
            rx, ry = self.rx, self.ry
        cx, cy, cz = cam
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.minimum.reduce([
                np.where(ry < 0, -cy / ry, np.inf), np.where(ry > 0, (self.roof - cy) / ry, np.inf),
                np.where(rx > 0, (self.half - cx) / rx, np.inf), np.where(rx < 0, (-self.half - cx) / rx, np.inf),
                np.full_like(rx, self.depth - cz)])
        X, Y, Z = cx + rx * t, cy + ry * t, cz + t
        u = self.cx + self.f * X / np.maximum(Z, 0.05)
        v = self.cy - self.f * (Y - self.eye) / np.maximum(Z, 0.05)
        im = cv2.remap(self.im, u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        self.far = t.astype(np.float32)  # metres to what each pixel shows
        if self.haze:  # incense in the air: separates a dark head from a dark wall
            k = self.haze * np.clip((t - 4.0) / 7.0, 0, 1)[..., None].astype(np.float32)
            glow = np.exp(-((rx * 1.7) ** 2 + ((ry - 0.10) * 2.4) ** 2))[..., None].astype(np.float32)
            im = im * (1 - k * (0.35 + 0.65 * glow)) + np.array([0.78, 0.62, 0.46], np.float32) * k * (0.25 + 0.75 * glow)
        return im


def _smooth(x, fps, tau):
    """Critically damped follow: how a camera operator keeps up with a walker."""
    v, out, w = np.gradient(x, 1 / fps, axis=0)[:6].mean(0), [], 2 / tau
    y = x[0] - v * tau  # already as far behind as he will stay
    for k in range(len(x)):
        for _ in range(8):
            a = w * w * (x[k] - y) - 2 * w * v
            v = v + a / fps / 8
            y = y + v / fps / 8
        out.append(y.copy())
    out = np.array(out)
    return out + (x - out).mean(0)


def _soft(u):
    u = min(1.0, max(0.0, u))
    return u ** 3 * (10 - 15 * u + 6 * u * u)


def passing(clip, about, within=0.35):
    """Seconds into a recording, near `about`, at which one foot swings past the
    other: the moment that looks most like a man standing."""
    from clips import load
    from skeleton import PIVOT

    m = load(clip)
    at = lambda s, b: (lambda p: p[b][0] @ PIVOT[b] + p[b][1])(m.at(s))
    ahead = at(min(m.seconds - 1e-3, about + 1), "pelvis") - at(about, "pelvis")
    ahead = ahead / np.linalg.norm(ahead)
    t = np.arange(max(0.0, about - within), min(m.seconds, about + within), 1 / 48)
    return float(t[np.argmin([abs((at(s, "l-ankle") - at(s, "r-ankle")) @ ahead) for s in t])])


def booted(V, pivot):
    """The recorded man is barefoot. Boots for him: a stiff shaft, one round toe
    cap instead of five toes, a flat sole, a heel. Same points, new places."""
    W, (x, y, z) = V.copy(), V.T
    for side in "lr":
        ax, _, az = pivot[side + "-ankle"]
        mine = (x * ax > 0) & (abs(x) < 0.36) & (y < 0.44)
        at, rows = np.linspace(-0.055, 0.205, 27), []
        for q in at:
            s = mine & (y < 0.11) & (abs(z - q) < 0.02)
            rows.append(((x[s].min() + x[s].max()) / 2, (x[s].max() - x[s].min()) / 2, y[s].max()))
        mid, half, top = (np.interp(z, at, gaussian_filter1d(q, 2.0)) for q in np.array(rows).T)
        s = ((x - mid) / half).clip(-1, 1)
        cap = mine & (z > 0.095) & (y < 0.06)
        W[cap, 1] = np.where(y > 0.4 * top, 0.012 + 1.15 * top * np.sqrt(1 - 0.8 * s * s), 0)[cap]
        W[mine & (y < 0.022), 1] = -0.003
        W[mine & (y < 0.05) & (z < 0), 2] -= 0.012
        u = np.clip((y - 0.05) / 0.05, 0, 1)  # from the foot to the shaft
        knee = pivot[side + "-knee"]
        k = np.clip((y - 0.07) / (knee[1] - 0.07), 0, 1)
        cx, cz = (1 - u) * mid + u * (ax + (knee[0] - ax) * k), az + 0.006
        W[mine, 0] = (cx + (x - cx) * 1.30)[mine]
        W[mine, 2] += (u * (z - cz) * 0.30)[mine]
    return W


def _about(deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


class Walker:
    def __init__(self, clip, seconds, fps=24, start=0.0, turn=None, stout=1.0, cuff=0.120, glance=None):
        """turn: (hips, head) in degrees still to go when the shot starts.
        cuff: how much wider the sleeve is at the hand, metres.
        glance: second -> degrees the head turns away from the way he goes."""
        import live
        from clips import load
        from rig import TRI, V
        from skeleton import PIVOT, skin

        shod = booted(V, PIVOT)
        self.live, self.V, self.TRI, self.PIVOT, self.skin = live, V, TRI, PIVOT, lambda pose, face: skin(pose, face, shod)
        m = load(clip)
        # Turn the recording so that it leaves along +Z, the axis of the hall.
        a, b = m.pos["pelvis"][int(start * m.fps)], m.pos["pelvis"][min(len(m) - 1, int((start + seconds) * m.fps))]
        yaw = np.arctan2(b[0] - a[0], b[2] - a[2])
        c, s = np.cos(-yaw), np.sin(-yaw)
        self.turn = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        self.origin = np.array([a[0], 0, a[2]])
        self.m, self.fps, self.n, self.start, self.late, self.stout, self.cuff, self.glance = m, fps, round(seconds * fps), start, turn, stout, cuff, glance

    def pose(self, t):
        s = min(t + self.start, self.m.seconds - 1e-3)
        p, grip, joint = self.m.at(s), {}, lambda k: p[k][0] @ self.PIVOT[k] + p[k][1]
        for q in "lr":  # a hanging hand closes a little as it swings forward
            grip[q] = 0.38 + 0.25 * float((joint(q + "-hand") - joint(q + "-shoulder")) @ p["spine-3"][0][:, 2])
        p = self.live.fingers(p, s, grip)
        p = {k: (self.turn @ r, self.turn @ (o - self.origin)) for k, (r, o) in p.items()}
        for side, sign in (("l", -1), ("r", 1)):  # in a wide-sleeved robe the arms hang by the body, whatever the recorded man did
            r, o = p[side + "-shoulder"]
            a, h = r @ self.PIVOT[side + "-shoulder"] + o, p[side + "-hand"][0] @ self.PIVOT[side + "-hand"] + p[side + "-hand"][1]
            out = np.degrees(np.arctan2(-sign * (h - a) @ p["spine-3"][0][:, 0], a[1] - h[1]))
            ahead = np.degrees(np.arctan2((h - a) @ p["spine-3"][0][:, 2], a[1] - h[1]))  # and swing a little wider, or the sleeves hide it
            q = Rot.from_rotvec(np.radians(sign * 0.80 * max(0.0, out - 3)) * p["spine-3"][0][:, 2] - np.radians(0.35 * (ahead - 5)) * p["spine-3"][0][:, 0]).as_matrix()
            for k in p:
                if k.startswith((side + "-shoulder", side + "-elbow", side + "-hand", side + "-finger", side + "-twist")):
                    p[k] = q @ p[k][0], q @ (p[k][1] - a) + a
        if self.glance is not None:  # he looks about him a little: the recorded walker stared ahead
            r, o = p["head"]
            c, q = r @ self.PIVOT["neck"] + o, _about(self.glance(t))
            p["head"] = q @ r, q @ (o - c) + c
        if self.late and t < 1.1:  # he finishes turning away: hips first, the head follows
            hips, head = self.late
            r, o = p["pelvis"]
            c, q = r @ self.PIVOT["pelvis"] + o, _about(hips * (1 - _soft(t / 0.9)))
            p = {k: (q @ r, q @ (o - c) + c) for k, (r, o) in p.items()}
            r, o = p["head"]
            c, q = r @ self.PIVOT["neck"] + o, _about(head * (1 - _soft((t - 0.1) / 0.9)))
            p["head"] = (q @ r, q @ (o - c) + c)
        return p

    def collar(self, i):
        r, o = self.frames[i]["pose"]["spine-3"]
        return r @ np.array([0, 1.415, -0.05]) + o

    def broaden(self):
        """The recorded actor is slim. Widen body and cloth below the neck, and
        his steps with them, or a boot on the floor would slide back."""
        at = lambda f, b: f["pose"][b][0] @ self.PIVOT[b] + f["pose"][b][1]
        first, deep = at(self.frames[0], "pelvis"), 0.4 + 0.6 * self.stout
        for f in self.frames:
            hips, head = at(f, "pelvis"), at(f, "head")
            on = (hips - first) * [self.stout - 1, 0, deep - 1]
            for k in f.keys() - {"pose"}:
                v = f[k]
                g = 1.06 + (self.stout - 1.06) * np.clip((head[1] - 0.03 - v[:, 1]) / 0.08, 0, 1)
                f[k] = (np.stack([hips[0] + (v[:, 0] - hips[0]) * g, v[:, 1], hips[2] + (v[:, 2] - hips[2]) * (0.4 + 0.6 * g)], 1) + on).astype("f4")
            f["pose"] = {k: (r, o + on) for k, (r, o) in f["pose"].items()}

    def hips(self, fr):
        return fr["pose"]["pelvis"][0] @ self.PIVOT["pelvis"] + fr["pose"]["pelvis"][1]

    def boot(self, fr, side, at):
        """A point of a boot, standing as wide as he now does."""
        r, o = fr["pose"][side + "-ankle"]
        h = self.hips(fr)
        return h + (r @ at + o - h) * [self.stout, 1, 0.4 + 0.6 * self.stout]

    def sole(self, fr, side):
        return self.boot(fr, side, self.PIVOT[side + "-ankle"] + [0, -0.06, 0.05])

    def carrying(self, side):
        """Per picture: does this boot carry him?"""
        k = [min(len(self.m) - 1, int((self.start + i / self.fps) * self.m.fps)) for i in range(len(self.frames))]
        return self.m.planted[side][k].astype(bool)

    def plant(self):
        """A boot that carries him stays on its spot. What little the ball of the
        foot still drifts is taken out of the path of the whole man."""
        drift, on = np.zeros((len(self.frames), 3)), np.full(len(self.frames), 1e-3)
        for side in "lr":
            ball = np.array([self.boot(f, side, self.PIVOT[side + "-toe"]) for f in self.frames])
            c = self.carrying(side) & (ball[:, 1] < 0.05)
            both = c & np.roll(c, 1)
            both[0] = False
            drift[1:] += np.diff(ball, axis=0) * both[1:, None]
            on += both
        path = -np.cumsum(gaussian_filter1d(drift / on[:, None], 0.8, axis=0), axis=0) * [1, 0, 1]
        for f, by in zip(self.frames, path):
            for k in f.keys() - {"pose"}:
                f[k] = (f[k] + by).astype("f4")
            f["pose"] = {k: (r, o + by) for k, (r, o) in f["pose"].items()}

    def dress(self, sub=10, seed=4):
        """Simulate the robe for every frame. Returns body and cloth per frame."""
        from .cloth import Sheet

        PV = self.PIVOT
        put = lambda pose, bone, q: (pose[bone][0] @ (np.asarray(q) - PV[bone]).T).T + pose[bone][1] if False else \
            np.einsum("ij,...j->...i", pose[bone][0], np.asarray(q, float)) + pose[bone][1]
        phi = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        rows = np.linspace(0, 1, 24)
        ring = lambda rx, rz: np.stack([rx * np.sin(phi), 0 * phi, rz * np.cos(phi)], 1)
        skirt = np.stack([ring(0.168 + 0.125 * u ** 0.9, 0.130 + 0.150 * u ** 0.9) * (1 + (0.030 * min(1, 6 * u) + 0.080 * u) * (0.75 * np.sin(phi * 13 + 1.1 * np.sin(phi * 3)) + 0.35 * np.sin(phi * 29 + 2.0 * np.sin(phi * 5))))[:, None]
                          + [0, 1.02 - 0.82 * u, -0.005 - 0.03 * u] for u in rows])  # to the shins, as on the still: the boots are seen
        pin = np.zeros(skirt.shape[:2], bool)
        pin[:2] = True
        sheet = {"skirt": Sheet(skirt, pin, bend=0.08)}
        spec = {}
        for side in "lr":
            a, e, w = PV[side + "-shoulder"], PV[side + "-elbow"], PV[side + "-hand"]
            psi = np.linspace(0, 2 * np.pi, 28, endpoint=False)
            along = np.linspace(0.16, 1.08, 18)  # over the wrist: only the fingers look out
            mid = np.array([a + (e - a) * min(1, 2 * u) + (w - e) * max(0, 2 * u - 1) for u in along])
            axis = (w - a) / np.linalg.norm(w - a)
            up = np.array([0, 1.0, 0]) - axis * axis[1]
            up /= np.linalg.norm(up)
            sidev = np.cross(axis, up)
            r = 0.078 + self.cuff * np.clip((along - 0.35) / 0.65, 0, 1) ** 1.3
            tube = np.stack([mid[i] + up * (0.055 - r[i]) + r[i] * (np.cos(psi)[:, None] * up + np.sin(psi)[:, None] * sidev * 0.8) for i in range(len(along))])
            ps = np.zeros(tube.shape[:2], bool)
            ps[:2] = True
            ps[:, [0, 1, 27]] = True
            sheet[side] = Sheet(tube, ps, bend=0.12)
            spec[side] = (tube, along)
        tail = np.stack([np.stack([0.075 + np.linspace(-0.045, 0.045, 5) * (1 + 0.4 * u), np.full(5, 1.0 - 0.62 * u), np.full(5, -0.150 - 0.035 * u)], 1) for u in np.linspace(0, 1, 16)])
        pt = np.zeros(tail.shape[:2], bool)
        pt[:2] = True
        sheet["tail"] = Sheet(tail, pt, closed=False, bend=0.1)
        band = np.stack([ring(0.184 + 0.020 * u, 0.148 + 0.021 * u) + [0, 1.02 - 0.115 * u, -0.005 - 0.004 * u] for u in np.linspace(0, 1, 6)])
        self.band = band.reshape(-1, 3)

        def targets(pose):
            out = {"skirt": put(pose, "pelvis", sheet_rest["skirt"]), "tail": put(pose, "pelvis", sheet_rest["tail"])}
            for side in "lr":
                tube, along = spec[side]
                q = np.empty_like(tube)
                for i, u in enumerate(along):
                    q[i] = put(pose, side + "-shoulder" if u < 0.5 else side + "-elbow", tube[i])
                out[side] = q.reshape(-1, 3)
            return out

        sheet_rest = {k: s.x.copy() for k, s in sheet.items()}

        def capsules(pose):
            P = {k: v for k, v in ((k, put(pose, k, PV[k])) for k in pose if k in PV)}
            legs = []
            for s in "lr":
                hip, knee, ankle = P[s + "-upper-leg"], P[s + "-knee"], P[s + "-ankle"]
                foot = lambda dy, dz: put(pose, s + "-ankle", PV[s + "-ankle"] + [0, dy, dz])
                legs += [(hip, knee, 0.092, 0.074), (knee, ankle, 0.074, 0.066), (ankle, foot(-0.035, 0.12), 0.06, 0.05), (foot(0.02, -0.02), foot(-0.045, -0.055), 0.066, 0.062)]
            trunk = [(P["pelvis"], P["spine-3"] + 0.03, 0.150, 0.165)]
            return legs, trunk

        rng = np.random.default_rng(seed)
        frames = []
        dt = 1 / self.fps / sub
        p0 = self.pose(0)
        tg = targets(p0)
        for k, s in sheet.items():
            s.x = tg[k].copy()
            s.p = s.x.copy()
        gust = np.zeros(3)
        for i in range(-30, self.n):  # settle for a moment before the camera rolls
            for j in range(sub):
                t = max(0.0, (i + j / sub) / self.fps)
                pose = self.pose(t)
                tg = targets(pose)
                legs, trunk = capsules(pose)
                gust += (-gust * 1.2 + rng.normal(0, 1.0, 3) * [1, 0.2, 1]) * dt * 3
                sheet["skirt"].step(tg["skirt"], legs, dt, wind=gust)
                for side in "lr":
                    sheet[side].step(tg[side], trunk, dt, drag=2.2, rounds=4, wind=gust)
                sheet["tail"].step(tg["tail"], [(c[0], c[1], c[2] + 0.05, c[3] + 0.09) for c in legs[:2] + legs[4:6]], dt, rounds=4, wind=gust)
            if i >= 0:
                pose = self.pose(i / self.fps)
                body = self.skin(pose, {})
                frames.append(dict(pose=pose, body=body.astype("f4"), band=put(pose, "pelvis", self.band).astype("f4"), **{k: s.x.astype("f4").copy() for k, s in sheet.items()}))
        self.tri = {k: s.tri for k, s in sheet.items()}
        g = np.arange(6 * 72).reshape(6, 72)
        a, b, c, d = (q.reshape(-1) for q in (g[:-1], np.roll(g, -1, 1)[:-1], g[1:], np.roll(g, -1, 1)[1:]))
        self.tri["band"] = np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)])
        self.frames = frames
        if self.stout != 1.0:
            self.broaden()
        self.plant()
        return frames


VERT = """#version 330
in vec3 p; in vec3 n; in vec3 c; uniform vec4 lens; uniform vec3 cam; uniform vec2 turn; out vec3 N; out vec3 C; out vec3 P;
void main(){ vec3 w=p-cam; N=n; C=c; P=w; vec3 q=vec3(w.x*turn.x-w.z*turn.y, w.y, w.x*turn.y+w.z*turn.x); float z=q.z;
 gl_Position=vec4(lens.x*q.x+lens.z*z, lens.y*q.y+lens.w*z, (z*1.002-0.1), z);}"""
FRAG = """#version 330
in vec3 N; in vec3 C; in vec3 P; out vec4 o; uniform sampler2D photo; uniform float real;
void main(){ vec3 v=normalize(-P), n=normalize(N); if(dot(n,v)<0) n=-n;
 vec3 L=vec3(.20,.17,.17);
 L+=vec3(1.0,.58,.26)*.85*max(0,dot(n,normalize(vec3(-.9,.45,.15))));
 L+=vec3(1.0,.58,.26)*.60*max(0,dot(n,normalize(vec3(.9,.5,.1))));
 L+=vec3(.55,.62,.72)*.35*max(0,dot(n,normalize(vec3(.2,.9,-.6))));
 float rim=pow(1-max(0,dot(n,v)),3);
 if(real<-1.5){ o=vec4(.5,.5,.5,1); return; }
 if(real<0){ o=vec4(texture(photo,C.xy).rgb,1); return; }
 if(real>0){ // C.xy: place on the still. It brings its own light, the folds of this moment add theirs.
  L=mix(vec3(1),min(L/.30,vec3(3.0,2.4,2.0)),.50)+vec3(1.0,.66,.35)*rim*.9;
  o=vec4(pow(pow(texture(photo,C.xy).rgb*real,vec3(2.2))*L,vec3(1/2.2)),1); return; }
 L+=vec3(1.0,.66,.35)*rim*2.2;
 o=vec4(pow(C*L,vec3(1/2.2)),1);}"""


def focus(im, far, at, wide=5.2):
    """Lens blur by depth: sharp where the actor stands, soft behind and before."""
    coc = np.clip(np.abs(1 / np.maximum(far, 0.4) - 1 / at) * at * wide, 0, wide)
    out, lv = im, (1.6, 3.4, 6.0)
    prev = 0.0
    for s in lv:
        k = np.clip((coc - prev) / (s - prev), 0, 1)[..., None]
        out = out * (1 - k) + cv2.GaussianBlur(im, (0, 0), s) * k
        prev = s
    return out


class Stage:
    """lens: focal length in pixels. yaw: degrees to the right. eye: the height
    of the horizon in the picture (a shift lens, so columns stay upright)."""

    def __init__(self, hall, palette=None, lens=1500.0, yaw=-7.0, eye=307.0, light=0.72, soft=5.2, tail=True):
        import moderngl

        self.hall, self.origin, self.tail = hall, np.zeros(3), tail  # origin: where on the walk the picture of the hall was taken
        self.still = self.place = None  # the actor's real back view, see wear()
        self.threads = np.full((H, W), 127, np.uint8)
        self.f, self.yaw, self.u0, self.v0, self.light, self.soft = lens, yaw, W / 2, eye, light, soft
        self.cs = float(np.cos(np.radians(yaw))), float(np.sin(np.radians(yaw)))
        self.gl = moderngl
        self.ctx = moderngl.create_standalone_context(backend="egl")
        self.prog = self.ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.msaa = self.ctx.framebuffer(self.ctx.renderbuffer((W, H), 4, samples=4), self.ctx.depth_renderbuffer((W, H), samples=4))
        self.fbo = self.ctx.framebuffer(self.ctx.renderbuffer((W, H), 4))
        self.pal = dict(robe=(0.016, 0.026, 0.066), sash=(0.17, 0.012, 0.010), skin=(0.24, 0.125, 0.075), hair=(0.012, 0.011, 0.012),
                        wrap=(0.018, 0.017, 0.020), boot=(0.0075, 0.0066, 0.0062), collar=(0.45, 0.40, 0.32)) | (palette or {})

    def mesh(self, p, tri, col, cam, real=0.0):
        """col: a colour, or with `real` the place of every point on the still."""
        fn = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
        n = np.zeros_like(p)
        for k in range(3):
            np.add.at(n, tri[:, k], fn)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        c = np.hstack([col, 0 * col[:, :1]]) if real and np.shape(col)[-1] == 2 else np.broadcast_to(np.asarray(col, "f4"), p.shape)
        b = self.ctx.buffer(np.hstack([p, n, c]).astype("f4").tobytes())
        i = self.ctx.buffer(tri.astype("i4").tobytes())
        va = self.ctx.vertex_array(self.prog, [(b, "3f 3f 3f", "p", "n", "c")], i)
        self.prog["lens"].value = (2 * self.f / W, 2 * self.f / H, 2 * self.u0 / W - 1, 1 - 2 * self.v0 / H)
        self.prog["turn"].value = self.cs
        self.prog["cam"].value = tuple(map(float, cam))
        self.prog["real"].value = real
        va.render(self.gl.TRIANGLES)
        for q in (va, b, i):
            q.release()

    def draw(self, walker, fr, cam):
        self.msaa.use()
        self.msaa.clear(0, 0, 0, 0)
        self.ctx.enable(self.gl.DEPTH_TEST)
        V, pal = walker.V, self.pal
        x, y, z = V.T
        # Upper garment: the body itself, a finger's width looser.
        robe = (y > 0.86) & (y < (1.415 if self.still else 1.375)) & (abs(x) < 0.50)  # with his real head on, the collar stands up to the hair
        col = np.tile(np.array(pal["skin"], "f4"), (len(V), 1))
        col[(y > 1.28) & (y < 1.47)] *= 0.45  # the neck lies in the shadow of head and hair
        col[abs(x) > 0.43] *= 0.42  # hands in the shade of the sleeve
        col[y < 0.12] = pal["boot"]
        col[(y >= 0.12) & (y < 0.9)] = pal["boot"]
        head = y > 1.40
        back = z < 0.055 + (y - 1.40) * 0.25
        col[head & back & (y > 1.425)] = pal["hair"]
        col[(y > 1.525)] = pal["wrap"]
        body = fr["body"].copy()
        fn = np.cross(body[walker.TRI[:, 1]] - body[walker.TRI[:, 0]], body[walker.TRI[:, 2]] - body[walker.TRI[:, 0]])
        n = np.zeros_like(body)
        for k in range(3):
            np.add.at(n, walker.TRI[:, k], fn)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        arm = abs(x) > 0.17
        hand = abs(x) > 0.43
        wear = robe & ~hand
        body[wear] += n[wear] * np.where(arm[wear], 0.012, 0.030)[:, None]
        col[wear] = pal["robe"]
        waist = (y > 0.955) & (y < 1.045) & (abs(x) < 0.22)
        body[waist] += n[waist] * 0.016
        col[waist] = pal["sash"]
        scalp = y > 1.50
        body[scalp] += n[scalp] * 0.012
        boot = (y < 0.42) & (abs(x) < 0.36)
        body[boot] += n[boot] * np.interp(y[boot], [0.0, 0.04, 0.12, 0.30], [0.0, 0.008, 0.013, 0.013])[:, None]
        away = body - np.asarray(cam)  # the shafts lie a hand behind where they are, so they never show through the skirt
        body += away / np.linalg.norm(away, axis=1, keepdims=True) * (0.09 * np.clip((y - 0.10) / 0.10, 0, 1) * (boot | (y < 0.44) & (abs(x) < 0.36)))[:, None]
        shin = (y > 0.36) & (y < 0.90) & (abs(x) < 0.36)  # under the skirt, never seen
        if self.still:
            shin |= y > 1.415  # his real head and neck go there
        if self.place:
            self.prog["photo"].value = 0
            up = (wear | waist)[walker.TRI].all(1)
            for pic, real, other in ((self.linen, -1.0, -2.0), (self.photo, self.still["gain"], 0.0)):
                pic.use(0)
                self.msaa.clear(0, 0, 0, 0)
                self.mesh(body, walker.TRI[up], self.place["body"], cam, real)
                self.mesh(body, walker.TRI[~shin[walker.TRI].any(1) & ~up], col if real > 0 else self.place["body"], cam, other)
                for k in ("skirt", "band", "l", "r"):
                    if k in self.place:
                        self.mesh(fr[k], walker.tri[k], self.place[k], cam, real)
                a = self._read()
                if real < 0:
                    self.threads = (127.5 + (a[..., 0] - 0.5) * a[..., 3] * 255).astype(np.uint8)
            return a
        self.mesh(body, walker.TRI[~shin[walker.TRI].any(1)], col, cam)
        self.mesh(fr["skirt"], walker.tri["skirt"], pal["robe"], cam)
        for s in "lr":
            self.mesh(fr[s], walker.tri[s], pal["robe"], cam)
        if self.tail:
            self.mesh(fr["tail"] - np.array([0, 0, 0.035], "f4"), walker.tri["tail"], pal["sash"], cam)
        if self.still:
            return self._read()
        r, o = fr["pose"]["head"]
        u, v = np.meshgrid(np.linspace(0, np.pi, 14), np.linspace(0, 2 * np.pi, 20))
        ball = np.stack([np.sin(u) * np.cos(v), np.cos(u), np.sin(u) * np.sin(v)], -1).reshape(-1, 3)
        g = np.arange(19 * 14).reshape(19, 14)[:, :-1].reshape(-1)
        bt = np.concatenate([np.stack([g, g + 14, g + 1], 1), np.stack([g + 1, g + 14, g + 15], 1)])
        for centre, size, c in (((0, 1.672, -0.014), (0.050, 0.055, 0.050), "hair"), ((0, 1.632, -0.010), (0.036, 0.018, 0.036), "wrap"),
                                ((0, 1.475, -0.058), (0.078, 0.095, 0.034), "hair")):
            self.mesh(((ball * size + centre) @ r.T + o).astype("f4"), bt, pal[c], cam)
        return self._read()

    def _read(self):
        self.ctx.copy_framebuffer(self.fbo, self.msaa)
        return np.frombuffer(self.fbo.read(components=4, alignment=1), np.uint8).reshape(H, W, 4)[::-1].astype(np.float32) / 255

    def pixel(self, p, cam):
        """World point -> picture and distance."""
        x, y, z = np.asarray(p, float) - cam
        c, s = self.cs
        q = x * s + z * c
        return self.u0 + self.f * (x * c - z * s) / q, self.v0 - self.f * y / q, q

    def marks(self, walker, i, cam):
        """Heights in the picture, 0..1: collar, sash from and to, hem."""
        fr = walker.frames[i]
        v = lambda p: self.pixel(np.asarray(p, float).T, np.asarray(cam)[:, None])[1] / H
        hem = np.sort(v(fr["skirt"][-72:]))
        return [float(self.pixel(walker.collar(i), cam)[1] / H), float(v(fr["band"][:72]).min()), float(v(fr["band"][-72:]).max()), float(hem[-12:].mean())]

    def wear(self, walker, cam, plate, flip=False, gain=0.80):
        """Bring in the actor's real back view, at true scale, on the spot where the
        recording starts. Whole, it is the first picture of the shot, whose look
        the painter keeps. Its head is seen in every later picture of the guide."""
        rgba = np.asarray(plate["rgba"]).astype(np.float32) / 255
        x, y = plate["collar"]
        if flip:
            rgba, x = rgba[:, ::-1], rgba.shape[1] - 1 - x
        u, v, q = self.pixel(walker.collar(0), cam)
        k = self.f / q / plate["ppm"]
        low = v + (rgba.shape[0] - y) * k
        if low < H and (rgba.shape[0] - y) / plate["ppm"] < 1.3:
            raise ValueError(f"back view ends {H - low:.0f} px above the frame edge: start closer")
        h, w = rgba.shape[:2]
        self.still = dict(rgba=rgba, at=np.float32([[k, 0, u - x * k], [0, k, v - y * k]]), nape=self._nape(walker, 0, cam), gain=gain, flip=flip)
        self._crown(plate)
        if (h - y) / plate["ppm"] > 1.3:
            self._tailor(walker, cam, x, y, plate["ppm"])

    def _tailor(self, walker, cam, x, y, ppm):
        """Cut the robe out of the photograph: every point of the simulated cloth is
        given its place on the still, so linen, folds and sash travel with it."""
        rgba = self.still["rgba"]
        h, w = rgba.shape[:2]
        a = rgba[..., 3] > 0.5
        wide = a.sum(1)
        hem = int(np.flatnonzero(wide > 0.6 * wide.max())[-1]) - 4
        calm = lambda v: gaussian_filter1d(np.asarray(v, float), 4, mode="nearest")
        left = calm([np.flatnonzero(r)[0] if r.any() else w / 2 for r in a])
        right = calm([np.flatnonzero(r)[-1] if r.any() else w / 2 for r in a])
        m = lambda d: int(y + d * ppm)
        mid = np.interp(np.arange(h), [y, m(0.5), h - 1], [x, (left[m(0.5)] + right[m(0.5)]) / 2, (left[hem] + right[hem]) / 2])
        # The sash: where the middle of the back is of another colour than the robe.
        strip = np.stack([rgba[j, int(mid[j] - 0.05 * ppm):int(mid[j] + 0.05 * ppm), :3].mean(0) for j in range(h)])
        cloth = np.median(np.concatenate([strip[m(0.22):m(0.32)], strip[m(0.72):m(1.0)]]), 0)
        odd = np.flatnonzero(np.abs(strip[m(0.30):m(0.72)] - cloth).max(1) > 0.09) + m(0.30)
        sash = (int(odd[0]) + 1, int(odd[-1]) - 1) if len(odd) > 0.05 * ppm else None
        s0, s1 = sash or (m(0.42), m(0.53))
        self.sash = sash is not None
        # Colour of the edge spread outwards, so that no background shows on the cloth.
        solid = np.clip((rgba[..., 3] - 0.9) / 0.1, 0, 1)
        q = self.still["crown"]["mask"]  # nor his hair: that hangs from his head, and the head turns
        q = cv2.dilate(((q[:, ::-1] if self.still["flip"] else q) > 0.1).astype(np.uint8), np.ones((9, 9), np.uint8))
        solid[: len(q)] *= 1 - q
        pic, have = rgba[..., :3] * solid[..., None], solid.copy()
        for r in (2, 5, 12, 30, 60):
            v = cv2.GaussianBlur(solid, (0, 0), r)
            need = np.clip(1 - have, 0, 1) * (v > 1e-3)
            pic = pic + (cv2.GaussianBlur(rgba[..., :3] * solid[..., None], (0, 0), r) / np.maximum(v, 1e-3)[..., None]) * need[..., None]
            have = np.minimum(1, have + need)
        self.photo = self.ctx.texture((w, h), 3, (pic.clip(0, 1) * 255 + 0.5).astype(np.uint8).tobytes(), alignment=1)
        # Hand-woven linen: uneven threads, both ways.
        rng = np.random.default_rng(3)
        yarn = lambda sx, sy: (lambda v: v / v.std())(cv2.GaussianBlur(rng.normal(0, 1, (2 * h, 2 * w)).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy))
        weave = 0.6 * yarn(9, 1.1) + 0.6 * yarn(1.1, 12) + 0.35 * yarn(1.0, 1.0)
        weave = (0.5 + 0.17 * weave).clip(0, 1)
        self.linen = self.ctx.texture((2 * w, 2 * h), 3, np.repeat((weave * 255).astype(np.uint8)[..., None], 3, 2).tobytes(), alignment=1)
        for t in (self.photo, self.linen):
            t.build_mipmaps()
            t.filter = (self.gl.LINEAR_MIPMAP_LINEAR, self.gl.LINEAR)
        fr, where = walker.frames[0], {}
        inv = np.linalg.inv(np.vstack([self.still["at"], [0, 0, 1]]))
        flat = lambda p: np.stack(self.pixel(np.asarray(p, float).T, np.asarray(cam)[:, None])[:2], 1) @ inv[:2, :2].T + inv[:2, 2]  # world -> still
        row = lambda t, v: np.interp(t, np.arange(h), v)
        neck = walker.collar(0)[1]
        # Body: collar to sash.
        q, b = flat(fr["body"]), fr["body"]
        waist = fr["band"][:72, 1].mean()
        j = np.interp(-b[:, 1], [-neck - 0.3, -neck, -waist, 0], [y - 0.3 * ppm, y, s0, h - 1])
        j = np.maximum(j, y + 0.04 * ppm)  # the collar is cloth, not hair
        axis = np.interp(-b[:, 1], [-neck, -waist], [flat(walker.collar(0)[None])[0, 0], flat(fr["band"].mean(0)[None])[0, 0]])
        where["body"] = np.stack([row(j, mid) + (q[:, 0] - axis), j], 1)
        # Skirt: ring by ring, from edge to edge.
        q, k = flat(fr["skirt"]).reshape(24, 72, 2), fr["skirt"].reshape(24, 72, 3)[..., 1].mean(1)
        low = fr["band"][-72:, 1].mean()
        j = np.interp(-k, [-waist, -low, -k[-1]], [s0, s1, hem])
        u = (q[..., 0] - q[..., 0].min(1, keepdims=True)) / np.ptp(q[..., 0], axis=1)[:, None]
        t = np.clip((j - s1) / (m(0.88) - s1), 0, 1)  # above the cuffs his arms hide the edges of the skirt
        e0, e1 = (1 - t) * (row(j, mid) - 0.19 * ppm) + t * (row(j, left) + 3), (1 - t) * (row(j, mid) + 0.19 * ppm) + t * (row(j, right) - 3)
        where["skirt"] = np.stack([e0[:, None] + u * (e1 - e0)[:, None], np.repeat(j[:, None], 72, 1)], 2).reshape(-1, 2)
        if sash:
            q = flat(fr["band"]).reshape(6, 72, 2)
            u = (q[..., 0] - q[..., 0].min(1, keepdims=True)) / np.ptp(q[..., 0], axis=1)[:, None]
            j = np.repeat(np.linspace(s0, s1, 6)[:, None], 72, 1)
            where["band"] = np.stack([row(j, mid) + (u - 0.5) * 0.34 * ppm, j], 2).reshape(-1, 2)
        # Sleeves: from the outer edge of the figure inwards.
        side = {s: flat(fr[s])[:, 0].mean() for s in "lr"}
        for s in "lr":
            q = flat(fr[s]).reshape(18, 28, 2)
            u = (q[..., 0] - q[..., 0].min(1, keepdims=True)) / np.ptp(q[..., 0], axis=1)[:, None]
            j = np.repeat(np.linspace(m(0.14), m(0.84), 18)[:, None], 28, 1)
            on_left = side[s] == min(side.values())
            where[s] = np.stack([row(j, left) + 4 + u * 0.08 * ppm if on_left else row(j, right) - 4 - (1 - u) * 0.08 * ppm, j], 2).reshape(-1, 2)
        self.place = {key: (v / [w, h]).astype("f4") for key, v in where.items()}

    def _crown(self, plate):
        """His head on the still: which part is hair, which is face, and what it
        looks like from right behind, so that it can turn."""
        rgba, (x, y), ppm = np.asarray(plate["rgba"]).astype(np.float32) / 255, plate["collar"], plate["ppm"]
        n = int(y + 0.17 * ppm)
        c, a = rgba[:n, :, :3], rgba[:n, :, 3]
        calm = lambda q, s=2.0: gaussian_filter1d(np.asarray(q, np.float32), s, mode="nearest")
        # Over the robe only what is not blue-grey cloth is hair: strands, not a fade.
        blue = cv2.GaussianBlur(c[..., 2] - c[..., 0], (0, 0), sigmaX=0.9, sigmaY=3.0)
        row, col = np.mgrid[0:n, 0:rgba.shape[1]].astype(np.float32)
        yarn = lambda q, sx: (lambda v: v / v.std())(gaussian_filter1d(np.random.default_rng(q).normal(0, 1, rgba.shape[1]), sx))
        ends = 0.030 * ppm * (0.6 * yarn(1, 0.8) + 0.5 * yarn(2, 3.0))  # single strands end where they like
        hair = np.clip((0.019 - blue) / 0.010, 0, 1) * np.clip((0.24 - c.max(2)) / 0.06, 0, 1) * np.clip((n - 0.035 * ppm + ends - row) / 3, 0, 1)
        hair = hair * np.exp(-((col - x + 0.09 * ppm) / (0.17 * ppm)) ** 6)  # nothing of the shoulders
        over = np.clip((row - y + 3) / 8, 0, 1)
        cloth = np.clip((blue - 0.022) / 0.012, 0, 1) * (row > y - 0.08 * ppm)  # tops of the shoulders beside the neck
        mask = (a * (1 - cloth) * (1 - over) + a * hair * over).astype(np.float32)
        k, lab, st, _ = cv2.connectedComponentsWithStats((mask > 0.35).astype(np.uint8))
        mask = mask * cv2.dilate((lab == 1 + int(st[1:, 4].argmax())).astype(np.uint8), np.ones((3, 3), np.uint8))
        on = mask > 0.4
        edge = lambda q, side, empty: calm([(np.flatnonzero(r)[0 if side < 0 else -1] if r.any() else empty) for r in q])
        l, r_ = edge(on, -1, x), edge(on, 1, x)
        skin = (on & (c[..., 0] - c[..., 2] > 0.07) & (c.max(2) > 0.16)).astype(np.uint8)  # an ear, a cheek: one piece, not lamplight on the cloth
        k, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)))
        skin = skin * (lab == 1 + int(st[1:, 4].argmax())) if k > 1 else skin
        rows = np.flatnonzero(skin.sum(1) > 0.012 * ppm)
        face = r_.copy()  # where hair ends and the face begins
        if len(rows):
            face[rows] = [np.flatnonzero(skin[j])[0] for j in rows]
            face[rows[-1]:min(n, int(y))] = face[rows[-1]]
            face = np.minimum(calm(face, 1.5), r_)
        band = slice(int(rows[0] - 0.12 * ppm), int(rows[0] - 0.01 * ppm)) if len(rows) else slice(int(0.15 * ppm), int(0.25 * ppm))
        mid, half = (l[band].mean() + r_[band].mean()) / 2, (r_[band].mean() - l[band].mean()) / 2
        down = np.clip((np.arange(n) - band.stop) / max(1.0, y - band.stop), 0, 1)
        want = np.where(np.arange(n) < band.stop, (r_ - l) / 2, half * (1 - 0.24 * down))
        tip = np.clip((np.arange(n) - y) / max(1.0, n - y), 0, 1)  # loose hair narrows to its ends
        want = np.where(np.arange(n) > y, np.minimum(want, (r_ - l) * 0.62) * (1 - 0.45 * tip ** 1.5), want)
        ease = np.clip((np.arange(n) - band.start) / max(1, band.stop - band.start), 0, 1)
        centre = (l + r_) / 2 * (1 - ease) + mid * ease
        # below the headcloth: hair and cheek. There the painter does better than a flat picture.
        fall = np.repeat(np.clip((np.arange(n, dtype=np.float32) - band.stop - 0.012 * ppm) / (0.030 * ppm), 0, 1)[:, None], rgba.shape[1], 1)
        self.still["crown"] = dict(rgb=c * a[..., None], mask=mask, l=l, face=face, r=r_, to=(calm(centre - want, 3), calm(centre + want, 3)), fall=fall)

    def _turned(self, u):
        """u: 0 = as on the still, 1 = seen from right behind. -> picture (premultiplied), mask."""
        q = self.still["crown"]
        n, w = q["mask"].shape
        L, R, F = q["l"] + (q["to"][0] - q["l"]) * u, q["face"] + (q["to"][1] - q["face"]) * u, q["r"] + (q["to"][1] - q["r"]) * u
        x = np.arange(w, dtype=np.float32)
        gone = F - R < 2.2  # the last sliver of cheek goes behind the hair
        R = np.where(gone, F, R)
        mx = np.stack([np.interp(x, [L[j] - 40, L[j], max(L[j] + 1, R[j]), max(L[j] + 1.02, F[j] + 0.02), F[j] + 41], [q["l"][j] - 40, q["l"][j], q["face"][j], q["r"][j] + 1.5 * gone[j], q["r"][j] + 41]) for j in range(n)]).astype(np.float32)
        my = np.repeat(np.arange(n, dtype=np.float32)[:, None], w, 1)
        pic, m = (cv2.remap(z, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) for z in (q["rgb"], q["mask"]))
        return (pic[:, ::-1], m[:, ::-1]) if self.still["flip"] else (pic, m)

    def _nape(self, walker, i, cam):
        r, o = walker.frames[i]["pose"]["head"]
        a, b = (np.array(self.pixel(r @ np.array(p) + o, cam)) for p in ((0, 1.43, -0.04), (0, 1.72, -0.02)))
        return a, b

    def _paste(self, bg, m, pic, a):
        """A premultiplied picture at matrix m, seen through a, in the light of the room."""
        fit = lambda q: cv2.warpAffine(np.ascontiguousarray(q), m, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
        whole, a = fit(pic), fit(a)
        solid = fit((pic.max(2) > 0).astype(np.float32))
        c = whole / np.maximum(solid, 1e-3)[..., None]
        inner = np.clip(1 - cv2.GaussianBlur(a, (0, 0), 9), 0, 1)[..., None] * a[..., None]
        c = 1 - (1 - c * self.still["gain"]) * (1 - cv2.GaussianBlur(bg, (0, 0), 22) * inner * 0.6)  # the room spills over his outline
        return (c * a[..., None] + bg * (1 - a[..., None])).clip(0, 1), a

    def stand(self, walker, cam):
        q = self.still["rgba"]
        return self._paste(self.frame(walker, 0, cam, empty=True), self.still["at"], q[..., :3] * q[..., 3:], q[..., 3].copy())[0]

    def _head(self, walker, i, cam, bg):
        """His own head, headcloth and hair, carried along by the recorded head."""
        (a0, b0), (a, b) = self.still["nape"], self._nape(walker, i, cam)
        d0, d = b0[:2] - a0[:2], b[:2] - a[:2]
        k, t = a0[2] / a[2], np.arctan2(d[1], d[0]) - np.arctan2(d0[1], d0[0])
        c, s = k * np.cos(t), k * np.sin(t)
        m0, m1 = (a0[:2] + b0[:2]) / 2, (a[:2] + b[:2]) / 2
        r = np.array([[c, -s, m1[0] - c * m0[0] + s * m0[1]], [s, c, m1[1] - s * m0[0] - c * m0[1]], [0, 0, 1]])
        # How far round he looks, seen from here: 0 = straight away from the camera.
        f, to = walker.frames[i]["pose"]["head"][0] @ [0, 0, 1.0], walker.collar(i) - cam
        round_ = np.degrees(np.arctan2(f[0], f[2]) - np.arctan2(to[0], to[2])) * (-1 if self.still["flip"] else 1)
        m = np.float32((r @ np.vstack([self.still["at"], [0, 0, 1]]))[:2])
        self.fall = cv2.warpAffine(self.still["crown"]["fall"], m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return self._paste(bg, m, *self._turned(float(np.clip(1 - (round_ - 9) / 24, 0, 1))))

    def frame(self, walker, i, cam, empty=False):
        fr = walker.frames[i]
        bg = self.hall.view(np.asarray(cam) - self.origin, self.yaw, self.f, (W, H), (self.u0, self.v0)).clip(0, 1)
        hip = self.pixel(fr["skirt"].mean(0), cam)
        bg = focus(bg, self.hall.far, hip[2], self.soft)
        self.coc = np.clip(np.abs(1 / np.maximum(self.hall.far, 0.4) - 1 / hip[2]) * hip[2], 0, 1)  # how far out of focus
        hot = np.clip((bg.max(2, keepdims=True) - 0.55) / 0.45, 0, 1)
        bg = bg * (self.light * (1 - 0.18 * hot))
        bg = bg * (0.62 + 0.38 * np.clip(bg.max(2, keepdims=True) / 0.45, 0, 1.25))  # deeper blacks
        a = self.draw(walker, fr, cam) * (0.0 if empty else 1.0)
        # Contact shadow under each boot, a wider one under the robe.
        sh = np.zeros((H, W), np.float32)
        for s in "lr":
            q = walker.sole(fr, s)
            u, v, zz = self.pixel([q[0], 0, q[2]], cam)
            cv2.ellipse(sh, (int(u), int(v)), (int(0.21 * self.f / zz), int(0.045 * self.f / zz)), 0, 0, 360, float(max(0.25, 0.85 - 3 * max(0.0, q[1]))), -1)
        c = fr["skirt"].mean(0)
        u, v, zz = self.pixel([c[0], 0, c[2]], cam)
        soft = np.zeros((H, W), np.float32)
        cv2.ellipse(soft, (int(u), int(v)), (int(0.48 * self.f / zz), int(0.10 * self.f / zz)), 0, 0, 360, 0.6, -1)
        fall = np.zeros((H, W), np.float32)
        for far, near, half, dark in ((0.10, -0.40, 0.22, 0.75), (-0.05, -0.95, 0.30, 0.50)):
            quad = [self.pixel([c[0] + sx * hw, 0, c[2] + z], cam)[:2] for sx, hw, z in ((-1, 0.20, far), (1, 0.20, far), (1, half, near), (-1, half, near))]
            lay = np.zeros((H, W), np.float32)
            cv2.fillConvexPoly(lay, np.int32(quad), dark)
            fall = np.maximum(fall, lay)
        self.shade = np.maximum.reduce([cv2.GaussianBlur(sh, (0, 0), 7), cv2.GaussianBlur(soft, (0, 0), 16), cv2.GaussianBlur(fall, (0, 0), 15)])
        bg = bg * (1 - 0.85 * self.shade[..., None])
        rgb, al = a[..., :3], a[..., 3:]
        out = (rgb * al + bg * (1 - al)).clip(0, 1)
        al, self.top, self.wrap = al[..., 0], np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)  # top: his head, wrap: headcloth and bun alone
        if self.still and not empty:
            out, top = self._head(walker, i, cam, out)
            al, self.top, self.wrap = np.maximum(al, top), (top * 255).astype(np.uint8), (top * (1 - self.fall) * 255).astype(np.uint8)
        self.matte = (al * 255).astype(np.uint8)  # where the actor is, for the grade and for QA
        return out


def camera(walker, near=2.88, far=5.05, height=1.30, side=0.80, seed=7):
    """An operator who walks behind the actor, a little late, a little unsteady.
    near, far: metres behind the hips at the start and at the end."""
    dressed = getattr(walker, "frames", None) or [dict(pose=walker.pose(i / walker.fps)) for i in range(walker.n)]
    p = np.array([walker.hips(f) for f in dressed])
    q = _smooth(p, walker.fps, 0.9)
    rng = np.random.default_rng(seed)
    hand = gaussian_filter1d(rng.normal(0, 1, (walker.n + 80, 2)), 11, axis=0)[40:40 + walker.n]
    hand = hand / hand.std(0) * [0.010, 0.006]
    away = near + (far - near) * np.linspace(0, 1, walker.n) ** 1.15
    return np.stack([0.35 * q[:, 0] + side + hand[:, 0], np.full(walker.n, height) + hand[:, 1], q[:, 2] - away], 1)
