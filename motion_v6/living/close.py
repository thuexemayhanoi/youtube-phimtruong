"""Shot type "close" with a living body.

    1. V5's face networks play the head, on a green screen, exactly as before.
    2. body.Rig moves neck, collarbones, ribs, back and sleeves under it.
    3. The painter (FastWan2.2, Apache-2.0) sees that moving picture and paints the
       robe again, so that folds open and close with the body. He may do as he
       likes with the cloth, hardly anything with the hall, nothing with the head.
    4. Head and hall come back from step 2, sharp; only the cloth is his.
"""

import hashlib
import json
import time
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

from engine import act, qa, shot as S, walk
from engine.act import FPS

from . import VERSION, body

W, H = 1280, 720
PH = 704  # the painter works in steps of 32


def compose(actor, rig, a, track, back, frame, camera, air, look=None):
    """Like V5's shot.close, but the body is a rig. Yields for every picture:
    picture before the grade, outline, head (both 0..1), hall behind him."""
    n = len(a["perf"]["pitch"])
    look = dict(blur=11, wrap=0.35, set_gain=0.80, smoke=0.16) | (look or {})
    push = np.linspace(0, 1, n)
    push = push * push * (3 - 2 * push) * 0.35 + push * 0.65
    rng = np.random.default_rng(look.get("seed", 3))
    hand = gaussian_filter1d(rng.normal(0, 1, (n + 60, 2)), 9, axis=0)[30:30 + n]
    hand = hand / hand.std(0) * [1.3, 0.9]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    buf, chins = [], []
    for rgb, al, d in actor.frames(a["perf"]):
        buf.append(((rgb * 65535).astype(np.uint16), (al * 255).astype(np.uint8))), chins.append(d)
    chins = np.array(chins)
    j, sway, log = track
    d = rig.moves(body.forward(j, sway), a["breath"])
    # A beard hangs from the jaw: late, and more so towards its tip.
    fh, ex, chin, f = actor.face_h, actor.eyes[0], actor.chin_y, a["facing"]
    g = rig.GRID
    at = (int(chin / g), int(np.clip(actor.p.pts[:, 0].mean() / g, 0, rig.gw - 1)))
    jaw = chins + d[:, at[0], at[1]]
    slow = np.stack([act.spring(gaussian_filter1d(jaw[:, q], 0.8), 1.9, 0.42) for q in (0, 1)], 1)
    long = float(np.clip(((actor.tip - chin) / fh - 0.10) / 0.60, 0.25, 1))
    head = np.clip(1 - _plate(actor, actor.torso) * 1.0, 0, 1)
    head[int(min(actor.h, actor.tip + 0.04 * fh)):] = 0
    head = (head * 255).astype(np.uint8)
    for i in range(n):
        rgb, al = buf[i]
        buf[i] = None
        z = 1 + camera.get("push", 0.03) * push[i]
        cx, cy = camera.get("slide", 0) * push[i] + hand[i, 0], camera.get("rise", 0) * push[i] + hand[i, 1]
        ox, oy = frame.o + actor.eyes * frame.s
        qx = ((xx - ox - cx) / z + ox - frame.o[0]) / frame.s
        qy = ((yy - oy - cy) / z + oy - frame.o[1]) / frame.s
        mx, my = rig.back(d[i], qx, qy)
        reach = np.clip((my - chin) / max(1.0, actor.tip - chin), 0, 1)
        hang = np.clip((my - chin + 0.10 * fh) / (0.30 * fh), 0, 1) ** 1.3 * np.exp(-((mx - ex - 0.10 * fh * f) / (0.28 * fh)) ** 2) * np.clip((actor.tip + 0.22 * fh - my) / (0.22 * fh), 0, 1)
        led = np.interp(my, np.arange(actor.h), actor.led)
        swing = [hang * long * ((slow[i, q] - jaw[i, q]) * (0.35 + 0.65 * reach) + chins[i, q] * (1 - led) * (1 - 0.35 * reach)) for q in (0, 1)]
        mx, my = (mx - swing[0]).astype(np.float32), (my - swing[1]).astype(np.float32)
        c = cv2.remap(rgb, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 65535
        al = cv2.remap(al, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255
        hd = cv2.remap(head, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255
        bg = S.bokeh(air.lamps(back(i), i), look["blur"])
        bg = air.haze(bg * look["set_gain"], i, look["smoke"], 1.6)
        inner = np.clip(1 - S._blur(al, 9), 0, 1)[..., None] * al[..., None]
        c = 1 - (1 - c) * (1 - S._blur(bg, 22) * inner * look["wrap"] * 1.6)
        c = c * (1 + 0.45 * float(air.fire[i].mean()) + 0.25 * float(air.fire[i, 2, 2]))
        yield c * al[..., None] + bg * (1 - al[..., None]), al, hd * al, bg, (cx, cy)


def _plate(actor, x):
    """From the animated square back to the whole still; outside it: torso below, head above."""
    inv = cv2.invertAffineTransform(actor.Mk)
    inside = cv2.warpAffine(np.ones_like(x, np.float32), inv, (actor.w, actor.h))
    y = cv2.warpAffine(x.astype(np.float32), inv, (actor.w, actor.h), flags=cv2.INTER_LINEAR)
    low = (np.arange(actor.h)[:, None] > actor.chin_y).astype(np.float32)
    return y * inside + low * (1 - inside)


def over(im, i, bg, move, air, look):
    """What is nearer than the actor, and the air between."""
    if look.get("front"):
        near = look["front"](i, move)
        im = im * (1 - near[..., 3:]) + near[..., :3]
    return air.motes(air.haze(im, i, look["smoke"] * 0.22, 2.6, bg), i).astype(np.float32)


def freedom(alpha, head, cloth=0.80, hall=0.12, skin=0.0, more=None):
    """How far the painter may go, for each of his tokens (32 x 32 pixels, four
    pictures): cloth much, hall little, head not at all. more: (mask, value)
    places that must be made up from nothing, like a hand that comes into view."""
    from engine import video

    n = len(alpha)
    fit = lambda x: np.stack([cv2.resize(q, (W, PH), interpolation=cv2.INTER_AREA) for q in x])
    a, h = fit(alpha), fit(head)
    ring = np.stack([cv2.dilate(q, np.ones((41, 41), np.uint8)) for q in a])
    body_ = video.tokens(ring, 0.10)
    face = video.tokens(h, 0.35)
    cap = np.where(body_, cloth, hall).astype(np.float32)
    if more is not None:
        m, v = more
        cap = np.where(video.tokens(fit(m), 0.05), np.maximum(cap, v), cap)
    return np.where(face, skin, cap).astype(np.float32)


def paint(models, guide, first, cap, text, seed, steps, kept, log=print):
    """guide: (n, 720, 1280, 3) uint8. The slowest step by far, so it is kept."""
    import torch

    from engine import video

    n = len(guide)
    pad = (-(n - 1)) % 4
    full = np.concatenate([guide] + [guide[-1:]] * pad)
    small = np.stack([cv2.resize(q, (W, PH), interpolation=cv2.INTER_AREA) for q in full])
    light = video.Light(models)
    if not Path(kept).exists():
        z = light.encode(small)
        look = light.encode(small[:1] if first is None else cv2.resize(first, (W, PH), interpolation=cv2.INTER_AREA)[None])
        del small
        painter = video.Painter(models)
        parts, k, span = [], 0, 31
        while k < z.shape[2] - 1:
            g = z[:, :, k:k + span]
            x = painter.sample(text, g.shape[2:], seed, first=look if k == 0 else parts[-1][:, :, -1:], guide=g, strength=steps[0] / 1000, steps=steps, cap=cap[k:k + span], log=log)
            parts.append(x)
            k += g.shape[2] - 1
        x = torch.cat([parts[0]] + [p[:, :, 1:] for p in parts[1:]], 2)
        Path(kept).parent.mkdir(parents=True, exist_ok=True)
        torch.save(x, str(kept) + ".part")
        Path(str(kept) + ".part").replace(kept)
        del painter
    film = light.decode(torch.load(kept, weights_only=True))[:n]
    return film


def key(*what):
    h = hashlib.sha256(VERSION.encode())
    for w in what:
        h.update(w.tobytes() if isinstance(w, np.ndarray) else w.read_bytes() if isinstance(w, Path) else json.dumps(w, sort_keys=True, default=str).encode())
    return h.hexdigest()[:16]


def unite(film, g, k):
    """The painter's cloth, the photograph's head and the hall, in one light."""
    air, look = k["air"], k["look"]
    n = len(film)
    lum = np.float32([0.3, 0.59, 0.11])
    big = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)
    gain = []
    for i in range(n):  # his tones on the cloth, against those of the guide
        m = (g["al"][i] > 200) & (g["hd"][i] < 20)
        a, b = (x[::4, ::4][m[::4, ::4]].astype(np.float32) / 255 for x in (big(film[i]), g["im"][i]))
        gain.append(np.clip((b.mean(0) + 0.01) / (a.mean(0) + 0.01), 0.7, 1.4) if len(a) > 50 else np.ones(3))
    gain = gaussian_filter1d(np.array(gain, np.float32), 4, axis=0, mode="nearest")
    for i in range(n):
        y = big(film[i]).astype(np.float32) / 255 * gain[i]
        y = y + 0.35 * (y - cv2.GaussianBlur(y, (0, 0), 1.5))
        x = g["im"][i].astype(np.float32) / 255
        al, hd = g["al"][i].astype(np.float32) / 255, g["hd"][i].astype(np.float32) / 255
        him = cv2.GaussianBlur(cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), (0, 0), 7)
        keep = cv2.GaussianBlur(cv2.dilate(hd, np.ones((5, 5), np.uint8)), (0, 0), 3.0)
        m = (him * (1 - keep.clip(0, 1)))[..., None]
        yield over((x * (1 - m) + y * m).clip(0, 1), i, g["bg"][i].astype(np.float32) / 255, tuple(g["mv"][i]), air, look)
