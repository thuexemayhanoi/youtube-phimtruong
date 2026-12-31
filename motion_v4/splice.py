"""Join recordings without a visible seam.

Search both takes for the pair of frames whose poses and velocities agree best,
turn and slide the second take onto the first, then let the remaining difference
die away as a C2 curve (inertialized blend) instead of cross-fading two bodies.
Run it on raw takes: ground contacts are locked afterwards over the whole result."""

import numpy as np
from scipy.spatial.transform import Rotation as Rot

from bvh import Take
from retarget import FWD, UP

WATCH = ("Hips", "Chest4", "Head", "LeftWrist", "RightWrist", "LeftKnee", "RightKnee",
         "LeftAnkle", "RightAnkle", "LeftToe", "RightToe")


def features(take, names=WATCH):
    """Positions and velocities in the body's own ground frame."""
    f = take.rot[:, 0] @ FWD
    yaw = np.arctan2(f[:, 0], f[:, 2])
    q = Rot.from_rotvec(-yaw[:, None] * UP).as_matrix()
    idx = [take.index(n) for n in names]
    p = take.pos[:, idx] - (take.pos[:, :1] * [1, 0, 1])
    v = np.gradient(take.pos[:, idx], 1 / take.fps, axis=0)
    local = lambda x: np.einsum("nij,nkj->nki", q, x)
    return np.concatenate([local(p), 0.16 * local(v)], -1).reshape(len(take), -1), yaw


def best(a, b, range_a, range_b, step=2):
    fa, _ = features(a)
    fb, _ = features(b)
    ia = np.arange(round(range_a[0] * a.fps), round(range_a[1] * a.fps), step)
    ib = np.arange(round(range_b[0] * b.fps), round(range_b[1] * b.fps), step)
    d = ((fa[ia, None] - fb[None, ib]) ** 2).sum(-1)
    i, j = np.unravel_index(d.argmin(), d.shape)
    return int(ia[i]), int(ib[j]), float(np.sqrt(d[i, j] / len(WATCH)))


def settle(x0, v0, t, T):
    """Quintic from offset x0, velocity v0 to rest at T, with no jump in speed."""
    u = np.clip(t / T, 0, 1)[(...,) + (None,) * np.ndim(x0)]
    a = 1 - 10 * u**3 + 15 * u**4 - 6 * u**5
    b = (u - 6 * u**3 + 8 * u**4 - 3 * u**5) * T
    return x0 * a + v0 * b


def join(a, i, b, j, seconds=0.45):
    """Frames of `a` up to i, continued by `b` from j."""
    fps, dt = a.fps, 1 / a.fps
    if b.fps != fps or a.names != b.names:
        raise ValueError("Takes must share skeleton and rate")
    f = lambda t, k: np.arctan2(*(t.rot[k, 0] @ FWD)[[0, 2]])
    q = Rot.from_rotvec((f(a, i) - f(b, j)) * UP).as_matrix()
    root = (b.root[j:] - b.root[j] * [1, 0, 1]) @ q.T + a.root[i] * [1, 0, 1]
    local = b.local[j:].copy()
    local[:, 0] = q @ local[:, 0]
    t = np.arange(len(root)) * dt
    va = (a.root[i] - a.root[i - 1]) / dt
    vb = (root[1] - root[0]) / dt
    root = root + settle(a.root[i] - root[0], va - vb, t, seconds)
    for k in range(local.shape[1]):
        rel = lambda x, y: Rot.from_matrix(x @ y.T).as_rotvec()
        x0 = rel(a.local[i, k], local[0, k])
        prev = rel(a.local[i - 1, k], local[0, k] @ (local[1, k].T @ local[0, k]))
        off = settle(x0, (x0 - prev) / dt, t, seconds)
        m = t < seconds
        local[m, k] = Rot.from_rotvec(off[m]).as_matrix() @ local[m, k]
    return Take(a.names, a.parents, a.offsets, fps,
                np.concatenate([a.root[:i], root]), np.concatenate([a.local[:i], local])).solve()
