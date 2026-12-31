"""A long robe as real cloth: masses, threads that refuse to stretch, legs that
push it out, air that holds it back. Driven by a V4 motion capture."""

import numpy as np

G = np.array([0, -9.81, 0])


def _colour(pairs, n):
    """Split constraints into groups that share no mass, so each solves at once."""
    groups, used = [], []
    for k, (a, b) in enumerate(pairs):
        for g, u in zip(groups, used):
            if not (u[a] or u[b]):
                g.append(k), u.__setitem__(a, True), u.__setitem__(b, True)
                break
        else:
            u = np.zeros(n, bool)
            u[a] = u[b] = True
            groups.append([k]), used.append(u)
    return [np.array(g) for g in groups]


class Sheet:
    """rows x cols masses, closed around the columns."""

    def __init__(self, rest, pinned, closed=True, bend=0.25):
        self.rows, self.cols = rest.shape[:2]
        self.x = rest.reshape(-1, 3).copy()
        self.p = self.x.copy()
        self.pin = pinned.reshape(-1)
        at = lambda r, c: r * self.cols + c % self.cols
        pairs, stiff = [], []
        for r in range(self.rows):
            for c in range(self.cols):
                last = not closed and c == self.cols - 1
                if not last:
                    pairs.append((at(r, c), at(r, c + 1))), stiff.append(1)
                if r + 1 < self.rows:
                    pairs.append((at(r, c), at(r + 1, c))), stiff.append(1)
                    if not last:
                        pairs.append((at(r, c), at(r + 1, c + 1))), stiff.append(0.35)
                    if closed or c > 0:
                        pairs.append((at(r, c), at(r + 1, c - 1))), stiff.append(0.35)
                if r + 2 < self.rows:
                    pairs.append((at(r, c), at(r + 2, c))), stiff.append(bend)
                if closed or c + 2 < self.cols:
                    pairs.append((at(r, c), at(r, c + 2))), stiff.append(bend)
        pairs = np.array(pairs)
        self.len = np.linalg.norm(self.x[pairs[:, 0]] - self.x[pairs[:, 1]], axis=1)
        self.groups = [(pairs[g, 0], pairs[g, 1], self.len[g], np.array(stiff)[g]) for g in _colour(pairs, len(self.x))]
        a = np.arange(self.rows - 1)[:, None] * self.cols
        c = np.arange(self.cols if closed else self.cols - 1)[None]
        q = [a + c, a + (c + 1) % self.cols, a + self.cols + c, a + self.cols + (c + 1) % self.cols]
        q = [v.reshape(-1) for v in q]
        self.tri = np.concatenate([np.stack([q[0], q[2], q[1]], 1), np.stack([q[1], q[2], q[3]], 1)])

    def step(self, target, bodies, dt, drag=1.6, rounds=6, wind=None):
        """target: where pinned masses must be. bodies: capsules (a, b, ra, rb)."""
        v = (self.x - self.p) / dt
        air = 0 if wind is None else wind
        acc = G - drag * (v - air)
        new = self.x + (v + acc * dt) * dt
        self.p = self.x.copy()
        w = (~self.pin).astype(float)
        new[self.pin] = target[self.pin]
        for _ in range(rounds):
            for a, b, rest, k in self.groups:
                d = new[b] - new[a]
                n = np.linalg.norm(d, axis=1) + 1e-9
                s = w[a] + w[b]
                f = np.where(s > 0, k * (n - rest) / n / np.maximum(s, 1e-9), 0)[:, None] * d
                new[a] += f * w[a][:, None]
                new[b] -= f * w[b][:, None]
            for a, b, ra, rb in bodies:
                ab = b - a
                u = np.clip((new - a) @ ab / (ab @ ab + 1e-9), 0, 1)
                c = a + u[:, None] * ab
                r = ra + (rb - ra) * u
                d = new - c
                n = np.linalg.norm(d, axis=1) + 1e-9
                hit = (n < r) & ~self.pin
                new[hit] = c[hit] + d[hit] / n[hit, None] * r[hit, None]
                self.p[hit] += 0.25 * (new[hit] - self.p[hit]) * 0.3  # a little friction
            low = (new[:, 1] < 0.012) & ~self.pin
            new[low, 1] = 0.012
        self.x = new
        return new
