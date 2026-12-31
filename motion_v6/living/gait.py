"""Walking: recordings joined and set on their feet again.

V4 locks each foot of one recording to the floor. Two recordings joined, or a
recording stretched to another man, need it done afresh: contact is read from the
heel and the ball of the foot in the coordinates of the floor, the part that
carries weight stays on its spot (heel first, then the ball while the heel
rises), the correction fades out while the foot is in the air, and the leg is
solved again with its own bone lengths."""

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial.transform import Rotation as Rot

from . import VERSION, measure  # noqa: F401  (VERSION puts V4 on the path)

UP = np.array([0, 1.0, 0])


# V5 walks by 100STYLE's "Proud": there hips and chest turn as one block (+0.86) and
# the hands come a third of a second late. CMU 82-08 is a man who stands, sets off
# and walks straight: hands against feet -0.79, hips and chest apart (+0.12).
WALK = ("cmu-82-08", 9.22)


def _tools():
    from clips import JOINTS, PARENT, load
    from retarget import FWD, Motion, basis, bind_frames, finish, unit
    from skeleton import J, PIVOT

    return dict(JOINTS=JOINTS, PARENT=PARENT, load=load, FWD=FWD, Motion=Motion, basis=basis, bind=bind_frames, finish=finish, unit=unit, J=J, PIVOT=PIVOT)


def local(m, T):
    return {k: (m.rot[k] if k == "pelvis" else np.einsum("nji,njk->nik", m.rot[T["PARENT"][k]], m.rot[k])) for k in T["JOINTS"]}


def build(fps, rot, root, T, planted=None):
    """Local rotations and a path of the hips -> a V4 Motion."""
    R, P = {"pelvis": rot["pelvis"]}, {"pelvis": root}
    for k, p in T["PARENT"].items():
        R[k] = R[p] @ rot[k]
        P[k] = P[p] + np.einsum("nij,j->ni", R[p], T["PIVOT"][k] - T["PIVOT"][p])
    T["finish"](R, P)
    n = len(root)
    return T["Motion"](fps, R, P, planted or dict(l=np.zeros(n, bool), r=np.zeros(n, bool)), {})


def _fade(x0, v0, t, T):
    u = np.clip(t / T, 0, 1)[(...,) + (None,) * np.ndim(x0)]
    return x0 * (1 - 10 * u ** 3 + 15 * u ** 4 - 6 * u ** 5) + v0 * (u - 6 * u ** 3 + 8 * u ** 4 - 3 * u ** 5) * T


def join(a, i, b, j, seconds=0.5):
    """Pictures of `a` up to i, then `b` from j on. b is turned and set down where a
    is; what still differs dies away smoothly, and nobody is two men for a while."""
    T = _tools()
    fps, dt = a.fps, 1 / a.fps
    assert a.fps == b.fps
    way = lambda m, k: np.arctan2(*(m.rot["pelvis"][k] @ T["FWD"])[[0, 2]])
    q = Rot.from_rotvec((way(a, i) - way(b, j)) * UP).as_matrix()
    la, lb = local(a, T), local(b, T)
    root = (b.pos["pelvis"][j:] - b.pos["pelvis"][j] * [1, 0, 1]) @ q.T + a.pos["pelvis"][i] * [1, 0, 1]
    t = np.arange(len(root)) * dt
    va, vb = (a.pos["pelvis"][i] - a.pos["pelvis"][i - 1]) / dt, (root[1] - root[0]) / dt
    root = root + _fade(a.pos["pelvis"][i] - root[0], va - vb, t, seconds)
    rot = {}
    for k in T["JOINTS"]:
        y = lb[k][j:].copy()
        if k == "pelvis":
            y = q @ y
        rel = lambda u, v: Rot.from_matrix(u @ v.T).as_rotvec()
        x0 = rel(la[k][i], y[0])
        prev = rel(la[k][i - 1], y[0] @ (y[1].T @ y[0]))
        off = _fade(x0, (x0 - prev) / dt, t, seconds)
        on = t < seconds
        y[on] = Rot.from_rotvec(off[on]).as_matrix() @ y[on]
        rot[k] = np.concatenate([la[k][:i], y])
    plant = {s: np.concatenate([a.planted[s][:i], b.planted[s][j:]]) for s in "lr"}
    return build(fps, rot, np.concatenate([a.pos["pelvis"][:i], root]), T, plant)


ARMS = ("shoulder", "elbow", "hand")


def phase(m):
    """How well the arms go against the legs, and how late they are.
    -> (correlation now, best correlation, seconds the hands come late)
    A person who walks shows -0.65 to -0.85 (three CMU recordings)."""
    go = gaussian_filter1d(np.gradient(m.pos["pelvis"], axis=0) * [1, 0, 1], 0.4 * m.fps, axis=0, mode="nearest")
    go = go / (np.linalg.norm(go, axis=1, keepdims=True) + 1e-9)
    d = lambda k: (lambda v: v - v.mean())(np.sum((m.pos["l-" + k] - m.pos["r-" + k]) * go, 1))
    h, k = d("hand"), d("ankle")
    top = round(0.36 * m.fps)
    r = [(float(np.corrcoef(h[max(0, q):len(h) + min(0, q)], k[max(0, -q):len(k) + min(0, -q)])[0, 1]), q) for q in range(-top, top + 1)]
    best = min(r)
    return float(np.corrcoef(h, k)[0, 1]), best[0], best[1] / m.fps


def counter(m):
    """Do hips and chest turn as one block (+1) or against each other (-1)? The way
    he is heading is taken out first."""
    def yaw(k):
        y = np.unwrap(np.arctan2(*(m.rot[k] @ np.array([0, 0, 1.0]))[:, [0, 2]].T))
        return y - gaussian_filter1d(y, 0.55 * m.fps)

    return float(np.corrcoef(yaw("pelvis"), yaw("spine-3"))[0, 1])


def in_step(m, lead=0.06):
    """Bring late arms back into step with the legs. The arms are still the recorded
    ones, joint by joint; only their clock is set, so that a hand goes forward with
    the other foot, `lead` seconds before it as in the recordings that are sound."""
    T = _tools()
    now, best, late = phase(m)
    if now < -0.60 or best > -0.55:
        return m, 0.0
    q, by = local(m, T), late + lead
    t = np.arange(len(m))
    at = np.clip(t + by * m.fps, 0, len(m) - 1)
    i = np.minimum(at.astype(int), len(m) - 2)
    u = (at - i)[:, None]
    for s in "lr":
        for k in ARMS:
            r = Rot.from_matrix(q[f"{s}-{k}"])
            step = (r[i].inv() * r[i + 1]).as_rotvec()
            q[f"{s}-{k}"] = (r[i] * Rot.from_rotvec(step * u)).as_matrix()
    return build(m.fps, q, m.pos["pelvis"], T, m.planted), by


def cut(m, start, end):
    T = _tools()
    a, b = round(start * m.fps), round(end * m.fps)
    return T["Motion"](m.fps, {k: v[a:b] for k, v in m.rot.items()}, {k: v[a:b] for k, v in m.pos.items()}, {k: v[a:b] for k, v in m.planted.items()}, {})


def soles(m, T=None):
    """Heel and ball of both feet on the floor, metres."""
    PV = (T or _tools())["PIVOT"]
    out = {}
    for s in "lr":
        R, p = m.rot[s + "-ankle"], m.pos[s + "-ankle"]
        heel = np.array([PV[s + "-ankle"][0], 0.0, -0.045]) - PV[s + "-ankle"]
        ball = PV[s + "-toe"] * [1, 0, 1] - PV[s + "-ankle"]
        out[s] = (p + R @ heel, p + R @ ball)
    return out


ABOVE = ("ribs", "spine-3", "l-clavicle", "r-clavicle", "l-shoulder", "r-shoulder", "l-elbow", "r-elbow", "l-hand", "r-hand")


def against(hips, chest, calm, much=0.70):
    """What to turn the chest by so that it goes against the hips, as it does in anybody who walks
    at ease; the one who was recorded walking proudly carries both round like a chest of drawers.
    Only what the chest does along with the hips, there and then, is turned over. What it does by
    itself stays, and where the hips are still nothing is done."""
    along = calm(hips * chest, 0.5) / (calm(hips * hips, 0.5) + np.radians(0.8) ** 2)
    return -np.clip(along + much, 0, 1.4) * calm(hips, 0.05)  # no more: to look over a shoulder is not walking


def stand(m, shift=1.0, twist=1.0, sync=True):
    """Set a motion on its feet. sync: arms against legs, see in_step. shift > 1 brings the hips further over the leg that
    carries, twist > 1 lets hips and shoulders turn more against each other."""
    T = _tools()
    if sync:
        m, _ = in_step(m)
    PV, unit, basis, bind = T["PIVOT"], T["unit"], T["basis"], T["bind"]()
    n, fps = len(m), m.fps
    R = {k: v.copy() for k, v in m.rot.items()}
    P = {k: v.copy() for k, v in m.pos.items()}
    calm = lambda x, s: gaussian_filter1d(x, s * fps, axis=0, mode="nearest")
    feet = soles(m, T)
    touch = {s: measure.phases(*feet[s], fps) for s in "lr"}
    if twist != 1.0:  # about the upright, around what is usual over a whole step
        yaw = lambda k: np.unwrap(np.arctan2(*(R[k] @ T["FWD"])[:, [0, 2]].T))
        q = Rot.from_rotvec(against(*(y - calm(y, 0.45) for y in (yaw("pelvis"), yaw("spine-3"))), calm)[:, None] * UP).as_matrix()
        for o in ABOVE:
            R[o] = q @ R[o]
        for k, others in (("pelvis", ("pelvis",)), ("spine-3", ABOVE)):
            y = yaw(k)
            q = Rot.from_rotvec(((twist - 1) * (y - calm(y, 0.45)))[:, None] * UP).as_matrix()
            for o in others:
                R[o] = q @ R[o]
    if shift != 1.0:
        mid = calm(P["pelvis"], 0.45)
        P["pelvis"] = mid + (P["pelvis"] - mid) * [shift, 1, 1 if shift == 1 else 1] if abs(np.ptp(P["pelvis"][:, 2])) > abs(np.ptp(P["pelvis"][:, 0])) else mid + (P["pelvis"] - mid) * [1, 1, shift]
    ankle = {}
    for s in "lr":
        raw = m.pos[s + "-ankle"]
        c = touch[s]
        # A sole that lies flat does not turn on the floor either.
        way = R[s + "-ankle"] @ T["FWD"]
        yaw = np.unwrap(np.arctan2(way[:, 0], way[:, 2]))
        turn, flat = np.zeros(n), measure.runs(c["any"], 2)
        for k, (a, b) in enumerate(flat):
            lie = np.arange(a, b)[c["flat"][a:b]]
            to = np.median(yaw[lie]) if len(lie) else np.median(yaw[a:b])
            turn[a:b] = to - yaw[a:b]
            z = flat[k + 1][0] if k + 1 < len(flat) else n
            nxt = 0.0
            if k + 1 < len(flat):
                lie = np.arange(*flat[k + 1])[c["flat"][slice(*flat[k + 1])]]
                nxt = (np.median(yaw[lie]) if len(lie) else yaw[z]) - yaw[z]
            u = (np.arange(b, z) - b + 1) / max(1, z - b)
            turn[b:z] = turn[b - 1] * (1 - u ** 2 * (3 - 2 * u)) + nxt * u ** 2 * (3 - 2 * u)
        if flat:
            turn[:flat[0][0]] = turn[flat[0][0]]
        q = Rot.from_rotvec(turn[:, None] * UP).as_matrix()
        R[s + "-ankle"], R[s + "-toe"] = q @ R[s + "-ankle"], q @ R[s + "-toe"]
        heel, ball = (np.einsum("nij,nj->ni", q, v - raw) for v in feet[s])
        fix, spans = np.zeros((n, 3)), []
        for a, b in measure.runs(c["any"], 2):
            k = np.arange(a, b)
            # The lower end of the sole is the pivot; while the heel rises it is the ball.
            w = 1 / (1 + np.exp((ball[k, 1] - heel[k, 1]) / 0.006))[:, None]
            v = np.zeros((len(k), 3))
            v[1:] = (1 - w[1:]) * np.diff((raw + heel)[k], axis=0) + w[1:] * np.diff((raw + ball)[k], axis=0)
            drift = np.cumsum(v, 0)
            f = -(drift - drift.mean(0)) * [1, 0, 1]
            fix[k] = f
            spans.append((a, b, f[0], f[-1]))
        for (a, b, _, last), nxt in zip(spans, spans[1:] + [None]):  # in the air the correction passes from one step to the next
            z = n if nxt is None else nxt[0]
            to = last if nxt is None else nxt[2]
            u = (np.arange(b, z) - b + 1) / max(1, z - b)
            u = (u ** 3 * (10 - 15 * u + 6 * u * u))[:, None]
            fix[b:z] = last * (1 - u) + to * u
        if spans:
            fix[:spans[0][0]] = spans[0][2]
        ankle[s] = raw + fix
        low = np.minimum((ankle[s] + heel)[:, 1], (ankle[s] + ball)[:, 1])
        ankle[s] = ankle[s] + np.maximum(0, -low)[:, None] * UP
    up, lo = (np.linalg.norm(PV["l" + a] - PV["l" + b]) for a, b in (("-knee", "-upper-leg"), ("-ankle", "-knee")))
    drop = np.zeros(n)
    for s in "lr":
        d = P["pelvis"] + R["pelvis"] @ (PV[s + "-upper-leg"] - PV["pelvis"]) - ankle[s]
        drop = np.maximum(drop, d[:, 1] - np.sqrt(np.maximum(0, (0.9965 * (up + lo)) ** 2 - d[:, 0] ** 2 - d[:, 2] ** 2)))
    k = max(3, round(0.18 * fps)) | 1
    P["pelvis"] = P["pelvis"] - gaussian_filter1d(maximum_filter1d(np.maximum(drop, 0), k), k / 4)[:, None] * UP
    child = lambda k, p: P[p] + np.einsum("nij,j->ni", R[p], PV[k] - PV[p])
    for k, p in T["PARENT"].items():
        if not k.endswith(("-knee", "-ankle", "-toe", "-upper-leg")):
            P[k] = child(k, p)
    for s in "lr":
        h = child(s + "-upper-leg", "pelvis")
        d = ankle[s] - h
        length = np.linalg.norm(d, axis=1).clip(abs(up - lo) + 1e-4, up + lo - 1e-5)
        axis = unit(d)
        pole = R[s + "-upper-leg"] @ T["FWD"] + 0.35 * (R[s + "-ankle"] @ T["FWD"])
        pole = unit(pole - np.sum(pole * axis, 1, keepdims=True) * axis)
        along = (up ** 2 - lo ** 2 + length ** 2) / (2 * length)
        knee = h + axis * along[:, None] + pole * np.sqrt(np.maximum(0, up ** 2 - along ** 2))[:, None]
        R[s + "-upper-leg"] = basis(knee - h, pole) @ bind[s + "-upper-leg"].T
        R[s + "-knee"] = basis(h + axis * length[:, None] - knee, pole) @ bind[s + "-knee"].T
        P[s + "-upper-leg"], P[s + "-knee"], P[s + "-ankle"] = h, knee, h + axis * length[:, None]
        P[s + "-toe"] = child(s + "-toe", s + "-ankle")
    T["finish"](R, P)
    out = T["Motion"](fps, R, P, {s: touch[s]["any"] for s in "lr"}, {})
    out.report["touch"] = touch
    return out


def upright(m, limit=2.5, head=3.0):
    """A man coming to rest leans over the standing leg by two or three degrees, not by
    eight. What the recording leans beyond that is taken out above the hips, a third in
    each part of the spine, so hips, legs and feet stay where they were recorded; the
    neck then keeps the head as level as it was. Side lean only: bowing is acting."""
    T = _tools()
    n = len(m.pos["pelvis"])
    F = np.stack([(m.rot["pelvis"][i] @ T["FWD"]) * [1, 0, 1] for i in range(n)])
    F /= np.linalg.norm(F, axis=1, keepdims=True)
    S = np.cross(UP, F)
    over = lambda x, lim: gaussian_filter1d(x - np.clip(x, -lim, lim), 0.12 * m.fps, mode="nearest")
    lean = lambda v: np.degrees(np.arctan2((v * S).sum(1), (v * UP).sum(1)))
    roll = lambda e: Rot.from_rotvec(np.radians(e)[:, None] * np.asarray(T["FWD"], float)).as_matrix()
    loc = local(m, T)
    spine = [k for k in ("waist", "ribs", "spine-3") if k in loc]
    out = m
    for _ in range(4):  # rolling the ribs moves the neck less than rolling the waist
        e = over(lean(out.pos["neck"] - out.pos["pelvis"]), limit)
        for k in spine:
            loc[k] = roll(e / len(spine)) @ loc[k]
        out = build(m.fps, loc, m.pos["pelvis"], T, m.planted)
    up = lambda q: np.einsum("nij,j->ni", q.rot["head"] if "head" in q.rot else q.rot["neck"], UP)
    h = over(lean(up(out)) - np.clip(lean(up(m)), -head, head), 0.0)
    loc["neck"] = roll(h) @ loc["neck"]
    return build(m.fps, loc, m.pos["pelvis"], T, m.planted)


def ahead(m, most=8.0):
    """He looks where he goes. Before he sets off the recorded person looks over his left shoulder,
    having come to rest over his right one: seen from behind that is a profile, and all there is of
    his head is a photograph from behind. The painter, asked for a man like that, moved the head to
    where it belongs, and so he had two. His head goes with the chest, slowly; of the glance the
    first few degrees are left. The neck shares in it."""
    T = _tools()
    n = len(m.pos["pelvis"])
    way = lambda k: np.unwrap(np.arctan2(*np.stack([m.rot[k][i] @ T["FWD"] for i in range(n)])[:, [0, 2]].T))
    chest, neck, head = way("spine-3"), way("neck"), way("head")
    wrap = lambda q: (q + np.pi) % (2 * np.pi) - np.pi
    slow = lambda q, s: gaussian_filter1d(q, s * m.fps, mode="nearest")
    lim = np.radians(most)
    go = slow(chest, 0.35) + lim * np.tanh(slow(wrap(head - chest), 0.20) / (4 * lim))
    about = lambda q: Rot.from_rotvec(q[:, None] * UP).as_matrix()
    N = about(wrap(chest + 0.5 * wrap(go - chest) - neck)) @ m.rot["neck"]
    H = about(wrap(go - head)) @ m.rot["head"]
    loc = local(m, T)
    loc["neck"] = np.einsum("nji,njk->nik", m.rot[T["PARENT"]["neck"]], N)
    loc["head"] = np.einsum("nji,njk->nik", N, H)
    return build(m.fps, loc, m.pos["pelvis"], T, m.planted)


def step_and_stop(seconds=6.0, wait=1.25):
    """T02: he stands, takes three steps, stops and settles. A person of the CMU
    recordings sets off, a person of 100STYLE arrives and goes on standing."""
    T = _tools()
    a, b, c = T["load"]("cmu-82-08"), T["load"]("st-di-rung"), T["load"]("100s-dung-tho")
    go = 8.93  # the right foot leaves the floor
    m = join(cut(a, go - wait, 9.72), round((9.55 - go + wait) * a.fps), b, round(5.16 * b.fps), 0.45)  # right foot has landed, the left one leaves
    end = len(m) - 5
    m = join(m, end, c, round(2.0 * c.fps), 0.8)
    m = ahead(upright(cut(m, 0, seconds + 0.6)))
    m = stand(m, sync=False)
    return stand(m, shift=1.10, twist=1.10, sync=False)
