"""VN-STTT CH-001 / CH-002. A layered costume over the V2 46-bone rig.

All shape edits, material coordinates and offsets are in metres, Y up.
Source JPGs provide colour samples. Geometry and skinning are independent.
"""

from functools import lru_cache
from pathlib import Path
from math import sin, cos, pi
from PIL import Image
import numpy as np

from cast import CastStage
from plates import ROOT
from rig import V, TRI, J, I, angles, frame, point, solve, skin, unit
from stage import normals, sphere, surface


@lru_cache(None)
def bind(blue):
    v = V.copy()
    x, y, z = v.T

    def g(q):
        return np.exp(-q * q)

    # Keep the eyelids in the original sockets. Narrow the jaw at the chin
    # only and give each face a separate bridge, chin, zygoma and forehead.
    face = g((y - 1.46) / 0.064) * np.clip((z - 0.054) * 18, 0, 1)
    x *= 1 + face * (-0.128 if blue else -0.037) - 0.035 * g((y - 1.49) / 0.021)
    z += (
        g(x / 0.013)
        * g((y - 1.481) / 0.03)
        * np.clip((z - 0.124) * 36, 0, 1)
        * (0.006 if blue else 0.009)
    )
    z += g((y - 1.42) / 0.02) * face * (0.002 if blue else 0.004)
    # More mass in the pectoral and deltoid than on the shared rig.
    ab = np.abs(x)
    chest = g((y - 1.216) / 0.147) * np.clip((0.247 - ab) / 0.079, 0, 1)
    x *= 1 + chest * (0.059 if blue else 0.092)
    z += chest * (
        (z - 0.018) * (0.066 if blue else 0.128) + 0.005 * g((ab - 0.083) / 0.052)
    )
    arm = g((ab - 0.26) / 0.10) * g((y - 1.233) / 0.104)
    z += arm * (z - 0.012) * (0.098 if blue else 0.30)
    # Open sleeves and bare shoulder link the cuff and chest layers.
    return v


@lru_cache(None)
def grid(n, m):
    # UV seams are explicit so the pattern continues around each tube.
    return (
        np.linspace(0, 1, n)[:, None],
        np.linspace(0, 1, m)[None, :],
        surface(np.empty((n, m, 1)), False),
    )


def apply(t, pts):
    return pts @ t[0].T + t[1]


class ActorStage(CastStage):
    triangles = TRI
    fragment_shader = Path(__file__).with_name("actor.frag").read_text()

    def __init__(self, w=1280, h=720, samples=4):
        super().__init__(w, h, samples)
        self.flash = 0.0
        self.warmth = 0.0
        im = Image.open(ROOT / "VN-STTT-CH-002.jpg").convert("RGB")
        if im.size != (2048, 1152):
            raise ValueError("CH-002 reference changed")
        self.river = self.ctx.texture(im.size, 3, im.tobytes())
        self.river.build_mipmaps()
        self.p["river"].value = 3
        # Reserve enough indices for overlapping actors, water and debris.
        self.vbo.orphan(350000 * 48)
        self.ibo.orphan(350000 * 24)
        im = Image.open(ROOT / "VN-STTT-CL-004.jpg").convert("RGB")
        self.earth = self.ctx.texture(im.size, 3, im.tobytes())
        self.earth.build_mipmaps()
        self.p["earth"].value = 4
        self.roots = []

    def clear(self):
        super().clear()
        self.roots = []

    def shadow_pass(self, count, target):
        self.p["flash"].value = float(self.flash)
        self.p["warmth"].value = float(self.warmth)
        self.p["clock"].value = float(self.time)
        self.river.use(3)
        self.earth.use(4)
        self.p["ankleA"].value = (
            tuple(self.roots[0]) if self.roots else (0.0, -100.0, 0.0)
        )
        self.p["ankleB"].value = (
            tuple(self.roots[1]) if self.roots else (0.0, -100.0, 0.0)
        )
        super().shadow_pass(count, target)

    def panel(self, pts, material, wrap=False):
        n, m = pts.shape[:2]
        r, u, f = grid(n, m)
        uv = np.stack((0 * r + u, r + 0 * u, 0 * r + 0 * u), -1)
        self.mesh(pts.reshape(-1, 3), f, material, rest=uv.reshape(-1, 3))

    def actor(self, c, blue=False):
        c = dict(c)
        c["squint"] = min(1, 0.069 + c.get("squint", 0))
        if "blade" in c:
            t = solve(c)
            axis = t["spine-3"][0] @ angles(*c["blade"])[:, 1]
            if abs(c.get("yaw", 0)) > 65 and "x" in c:
                wrist = point(t["r-hand"], J["r-hand"])
                w = (c["blade"][0] - 24) / 48
                axis = unit(
                    (1 - w) * axis
                    + w * unit(np.array([0.069 * np.sign(c["x"]), 1.51, 0]) - wrist)
                )
            c["r-shaft"] = axis
        t = self.pose = solve(c)
        v = skin(t, c, bind(blue))
        # Flesh compression as elbow flexes. Attenuate near the shoulder seam.
        for side, sg in [("l", 1), ("r", -1)]:
            a, b, d = [
                point(t[side + "-" + k], J[side + "-" + k])
                for k in ["shoulder", "elbow", "hand"]
            ]
            tension = 1 - unit(b - a) @ unit(d - b)
            m = (sg * V[:, 0] > 0.218) & (V[:, 1] > 1.126)
            normal = unit(d - b) - unit(b - a) * (unit(d - b) @ unit(b - a))
            v[m] += (
                0.008
                * tension
                * normal
                * np.exp(-(((V[m, 0, None] - sg * 0.27) / 0.052) ** 2))
            )
        self.mesh(v, TRI, [-1, float(blue), 0], normals(v, TRI), V)
        self.face(t, c, blue)
        self.hair(t, c, blue)
        self.costume(t, c, blue)
        for label, key in [
            ("root", "pelvis"),
            ("footL", "l-ankle"),
            ("footR", "r-ankle"),
        ]:
            self.p[label].value = tuple(point(t[key], J[key]))
            if label != "root":
                self.roots.append(point(t[key], J[key]))
        return t

    def face(self, t, c, blue):
        h = t["head"]
        gaze = angles(-c.get("gazeY", 0), c.get("gaze", 0))
        eye, f = sphere(22)
        for s in [-1, 1]:
            close = min(
                1,
                c.get("blink", 0)
                + c.get("l-blink" if s == 1 else "r-blink", 0)
                + c.get("squint", 0),
            )
            center = [s * 0.031, 1.519, 0.12265 - 0.005 * close**2]
            # Convex cornea with the iris and pupil viewed through it.
            ray = eye @ gaze.T
            sclera = ray * 0.01620 + center
            sclera += gaze[:, 2] * np.maximum(0, eye[:, 2:3] - 0.917) ** 2 * 0.10
            self.mesh(apply(h, sclera), f, [5, float(blue), 0], ray @ h[0].T, eye)
        self.ell(
            point(h, [0, 1.441 - 0.008 * c.get("jaw", 0), 0.112]),
            [0.028, 0.019, 0.015],
            [0.077, 0.022, 0.018],
            h[0],
            12,
        )
        self.ell(
            point(h, [0, 1.45, 0.128]),
            [0.018, 0.004, 0.007],
            [0.54, 0.462, 0.38],
            h[0],
            14,
        )

    def hair(self, t, c, blue):
        h = t["head"]
        chest = t["spine-3"]
        metal = [3, int(blue), 0]
        dry = [4, 0.1, 0]

        def head(p, r, col, n=9):
            self.ell(point(h, p), r, col, h[0], n)

        if not blue:
            head([0, 1.66, 0.012], [0.048, 0.041, 0.047], dry, 18)
            rr, u, _ = grid(7, 61)
            a = 2 * pi * u
            radius = 0.035 + 0.004 * np.sin(pi * rr)
            self.panel(
                apply(
                    h,
                    np.stack(
                        (
                            radius * np.sin(a),
                            1.62 + 0.029 * rr + 0 * a,
                            0.012 + radius * np.cos(a),
                        ),
                        -1,
                    ),
                ),
                metal,
            )
            self.rod(
                point(h, [-0.101, 1.629, 0.008]),
                point(h, [0.094, 1.629, 0.008]),
                0.0052,
                [0.54, 0.33, 0.162],
            )
            self.box(
                point(h, [-0.091, 1.63, 0.008]),
                [0.014, 0.012, 0.006],
                [0.545, 0.29, 0.122],
                h[0] @ angles(0, 0, 8),
            )
        else:
            for side in [-1, 1]:
                for i in range(8):
                    head(
                        [
                            side * (0.073 - 0.002 * i),
                            1.548 + 0.0054 * i,
                            0.065 - 0.010 * i,
                        ],
                        0.0036,
                        [0.7, 0.62, 0.53],
                        4,
                    )
                head(
                    [side * 0.078, 1.545, 0.056],
                    [0.008, 0.011, 0.009],
                    [0.82, 0.735, 0.658],
                )
        # Combed crown. Cap follows the forehead and ear profile.
        r, u, _ = grid(25, 129)
        a = u * 2 * pi
        b = 0.09 + (0.93 + 0.46 * (1 - np.cos(a))) * r
        scallop = 1 + 0.009 * np.sin(41 * a + 6 * r) + 0.013 * np.sin(17 * a + 3 * r)
        crown = np.stack(
            (
                0.087 * np.sin(b) * np.sin(a) * scallop,
                1.525 + 0.118 * np.cos(b) * scallop,
                0.032 + 0.132 * np.sin(b) * np.cos(a) * scallop,
            ),
            -1,
        )
        self.panel(apply(h, crown), dry)
        # Wavy locks are separate curved ribbons. Treat the root as fixed to
        # the skull and constrain the rest to fall behind the shoulders.
        n = 129 if blue else 108
        j = np.arange(n)[None, :, None]
        a = 1.09 + (2 * pi - 2.18) * ((j * 0.618034) % 1)
        r = np.linspace(0, 1, 18)[:, None, None]
        s = np.linspace(-1, 1, 4)[None, None, :]
        phi = j * 2.45
        length = (0.51 if blue else 0.36) * (
            0.86 + 0.13 * np.sin(phi) + 0.069 * np.sin(3 * phi)
        )
        curl = 0.004 * np.cos(9 * r + phi)
        width = (
            (0.008 + 0.004 * np.cos(phi * 3.8))
            * (1 - r**2.7)
            * s
            * (1 - 0.28 * self.storm)
        )
        p = np.stack(
            (
                (0.078 + curl) * np.sin(a) + width * np.cos(a),
                1.577 - length * r + 0.0001 * s,
                0.034 + (0.097 + curl) * np.cos(a) - width * np.sin(a),
            ),
            -1,
        )
        base = apply(h, p)
        inv = (base - chest[1]) @ chest[0]
        amount = 0.036 + 0.064 * self.storm
        inv[..., 0] += r**2 * (
            amount * (1 + 0.44 * np.sin(5 * self.time - 3 * r + 2 * a))
            + 0.025 * np.cos(phi + 5 * r)
        )
        inv[..., 2] -= r**1.4 * (
            0.09 + 0.092 * self.storm + 0.021 * np.sin(4 * self.time - 7 * r + a)
        )
        # Neck capsule and tapered shoulder bound in chest space.
        bound = -0.124 + 0.158 * np.clip((inv[..., 1] - 1.24) * 6.2, 0, 1)
        inv[..., 2] = np.minimum(
            inv[..., 2], bound + 0.18 * (1 - np.clip((1.49 - inv[..., 1]) * 7.7, 0, 1))
        )
        self.ribbons(apply(chest, inv), dry)
        # Fine wisps in front of the temples with unequal lengths.
        j = np.arange(40)[None, :, None]
        side = 1 - 2 * (j % 2)
        strand = np.stack(
            (
                side
                * (
                    0.034
                    + 0.012 * np.sin(j * 1.89) ** 2
                    + 0.009 * np.sin(pi * r)
                    + 0.027 * np.clip(5 * r, 0, 1)
                )
                + 0.001 * s * (1 - r)
                + 0.013 * r * r * np.sin(self.time * 5 + j * 0.29 - 5 * r),
                1.585 - r * (0.128 + 0.14 * np.sin(j * 0.49) ** 2) + 0.0003 * s,
                0.084
                - 0.015 * np.sin(j * 3) ** 2
                - 0.015 * r
                + 0.004 * np.sin(5 * r + j)
                + 0.0005 * s,
            ),
            -1,
        )
        self.ribbons(apply(h, strand), dry)

    def ribbons(self, xyz, mat):
        n, k, m = xyz.shape[:3]
        r, u, f = grid(n, m)
        uv = np.stack((r * 0 + u, r + 0 * u, 0 * r + 0 * u), -1)
        self.mesh(
            xyz.transpose(1, 0, 2, 3).reshape(-1, 3),
            (f + np.arange(k)[:, None, None] * n * m).reshape(-1, 3),
            mat,
            rest=np.tile(uv.reshape(-1, 3), (k, 1)),
        )

    def costume(self, t, c, blue):
        chest = t["spine-3"]
        belt = t["pelvis"]
        metal = [3, int(blue), 0]
        dark = [2, int(blue), 0]
        # Use a split robe to avoid sewing the knees together. Cross sections
        # follow hip, knee and calf matrices with raised hems over the ankles.
        for side, sign in [("l", 1), ("r", -1)]:
            hip, knee, ankle = [
                point(t[side + "-" + k], J[side + "-" + k])
                for k in ["upper-leg", "knee", "ankle"]
            ]
            r, u, _ = grid(29, 51)
            a = (u - 0.5) * 2 * pi
            thigh = unit(hip - knee)
            shin = unit(knee - ankle)
            top = np.clip(2 * r - 1, 0, 1)
            p = (
                ankle
                + 0.076 * shin
                + np.minimum(2 * r, 1) * (knee - ankle - 0.076 * shin)
                + top * (hip - knee)
            )
            # Arc the seam into the pelvis as the thigh rotates under it.
            blend = np.clip((r - 0.76) / 0.24, 0, 1)
            p += blend * (0.078 * belt[0][:, 1])
            d = (
                shin
                + (thigh - shin) * np.clip((r - 0.32) / 0.36, 0, 1)
                + blend * (belt[0][:, 1] - thigh)
            )
            d /= np.maximum(1e-6, np.linalg.norm(d, axis=1, keepdims=True))
            w = np.cross(d, belt[0][:, 2])
            w /= np.maximum(1e-6, np.linalg.norm(w, axis=1, keepdims=True))
            front = np.cross(w, d)
            radius = (
                0.095 + 0.035 * r - 0.016 * np.exp(-((r / 0.12) ** 2)) - 0.043 * blend
            ) * (1 + 0.062 * np.sin(11 * a + 4 * r) + 0.029 * np.sin(17 * a - 6 * r))
            wind = (
                (0.017 + 0.019 * self.storm)
                * (1 - r) ** 2
                * np.sin(5 * self.time - 6 * r)
            )
            tube = (
                p[:, None, :]
                + w[:, None, :] * (radius * np.sin(a) * 0.78 + wind)[..., None]
                + front[:, None, :] * (radius * np.cos(a))[..., None]
            )
            self.panel(tube, [6, int(blue), 1 if sign > 0 else 0])
            # Loose overlapping front flaps pinned to the waist. Each short
            # tail follows its thigh while the ankle stays clear of the hem.
            flap = tube[8:27, 16:35].copy()
            amount = np.linspace(1, 0, len(flap))[:, None, None]
            flap += front[8:27, None, :] * (
                0.008 + amount**2 * (0.032 + 0.026 * sin(self.time * 4 + sign))
            )
            flap += w[8:27, None, :] * (
                -sign * 0.032 + 0.018 * amount * sin(3 * self.time)
            )
            self.panel(flap, dark)
            # Sleeve and bracer taper along arm bones, extending past elbows.
            shoulder, elbow, wrist = [
                point(t[side + "-" + k], J[side + "-" + k])
                for k in ["shoulder", "elbow", "hand"]
            ]
            for fore in (False, True):
                if not blue and sign < 0 and not fore:
                    continue
                low, high = (wrist, elbow) if fore else (elbow, shoulder)
                rot = frame(high - low, chest[0][:, 2])
                r, u, _ = grid(16, 31)
                a = (u - 0.5) * 2 * pi
                if fore:
                    start = 0.05
                    stop = 0.83
                    rad = 0.033 + 0.023 * r + 0.003 * np.sin(14 * r)
                    mat = [7, int(blue), 0]
                else:
                    start = -0.12
                    stop = 1.20
                    rad = (
                        (0.084 + 0.009 * np.sin(7 * r))
                        * (1 - 0.94 * np.clip((r - 0.72) / 0.28, 0, 1) ** 1.45)
                        * (1 + 0.047 * np.sin(11 * a + 5 * r))
                    )
                    mat = [8, int(blue), 1 if sign > 0 else 0]
                y = (start + (stop - start) * r) * np.linalg.norm(high - low)
                tube = (
                    np.stack((rad * np.sin(a), y + 0 * a, rad * np.cos(a)), -1) @ rot.T
                    + low
                )
                self.panel(tube, mat)
        # Sash follows the pelvis independently of spine flexion.
        r, u, _ = grid(13, 67)
        a = (u - 0.5) * 2 * pi
        radius = 1 + 0.018 * np.sin(13 * r + 2 * a)
        waist = np.stack(
            (
                0.172 * radius * np.sin(a),
                0.887 + 0.117 * r + 0.007 * np.sin(a * 3),
                0.023 + 0.137 * radius * np.cos(a),
            ),
            -1,
        )
        self.panel(apply(belt, waist), [9, int(blue), 0])
        # Shoulder scarf. Resolve against an elliptical torso, then let the
        # free end swing over the back in the prevailing wind.
        for sign in [-1, 1] if blue else [1]:
            r, u, _ = grid(48, 20)
            drape = np.sin(13 * u + 2 * r + 0.32 * sin(self.time * 3))
            front = np.stack(
                (
                    sign * (0.147 + 0.103 * (u - 0.5) + 0.018 * np.sin(6 * r))
                    + 0.006 * drape,
                    1.342
                    - 0.368 * r
                    + 0.016 * np.cos(3 * u)
                    + 0.006 * drape
                    - 0.020 * u * u,
                    0.021
                    + (0.162 + 0.014 * drape - 0.045 * u) * (1 - np.exp(-15 * r))
                    + 0.022 * np.sin(pi * r),
                ),
                -1,
            )
            self.panel(apply(chest, front), dark)
            wind = 0.054 + 0.108 * self.storm
            back = np.stack(
                (
                    sign * (0.141 + 0.147 * (u - 0.5) + 0.023 * np.sin(4 * r))
                    + 0.009 * drape
                    + wind * r * r * (1 + 0.55 * np.sin(6 * self.time - 6 * r)),
                    1.337
                    - 0.854 * r
                    + 0.007 * drape
                    + 0.055 * np.sin(4 * u) * r
                    - 0.036 * u * u,
                    0.022
                    - (0.149 + 0.018 * drape) * (1 - np.exp(-19 * r))
                    - r**1.38
                    * (0.159 + wind * 0.7 + 0.034 * np.sin(self.time * 4 - 7 * r)),
                ),
                -1,
            )
            self.panel(apply(chest, back), dark)
            # Bridge the pleats at the shoulder instead of leaving a cut edge.
            bridge = np.stack(
                [back[0], 0.5 * (back[0] + front[0]) + [0, 0.009, 0], front[0]]
            )
            self.panel(apply(chest, bridge), dark)
