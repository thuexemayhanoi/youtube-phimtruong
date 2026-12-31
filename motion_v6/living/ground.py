"""The floor follows his feet, not his feet the floor.

First V6 held the painter to the staging, so that every boot stood where it had been staged.
The boots stood, and the man was gone: no hands, sleeves like pipes, a skirt like a board.
Then the painter was free, and his man was cut out and hung in a hall of ours. The floor went
with the boots, but a dark robe before a dark hall cannot be cut out cleanly: hem, hand and
toe came and went, and the hall was a poor one beside his. Judges who did not know which was
which put V5 above both.

V5's painter had been free and his picture had stayed whole. He gives the actor longer legs
than the staging has, so his boots come down nearer to the camera, where a floor runs by
faster: that, and no fault of the feet, was V5's slide. So he paints twice. From the first
painting is read how fast the floor would have to go: while a boot stands, the floor under it
moves exactly as it does. The hall is staged again on that way, the man as before, and the
second painting is the shot, whole. What is left, a pixel or two in a step, the legs take up
between hem and sole."""

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

from . import measure

LUM = np.float32([0.3, 0.59, 0.11])
REACH = 80  # so many pixels below the staged matte his own soles may be; up to 74 were seen


def outline(film, mattes, cutter, K, plain):
    """V5's outline (plain: its own function), but not ending at the staged soles. K: V5's worker."""
    longer = np.stack([np.maximum(m, cv2.dilate(m, np.ones((REACH, 1), np.uint8), anchor=(0, REACH - 1))) for m in mattes])
    keep, K._firm = K._firm, lambda a, y, m: a
    try:
        who = plain(film, longer, cutter)
    finally:
        K._firm = keep
    return np.stack([firm(*q) for q in zip(who, film, mattes)]).astype(np.float32)


def firm(a, y, m):
    """Cloth and leather end sharply and are not seen through, hair is. V5 fills the outline up
    to the staged one, because behind him stood the painter's own hall anyway. Here it is another
    hall, and what stood between belt and arm, or gold on the floor beside his hem, came along.
    So: what the network saw, and of the staging only the core, which is his whatever he does.
    a: outline as the network gave it, y: painted picture, m: staged outline."""
    h, w = a.shape
    rows = np.flatnonzero((m > 127).any(1)) * h / m.shape[0]
    if not len(rows):
        return a
    core = cv2.erode(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    c = cv2.resize(y, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    core = core * np.clip((0.03 - (c[..., 0] - c[..., 2])) / 0.02, 0, 1) * np.clip((0.35 - c @ LUM) / 0.05, 0, 1)  # dark or blue: linen, no lamp, no stone
    sure = np.clip((a - 0.18) / 0.64, 0, 1)
    low = np.clip((np.arange(h) - rows[0] - 0.26 * np.ptp(rows)) / 6, 0, 1)[:, None]  # head and hair stay soft
    return a * (1 - low) + np.maximum(sure, core) * low


def large(a, size):
    return cv2.resize(np.asarray(a, np.float32), size, interpolation=cv2.INTER_LINEAR)


def carrying(foot):
    """-> the point a boot stands on in the staging (heel until the ball is down), and when."""
    heel, ball = np.array(foot["heel_px"], float), np.array(foot["ball_px"], float)
    on = np.array(foot["ball_on"], bool)
    return np.where(on[:, None], ball, heel), np.array(foot["heel_on"], bool) | on


def flat(foot):
    """Heel and ball down together. Before and after that the boot turns about one of them, and
    what is seen of it from behind moves although it does not slide."""
    return np.array(foot["heel_on"], bool) & np.array(foot["ball_on"], bool)


def sole(a, x, hem, at=None, wide=36, tall=26):
    """The lowest part of the painted boot near column x. at: the row where it should end; then
    a boot that swings past in front of it is not taken for it. -> rows, columns, (x, y) of the
    middle of its lower edge; None if no boot is to be seen there."""
    l, r = max(0, round(x) - wide), min(a.shape[1], round(x) + wide)
    if r - l < 8:  # he stands outside the picture
        return None
    on = a[hem:, l:r] > 0.6
    cols = np.flatnonzero(on.sum(0) > 8)
    if len(cols) < 8:
        return None
    low = hem + on.shape[0] - 1 - on[::-1, cols].argmax(0)
    end = np.percentile(low, 85) if at is None else at
    good = low > end - 16 if at is None else np.abs(low - end) < 9  # the other boot, further off, ends higher up
    cols, low = cols[good], low[good]
    if len(cols) < 6:
        return None
    end = np.percentile(low, 85)
    ys = np.concatenate([np.arange(b - tall, b - 1) for b in low])
    xs = np.repeat(cols + l, tall - 1)
    k = (ys > hem) & (ys < a.shape[0])
    return ys[k], xs[k], (float(np.median(cols) + l), float(end))


def longer(who, note, hems, size):
    """By how many pixels his painted legs reach lower than the staged ones. He is the same man
    all through the shot, so it is one number."""
    low = []
    for s in "lr":
        spot, on = carrying(note[s])[0], flat(note[s])
        for i in np.flatnonzero(on):
            q = sole(large(who[i], size), spot[i][0], hems[i])
            if q is not None:
                low.append(q[2][1] - spot[i][1])
    low = np.array(low or [0.0])
    m = max(low, key=lambda v: (np.abs(low - v) < 6).sum())  # the swinging boot disturbs, but not twice at the same height
    return float(np.median(low[np.abs(low - m) < 8]))


def goes(ys, xs, end, L, high):
    """How far spots of a boot that stands with its sole in row `end` move in the picture for each
    metre the camera goes in x and in z. All of the boot is as far off as its sole is: taken for
    floor, its shaft would lie further back and move less. -> (m, 2, 2)"""
    (c, s), far = L["turn"], L["f"] * high / max(end - L["v0"], 1.0)
    aside, out = (xs - L["u0"]) * far / L["f"], []
    for dx, dz in ((1, 0), (0, 1)):
        da, dd = -(dx * c - dz * s), -(dx * s + dz * c)
        out.append(np.stack([L["f"] * (da * far - aside * dd) / far**2, -(ys - L["v0"]) * dd / far], 1))
    return np.stack(out, 2)


def grey(y, a):
    """Him alone, dark leather made to be seen; no carpet that could be followed instead of a boot."""
    l = np.clip(np.asarray(y).astype(np.float32) @ LUM / 255 / 0.35, 0, 1) ** 0.6 * 200
    return (l * a + 110 * (1 - a)).astype(np.uint8)


def path(film, who, note, hems, smooth=3e3):
    """The way of the camera on which the floor moves as his boots do. film: painted
    pictures, who: outline, note: what contact() wrote down of the staging, hems: row of the hem.
    -> camera (n, 3), and per picture the share of the boot that agrees with it within 0.8 pixels."""
    L, cam = note["lens"], np.array(note["camera"], float)
    n, (h, w) = len(film), film.shape[1:3]
    feet = {s: (carrying(note[s])[0], flat(note[s])) for s in "lr"}
    down = longer(who, note, hems, (w, h))
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(0)
    top = max(0, min(hems) - 30)
    seen, last, ends = [], None, {}
    for i in range(n):
        a = large(who[i], (w, h))
        g = grey(film[i], a)[top:]
        if last is not None:
            la, lg = last
            f, b = dis.calc(lg, g, None), dis.calc(g, lg, None)
            got = []
            for s, (spot, on) in feet.items():
                # Where it was a picture ago, and where the leather went since: near there it ends now.
                was = ends.pop(s, None)
                if not (on[i - 1] and on[i]):
                    continue
                q = sole(la, *was[:1], hems[i - 1], was[1]) if was else None
                q = q or sole(la, spot[i - 1][0], hems[i - 1], spot[i - 1][1] + down)
                if q is None:
                    continue
                ys, xs, (x, end) = q
                d = f[ys - top, xs]
                back = b[(ys - top + d[:, 1]).clip(0, h - top - 1).astype(int), (xs + d[:, 0]).clip(0, w - 1).astype(int)]
                ok = np.abs(d + back).max(1) < 0.7
                if ok.sum() > 20:
                    ends[s] = x + float(np.median(d[ok, 0])), end + float(np.median(d[ok, 1]))
                    # A camera held in the hand also goes up and down; that is known, and no step.
                    high, up = cam[i - 1][1], cam[i][1] - cam[i - 1][1]
                    got.append((goes(ys[ok], xs[ok], end, L, high), d[ok] - [0, up * max(end - L["v0"], 1.0) / high]))
            seen.append(got)
        last = a, g
    s, agree = fit([(i, J, d) for i, got in enumerate(seen) for J, d in got], cam, smooth)
    return along(cam, s), agree


def along(cam, s):
    go = np.array(cam, float)
    go[1:, [0, 2]] = go[0, [0, 2]] + np.cumsum(s, 0)
    return go


def fit(rows, cam, smooth):
    """Steps of the camera in x and z that go best with what was seen. rows: (step, how spots move
    for each metre (goes), how they moved). -> (n - 1, 2), and per step the share of spots that
    agree within 0.8 pixels."""
    n, staged = len(cam), np.diff(cam, axis=0)[:, [0, 2]]
    if not rows:
        return staged, np.zeros(n - 1)
    bend = np.zeros((max(0, n - 3), n - 1))
    for i in range(n - 3):
        bend[i, i:i + 3] = 1, -2, 1

    # Longer legs, nearer boots: the floor there runs by faster than under the staged ones. So
    # the whole way is the staged one times one factor, and what is seen of the boots corrects it.
    cost = lambda s: sum(float(np.minimum(np.linalg.norm(d - J @ s[i], axis=1), 2).mean()) for i, J, d in rows)
    whole = staged * min(np.arange(0.4, 1.21, 0.02), key=lambda k: cost(staged * k))

    def solve(s):
        for turn in range(30):
            M, b = 500.0 * np.eye(2 * n - 2), 500.0 * whole.reshape(-1)
            for i, J, d in rows:
                r = np.linalg.norm(d - J @ s[i], axis=1)
                k = 1 / (1 + (r / (1.5 if turn < 15 else 0.7)) ** 2) ** 2 / len(d)
                M[2 * i:2 * i + 2, 2 * i:2 * i + 2] += np.einsum("m,mji,mjk->ik", k, J, J)
                b[2 * i:2 * i + 2] += np.einsum("m,mji,mj->i", k, J, d)
            for e in (0, 1):
                j = np.arange(n - 1) * 2 + e
                M[np.ix_(j, j)] += smooth * bend.T @ bend
                b[j] += smooth * bend.T @ bend @ whole[:, e]
            s = np.linalg.solve(M, b).reshape(-1, 2)
        return s

    s = solve(whole)
    agree = np.full(n - 1, np.nan)
    for i, J, d in rows:
        agree[i] = np.nanmax([agree[i], float((np.linalg.norm(d - J @ s[i], axis=1) < 0.8).mean())])
    return s, agree


LIFT, HALF = 6, 16  # the patch a boot is followed by: its sole, and not its ankle. While the foot
# comes down flat the creases above it sink towards the sole, and he was set down six pixels too high.


def stands(film, who, note, hems, before=4):
    """The first pictures of a man who stands before a camera on a tripod. The painter is not yet
    settled there: one boot turned on the floor for half a second while the man waited. Below
    the hem nothing moves then, neither boots nor carpet, so all of it is taken from the picture in
    which he has settled, `before` pictures ahead of the first boot that goes. -> how many were changed"""
    ends = [next((i for i, q in enumerate(flat(note[s])) if not q), len(film)) for s in "lr"]
    m = min(ends) - before
    if m < 3:
        return 0
    k = film.shape[1] / who.shape[1]
    low = 0
    for i in range(m + 1):  # the lowest row of his skirt: below it he is only two legs wide
        h = int(hems[i] / k)
        wide = (who[i] > 0.5).sum(1)
        low = max(low, h, *(np.flatnonzero(wide[h:h + 24] > 0.7 * wide[max(0, h - 24):h].max()) + h))
    row = int(k * (low + 1)) + 2
    if row + 20 > film.shape[1]:
        return 0
    ease = lambda n, r: np.clip((np.arange(n, dtype=np.float32) - r) / 8, 0, 1)[:, None]
    a, b = ease(film.shape[1], row)[..., None], ease(who.shape[1], row / k)
    for i in range(m):
        film[i] = (film[i] * (1 - a) + film[m] * a + 0.5).astype(np.uint8)
        who[i] = who[i] * (1 - b) + who[m] * b
    return m


LIFTED = 5.0  # pixels: S04 never needed more than 4.2 to be held


def off_the_floor(q, a, b):
    """q: what a boot was to be moved by in the pictures a to b of one stand. A boot that must be pulled
    down by more than a few pixels at the end of it, or at the beginning, does not slide: the
    painter has lifted it earlier than it was staged, or set it down later. -> those pictures"""
    up = q[:, 1] > LIFTED
    n = len(up)
    end = n - next((i for i, v in enumerate(up[::-1]) if not v), n)
    start = next((i for i, v in enumerate(up) if not v), n)
    return [] if up.all() else [*range(a, a + start), *range(a + end, b)]


def at_rest(film, who, note, hems, go, creeps=True):
    """What is left of sliding once the floor goes with him. For each time a boot stands: its
    painted patch in every picture against the one in the middle, with the floor and the
    scale taken out. creeps: a boot that is hidden goes on sliding as it did beside it. -> per boot {side: (n, 2) pixels to move it by, (n, 2) where it is},
    and a list of (side, first, last, largest remaining pixels, confidence)."""
    L, (h, w) = note["lens"], film.shape[1:3]
    n = len(film)
    way, spots, found, lifted = {}, {}, [], dict(l=[], r=[])
    down = longer(who, note, hems, (w, h))
    look = lambda i, at: sole(large(who[i], (w, h)), at[0], hems[i], at[1] + down)
    for s in "lr":
        (spot, any_), on = carrying(note[s]), flat(note[s])
        fix, sure = np.zeros((n, 2)), np.zeros(n)
        place = np.full((n, 2), np.nan)
        for i in np.flatnonzero(any_ & ~on):
            q = look(i, spot[i])
            place[i] = place[i] if q is None else q[2]
        for a, b in measure.runs(on, 3):
            # Looked for from a picture when the other boot has swung past.
            for m in sorted(range(a, b), key=lambda i: abs(i - (a + 0.7 * (b - a)))):
                q = look(m, spot[m])
                if q is not None:
                    break
            else:
                found.append((s, int(a), int(b), 0.0, 0.0))
                continue
            floor = plane(L, go)
            x, y = q[2]
            r, i, off = HALF, np.arange(a, b), np.zeros((n, 2))
            ref = patch(film[m], large(who[m], (w, h)), (x, y - LIFT), 1.0, r)
            inside = within(large(who[m], (w, h)), (x, y - LIFT), r)
            if inside.mean() < 0.15 or ref[inside > 0].std() < 4:
                inside = None  # not enough of his boot is seen: then with its outline, as well as it goes
            sure[m] = 1.0
            # From there outwards, each time near where it was last: so a slide can be followed however
            # far it goes. A boot creeps, it does not leap; what jumps was mistaken for it. When the
            # other one has swung past in front of it, it may have crept on meanwhile.
            for way_ in (range(m + 1, b), range(m - 1, a - 1, -1)):
                last, seen = np.zeros(2), m
                for j in way_:
                    (fx, fy), k = floor(m, j, (x, y))
                    win = patch(film[j], large(who[j], (w, h)), (fx + k * last[0], fy + k * (last[1] - LIFT)), k, r + 14)
                    c = measure._alike(win, ref, inside)
                    _, top, _, (px, py) = cv2.minMaxLoc(c)
                    if inside is not None and not measure._only(c, (px, py), 4):
                        continue
                    sub = lambda v, q: 0.0 if not 0 < q < len(v) - 1 else 0.5 * (v[q - 1] - v[q + 1]) / (v[q - 1] - 2 * v[q] + v[q + 1] - 1e-9)
                    step = np.array([px + sub(c[py], px) - 14, py + sub(c[:, px], py) - 14])
                    if top > 0.66 and 0 < px < 28 and 0 < py < 28 and np.abs(step).max() < (6.0 if top > 0.8 else 3.0) * min(3, abs(j - seen)):
                        off[j], sure[j], last, seen = last + step, top, last + step, j
            good = sure[a:b] > 0
            if good.sum() < 3:
                sure[a:b] = 0
                found.append((s, int(a), int(b), 0.0, float(good.mean())))
                continue
            at, k = zip(*(floor(m, j, (x, y)) for j in i))
            off = np.stack([np.interp(i, i[good], off[a:b][good, e]) for e in (0, 1)], 1)
            # Hidden at the beginning or the end he goes on creeping as he did beside it.
            if creeps and good.sum() > 4:
                t, v = i[good], off[good]
                for end, near, e in ((i < t[0], slice(0, 6), 0), (i > t[-1], slice(-6, None), -1)):
                    off[end] = v[e] + np.clip(i[end, None] - t[e], -5, 5) * np.polyfit(t[near], v[near], 1)[0]
            place[a:b] = np.array(at) + np.array(k)[:, None] * off
            # Only what is common to neighbours is sliding; the rest is the painter's brush.
            q = -np.array(k)[:, None] * off
            # And the carpet he painted goes a pixel or two its own way. It is that carpet the boot is
            # seen to stand on, and not the floor of the plan.
            own = measure.floor_goes_off(film, lambda *p: floor(*p)[0], m, (x, y), list(i), lambda j: large(who[j], (w, h)))
            q = q if own is None else q + own
            q = gaussian_filter1d(q - np.median(q, 0), 0.7, axis=0, mode="nearest")
            fix[a:b], sure[a:b] = q, sure[a:b][good].min()
            gone = off_the_floor(q, a, b)
            sure[gone], place[gone] = 0, np.nan
            lifted[s] += gone
            q = np.delete(q, np.array(gone, int) - a, 0)
            found.append((s, int(a), int(b), float(np.abs(q).max()), float(good.mean())))
        # Between two stands the boot is in the air, and goes over from one offset to the next.
        ok = np.flatnonzero(sure > 0)
        way[s] = np.stack([np.interp(np.arange(n), ok, fix[ok, e]) for e in (0, 1)], 1) if len(ok) else np.zeros((n, 2))
        px = np.array(note[s]["ball_px"], float)
        known = np.isfinite(place[:, 0])
        spots[s] = np.where(known[:, None], np.nan_to_num(place), px + [0, down])
    return way, spots, found, lifted


def plane(L, go):
    """floor(i, j, xy): where the spot of the floor under xy in picture i is in picture j, and
    how much larger things look there."""
    c, s = L["turn"]

    def floor(i, j, xy):
        ahead = L["f"] * go[i][1] / max(xy[1] - L["v0"], 1.0)
        side = (xy[0] - L["u0"]) * ahead / L["f"]
        x, z = side * c + ahead * s + go[i][0] - go[j][0], -side * s + ahead * c + go[i][2] - go[j][2]
        far = x * s + z * c
        return (L["u0"] + L["f"] * (x * c - z * s) / far, L["v0"] + L["f"] * go[j][1] / far), ahead / far

    return floor


def patch(y, a, at, k, r):
    """A square of 2r+1 pixels around `at`, brought to scale; of him alone."""
    g = np.linspace(-r, r, 2 * r + 1, dtype=np.float32) * np.float32(k)
    u, v = np.meshgrid(g + np.float32(at[0]), g + np.float32(at[1]))
    x0, y0 = max(0, int(u.min()) - 2), max(0, int(v.min()) - 2)
    box = slice(y0, int(v.max()) + 3), slice(x0, int(u.max()) + 3)
    if y[box].size == 0:
        return np.full((2 * r + 1,) * 2, 110, np.uint8)
    return cv2.remap(grey(y[box], a[box]), u - x0, v - y0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def within(a, at, r):
    """The part of patch() that is him, two pixels off his edge. His drawn outline is the clearest
    thing about a black boot, and it stands where he was staged also when the boot slides."""
    q = cv2.erode((a > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    return (cv2.getRectSubPix(q, (2 * r + 1,) * 2, (float(at[0]), float(at[1]))) > 0.5).astype(np.float32)


def legs(y, a, i, way, spots, hem):
    """Moves each boot by its own few pixels: nothing at the hem, all of it at the ankle, and
    nothing again a hand's breadth away from it on the floor."""
    h, w = y.shape[:2]
    if max(np.abs(way[s][i]).max() for s in "lr") < 0.15:
        return y, a
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    ease = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
    # The boot further off ends higher up: each has a length of its own to do it in, and below its
    # sole it has no say. (Both in one column, the front one was moved by half of what it needed.)
    foot = {s: 1 - ease((yy - spots[s][i][1] - 6) / 36) for s in "lr"}
    k = {s: foot[s] / (1 + (np.abs(xx - spots[s][i][0]) / 14) ** 4) + 1e-6 for s in "lr"}
    down = {s: ease((yy - hem - 4) / max(20.0, 0.55 * (spots[s][i][1] - hem))) for s in "lr"}
    aside = np.min([np.abs(xx - spots[s][i][0]) for s in "lr"], 0)
    near = (1 - ease((aside - 34) / 36)) * np.maximum(foot["l"], foot["r"]) / (k["l"] + k["r"])
    dx, dy = (sum(way[s][i][e] * k[s] * down[s] for s in "lr") * near for e in (0, 1))
    go = lambda q: cv2.remap(q, (xx - dx).astype(np.float32), (yy - dy).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return go(y).clip(0, 1), go(a).clip(0, 1)


class Road:
    """The hall as seen from a camera that goes another way than the one the man is seen from.
    cams: where he is seen from in every picture, road: where the hall is, origin: the stage's."""

    def __init__(self, hall, cams, road, origin):
        self.hall, self.cams, self.road, self.origin = hall, np.asarray(cams, float), np.asarray(road, float), np.asarray(origin, float)

    def view(self, at, *a, **k):
        i = int(np.linalg.norm(self.cams - self.origin - np.asarray(at, float), axis=1).argmin())
        return self.hall.view(self.road[i] - self.origin, *a, **k)

    def __getattr__(self, name):
        if name.startswith("__") or name == "hall":
            raise AttributeError(name)
        return getattr(self.hall, name)


def onward(go, lead, total):
    """A way known for the pictures of the shot, carried on to those before and after it."""
    go = np.asarray(go, float)
    a, b = go[1] - go[0], go[-1] - go[-2]
    a[1] = b[1] = 0
    return np.concatenate([[go[0] - a * k for k in range(lead, 0, -1)], go, [go[-1] + b * k for k in range(1, total - lead - len(go) + 1)]]) if total > len(go) else go


def hold(film, who, plan, marks, note, go):
    """The painted pictures, with what is left of sliding taken up by the legs. go: the way of the
    camera through the hall. Of plan is written over how dark it is under his boots: they stand
    lower than the staged ones. -> film, outline, note for the checks, what was done"""
    n, (h, w) = len(film), film.shape[1:3]
    hems = [int(m[3] * h) for m in marks]
    way, spots, found, lifted = at_rest(film, who, note, hems, go)

    def moved(way, i):
        return legs(film[i].astype(np.float32) / 255, large(who[i], (w, h)), i, way, spots, hems[i])

    # What the first round left is looked for once more on boots that stand nearly still, where a
    # patch of one picture is found more surely in the next. Both are then done in one go: moved
    # twice they would be blurred twice. (A third round found nothing but its own noise.)
    first, his = np.empty_like(film), np.empty_like(who)
    for i in range(n):
        y, a = moved(way, i)
        first[i], his[i] = (y * 255 + 0.5).clip(0, 255).astype(np.uint8), cv2.resize(a, his.shape[2:0:-1], interpolation=cv2.INTER_AREA)
    rest = at_rest(first, his, note, hems, go, creeps=False)[0]
    way = {s: way[s] + rest[s] for s in "lr"}
    out, outline_ = np.empty_like(film), np.empty_like(who)
    rows, cols = np.arange(h, dtype=np.float32)[:, None], np.arange(w, dtype=np.float32)[None]
    weight = {s: gaussian_filter1d(carrying(note[s])[1].astype(float), 0.8) for s in "lr"}
    for i in range(n):
        y, a = moved(way, i)
        boot = a * np.clip((rows - hems[i] - 6) / 8, 0, 1)
        edge = np.clip(boot - np.roll(boot, -14, 0), 0, 1)
        edge[-14:], edge[: hems[i] + 20] = 0, 0
        carry = np.max([np.exp(-((cols - spots[s][i][0]) / 34) ** 2) * weight[s][i] for s in "lr"], 0)
        low = np.zeros_like(edge)
        low[3:] = edge[:-3]
        shade = 1.2 * cv2.GaussianBlur((low * carry).astype(np.float32), (0, 0), sigmaX=9, sigmaY=3.5)  # he paints a shadow himself; this is the line where leather meets the floor
        plan[i, ..., 4] = (shade.clip(0, 1) * (1 - boot) * 255).astype(np.uint8)
        out[i] = (y * 255 + 0.5).clip(0, 255).astype(np.uint8)
        outline_[i] = cv2.resize(a, outline_.shape[2:0:-1], interpolation=cv2.INTER_AREA)
    new = dict(note, camera=[[round(float(v), 5) for v in q] for q in go])
    for s in "lr":
        at = [[round(float(v), 2) for v in q + d] for q, d in zip(spots[s], way[s])]
        new[s] = dict(note[s], heel_px=at, ball_px=at, hem_px=hems)
        if lifted[s]:  # not standing there, as painted: the checks must know
            new[s]["heel_on"] = [int(v and i not in lifted[s]) for i, v in enumerate(note[s]["heel_on"])]
    return out, outline_, new, dict(taken_up=[[s, a, b, round(q, 2), round(c, 2)] for s, a, b, q, c in found])
