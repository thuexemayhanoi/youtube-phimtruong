"""Detectors. They find faults; none of them can award a pass for looks or acting.

Every measure says how sure it is. What cannot be seen is reported as not
measurable, never as zero error."""

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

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


def tracked_slip(film, spots, floor, on, height=512, box=12, search=14, lift=10):
    """Slip measured on the finished picture, camera taken out.

    film: uint8 (n, H, W, 3). spots: (n, 2) where the standing point of the boot is
    drawn (pixels) by the engine. floor: function(i, j, xy) -> where a point of the
    floor seen at xy in picture i lies in picture j. For each contact the patch of
    the boot around the spot is followed from its middle picture outwards and
    compared with where the floor under it went. The patch sits `lift` pixels above
    the sole (at 720 high), on leather: with half of it on the floor it held on to the
    floor and found nothing. Result in pixels of a picture `height` high, with the
    correlation as confidence."""
    n, H, W = film.shape[:3]
    g = lambda i: cv2.cvtColor(film[i], cv2.COLOR_RGB2GRAY)
    out = []
    for a, b in runs(on, 3):
        m = (a + b) // 2
        up = lift * H / 720
        x, y = spots[m][0], spots[m][1] - up
        r = round(box * H / 720)
        if not (r + 1 < x < W - r - 1 and r + 1 < y < H - r - 1):
            out.append(dict(a=int(a), b=int(b), px=None, sure=0.0, why="ngoài khung"))
            continue
        ref = g(m)[round(y) - r:round(y) + r + 1, round(x) - r:round(x) + r + 1]
        if ref.std() < 2.0:
            out.append(dict(a=int(a), b=int(b), px=None, sure=0.0, why="không đủ chi tiết"))
            continue
        worst, sure = 0.0, 1.0
        for i in range(a, b):
            fx, fy = floor(m, i, (x, y + up))
            fy -= up
            s = round(search * H / 720)
            x0, y0 = round(fx) - r - s, round(fy) - r - s
            win = g(i)[max(0, y0):y0 + 2 * (r + s) + 1, max(0, x0):x0 + 2 * (r + s) + 1]
            if win.shape[0] < ref.shape[0] or win.shape[1] < ref.shape[1]:
                continue
            c = cv2.matchTemplate(win, ref, cv2.TM_CCOEFF_NORMED)
            _, top, _, at = cv2.minMaxLoc(c)
            px, py = at
            sub = lambda v, k: 0.0 if not 0 < k < len(v) - 1 else 0.5 * (v[k - 1] - v[k + 1]) / (v[k - 1] - 2 * v[k] + v[k + 1] - 1e-9)
            px, py = px + sub(c[at[1]], at[0]), py + sub(c[:, at[0]], at[1])
            d = np.hypot(max(0, x0) + px + r - fx, max(0, y0) + py + r - fy)
            worst, sure = max(worst, d), min(sure, top)
        out.append(dict(a=int(a), b=int(b), px=round(worst * height / H, 2), sure=round(float(sure), 2)))
    return out


def drift(film, guide, spots, on, height=512, box=(34, 22), search=9, lift=14, hem=None):
    """How far the painter let a standing boot wander from where it was staged.

    The staged walk (guide) has feet locked to the floor to a tenth of a millimetre and
    the floor of the finished shot is the staged floor. So whatever the boot, or the hem
    that hides it, moves against the guide while it stands is slip added by painting.
    Both pictures show the same thing at the same moment: rolling heels, a camera on the
    move and a swinging hem do not count as slip, as they would when a patch is followed
    through time. hem: the row where the robe ends above that spot; what lies over it is
    cloth, which the painter may move, and no boot. -> like tracked_slip"""
    H, W = film.shape[1:3]
    k = H / 720
    rx, ry, s, up = round(box[0] * k), round(box[1] * k), round(search * k), lift * k
    g = lambda f: cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) if f.ndim == 3 else np.asarray(f), (0, 0), 1.2 * k)
    sub = lambda v, i: 0.0 if not 0 < i < len(v) - 1 else 0.5 * (v[i - 1] - v[i + 1]) / (v[i - 1] - 2 * v[i] + v[i + 1] - 1e-9)
    out = []
    for a, b in runs(on, 3):
        off, sure = [], []
        for i in range(a, b):
            x, y = round(spots[i][0]), round(spots[i][1] - up)
            x0, x1, y0, y1 = max(s, x - rx), min(W - s, x + rx), max(s, y - ry), min(H - s, y + ry)
            if hem is not None:
                if spots[i][1] < hem[i] + 4 * k:
                    continue  # the robe hangs over the foot: only carpet to be seen, and that proves nothing
                y0 = max(y0, round(hem[i] + 2 * k))
            if x1 - x0 < rx or y1 - y0 < (ry if hem is None else 10 * k):
                continue
            y0, y1 = int(y0), int(y1)
            ref = g(guide[i])[y0:y1, x0:x1]
            if ref.std() < 2.0:
                continue
            c = cv2.matchTemplate(g(film[i])[y0 - s:y1 + s, x0 - s:x1 + s], ref, cv2.TM_CCOEFF_NORMED)
            _, top, _, (px, py) = cv2.minMaxLoc(c)
            off.append((px + sub(c[py], px) - s, py + sub(c[:, px], py) - s)), sure.append(top)
        if len(off) < max(3, 0.6 * (b - a)):
            out.append(dict(a=int(a), b=int(b), px=None, sure=0.0, why="ngoài khung hoặc không đủ chi tiết"))
            continue
        # A slide lasts; one picture in which grain wins over leather does not count.
        off = median_filter(np.array(off), (min(5, len(off) | 1), 1), mode="mirror")
        worst = np.linalg.norm(off - np.median(off, 0), axis=1).max()
        out.append(dict(a=int(a), b=int(b), px=round(float(worst) * height / H, 2), sure=round(float(np.percentile(sure, 20)), 2)))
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
def cloth_life(film, mask, stride=2):
    """Does the robe change, or does one picture of a robe slide about?

    Between pictures `stride` apart the cloth is laid back over itself with the
    best affine movement; what is left is folds opening and closing. mask: (n, H, W)
    where the cloth is, 0..1. -> dict(moves: px per second of the whole sheet,
    folds: change of shading left after it, percent of the cloth's own contrast)."""
    size = (640, round(640 * film.shape[1] / film.shape[2]))
    g = lambda i: cv2.GaussianBlur(cv2.cvtColor(cv2.resize(film[i], size, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY), (0, 0), 1.2).astype(np.float32)
    left, way = [], []
    for i in range(0, len(film) - 12, stride):
        k = i + 12  # half a second apart: long enough for a fold to change
        m = cv2.resize(np.asarray(mask[i], np.float32), size, interpolation=cv2.INTER_AREA)
        m = cv2.erode((m > 0.6).astype(np.uint8), np.ones((9, 9), np.uint8))
        if m.sum() < 1500:
            continue
        a, b = g(i), g(k)
        pts = cv2.goodFeaturesToTrack(a.astype(np.uint8), 300, 0.004, 6, mask=m)
        if pts is None or len(pts) < 12:
            continue
        q, ok, _ = cv2.calcOpticalFlowPyrLK(a.astype(np.uint8), b.astype(np.uint8), pts, None, winSize=(21, 21), maxLevel=3)
        ok = ok.ravel() == 1
        if ok.sum() < 12:
            continue
        M, _ = cv2.estimateAffine2D(pts[ok], q[ok], ransacReprojThreshold=2.0)
        if M is None:
            continue
        c = cv2.warpAffine(b, M, size, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        on = m > 0
        aa, cc = a[on], c[on]
        cc = (cc - cc.mean()) * aa.std() / (cc.std() + 1e-6) + aa.mean()
        left.append(float(np.abs(aa - cc).mean() / (aa.std() + 1e-6)))
        way.append(float(np.linalg.norm((q - pts)[ok].reshape(-1, 2), axis=1).mean()) * 2)
    if not left:
        return dict(moves=None, folds=None)
    return dict(moves=round(float(np.mean(way)) * film.shape[2] / 640, 1), folds=round(100 * float(np.mean(left)), 1))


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


def stuck(film, least=0.10):
    """Frozen pictures: nothing at all changes, not even the air. A man who stands
    still on purpose is no fault, because lamps, breath and grain go on."""
    s = np.stack([cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA) for f in film]).astype(np.float32).mean(3)
    d = np.abs(np.diff(s, axis=0)).mean((1, 2))
    return [int(i) + 1 for i in np.flatnonzero(d < least)]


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
