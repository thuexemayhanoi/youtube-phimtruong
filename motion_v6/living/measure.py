"""Detectors. They find faults; none of them can award a pass for looks or acting.

Every measure says how sure it is. What cannot be seen is reported as not
measurable, never as zero error."""

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

FPS = 24


# ------------------------------------------------------------ feet on the floor
def phases(heel, toe, fps, low=0.035, still=0.22):
    """Contact from the recording itself, in the coordinates of the floor.

    heel, toe: (n, 3) metres, y up. A part of the foot carries weight while it is
    near its lowest height and slower than `still` m/s. -> dict of (n,) bools:
    heel, toe, flat, any. Gaps and blips of a picture or two are closed."""
    def on(p):
        p = gaussian_filter1d(np.asarray(p, float), 0.03 * fps, axis=0, mode="nearest")
        v = np.linalg.norm(np.gradient(p, 1 / fps, axis=0), axis=1)
        base = np.percentile(p[:, 1], 5)
        c = (p[:, 1] < base + low) & (v < still + 0.25 * np.percentile(v, 90))
        k = max(1, round(0.05 * fps))
        c = cv2.morphologyEx(c.astype(np.uint8)[None], cv2.MORPH_CLOSE, np.ones((1, 2 * k + 1), np.uint8))
        return cv2.morphologyEx(c, cv2.MORPH_OPEN, np.ones((1, 2 * k + 1), np.uint8))[0].astype(bool)

    h, t = on(heel), on(toe)
    # While the foot rolls over the ball the heel is close to the floor but carries
    # nothing: from its first rise to lift-off it is the ball alone.
    y = gaussian_filter1d(np.asarray(heel, float)[:, 1], 0.03 * fps, mode="nearest")
    for a, b in runs(h, 2):
        base = np.median(y[a:b])
        k = b
        while k > a + 1 and y[k - 1] > base + 0.006:
            k -= 1
        h[k:b] = False
    return dict(heel=h, toe=t, flat=h & t, any=h | t)


def runs(on, least=2):
    e = np.flatnonzero(np.diff(np.r_[0, np.asarray(on, int), 0]))
    return [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a >= least]


def slip(points, on, least=3):
    """How far a standing point wanders on the floor during each contact, in the
    units it is given in. -> [(from, to, worst distance from its middle)]"""
    p, out = np.asarray(points, float), []
    for a, b in runs(on, least):
        q = p[a:b]
        out.append((a, b, float(np.linalg.norm(q - np.median(q, 0), axis=1).max())))
    return out


def sole_speed(heel, ball):
    """Per picture: how far the point he stands on moved. That is the lowest place of
    the sole, the heel at first and the ball at last."""
    w = 1 / (1 + np.exp((ball[:, 1] - heel[:, 1]) / 0.006))[:, None]
    v = np.zeros((len(heel), 3))
    v[1:] = (1 - w[1:]) * np.diff(heel, axis=0) + w[1:] * np.diff(ball, axis=0)
    return v


def skid(heel, ball, fps, on=None):
    """How far a foot slides while it carries him, metres, for every contact.
    A boot that rolls from heel to toe is not sliding, though each point of it
    moves: what must stand still is the lowest place of the sole at that moment."""
    heel, ball = np.asarray(heel, float), np.asarray(ball, float)
    v = sole_speed(heel, ball)
    out = []
    for a, b in runs(phases(heel, ball, fps)["any"] if on is None else on, 3):
        q = np.cumsum(v[a + 1:b], 0)[:, [0, 2]]
        q = np.vstack([[0, 0], q])
        out.append((a, b, float(np.linalg.norm(q - np.median(q, 0), axis=1).max())))
    return out


def _believed(found, m, leap):
    """found: {picture: offset}. A boot creeps. What leaps away for a picture or two and is back
    was another crease of the shaft, and is no measurement; what stays away for three pictures
    or more, back or not, is the boot, and a fault. What leaps in the last picture or two of a
    stand cannot be told: no measurement either, so it has to be named as not seen.
    m: the picture it was looked for with. -> those that count"""
    keep = {m: found.get(m, np.zeros(2))}
    for way in (sorted(i for i in found if i > m), sorted((i for i in found if i < m), reverse=True)):
        last, gone = keep[m], []
        for i in way:
            if np.abs(found[i] - last).max() < leap:
                if len(gone) >= 3:
                    keep.update({j: found[j] for j in gone})
                keep[i], last, gone = found[i], found[i], []
            else:
                gone.append(i)
                if len(gone) >= 3:  # it went, and did not come back
                    keep.update({j: found[j] for j in gone})
                    last, gone = found[i], []
    return keep


def beside(film, floor, m, i, at, who, least=0.75, r=20, s=9):
    """How far the floor painted around a boot at `at` has gone, from picture m to i, beyond where
    `floor` puts it: the floor of a painting goes its own way a little, and that is the floor a
    boot is seen to slide on. Patches of it, at both sides of him. The pattern of a painted carpet
    changes too, so m and i have to be close. -> (dx, dy), or None with fewer than four found, or
    with less than half of them of one mind: those saw other places of the carpet."""
    H, W = film.shape[1:3]
    z = H / 720
    r, s = round(r * z), round(s * z)
    grey = lambda j: cv2.cvtColor(film[j], cv2.COLOR_RGB2GRAY).astype(np.float32)
    clear = lambda a, x, y, q: a[max(0, int(y - q)):int(y + q) + 1, max(0, int(x - q)):int(x + q) + 1].max(initial=0) < 0.05
    A, B, a, b, out = grey(m), grey(i), who(m), who(i), []
    for dx in (-250, -215, -180, -145, -110, -75, 75, 110, 145, 180, 215, 250):
        for dy in (-45, -20, 5):
            x, y = round(at[0] + dx * z), round(at[1] + dy * z)
            if not (r < x < W - r - 1 and r < y < H - r - 1) or not clear(a, x, y, r):
                continue
            ref = A[y - r:y + r + 1, x - r:x + r + 1]
            (fx, fy) = floor(m, i, (x, y))
            k = np.hypot(*np.subtract(floor(m, i, (x + 20, y)), floor(m, i, (x - 20, y)))) / 40
            gx, gy = cv2.Sobel(ref, cv2.CV_32F, 1, 0), cv2.Sobel(ref, cv2.CV_32F, 0, 1)
            e = np.linalg.eigvalsh([[(gx * gx).mean(), (gx * gy).mean()], [(gx * gy).mean(), (gy * gy).mean()]])
            if ref.std() < 5 or e[0] < 0.2 * e[1] or not (0 < fx < W and 0 < fy < H - k * r) or not clear(b, fx, fy, k * r):
                continue
            grid = np.arange(-r - s, r + s + 1, dtype=np.float32) * np.float32(k)
            u, v = np.meshgrid(grid + np.float32(fx), grid + np.float32(fy))
            c = cv2.matchTemplate(cv2.remap(B, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), ref, cv2.TM_CCOEFF_NORMED)
            _, top, _, (px, py) = cv2.minMaxLoc(c)
            if top >= least and 0 < px < 2 * s and 0 < py < 2 * s:
                peak = lambda v, q: 0.5 * (v[q - 1] - v[q + 1]) / (v[q - 1] - 2 * v[q] + v[q + 1] - 1e-9)
                out.append((k * (px + peak(c[py], px) - s), k * (py + peak(c[:, px], py) - s)))
    way = np.median(out, 0) if len(out) > 3 else None
    return way if way is not None and (np.linalg.norm(np.array(out) - way, axis=1) < 3 * z).mean() >= 0.5 else None


def _floor_steps(film, floor, m, at, pictures, who):
    """beside() from the first of `pictures` to the last, three at a time. Where the carpet jumped
    too far to be found close by it is looked for three times as far. -> nodes, a step or None for each"""
    nodes = sorted({*range(pictures[0], pictures[-1], 3), pictures[-1]})
    gone = []
    for i, j in zip(nodes, nodes[1:]):
        f = beside(film, floor, i, j, floor(m, i, at), who)
        gone.append(beside(film, floor, i, j, floor(m, i, at), who, s=27) if f is None else f)
    return nodes, gone


def floor_goes_off(film, floor, m, at, pictures, who):
    """How far the painted floor under a boot leaves the way given, for the engine that puts the
    boot back on it. at: a point of the floor in picture m. One stretch that could not be followed
    goes like the others. -> (len(pictures), 2) pixels, or None if it could not be followed."""
    nodes, gone = _floor_steps(film, floor, m, at, pictures, who)
    if len(nodes) < 2 or sum(f is not None for f in gone) < max(1, len(gone) - 1):
        return None
    some = np.mean([f for f in gone if f is not None], 0)
    gone = np.vstack([[0, 0], np.cumsum([some if f is None else f for f in gone], 0)])
    return np.stack([np.interp(pictures, nodes, gone[:, e]) for e in (0, 1)], 1)


def floor_seen(film, floor, m, at, pictures, who):
    """floor_goes_off() for the checker, where nothing may be made up: a carpet that jumped 12 pixels
    under S04's boot was given the mean of the other stretches, and the slide was gone from the
    figures. -> (len(pictures), 2) pixels, nan in what does not hang together with the longest
    piece that was followed; or None if nothing was."""
    nodes, gone = _floor_steps(film, floor, m, at, pictures, who)
    pieces, out = [[nodes[0]]], np.full((len(pictures), 2), np.nan)
    way = {nodes[0]: np.zeros(2)}
    for i, j, f in zip(nodes, nodes[1:], gone):
        if f is None:
            pieces.append([])
        way[j] = np.zeros(2) if f is None else way[i] + f
        pieces[-1].append(j)
    p = np.asarray(pictures)
    q = max(pieces, key=lambda q: ((p >= q[0]) & (p <= q[-1])).sum())
    if len(q) < 2:
        return None
    on = (p >= q[0]) & (p <= q[-1])
    out[on] = np.stack([np.interp(p[on], q, [way[i][e] for i in q]) for e in (0, 1)], 1)
    return out


DETAIL = 5.0  # contrast inside the outline of a boot, in the levels of _boot_grey(): S04's boots have 10 to 41, painted flat under the film's grain 1 to 3
APART = 0.03  # by how much a place must look more like the boot than any other place at hand


def _boot_grey(f, z):
    """A picture in which the creases of a black boot can be seen, as they cannot in the film."""
    g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
    return cv2.GaussianBlur(np.clip(g / 255 / 0.35, 0, 1) ** 0.6 * 200, (0, 0), 1.2 * z)


def _alike(win, ref, mask):
    """How much each place of `win` looks like `ref`, -1..1. With a mask only what it covers counts:
    painting everything else grey made his drawn outline the clearest thing in the picture, and
    boots without one crease in them were "found standing still" by that line alone."""
    if mask is None:
        return cv2.matchTemplate(win, ref, cv2.TM_CCOEFF_NORMED)
    c = cv2.matchTemplate(win, ref, cv2.TM_CCOEFF_NORMED, mask=mask)
    return np.where(np.isfinite(c) & (np.abs(c) < 1.001), c, -1).astype(np.float32)


def _only(c, at, near):
    """Is the best place of c clearly better than every other peak more than `near` away from it?"""
    q = c.copy()
    cv2.circle(q, at, near, -1, -1)
    peak = (q == cv2.dilate(q, np.ones((3, 3), np.uint8))) & (q > -1)
    return not peak.any() or c[at[1], at[0]] - q[peak].max() >= APART


def tracked_slip(film, spots, floor, on, height=512, box=22, search=14, lift=20, least=0.66, who=None):
    """Slip measured on the finished picture, camera taken out.

    film: uint8 (n, H, W, 3). spots: (n, 2) where the standing point of the boot is
    drawn (pixels) by the engine. floor: function(i, j, xy) -> where a point of the
    floor seen at xy in picture i lies in picture j. who: function(i) -> his outline
    (H, W, 0..1) or None. For each contact the patch of the boot around the spot is taken
    from one picture (late, when the other boot has swung past) and looked for in the others,
    enlarged as much as the floor under it is nearer there, and compared with where that floor
    went. The patch sits `lift` pixels above the sole (at 720 high), and only what is him counts
    in it: a boot is narrower than the patch, and the carpet beside it, which of course stands
    still, was found instead of a sliding boot. Without `who` that cannot be ruled out.
    What is looked for is what lies inside that outline, and never the line itself: that one
    stands still also when the boot does not.

    px: from one end of its slide to the other, in pixels of a picture `height` high; one
    picture alone does not make a slide (median of three). sure: the share of the contact in
    which the boot was found. lost: [(from, to)] pictures of it in which it was not, for
    whatever reason; elsewhere: how far off something just like it was seen there, if so.
    floor: by how much the painted floor beside the boot left the way given meanwhile (it is
    taken out of px), None if no floor could be followed there. off_floor: pictures (among the
    lost) in which the boot was seen, but not what the floor beside it did."""
    n, H, W = film.shape[:3]
    z = H / 720
    g = (lambda i: cv2.cvtColor(film[i], cv2.COLOR_RGB2GRAY)) if who is None else (lambda i: _boot_grey(film[i], z))
    sub = lambda v, k: 0.0 if not 0 < k < len(v) - 1 else 0.5 * (v[k - 1] - v[k + 1]) / (v[k - 1] - 2 * v[k] + v[k + 1] - 1e-9)
    gaps = lambda a, b, there: [(int(a + p), int(a + q)) for p, q in runs(~np.isin(np.arange(a, b), list(there)), 1)]
    out = []
    for a, b in runs(on, 3):
        m = min(b - 1, a + round(0.7 * (b - a)))
        up, r = lift * z, round(box * z)
        no = lambda why, sure=0.0: out.append(dict(a=int(a), b=int(b), px=None, sure=sure, lost=[(int(a), int(b))], why=why))
        x, y = spots[m][0], spots[m][1] - up
        if not (r + 1 < x < W - r - 1 and r + 1 < y < H - r - 1):
            no("ngoài khung")
            continue
        cut = lambda q: q[round(y) - r:round(y) + r + 1, round(x) - r:round(x) + r + 1]
        ref, mask = cut(g(m)), None
        if who is not None:
            # Two pixels off his edge: with the carpet at the edge in it a boot pasted in place read 3 pixels.
            mask = cut(cv2.erode((who(m) > 0.5).astype(np.uint8), np.ones((2 * round(2 * z) + 1,) * 2, np.uint8))).astype(np.float32)
        x, y = float(round(x)), float(round(y))
        if ref.std() < 2.0 or who is not None and (mask.mean() < 0.15 or ref[mask > 0].std() < DETAIL):
            no("ủng không đủ chi tiết để bám")
            continue

        def seen(i, s):
            fx, fy = floor(m, i, (x, y + up))
            k = np.hypot(*np.subtract(floor(m, i, (x + 20, y + up)), floor(m, i, (x - 20, y + up)))) / 40  # how much larger there
            grid = np.arange(-r - s, r + s + 1, dtype=np.float32)
            u, v = np.meshgrid(grid * np.float32(k) + np.float32(fx), grid * np.float32(k) + np.float32(fy - up * k))
            look = lambda q: cv2.remap(q, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            c = _alike(look(g(i)), ref, mask)
            _, top, _, (px, py) = cv2.minMaxLoc(c)
            if not (top >= least and 0 < px < 2 * s and 0 < py < 2 * s):  # best at the very rim: something else was found
                return None
            if mask is not None:  # it has to be on him, and at one place only
                if look(who(i))[py:py + 2 * r + 1, px:px + 2 * r + 1][mask > 0].mean() < 0.6 or not _only(c, (px, py), round(4 * z)):
                    return None
            return np.array([k * (px + sub(c[py], px) - s), k * (py + sub(c[:, px], py) - s)])

        found = {i: seen(i, round(search * z)) for i in range(a, b)}
        found = _believed({i: q for i, q in found.items() if q is not None}, m, 3 * z)
        q, gone = dict(a=int(a), b=int(b), px=None, sure=round(len(found) / (b - a), 2), lost=gaps(a, b, found), floor=None), None
        far = [seen(i, round(3 * search * z)) for p in q["lost"] for i in range(*p)]
        far = [float(np.linalg.norm(f)) for f in far if f is not None]
        if far and max(far) > 3 * z:
            q["elsewhere"] = round(max(far) * height / H, 1)
        if who is not None and len(found) > 2:  # and what the painted floor did beside him meanwhile
            at = sorted(found)
            gone = floor_seen(film, floor, m, (x, y + up), at, who)
            if gone is not None and np.isnan(gone).any():
                q["off_floor"] = [int(i) for i in np.array(at)[np.isnan(gone[:, 0])]]
                found = {i: found[i] for i in at if i not in q["off_floor"]}
                q.update(sure=round(len(found) / (b - a), 2), lost=gaps(a, b, found))
                gone = gone[np.isfinite(gone[:, 0])]
        if len(found) < 3:
            out.append(dict(q, lost=[(int(a), int(b))], why="mặt sàn cạnh ủng không bám được" if q.get("off_floor") else "chân kia che hoặc không nhận ra"))
            continue
        p = np.array([found[i] for i in sorted(found)])
        if gone is not None:
            q["floor"] = round(float(np.linalg.norm(gone[:, None] - gone[None], axis=2).max()) * height / H, 2)
            p = p - gone
        t = np.pad(p, ((1, 1), (0, 0)), mode="edge")
        p = np.median([t[:-2], t[1:-1], t[2:]], 0)
        q["px"] = round(float(np.linalg.norm(p[:, None] - p[None], axis=2).max()) * height / H, 2)
        out.append(q)
    return out


def footfalls(steps, down, fps=30.0):
    """Sound against picture: each footstep heard, to the nearest moment a heel
    lands, in pictures of a film at `fps`."""
    down = np.asarray(sorted(down), float)
    return [round(float((s - down[np.argmin(abs(down - s))]) * fps), 2) for s in steps] if len(down) else []


# --------------------------------------------------------------- lips and jerks
def jerks(track, fps=FPS, sharp=5.0):
    """Pictures where a track jumps and comes straight back: a pop. A quick real
    movement goes somewhere; a pop is one picture that both neighbours deny."""
    x = np.asarray(track, float)
    x = x[:, None] if x.ndim == 1 else x
    mid = 0.5 * (x[2:] + x[:-2])
    out = np.linalg.norm(x[1:-1] - mid, axis=1)
    step = np.linalg.norm(x[2:] - x[:-2], axis=1)
    usual = np.median(out) + 1e-9  # a "b" shuts the lips for three pictures and is no pop
    span = np.linalg.norm(np.ptp(x, axis=0)) + 1e-9
    return [int(i) + 1 for i in np.flatnonzero((out > sharp * usual) & (out > 0.28 * span) & (out > 0.75 * step))]


# --------------------------------------------------------------- cloth that lives
def _even(g, on, wide=24):
    """Cloth with its lamp light taken out: every place against the cloth around it. A light that
    swayed by a quarter was read as folds, 42 percent of them on a robe that was one dead picture."""
    on = on.astype(np.float32)
    round_ = cv2.GaussianBlur(g * on, (0, 0), wide) / (cv2.GaussianBlur(on, (0, 0), wide) + 1e-3)
    return np.where(on > 0, 90 * g / (round_ + 4), 90).clip(0, 255).astype(np.float32)


def cloth_life(film, mask, stride=2, stretch=24):
    """Does the robe change, or does one picture of a robe slide about?

    Between pictures half a second apart the cloth is laid back over itself with the best affine
    movement; what is left is folds opening and closing. mask: (n, H, W) where the cloth is and
    nothing in front of it, 0..1: an arm that rose before a dead robe passed for folds, so only
    what is cloth in both pictures counts. -> dict(moves: px per second of the whole sheet, folds:
    change of shading left after it, percent of the cloth's own contrast, lowest: the same over the
    poorest `stretch` pictures; a robe that lived for 40 pictures and was dead for 80 had a good mean)."""
    size = (640, round(640 * film.shape[1] / film.shape[2]))
    g = lambda i: cv2.GaussianBlur(cv2.cvtColor(cv2.resize(film[i], size, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY), (0, 0), 1.2).astype(np.float32)
    cloth = lambda i: (cv2.resize(np.asarray(mask[i], np.float32), size, interpolation=cv2.INTER_AREA) > 0.6).astype(np.uint8)
    left, way = {}, []
    for i in range(0, len(film) - 12, stride):
        k = i + 12  # half a second apart: long enough for a fold to change
        ma, mb = cloth(i), cloth(k)
        inner = cv2.erode(ma, np.ones((9, 9), np.uint8))
        if inner.sum() < 1500 or mb.sum() < 1500:
            continue
        a, b = _even(g(i), ma), _even(g(k), mb)
        pts = cv2.goodFeaturesToTrack(a.astype(np.uint8), 300, 0.004, 6, mask=inner)
        if pts is None or len(pts) < 12:
            continue
        q, ok, _ = cv2.calcOpticalFlowPyrLK(a.astype(np.uint8), b.astype(np.uint8), pts, None, winSize=(21, 21), maxLevel=3)
        ok = ok.ravel() == 1
        if ok.sum() < 12:
            continue
        M, _ = cv2.estimateAffine2D(pts[ok], q[ok], ransacReprojThreshold=2.0)
        if M is None:
            continue
        back = lambda x: cv2.warpAffine(x, M, size, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        c, on = back(b), (inner > 0) & (cv2.erode(back(mb), np.ones((9, 9), np.uint8)) > 0)
        if on.sum() < 1500:
            continue
        aa, cc = a[on], c[on]
        cc = (cc - cc.mean()) * aa.std() / (cc.std() + 1e-6) + aa.mean()
        left[i] = float(np.abs(aa - cc).mean() / (aa.std() + 1e-6))
        way.append(float(np.linalg.norm((q - pts)[ok].reshape(-1, 2), axis=1).mean()) * 2)
    if not left:
        return dict(moves=None, folds=None, lowest=None)
    spans = [[left[i] for i in left if t <= i < t + stretch] for t in range(0, max(1, len(film) - 12 - stretch + 1), stride)]
    lowest = min((np.mean(q) for q in spans if len(q) >= 0.6 * stretch / stride), default=np.mean(list(left.values())))
    return dict(moves=round(float(np.mean(way)) * film.shape[2] / 640, 1), folds=round(100 * float(np.mean(list(left.values()))), 1), lowest=round(100 * float(lowest), 1))


def flashes(film, mask, least=0.10):
    """Sudden brightening of one piece of cloth (the red sash of V5 at 11.1 s)."""
    v = []
    for f, m in zip(film, mask):
        q = f[m > 0.5] if (m > 0.5).sum() > 60 else None
        v.append(np.nan if q is None else np.percentile(q.max(1), 90) / 255)
    v = np.array(v)
    ok = np.flatnonzero(np.isfinite(v))
    if len(ok) < 5:
        return []
    v = np.interp(np.arange(len(v)), ok, v[ok])
    base = np.array([np.median(v[max(0, i - 8):i + 9]) for i in range(len(v))])
    return [int(i) for i in np.flatnonzero(v > base * (1 + 2.5 * least) + 0.02)]


STILL = 0.45  # the 2 percent of 32-pixel patches of him that change most, in a shot as it was drawn: a man who listens 0.83 and more, one who holds up his hand 0.56, a frozen one under the engine's own grain 0.34


def stuck(film, who=None, least=0.7, him=0.9, close=False):
    """Pictures that are the one before once more, but for the film's grain, which is drawn anew for
    each: with it every frozen picture used to pass for a living one. Seen in patches of 32 pixels
    the grain is gone (the 2 percent that change most: up to 0.5 of a level, after compression too),
    and even a man who only listens, with the lamps behind him, changes some of them (1.1 and more).
    who: function(i) -> his outline, 0..1, or None. Then a man frozen before a hall that goes on
    is found too, by the patches of 16 pixels inside it (0.4 frozen, 2.7 and more walking). close: he
    does not walk, he only listens: that is told from grain in larger patches, and before it is compressed. -> [picture]"""
    size, top, him = ((40, 22), 98, STILL) if close else ((80, 45), 90, him)
    cells = lambda f, size: cv2.resize(f.astype(np.float32), size, interpolation=cv2.INTER_AREA)
    out, last = [], None
    for i, f in enumerate(film):
        now = cells(f, (40, 22)), None if who is None else cells(f, size), None if who is None else cv2.resize(who(i), size, interpolation=cv2.INTER_AREA) > 0.9
        if last is not None:
            same = np.percentile(np.abs(now[0] - last[0]).mean(2), 98) < least
            if who is not None and not same and (now[2] & last[2]).sum() >= 12:
                same = np.percentile(np.abs(now[1] - last[1]).mean(2)[now[2] & last[2]], top) < him
            if same:
                out.append(i)
        last = now
    return out


def leaps(film, odd=1.0, jump=1.85, light=0.4):
    """What the eye calls a jerk, in the pictures of one shot: one that both its neighbours deny
    (thrown aside, or out of its place in the row), a jump of the whole picture that does not come
    back, and black, white or suddenly lighter ones. Every change is held against the changes
    before and after it, so that a quick shot is not a fault. Sixty finished shots have 0.7, 1.5 and
    0.05 at most; 8 pixels aside give 1.3, a jump of 8 gives 2.2, black 3.1 and white 1.5.
    -> dict(odd=[], jump=[], light=[])"""
    g = np.stack([cv2.cvtColor(cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY) for f in film]).astype(np.float32)
    off = lambda a, b: np.abs(a - b).mean((1, 2))
    n, m, d, two = len(g), g.mean((1, 2)), off(g[1:], g[:-1]), off(g[2:], g[:-2])
    round_ = lambda v, i, k: np.median(np.r_[v[max(0, i - 6):i], v[i + k:i + k + 6]])
    out = dict(odd=[i + 1 for i in range(n - 2) if min(d[i], d[i + 1]) > odd * (two[i] + 0.5)], jump=[], light=[])
    if n > 4:
        out["light"] = [i for i in range(n) if abs(np.log((m[i] + 2) / (round_(m, i, 1) + 2))) > light]
        told = {*out["odd"], *out["light"]}
        out["jump"] = [i + 1 for i in range(n - 1) if d[i] > jump * (round_(d, i, 1) + 0.5) and not {i, i + 1} & told]
    return out


# ------------------------------------------------------- body against its joints
def order(tracks, fps=FPS):
    """Who starts first: seconds until each track has made half of its largest
    move away from where it was. Eyes, neck, chest must come in this order."""
    out = {}
    for k, x in tracks.items():
        x = np.asarray(x, float) - np.asarray(x, float)[0]
        top = np.abs(x).max()
        out[k] = round(float(np.argmax(np.abs(x) > 0.5 * top) / fps), 3) if top > 1e-6 else None
    return out


def lengths(fk):
    """Largest change of any bone length, millimetres. Must be nil."""
    from .body import PARENT

    return round(1000 * max(float(np.ptp(np.linalg.norm(fk[k][1] - fk[p][1], axis=1))) for k, p in PARENT.items()), 4)
