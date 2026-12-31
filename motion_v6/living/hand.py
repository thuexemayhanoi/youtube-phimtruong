"""One arm that acts: shoulder, elbow, wrist and fifteen finger joints, in a wide sleeve.

The still shows his hand resting on the belt. For a gesture that arm is taken off the
photograph and a jointed one is hung on the same shoulder, solved from where the hand
has to be (inverse kinematics), so elbow and shoulder come along by themselves. It is
drawn plainly: shape, light, overlap and timing are its business; linen and skin are
the painter's, who works over it.

Space: his own axes (x to his left, y up, z forward) from the neck joint, metres of the
picture. Painted heroes have long bodies: below the neck the picture is stretched by
rig.tall, and the arm bones are lengthened to suit."""

import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot, Slerp

FPS = 24
UP = np.array([0, 1.0, 0])
THUMB = -35.0  # degrees, at rest
SHUTTER = 0.5  # open for half the time of a picture, as in the cinema

VERT = """#version 330
in vec3 p; in vec3 n; in vec3 c; in vec3 r; out vec3 vn; out vec3 vc; out vec3 vr; uniform vec2 size;
void main(){ vn=n; vc=c; vr=r; gl_Position=vec4(2*p.x/size.x-1, 1-2*p.y/size.y, -p.z*0.5, 1); }"""
FRAG = """#version 330
in vec3 vn; in vec3 vc; in vec3 vr; out vec4 o; uniform vec3 key; uniform vec3 rim; uniform vec3 warm; uniform vec3 cool; uniform float skin; uniform float flat_;
float h3(vec3 q){ return fract(sin(dot(q,vec3(127.1,311.7,74.7)))*43758.5453); }
float noise(vec3 q){ vec3 i=floor(q),f=fract(q); f=f*f*(3-2*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){ if(flat_>0.5){ o=vec4(vc,1); return; }
 vec3 n=normalize(vn); float inside=1.0; if(!gl_FrontFacing){n=-n; inside=0.30;}
 if(skin>0.5){ // light enters skin and comes out red a little further on; pores and veins keep it from looking like clay
  float a=noise(vr*140.0)-0.5, b=noise(vr*620.0)-0.5; n=normalize(n+0.10*vec3(b,noise(vr*620.0+7.0)-0.5,0));
  float d=dot(n,key), w=max((d+0.25)/1.25,0.0), e=max(d,0.0), r=pow(max(dot(n,rim),0.0),2.5);
  vec3 c=vc*(1.0+0.16*a+0.16*b)*mix(vec3(1),vec3(1.03,0.97,0.95),clamp(a*2.0+0.5,0.0,1.0));
  float s=pow(max(dot(n,normalize(key+vec3(0,0,1))),0.0),26.0);
  vec3 l=cool*(0.24+0.16*n.y)+cool*vec3(1.04,0.93,0.84)*w*1.05+vec3(0.14,0.045,0.025)*(w-e)+warm*0.75*r;
  o=vec4(c*l+vec3(0.055,0.050,0.044)*s*(0.7+b),1); return; }
 // coarse linen: threads along the arm and around it, sewn to the sleeve and not to the screen
 float t=noise(vec3(vr.x*300.0,vr.y*70.0,1.0))+noise(vec3(vr.x*70.0,vr.y*300.0,5.0))-1.0;
 float k=max(dot(n,key),0.0), r=pow(max(dot(n,rim),0.0),3.0);
 vec3 l=cool*(0.42+0.30*n.y)+cool*0.95*k+warm*0.55*r; o=vec4(vc*l*inside*(1.0+0.42*t),1); }"""


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def two_bones(a, target, pole, l1, l2):
    """Elbow and wrist: bones keep their length, the elbow goes towards `pole`."""
    d = target - a
    far = np.linalg.norm(d)
    r = np.clip(far, abs(l1 - l2) + 1e-4, (l1 + l2) * 0.995)
    u = d / (far + 1e-12)
    side = pole - (pole @ u) * u
    side = unit(side)
    x = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    return a + x * u + np.sqrt(max(0, l1 * l1 - x * x)) * side, a + r * u


def basis(f, n):
    """Columns: along the fingers, out of the palm, and across."""
    f = unit(f)
    n = unit(n - (n @ f) * f)
    return np.column_stack([f, n, np.cross(f, n)])


class Hand:
    """The bones and skin of one arm of the V4 body, from elbow to finger tips."""

    def __init__(self, side):
        from rig import TRI, V
        from skeleton import ALL, J, PIVOT, W4

        s = side + "-"
        self.side, self.sg = side, 1 if side == "l" else -1
        self.P = {k[2:]: np.asarray(PIVOT[k], float) for k in ALL if k.startswith(s)}
        self.fingers = sorted(k for k in self.P if k.startswith("finger"))
        bones = ["elbow", "twist", "hand"] + self.fingers
        w = np.stack([W4[:, ALL.index(s + k)] for k in bones], 1)
        near = w.sum(1) > 0.5
        near &= abs(V[:, 0] - self.P["hand"][0]) < 0.20
        idx = -np.ones(len(V), int)
        idx[near] = np.arange(near.sum())
        t = TRI[near[TRI].all(1)]
        self.V, self.tri = np.asarray(V, float)[near], idx[t]
        self.w = w[near] / w[near].sum(1, keepdims=True)
        self.bones = bones
        P = self.P
        f = unit(P["finger-3-1"] - P["hand"])
        across = unit(P["finger-2-1"] - P["finger-5-1"])
        n = unit(np.cross(f, across))
        curl = (P["finger-3-3"] - P["finger-3-1"]) @ n
        self.palm = n if curl > 0 else -n  # finger tips bend towards the palm
        self.bind = basis(f, self.palm)
        self.knuckle = unit(across - (across @ f) * f)  # axis the fingers bend about
        # How far each finger joint is bent on the resting mesh.
        self.bent = {}
        for k in self.fingers:
            q, j = k.rsplit("-", 1)
            if q.endswith("-1"):
                continue
            a = P["hand"] if j == "1" else P[f"{q}-{int(j) - 1}"]
            nxt = f"{q}-{int(j) + 1}"
            if nxt in P:
                u, v = unit(P[k] - a), unit(P[nxt] - P[k])
                self.bent[k] = np.degrees(np.arctan2(np.cross(u, v) @ self.knuckle, u @ v))
        # And how far it stands off to the side: a relaxed hand keeps its fingers together.
        self.fan = {}
        for q in {k.rsplit("-", 1)[0] for k in self.fingers}:
            d = unit(P[f"{q}-3"] - P[f"{q}-1"])
            self.fan[q] = 0.0 if q.endswith("-1") else np.degrees(np.arctan2(np.cross(f, d) @ self.palm, f @ d))
        last = {q: self.bent.get(f"{q}-2", 0) for q in {k.rsplit("-", 1)[0] for k in self.fingers}}
        for q, b in last.items():
            if not q.endswith("-1"):
                self.bent[f"{q}-3"] = 0.7 * b
        self.up = float(np.linalg.norm(P["elbow"] - P["shoulder"]))
        self.fore = float(np.linalg.norm(P["hand"] - P["elbow"]))

    def skin(self, elbow, wrist, hand, open_, long):
        """hand: rotation of the hand (3x3, from basis()). open_: 0 as the mesh rests,
        1 flat; one value for each joint of a finger from the palm outwards."""
        P = self.P
        R = {}
        b, u = unit(P["hand"] - P["elbow"]), unit(wrist - elbow)
        ax = np.cross(b, u)
        swing = Rot.from_rotvec(unit(ax) * np.arctan2(np.linalg.norm(ax), b @ u)).as_matrix() if np.linalg.norm(ax) > 1e-9 else np.eye(3)
        H = hand @ self.bind.T
        q = Rot.from_matrix(H @ swing.T).as_rotvec() @ u  # how far the forearm rolls to follow the hand
        roll = lambda k: Rot.from_rotvec(u * q * k).as_matrix() @ swing
        R["elbow"], R["twist"], R["hand"] = roll(0.35), roll(0.85), H
        at = {"elbow": elbow, "hand": wrist}
        at["twist"] = elbow
        for k in self.fingers:
            f, j = k.rsplit("-", 1)
            up = "hand" if j == "1" else f"{f}-{int(j) - 1}"
            a = 0.0
            if k in self.bent:
                # A finger curls the way it is bent at rest: towards the palm, on either hand.
                a = -self.bent[k] * open_[int(j) - 1] + np.sign(self.bent[k]) * 74.0 * (1 - open_[int(j) - 1]) ** 2
            L = Rot.from_rotvec(self.knuckle * np.radians(a)).as_matrix()
            if j == "1":
                L = L @ Rot.from_rotvec(self.palm * np.radians(-self.fan[f] * (0.55 + 0.55 * (1 - open_[0])))).as_matrix()
            if f.endswith("-1") and j == "1":  # the thumb lies along the palm
                # It opens away from the index finger. Turned the other way it lay across
                # the palm of his stop signal, nail to the front.
                L = Rot.from_rotvec(self.bind[:, 0] * np.radians(-self.sg * 45 * open_[0])).as_matrix()
                shut = max(0.0, 1 - 3 * open_[0])  # at rest it lies on the fingers
                L = L @ Rot.from_rotvec(self.palm * np.radians(self.sg * THUMB * shut)).as_matrix()
            R[k] = R[up] @ L
            at[k] = at[up] + R[up] @ (P[k] - P[up])
        out = np.zeros_like(self.V)
        for i, k in enumerate(self.bones):
            x = self.V - P[k]
            if k in ("elbow", "twist"):  # longer bones for a longer body
                x = x + (long - 1) * (x @ b)[:, None] * b
            out += self.w[:, i:i + 1] * (x @ R[k].T + at[k])
        return out, at


class Gesture:
    """The stop signal: hand off the belt, up before the shoulder, palm out; held; down."""

    def __init__(self, rig, times, rest, n):
        """times: leave, top, drop, home, seconds. rest: where the hand lies on the
        still, plate pixels."""
        self.rig, self.n = rig, n
        self.side = "l" if rig.f > 0 else "r"  # the arm away from the camera's side of his face
        self.sg = 1 if self.side == "l" else -1
        self.hand = Hand(self.side)
        self.T = times
        row = np.clip(round(rest[1] / rig.GRID), 0, rig.gh - 1)
        self.tall = float(rig.tall[row, 0])
        self.long = 1 + 0.75 * (self.tall - 1)
        self.px, self.rest = np.array(rest, float), self._on_plate(rest, 0.215)
        self.log = {}

    def _on_plate(self, px, z):
        """A point z metres before his neck joint that is seen at `px` on the still."""
        r = self.rig
        t = [(px[0] - r.neck[0]) / r.ppm, -(px[1] - r.neck[1]) / r.ppm]
        c, s = r.B[0, 0], r.B[0, 2]
        for _ in range(4):
            x = (t[0] - s * z) / c
            k = 1 + (r.B[2] @ [x, t[1], z]) / r.D
            t = [(px[0] - r.neck[0]) / r.ppm / k, -(px[1] - r.neck[1]) / r.ppm / k]
        return np.array([(t[0] - s * z) / c, t[1], z])

    def pixel(self, v):
        r = self.rig
        q = v @ r.B.T
        k = 1 + q[..., 2] / r.D
        return np.stack([r.neck[0] + q[..., 0] * k * r.ppm, r.neck[1] - q[..., 1] * k * r.ppm, q[..., 2]], -1)

    def settle(self, fk):
        """Lay the drawn hand where the photograph's is: its middle, not its wrist."""
        for _ in range(2):
            L = self.solve(fk)
            v, at = self.hand.skin(L["elbow"][0], L["wrist"][0], L["turn"][0], L["open"][0], self.long)
            mid = self.pixel(v[self.hand.w[:, 2:].sum(1) > 0.5])[:, :2].mean(0)
            self.px = self.px + (self.goal - mid)
            self.rest = self._on_plate(self.px, 0.215)
        return self.solve(fk)

    def solve(self, fk):
        """Every joint in every picture."""
        T, sg, n = self.T, self.sg, self.n
        t = np.arange(n) / FPS
        a, b, c, d = (T[k] for k in ("leave", "top", "drop", "home"))
        rest = self.rest
        top = np.array([0.150 * sg, -0.150, 0.470])
        mid = np.array([0.075 * sg, 0.55 * rest[1] + 0.45 * top[1], 0.400])
        low = np.array([0.120 * sg, 0.45 * rest[1] + 0.55 * top[1], 0.405])
        path = [(0, rest), (a - 0.14, rest), (a, rest + [0.004 * sg, 0.010, 0.014]), (a + 0.52 * (b - a), mid), (b, top + [0, 0.010, 0.018]), (b + 0.20, top),
                (c, top + [0, -0.012, -0.006]), (c + 0.45 * (d - c), low), (d, rest + [0, 0.004, 0.006]), (d + 0.15, rest), (max(n / FPS, d + 0.3), rest)]
        w = PchipInterpolator([k for k, _ in path], [v for _, v in path])(t)
        P = {k: v - self.rig.P["neck"] for k, v in self.rig.P.items()}
        # The shoulder hangs on ribs and clavicle, which the body already moves.
        arm = "l_arm" if self.side == "l" else "r_arm"
        sh = fk[arm][1] - self.rig.P["neck"]
        sh = np.column_stack([sh[:, 0] + 0.040 * sg, sh[:, 1] * self.tall ** 0.5 - 0.022, sh[:, 2]])  # the robe is thicker than he is
        # A living hold: the hand floats with the breath in the chest it hangs from.
        up = np.clip(PchipInterpolator([0, a, b, c, d, max(n / FPS, d + 0.3)], [0, 0, 1, 1, 0, 0])(t), 0, 1)
        w = w + up[:, None] * 0.7 * (sh - sh[0])
        # Turning of the hand: on the belt, carried with a loose wrist, then thrown open; the wrist is last.
        B = lambda f, m: basis(np.array(f, float) * [sg, 1, 1], np.array(m, float) * [sg, 1, 1])
        R = [B([-0.92, -0.30, 0.10], [-0.10, -0.15, -1]), B([-0.55, 0.05, 0.65], [-0.30, -0.95, 0.05]), B([-0.22, 0.45, 0.80], [-0.10, -0.80, 0.55]),
             B([-0.05, 1, 0.02], [-0.12, -0.02, 1]), B([-0.06, 1, 0.08], [-0.12, -0.06, 1]), B([-0.35, 0.10, 0.90], [-0.20, -0.95, 0.15]), B([-0.92, -0.30, 0.10], [-0.10, -0.15, -1])]
        late = 0.06
        when = [a - 0.05, a + 0.35 * (b - a), a + 0.72 * (b - a), b + late, c + 0.05, c + 0.55 * (d - c), d]
        turn = Slerp(when, Rot.from_matrix(R))(self._ease(np.clip(t, when[0], when[-1]), when)).as_matrix()
        pole = PchipInterpolator([0, a, b, c, d, max(n / FPS, d + 0.3)], [np.array(q) * [sg, 1, 1] for q in ([0.75, -0.45, -0.45], [0.75, -0.45, -0.45], [0.55, -0.90, -0.10], [0.50, -0.95, -0.10], [0.75, -0.45, -0.45], [0.75, -0.45, -0.45])])(t)
        # The elbow leads the hand by a sixth of a second.
        lead = np.interp(t + 0.16, t, t)
        pole = np.stack([np.interp(lead, t, pole[:, k]) for k in range(3)], 1)
        fingers = np.stack([np.clip(np.interp(t - q, [a, a + 0.5 * (b - a), b + 0.04, c, c + 0.4 * (d - c), d], [0.0, 0.22, 0.94, 0.88, 0.40, 0.0]), 0, 1) for q in (0, 0.035, 0.07)], 1)
        l1, l2 = self.hand.up * self.long, self.hand.fore * self.long
        e, h = map(np.array, zip(*(two_bones(sh[i], w[i], pole[i], l1, l2) for i in range(n))))
        self.log = dict(sh=sh, elbow=e, wrist=h, turn=turn, open=fingers, up=up, l=(l1, l2), t=t)
        return self.log

    @staticmethod
    def _ease(t, when):
        """Slow at the hold, quick through the middle."""
        when = np.asarray(when)
        i = np.clip(np.searchsorted(when, t, "right") - 1, 0, len(when) - 2)
        u = (t - when[i]) / (when[i + 1] - when[i])
        soft = np.isin(i, (2, 4, 5))
        u = np.where(soft, u * u * (3 - 2 * u), u)
        return when[i] + u * (when[i + 1] - when[i])

    def on(self, fade=6):
        """0 while the photograph's own arm is seen, 1 while this one is. One takes over from
        the other on the way, not at rest: there nothing hides that they are two."""
        t = np.arange(self.n) / FPS
        a, d = self.T["leave"] - 0.03, self.T["home"] - 0.02
        return np.clip(np.minimum((t - a) * FPS / fade, (d - t) * FPS / fade), 0, 1)

    def sleeve(self, rings=72, around=96, hz=1.45, damp=0.40):
        """A wide linen sleeve: held at the shoulder, resting on the arm, hanging below it
        and swinging late. When the arm goes up it slides back from the wrist."""
        L, n = self.log, self.n
        s = np.linspace(0, 1, rings)
        slide = 0.80 + 0.30 * (1 - np.clip(L["up"] / 0.7, 0, 1)) ** 1.2  # at rest the cuff lies over the back of his hand, as on the still
        C = np.empty((n, rings, 3))
        for i in range(n):
            a, e, h = L["sh"][i], L["elbow"][i], L["wrist"][i]
            in_ = a + [-0.030 * self.sg, 0.030, 0]
            l1, l2 = np.linalg.norm(e - in_), np.linalg.norm(h - e) * slide[i]
            x = s * (l1 + l2)
            r = 0.055  # the bend is round
            d1, d2 = unit(e - in_), unit(h - e)
            q = np.clip((x - l1 + r) / (2 * r), 0, 1)
            C[i] = np.where(x[:, None] < l1, in_ + d1 * x[:, None], e + d2 * (x - l1)[:, None])
            bow = (1 - abs(2 * q - 1)) * 0.5
            C[i] -= (bow * r * 0.55)[:, None] * unit(d1 - d2)
        G = np.gradient(C, axis=1)
        G /= np.linalg.norm(G, axis=2, keepdims=True)
        g = -UP - (G @ -UP)[..., None] * G
        pull = np.linalg.norm(g, axis=2)
        back = np.array([0.35 * self.sg, 0, -1.0])
        back = back - (G @ back)[..., None] * G
        down = unit(g + 0.18 * unit(back) * (1 - pull[..., None]))
        hang = (0.060 + s ** 1.5 * 0.150) * pull + (0.052 + 0.060 * s) * (1 - pull)
        # What hangs lags behind what carries it.
        goal = C + down * hang[..., None]
        tip = goal.copy()
        y, v = goal[0].copy(), np.zeros_like(goal[0])
        w, dt = 2 * np.pi * hz, 1 / FPS / 4
        for i in range(n):
            p = goal[max(0, i - 1)]
            for k in range(4):
                x = p + (goal[i] - p) * (k + 1) / 4
                v += (w * w * (x - y) - 2 * damp * w * v) * dt
                y = y + v * dt
            tip[i] = goal[i] + (y - goal[i]) * (s ** 1.2)[:, None] * 0.9
        side = unit(np.cross(G, down))
        th = np.linspace(0, 2 * np.pi, around, endpoint=False)
        ct, st = np.cos(th), np.sin(th)
        wide = (0.078 - 0.022 * s) * (0.45 + 0.55 * np.clip(s / 0.14, 0, 1) ** 0.6)  # it grows out of the shoulder and does not sit on it
        rng = np.random.default_rng(11)
        ph = rng.uniform(0, 6.28, 5)
        bend = np.clip(np.einsum("nk,nk->n", unit(L["elbow"] - L["sh"]), unit(L["wrist"] - L["elbow"])), -1, 1)
        bend = (1 - bend) / 2
        ridge = sum(np.sin(f * 6.28 * s[:, None] + m * th[None] + p) for f, m, p in zip((2.1, 3.4, 5.2, 6.6, 1.2), (3, 5, 4, 7, 6), ph)) / 5  # folds
        gather = np.exp(-((s - 0.48) / 0.12) ** 2)[:, None] * np.sin(9 * 6.28 * s[:, None] + 2 * th[None])
        # What hangs is not a bag blown up: linen falls in pleats from where the arm carries it,
        # deeper the further down, no two alike. And from the shoulder it pulls slantwise.
        low = np.maximum(-st, 0) ** 0.85
        run = 6.28 * (6.2 * s + 0.45 * np.sin(6.28 * 1.3 * s + ph[0]) + 0.22 * np.sin(6.28 * 2.9 * s + ph[1]))[:, None] + 1.9 * low[None]
        pleat = np.sin(run + 0.55 * np.sin(run)) * (0.72 + 0.28 * np.sin(0.37 * run + ph[2]))
        pleat = pleat * low[None] ** 0.8 * (np.clip((s - 0.10) / 0.25, 0, 1) * (1 - 0.45 * np.clip((s - 0.85) / 0.15, 0, 1)))[:, None]
        slant = np.exp(-((s - 0.24) / 0.15) ** 2)[:, None] * np.sin(6.28 * 5.0 * s[:, None] + 2.4 * np.cos(th)[None] + ph[3])
        out = np.empty((n, rings, around, 3), np.float32)
        for i in range(n):
            top = np.maximum(st, 0)
            fold = 1 + (0.16 * ridge + 0.20 * bend[i] * gather) * (1 - 0.8 * np.clip((s - 0.70) / 0.25, 0, 1))[:, None]  # a hem is sewn: it hangs in one line
            v_ = tip[i] - C[i]
            fold = fold + 0.06 * slant
            out[i] = (C[i][:, None] + side[i][:, None] * (wide[:, None] * ct[None] * (1 - 0.35 * low[None]) * fold)[..., None]
                      - unit(v_)[:, None] * (((0.072 - 0.024 * s) * (0.35 + 0.65 * np.clip(s / 0.14, 0, 1) ** 0.6))[:, None] * top[None] * fold)[..., None] + v_[:, None] * (low[None] * fold)[..., None]
                      + (0.032 * pull[i][:, None] * pleat)[..., None] * (0.9 * side[i] + 0.35 * G[i])[:, None])
            out[i] = gaussian_filter1d(out[i], 1.3, axis=0, mode="nearest")  # in the crook of the elbow rings ran through one another
        a = np.arange((rings - 1) * around).reshape(rings - 1, around)
        b = np.roll(a, -1, 1)
        q = np.stack([a, b, a + around, b, b + around, a + around], -1).reshape(-1, 3)
        # Sewn shut at the shoulder, or one looks into a black tube there.
        lid = np.stack([np.zeros(around - 2, int), np.arange(2, around), np.arange(1, around - 1)], 1)
        self.around = around
        # The bottom of a pleat sees little of the lamps.
        self.shade = (1 + 0.42 * (np.clip(pleat * np.sign(ct)[None], -1, 0.35))).reshape(-1, 1)
        self.flat = np.stack([np.repeat(s * 0.62, around), np.tile(th * 0.09, rings), np.zeros(rings * around)], 1)  # cloth laid flat, metres
        return out.reshape(n, -1, 3), np.vstack([q, lid])


class Easel:
    """Draws triangles that are already where they are seen."""

    def __init__(self, w, h):
        import moderngl

        self.gl, self.size = moderngl, (w, h)
        self.ctx = moderngl.create_standalone_context(backend="egl")
        self.prog = self.ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.ms = self.ctx.framebuffer(self.ctx.renderbuffer((w, h), 4, samples=4), self.ctx.depth_renderbuffer((w, h), samples=4))
        self.fb = self.ctx.framebuffer(self.ctx.renderbuffer((w, h), 4))
        self.prog["size"].value = (w, h)
        self.prog["key"].value = tuple(unit([-0.45, 0.55, 0.70]))
        self.prog["rim"].value = tuple(unit([0.85, 0.25, 0.10]))
        self.prog["warm"].value = (1.0, 0.72, 0.42)
        self.prog["cool"].value = (0.96, 1.0, 1.06)

    def draw(self, parts, B, mask=False):
        """parts: (points as seen: x, y, depth; the same in his axes; triangles; colour;
        where every point lies on the resting hand, or on the cloth laid flat; is it skin).
        mask: not the picture, but the colours as they are, without light."""
        self.ms.use()
        self.ctx.enable(self.gl.DEPTH_TEST)
        self.ctx.disable(self.gl.CULL_FACE)
        self.ctx.front_face = "ccw"
        self.ms.clear(0, 0, 0, 0)
        self.prog["flat_"].value = float(mask)
        for seen, own, tri, col, rest, skin in parts:
            self.prog["skin"].value = float(skin)
            fn = np.cross(own[tri[:, 1]] - own[tri[:, 0]], own[tri[:, 2]] - own[tri[:, 0]])
            nn = np.zeros_like(own)
            for k in range(3):
                np.add.at(nn, tri[:, k], fn)
            nn = unit(nn) @ B.T
            q = np.hstack([seen, nn, np.broadcast_to(np.asarray(col, float), seen.shape), rest]).astype("f4")
            b, i = self.ctx.buffer(q.tobytes()), self.ctx.buffer(np.asarray(tri, "i4").tobytes())
            va = self.ctx.vertex_array(self.prog, [(b, "3f 3f 3f 3f", "p", "n", "c", "r")], i)
            va.render(self.gl.TRIANGLES)
            for x in (va, b, i):
                x.release()
        self.ctx.copy_framebuffer(self.fb, self.ms)
        w, h = self.size
        return np.frombuffer(self.fb.read(components=4), np.uint8).reshape(h, w, 4)[::-1].astype(np.float32) / 255


def vacate(actor, rig, hand, waist):
    """The photograph without that arm: what is seen of the robe, its outline, and
    where something was taken away (all plate-sized)."""
    f, fh, n = rig.f, actor.face_h, rig.neck
    rows, cols = np.arange(actor.h, dtype=np.float32), np.arange(actor.w, dtype=np.float32)
    # The side of the chest and of the skirt, which the sleeve hid.
    edge = n[0] + f * fh * np.interp(rows, [n[1] + 0.35 * fh, n[1] + 1.0 * fh, waist, actor.h], [1.75, 1.42, 1.36, 1.62])
    out = np.clip(((cols[None] - edge[:, None]) * f) / 5 + 0.5, 0, 1) * np.clip((rows - n[1] - 0.45 * fh) / (0.30 * fh), 0, 1)[:, None]
    ys, xs = np.nonzero(hand > 0.5)
    grown = cv2.dilate(hand, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    x0 = (xs.min() if f > 0 else xs.max()) - 22 * f  # the tips of his fingers shine and the mask misses them
    # Belt and robe go on behind the hand and the cuff: mirrored about the near side of the hand.
    seam = np.clip((cols - x0) * f / 6, 0, 1)[None] * np.clip((rows - (ys.min() - 0.55 * fh)) / (0.25 * fh), 0, 1)[:, None]
    seam = np.maximum(seam * (1 - out), 0) * (cols[None] * f < (edge * f)[:, None] + 8)
    yy, xx = np.mgrid[0 : actor.h, 0 : actor.w].astype(np.float32)
    mirror = cv2.remap(actor.robe, np.where((xx - x0) * f > 0, 2 * x0 - xx, xx).astype(np.float32), (yy + 0.04 * abs(xx - x0)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    dark = 1 - 0.55 * np.clip((xx - x0) * f / np.maximum((edge[:, None] - x0) * f, 1), 0, 1) ** 1.5  # it turns away from the light
    rgb = actor.robe * (1 - seam[..., None]) + mirror * dark[..., None] * seam[..., None]
    gone = np.maximum(np.maximum(out, seam), grown) * (actor.a > 0.02)
    return rgb.astype(np.float32), (np.maximum(actor.robe_a, seam) * (1 - out)).astype(np.float32), gone.astype(np.float32)


def on_belt(actor, waist, facing):
    """His own hand on the still: plate pixels of its middle, its mask."""
    rgb = actor.rgb
    y0, y1 = int(waist - 0.45 * actor.face_h), int(min(actor.h, waist + 0.95 * actor.face_h))
    hsv = cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 0] < 19) & (hsv[..., 0] > 4) & (hsv[..., 1] > 60) & (hsv[..., 1] < 190) & (hsv[..., 2] > 80)).astype(np.uint8)
    m[:y0] = 0
    m[y1:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    k, lab, st, mid = cv2.connectedComponentsWithStats(m)
    assert k > 1, "không thấy bàn tay trên ảnh gốc"
    j = 1 + int(st[1:, 4].argmax())
    return mid[j], (lab == j).astype(np.float32)


class Act:
    """The gesture as compose() needs it: per picture the arm as drawn, and how far
    the photograph's own arm has made way for it."""

    SKIN = np.array([0.40, 0.262, 0.172])

    def __init__(self, actor, rig, times, waist, n, size):
        self.actor, self.rig = actor, rig
        mid, m = on_belt(actor, waist, rig.f)
        self.g = Gesture(rig, times, mid, n)
        ys, xs = np.nonzero(m)
        self.g.goal = np.array([(xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2])
        H = self.g.hand
        tip = H.w[:, [i for i, b in enumerate(H.bones) if b.endswith("-3")]].sum(1)
        fn = np.cross(H.V[H.tri[:, 1]] - H.V[H.tri[:, 0]], H.V[H.tri[:, 2]] - H.V[H.tri[:, 0]])
        nn = np.zeros_like(H.V)
        for k in range(3):
            np.add.at(nn, H.tri[:, k], fn)
        inner = np.clip(0.5 + 0.9 * (unit(nn) @ H.palm), 0, 1)[:, None]  # palms are paler than backs
        self.skin = self.SKIN * (1 - inner + inner * [1.06, 1.08, 1.10]) * (1 - tip[:, None] * [-0.03, 0.05, 0.06])
        self.rgb, self.a, self.gone = vacate(actor, rig, m, waist)
        k = (actor.a > 0.9) & (np.arange(actor.h)[:, None] > rig.neck[1] + 0.8 * actor.face_h) & (np.arange(actor.h)[:, None] < waist - 0.5 * actor.face_h)
        self.linen = np.median(actor.rgb[k], 0)
        self.size, self.easel = size, None

    def solve(self, fk):
        self.log = self.g.settle(fk)
        self.cloth, self.tri = self.g.sleeve()
        self.on = self.g.on()
        return self

    def _parts(self, i, to_picture):
        g, L = self.g, self.log
        v, _ = g.hand.skin(L["elbow"][i], L["wrist"][i], L["turn"][i], L["open"][i], g.long)
        out = []
        for own in (v, self.cloth[i]):
            seen = g.pixel(own)
            seen[:, 0], seen[:, 1] = to_picture(seen[:, 0], seen[:, 1])
            out.append((seen, own))
        return out

    def way(self, i, to_picture):
        """How far the drawn hand has turned since it left the belt, and where shoulder and
        hand are in the picture."""
        g, L = self.g, self.log
        look = lambda j: np.stack(to_picture(*g.pixel(g.hand.skin(L["elbow"][j], L["wrist"][j], L["turn"][j], L["open"][j], g.long)[0])[g.hand.w[:, 2:].sum(1) > 0.5].T[:2]), 1)
        p, q = look(0), look(i)
        p0, q0 = p - p.mean(0), q - q.mean(0)
        turn = np.arctan2((p0[:, 0] * q0[:, 1] - p0[:, 1] * q0[:, 0]).sum(), (p0 * q0).sum())
        sh = g.pixel(L["sh"][i])
        return float(turn), np.array(to_picture(sh[0], sh[1]), float), p.mean(0), q.mean(0)

    def draw(self, i, to_picture):
        """-> colour (premultiplied), outline, where in it there is hand, and how far down the
        sleeve one is (0 at the seam on the shoulder, 1 where it is a sleeve of its own). What
        moves fast is drawn as a camera sees it: over the time its shutter is open."""
        if self.easel is None:
            self.easel = Easel(*self.size)
        g = self.g
        now, last, then = (self._parts(min(max(0, i + k), g.n - 1), to_picture) for k in (0, -1, 1))
        far = max(np.abs(b[0][0][:, :2] - a[0][0][:, :2]).max() for a, b in ((last, now), (now, then)))
        turns = int(np.clip(np.ceil(far * SHUTTER / 2.5), 1, 9))
        pic, a, hand, down = 0, 0, 0, 0
        far_ = np.clip((self.g.flat[:, :1] / 0.62 - 0.06) / 0.30, 0, 1)
        plain = (np.ones_like(self.skin), far_ * far_ * (3 - 2 * far_) * [0.0, 1.0, 0.0])
        for u in (np.arange(turns) + 0.5) / turns - 0.5 if turns > 1 else [0.0]:
            to, k = (then if u > 0 else last), abs(u) * SHUTTER
            parts = [(p[0] + k * (q[0] - p[0]), p[1], tri, col, rest, skin) for p, q, tri, col, rest, skin in
                     zip(now, to, (g.hand.tri, self.tri), (self.skin, (self.linen * 0.75 + self.linen.mean() * 0.25) * 1.22 * self.g.shade), (g.hand.V, g.flat), (True, False))]
            q = self.easel.draw(parts, self.rig.B)
            pic, a = pic + q[..., :3] / turns, a + q[..., 3] / turns
            m = self.easel.draw([(*p[:3], c, *p[4:]) for p, c in zip(parts, plain)], self.rig.B, mask=True)
            hand, down = hand + m[..., 0] / turns, down + m[..., 1] / turns
        return pic, a, hand, down


def carried(q, off, at, to, turn, root):
    """The photograph's own arm taken along by the drawn one: pictures `q` moved so that his
    hand goes from `at` to `to`, turning by `turn`, while the shoulder at `root` stays.
    off: which pixels are arm."""
    h, w = off.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s = np.cos(turn), np.sin(turn)
    x, y = xx - to[0], yy - to[1]
    d = np.asarray(to, float) - root
    k = np.clip(((xx - root[0]) * d[0] + (yy - root[1]) * d[1]) / (d @ d) / 0.80, 0, 1) ** 1.4
    u = xx + k * (c * x + s * y + at[0] - xx)
    v = yy + k * (-s * x + c * y + at[1] - yy)
    go = lambda z: cv2.remap(z, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return [go(z) for z in q], go(off)


def bared(new, old, o, reach):
    """Which of the drawn hand is seen yet: what lies over the photograph's hand turns into it,
    the wrist beyond comes out of the cuff, nearest first. All at once it shone through the
    sleeve. reach: how much wrist there is, pixels."""
    far = cv2.distanceTransform((old < 0.3).astype(np.uint8), cv2.DIST_L2, 5) / reach
    out = np.clip((1.25 * o - np.clip(far, 0, 1)) / 0.25, 0, 1)
    return np.where(far <= 0, o, np.minimum(out, 1)) * new + o * (1 - new)


def shaded(sleeve, robe, low, much):
    """Between body and hanging sleeve is the dark of the sleeve, not a stick of light. low: the
    row his hand is in; much: 1 with the hand on the belt, less and less as it goes away."""
    if much <= 0:
        return np.zeros_like(robe)
    cloth, rows = sleeve > 0.5, np.arange(robe.shape[0])[:, None]
    body = robe > 0.5
    ahead = lambda m: np.maximum.accumulate(m, axis=1)
    behind = lambda m: np.maximum.accumulate(m[:, ::-1], axis=1)[:, ::-1]
    m = (ahead(body) & behind(cloth) | ahead(cloth) & behind(body)) & ~body & ~cloth & (rows > low)
    return much * cv2.GaussianBlur(cv2.dilate(m.astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0)


def joined(pic, a, hand, down, robe):
    """At the shoulder sleeve and robe are one cloth. With an edge all round, its upper end lay
    on his chest like a patch while the arm was still down. What Act.draw() gives, and where
    the robe is under it; beside the robe, before the hall, the sleeve is whole."""
    stay = 1 - (1 - np.maximum(down / np.maximum(a, 1e-3), hand > 0)) * robe * (a > 0)
    return pic * stay[..., None], (a * stay).astype(np.float32)


def morph(a, b, u):
    """An outline on its way from one shape to another: never see-through."""
    dist = lambda q: cv2.distanceTransform((q > 0.5).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((q <= 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    m = np.clip(((1 - u) * dist(a) + u * dist(b)) / 1.6 + 0.5, 0, 1)
    return np.where(abs(a - b) < 0.02, a, m).astype(np.float32)
