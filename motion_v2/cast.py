"""Pilot cast. The JPG files supply diffuse samples only, never a pose or topology."""

from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
import numpy as np
import moderngl
from PIL import Image
from rig import V, I, angles, point, unit, cross, solve, TRI, J, frame
from plates import ROOT
from stage import Stage, surface


@lru_cache(None)
def model(blue):
    # Shape in bind space. Do not scale eye sockets or alter animated joints.
    v = V.copy()
    x, y, z = v.T
    jaw = np.exp(-(((y - 1.441) / 0.047) ** 2))
    cheek = np.exp(-(((y - 1.487) / 0.019) ** 2))
    nose = np.exp(-(((y - 1.481) / 0.038) ** 2) - (x / 0.014) ** 2) * np.clip(
        (z - 0.11) * 25, 0, 1
    )
    x *= 1 + (-0.094 if blue else 0.108) * jaw + 0.04 * cheek
    z += nose * (0.003 if blue else 0.006)
    bulk = np.exp(-(((y - 1.24) / 0.156) ** 2)) * np.clip((0.31 - abs(x)) / 0.15, 0, 1)
    x *= 1 + bulk * (-0.023 if blue else 0.068)
    z += bulk * (z - 0.03) * (0.014 if blue else 0.107)
    return v


def covered_legs():
    mid = V[TRI].mean(1)
    return (mid[:, 1] > 0.19) & (mid[:, 1] < 0.97) & (abs(mid[:, 0]) < 0.31)


class CastStage(Stage):
    triangles = TRI[~covered_legs()]
    fragment_shader = Path(__file__).with_name("portrait.frag").read_text()

    def __init__(self, w=854, h=480, samples=4):
        super().__init__(w, h, samples)
        self.time = 0.0
        self.storm = 0.25
        self.textures = []
        for i, name in enumerate(["CH-001", "CH-002-EXPR"]):
            im = Image.open(ROOT / f"VN-STTT-{name}.jpg").convert("RGB")
            if im.size != (2048, 1152):
                raise ValueError("Face reference dimensions changed")
            tex = self.ctx.texture(im.size, 3, im.tobytes())
            tex.build_mipmaps()
            self.textures.append(tex)
            self.p[("faceA", "faceB")[i]].value = i
        self.depth = self.ctx.depth_texture((1536, 1536))
        self.depth.repeat_x = self.depth.repeat_y = False
        self.depth.compare_func = "<="
        self.shadows = self.ctx.framebuffer(depth_attachment=self.depth)
        self.p["shadows"].value = 2
        self.sunProgram = self.ctx.program(
            vertex_shader="""#version 330
        uniform mat4 vp;
        in vec3 pos;
        void main(){gl_Position=vp*vec4(pos,1.);}
        """,
            fragment_shader="""#version 330
        void main(){}""",
        )
        self.casters = self.ctx.vertex_array(
            self.sunProgram, [(self.vbo, "3f 36x", "pos")], self.ibo
        )
        self.vbo.orphan(250000 * 48)
        self.ibo.orphan(250000 * 24)

    def shadow_pass(self, count, target):
        sun = unit(np.array([-0.72, 0.76, 0.48]))
        u = unit(cross(I[1], sun))
        v = cross(sun, u)
        m = np.eye(4)
        m[:3, :3] = [u / 2.6, v / 2.6, -sun / 7]
        center = np.round(target * 24) / 24
        m[:3, 3] = -m[:3, :3] @ center
        self.p["sun"].value = tuple(sun)
        self.p["storm"].value = self.storm
        self.shadows.use()
        self.shadows.clear(depth=1.0)
        buf = m.T.astype("f").tobytes()
        self.sunProgram["vp"].write(buf)
        self.casters.render(vertices=count)
        self.fb.use()
        self.p["sunMatrix"].write(buf)
        for i, tex in enumerate(self.textures):
            tex.use(i)
        self.depth.use(2)

    def bind_vertices(self, blue):
        return model(blue)

    def panel(self, grid, material, wrap=True):
        n, m = grid.shape[:2]
        u, v = np.meshgrid(
            np.linspace(0, 1, m, endpoint=not wrap), np.linspace(0, 1, n)
        )
        uv = np.stack((u, v, np.zeros_like(v)), -1)
        self.mesh(
            grid.reshape(-1, 3), surface(grid, wrap), material, rest=uv.reshape(-1, 3)
        )

    def wrap(self, pose, profile, color, pleat=0.0, wind=0, origin=(0, 0, 0)):
        # Each cross section defines height, half-width, half-depth and center Z.
        y, rx, rz, cz = np.array(profile).T[:, :, None]
        a = np.linspace(0, 2 * pi, 97, endpoint=False)[None, :]
        fold = 1 + pleat * (np.sin(19 * a + 4 * y) + 0.48 * np.sin(32 * a - 6 * y))
        grid = np.stack(
            (rx * fold * np.sin(a) + wind, y + 0 * a, cz + rz * fold * np.cos(a)), 2
        )
        self.panel((grid + origin) @ pose[0].T + pose[1], color)

    def actor(self, c, blue=False):
        c = dict(c)
        c["squint"] = max(0.114, c.get("squint", 0))
        if "blade" in c:
            t = solve(c)
            axis = t["spine-3"][0] @ angles(*c["blade"])[:, 1]
            if abs(c.get("yaw", 0)) > 65:
                wrist = point(t["r-hand"], J["r-hand"])
                w = (c["blade"][0] - 24) / 48
                axis = unit(
                    (1 - w) * axis
                    + w * unit(np.array([0.069 * np.sign(c["x"]), 1.51, 0]) - wrist)
                )
            c["r-shaft"] = axis
        return super().actor(c, blue)

    def wardrobe(self, t, head, dark, gold, blue, c):
        h = t["head"]
        chest = t["spine-3"]
        belt = t["pelvis"]
        gold = [0.54, 0.65, 0.62] if blue else [0.706, 0.428, 0.196]
        metal = [3, int(blue), 0]
        ink = [4, 0.03, 0.02]
        fabric = [2, 0.221, 0.26] if blue else [2, 0.231, 0.141]
        head([0, 1.564, 0.024], [0.087, 0.077, 0.104], dark, 18)
        if not blue:
            head([0, 1.654, 0.012], [0.049, 0.039, 0.043], dark, 12)
            self.wrap(
                h,
                [
                    (1.614, 0.048, 0.049, 0.012),
                    (1.625, 0.046, 0.049, 0.012),
                    (1.646, 0.043, 0.045, 0.012),
                ],
                metal,
            )
            self.rod(
                point(h, [-0.099, 1.628, 0.01]),
                point(h, [0.092, 1.628, 0.01]),
                0.006,
                gold,
            )
            head([-0.091, 1.628, 0.01], [0.016, 0.012, 0.01], gold)
        else:
            for s in [-1, 1]:
                for i in range(9):
                    head(
                        [s * 0.078, 1.548 + i * 0.003, 0.055 - 0.011 * i],
                        0.0038,
                        gold,
                        5,
                    )
                head(
                    [s * 0.083, 1.556, 0.047],
                    [0.007, 0.012, 0.012],
                    [0.83, 0.782, 0.65],
                )
        # Flowing locks rooted in the moving head, pushed behind the shoulders.
        a = np.linspace(0.82, 2 * pi - 0.82, 100)[None, :]
        r = np.linspace(0, 1, 22)[:, None]
        swish = np.sin(4.7 * self.time + 2.1 * a + 3.2 * r)
        radius = (
            0.068 + 0.017 * np.sin(r * 2.5) + 0.004 * np.sin(26 * a + 3 * r) + 0.018 * r
        )
        hair = np.stack(
            (
                radius * np.sin(a) + (0.043 * swish + 0.074) * r * r,
                1.579 - (0.524 if blue else 0.394) * r + 0.022 * r * np.sin(13 * a),
                0.034 + 0.096 * np.cos(a) - r**1.3 * (0.246 + 0.033 * swish),
            ),
            axis=-1,
        )
        self.panel(hair @ h[0].T + h[1], ink, False)
        # Temple strands and swept crown.
        for side in [-1, 1]:
            for i in range(16):
                u = np.linspace(0, 1, 13)[:, None]
                a = np.linspace(-1, 1, 4)[None, :]
                width = (
                    0.043 + 0.0019 * i + 0.021 * np.sin(pi * u) + 0.0018 * a * (1.2 - u)
                )
                strand = np.stack(
                    (
                        side * width
                        + 0.020 * u * u * np.sin(self.time * 4 + i * 0.52 + u * 4),
                        1.575 - u * (0.16 + 0.009 * i + 0.03 * sin(i)) + 0.002 * a,
                        0.111 - 0.042 * u - 0.004 * i + 0.004 * np.sin(6 * u) + 0 * a,
                    ),
                    -1,
                )
                self.panel(strand @ h[0].T + h[1], ink, False)
        self.wrap(
            chest,
            [
                (0.993, 0.16, 0.134, 0.036),
                (1.055, 0.167, 0.14, 0.032),
                (1.164, 0.183, 0.151, 0.031),
                (1.25, 0.201, 0.145, 0.028),
                (1.303, 0.202, 0.128, 0.021),
                (1.361, 0.088, 0.099, 0.02),
            ],
            fabric,
            0.027,
        )
        # Bound shoulder cloth with fine pleats.
        for side in [-1, 1] if blue else [1]:
            a = np.linspace(-1, 1, 24)[None, :]
            r = np.linspace(0, 1, 28)[:, None]
            grid = np.stack(
                (
                    side
                    * (0.16 - 0.046 * r + 0.047 * a + 0.012 * np.sin(5 * a + r * 2)),
                    1.346 - r * 0.37 - 0.008 * a,
                    0.052
                    + 0.11 * (1 - np.exp(-r * 12))
                    + 0.021 * np.cos(12 * a + r * 2),
                ),
                axis=-1,
            )
            self.panel(grid @ chest[0].T + chest[1], fabric, False)
        # Crossed placket and raised brocade edging.
        for side in [-1, 1]:
            r = np.linspace(0, 1, 18)[:, None]
            a = np.linspace(-1, 1, 8)[None, :]
            xx = side * (0.086 - 0.199 * r) + a * 0.026
            yy = 1.353 - 0.338 * r + side * 0.008 * a
            zz = (
                0.029
                + (0.111 + 0.064 * np.sin(2.22 * r) ** 0.55)
                * np.sqrt(np.maximum(0.1, 1 - (xx / 0.203) ** 2))
                + 0.006 * side
            )
            grid = np.stack((xx, yy, zz), -1) @ chest[0].T + chest[1]
            self.panel(grid, metal, False)
        self.wrap(
            chest,
            [
                (0.95, 0.179, 0.153, 0.04),
                (0.998, 0.184, 0.155, 0.04),
                (1.035, 0.177, 0.154, 0.04),
            ],
            metal,
            0.008,
        )
        # Skirt moves with the hips, not a world-aligned cylinder.
        levels = np.linspace(0.16 + max(0, -c.get("y", 0)), 1.0, 24)
        fabric_profile = [
            (
                y,
                0.277 - 0.1 * (y - 0.22) / 0.757,
                0.256 - 0.09 * (y - 0.22) / 0.757 + 0.1 * max(0, -c.get("y", 0)),
                0.058 + 0.11 * max(0, -c.get("y", 0)),
            )
            for y in levels
        ]
        self.wrap(
            belt,
            fabric_profile,
            fabric,
            0.047,
            (0.048 * np.sin(4 * self.time + levels * 5) + 0.072)[:, None]
            * (1 - levels[:, None]) ** 2,
        )
        for i in range(27):
            a = i * pi / 26
            p = [0.1 * cos(a), 1.35 - 0.156 * sin(a), 0.09 + 0.12 * sin(a)]
            self.ell(point(chest, p), 0.0072, gold, n=4)
        for y, z in [(1.166, 0.213), (0.983, 0.205)]:
            self.ell(point(chest, [0, y, z]), [0.035, 0.037, 0.011], gold, chest[0])
            self.ell(
                point(chest, [0, y, z + 0.011]),
                [0.022, 0.023, 0.006],
                fabric[1:] + [0.12],
                chest[0],
            )


def funnel(stage, t):
    """Converging spirals: steepening depth, drifting spray and sediment."""
    r, a = np.mgrid[0.035:2.6:78j, 0 : 2 * pi : 145j]
    a = a[:, :-1]
    r = r[:, :-1]
    phase = 4 * a - 6 * np.log(r + 0.25) - t * 5 / (r + 0.56)
    y = (
        0.73
        - 0.94 * np.exp(-3.44 * r)
        + 0.04 * np.sin(phase)
        + 0.017 * np.sin(phase * 2.62 + 12 * r)
    )
    grid = np.stack([0.27 + r * np.cos(a), y, r * np.sin(a)], -1)
    geo = grid.reshape(-1, 3)
    uv = np.stack([r, np.sin(a) * 0 + t * 0 + a, t + 0 * a], -1)
    stage.mesh(geo, surface(grid), [-2, 0, 0], rest=uv.reshape(-1, 3))
    for i in range(82):
        radial = 0.42 + 1.43 * ((i * 0.173 - t * 0.33) % 1)
        theta = i * 2.42 + t * 3.7 / (radial + 0.45)
        center = [
            0.27 + radial * cos(theta),
            0.738 + 0.08 * sin(3 * theta + radial),
            radial * sin(theta),
        ]
        stage.ell(
            center,
            [0.016 + 0.012 * sin(i), 0.008, 0.01],
            [0.79, 0.72, 0.63],
            angles(0, -theta * 57.3 + 90),
            3,
        )
