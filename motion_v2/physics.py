"""Stateful 24 Hz preview physics. One advance per output frame."""

from stage import *
from math import sin
from movement import ease


class Dynamics:
    def __init__(self):
        self.chains = {}
        self.rng = np.random.default_rng(514)
        self.rocks = []
        self.splashes = []

    def ribbon(self, s, pose, anchor, length, width, name, color, t, wind):
        # Damped Verlet integration. Project distance constraints out from the pin.
        count = 12
        rest = length / (count - 1)
        right = pose[0][:, 0]
        back = -pose[0][:, 2]
        pin = point(pose, anchor)
        if name not in self.chains:
            start = pin - np.arange(count)[:, None] * I[1] * rest
            self.chains[name] = start, start.copy()
        p, last = self.chains[name]
        gust = right * (wind * (0.73 + 0.38 * sin(t * 5 + length))) + back * (
            1.8 + wind * 0.5
        )
        q = p + 0.72 * (p - last) + (gust - 9.81 * I[1]) / 576
        q[0] = pin
        for i in range(1, count):
            v = q[i] - q[i - 1]
            q[i] = q[i - 1] + unit(v) * rest
            q[i, 1] = max(0.01, min(q[i, 1], pin[1] - i * rest * 0.43))
            # Keep ribbons behind the body and clear of the neck.
            q[i] += back * max(0, min(i * 0.016, 0.067) - (q[i] - pin) @ back)
        self.chains[name] = q, p
        a = np.linspace(-1, 1, 7)
        r = np.linspace(0, 1, count)
        grid = q[:, None, :] + width * (1 - r[:, None, None] * 0.35) * (
            a[None, :, None] * right
            + 0.085 * np.cos(a[None, :, None] * 8 + r[:, None, None] * 3 + t * 5) * back
        )
        s.mesh(grid.reshape(-1, 3), surface(grid, False), color)

    def costume(self, s, pose, t, wind=4, blue=False):
        for side in [-1, 1]:
            self.ribbon(
                s,
                pose["head"],
                [side * 0.041, 1.583, -0.06],
                0.47 if blue else 0.32,
                0.045,
                "hair" + str(side),
                [0.069, 0.049, 0.06],
                t,
                wind,
            )
            self.ribbon(
                s,
                pose["spine-3"],
                [side * 0.077, 1.30, -0.08],
                0.92,
                0.094,
                "cape" + str(side),
                [0.05, 0.26, 0.34] if blue else [0.12, 0.28, 0.19],
                t,
                wind,
            )

    def storm(self, s, t, wet=True):
        level = 0.04 + 0.34 * ease((t - 1) / 4) - 0.22 * ease((t - 7) / 3)

        def wave(x, z):
            return (
                level
                + 0.046 * np.sin(5 * z - t * 5.6 + x)
                + 0.033 * np.cos(x * 8 - t * 3 + z * 4)
                + 0.011 * np.sin(z * 18 + t * 9)
            )

        if wet:
            z, x = np.mgrid[-5:4:86j, -5:5:100j]
            grid = np.stack([x, wave(x, z), z], -1)
            # +Y normals on upper surface.
            faces = surface(grid, False)[:, ::-1]
            vertices = grid.reshape(-1, 3)
            c = np.zeros_like(vertices)
            c[:, 0] = vertices[:, 1] - level
            c[:, 2] = -1
            s.mesh(vertices, faces, c, rest=[0, t, 0])
        if int(round(t * 24)) % 5 == 0:
            side = self.rng.choice([-1, 1])
            self.rocks.append(
                (
                    np.array(
                        [
                            side * self.rng.uniform(0.55, 1.6),
                            2.52,
                            self.rng.uniform(-1, 0.43),
                        ]
                    ),
                    np.array([0.48 * side, -0.15, 0.14]),
                    self.rng.uniform(0.04, 0.136),
                )
            )
        for pos, vel, r in self.rocks:
            prev = pos.copy()
            vel[1] -= 9.81 / 24
            pos += vel / 24
            boundary = wave(pos[0], pos[2]) if wet else -0.1
            if prev[1] - r > boundary >= pos[1] - r:
                vel *= 0.56
                for _ in range(9):
                    self.splashes.append(
                        (
                            pos.copy(),
                            self.rng.uniform([-1.1, 1.15, -0.8], [1.1, 2.8, 0.8]),
                        )
                    )
            if pos[1] < r:
                pos[1] = r
                vel[1] = abs(vel[1]) * 0.37
                vel[[0, 2]] *= 0.65
            s.ell(
                pos,
                np.array([1.1, 1, 0.94]) * r,
                [0.29, 0.24, 0.19],
                angles(0, 35 * pos[0], vel[1] * 23),
                4,
            )
        self.splashes = [
            (p, v) for p, v in self.splashes if p[1] >= level - 0.07 or v[1] > 0
        ]
        for pos, vel in self.splashes:
            vel[1] -= 9.81 / 24
            pos += vel / 24
            s.ell(pos, [0.012, 0.031, 0.012], [0.78, 0.9, 0.95], n=3)
