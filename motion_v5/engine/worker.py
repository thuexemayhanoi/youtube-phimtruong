"""Renders one shot in its own process, so memory is returned afterwards.
Usage: python -m engine.worker spec.json"""

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

from . import act, qa, shot as S, walk
from .act import FPS
from .plan import whole

HERE = Path(__file__).resolve().parents[1]
W, H = 1280, 720


class Out:
    """Near-lossless intermediate, readable by any tool."""

    def __init__(self, path):
        self.tmp, self.path = Path(str(path) + ".part.mkv"), Path(path)
        self.p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                   "-c:v", "libx264rgb", "-preset", "veryfast", "-crf", "8", str(self.tmp)], stdin=subprocess.PIPE)
        self.keep = []

    def add(self, f):
        self.p.stdin.write(f.tobytes())
        self.keep.append(f)

    def done(self):
        self.p.stdin.close()
        if self.p.wait():
            raise RuntimeError("ffmpeg")
        self.tmp.replace(self.path)
        return np.stack(self.keep)


def _voice(sp):
    if "voice" not in sp:
        return None
    import soundfile as sf

    w, sr = sf.read(sp["voice"]["wav"])
    return dict(wav=w if w.ndim == 1 else w.mean(1), sr=sr, start=sp["voice_at"], phones=[tuple(p) for p in sp["voice"]["phones"]])


def _set(sp, haze=0.0, walked=False):
    """walked: the version of the place whose floor is free to walk on."""
    s = sp["set_spec"]
    return walk.Set3D(HERE / "sets" / (walked and s.get("walk_plate") or s["plate"]), s["horizon"], s["vanish"], haze=haze)


def _plate(c, size="close", facing=1):
    """An actor's still, dressed and turned to face right (1) or left (-1)."""
    p = c["plates"][size]
    rgba = np.asarray(Image.open(HERE / "cast" / f"{p['file']}.webp").convert("RGBA"))
    parts = np.asarray(Image.open(HERE / "cast" / f"{p['file']}.parts.webp").convert("RGB"))
    if c.get("dye"):
        rgba = S.dye(rgba, parts[..., 1], c["dye"], c.get("dye_gain", 1.0))
    x, y, r = p["box"]
    if facing != p.get("faces", 1):
        rgba, parts, x = rgba[:, ::-1].copy(), parts[:, ::-1].copy(), rgba.shape[1] - 1 - x
    return dict(rgba=rgba, torso=parts[..., 0], box=(x, y, r), pale_brows=c.get("pale_brows"))


def _shoulder(sp, n):
    """The listener's shoulder at the edge of the picture, far out of focus: it tells
    to whom the line is spoken and gives the shot depth."""
    b, side = sp.get("over_plate"), sp["facing"]  # he stands where the speaker looks
    if not b:
        return None
    rgba = np.asarray(Image.open(HERE / "cast" / f"{b['file']}.webp").convert("RGBA")).astype(np.float32) / 255
    x, y = b["collar"]
    if side > 0:
        rgba, x = rgba[:, ::-1], rgba.shape[1] - 1 - x
    ppm = 1750.0  # nearer to the camera than the speaker
    k = ppm / b["ppm"] / 4  # a quarter of the size: it is a blur anyway
    at = (W / 2 + side * (W / 2 + 0.085 * ppm)) / 4 + 20 - k * x, 0.70 * H / 4 + 20 - k * y
    q = cv2.warpAffine(np.dstack([rgba[..., :3] * rgba[..., 3:] * 0.55, rgba[..., 3]]), np.float32([[k, 0, at[0]], [0, k, at[1]]]), (W // 4 + 40, H // 4 + 40), flags=cv2.INTER_LINEAR)
    q = cv2.GaussianBlur(q, (0, 0), 5.0)
    body = act.stillness(n, sp["seed"] + 21)["sway"] * ppm * 1.5
    body[:, 1] -= 0.006 * ppm * act.breath(n, (), sp["seed"] + 22)
    return lambda i, move: cv2.warpAffine(q, np.float32([[4, 0, -80 + body[i, 0] - 2.5 * move[0]], [0, 4, -80 + body[i, 1] - 2.5 * move[1]]]), (W, H), flags=cv2.INTER_LINEAR)


def close(sp, out):
    from . import face
    from .air import Air

    c, n = sp["cast_spec"], sp["frames"]
    t0 = time.time()
    nets = face.Networks(sp["models"])
    v = _voice(sp)
    speaks = v is not None and not sp.get("hears")
    joy = act.Joy(sp["models"]) if speaks else None
    a = act.perform(dict(mood=sp["mood"], beats=sp["beats"], facing=sp["facing"], mouth=c.get("mouth", 1.0), listen=None if speaks else v), n, v if speaks else None, joy, sp["seed"])
    actor = S.Actor(nets, _plate(c, sp["size"], sp["facing"]))
    fr = S.Framing(actor, **sp["framing"])
    hall = _set(sp)
    ang = sp["set_spec"]["angles"][str(sp["facing"])]
    x, y, z = ang["cam"]
    near = sp["size"] == "close"  # same direction, longer lens, softer distance
    lens, blur = ang["focal"] * (1.32 if near else 1.0), 12 if near else 6
    back = lambda i: hall.view((x - 0.12 * i / n * sp["facing"], y, z + (0.18 if near else 0.10) * i / n), ang["yaw"], lens * (1 + 0.012 * i / n), (W, H)).clip(0, 1)
    air = Air(n, sp["seed"] + 7)
    prep = time.time() - t0
    t0 = time.time()
    w = Out(out)
    for i, im in enumerate(S.close(actor, a, back, fr, sp["camera"], air, dict(blur=blur, seed=sp["seed"], front=_shoulder(sp, n)))):
        w.add(S.grade(im, sp["start"] + i))
    film = w.done()
    spent = time.time() - t0
    loud = act.loudness(v["wav"], v["sr"], n, v["start"]) if speaks else None
    ex, ey = actor.eyes * fr.s + fr.o
    fh = actor.face_h * fr.s
    m = dict(picture=qa.picture(film), face=qa.face(nets, film, (ex, ey + 0.15 * fh, 0.85 * fh), actor.p, sp["models"], loud, 1 if speaks else 2)[0],
             acting=a["log"], device=nets.device, prepare_s=round(prep, 1), render_s=round(spent, 1), s_per_frame=round(spent / n, 2))
    return m


def match(film, guide, amount=0.35, colour=0.55):
    """The painter likes bright, strong colour and drifts towards it. Frame by
    frame its tones are led part of the way back to the guide. Only part: the
    light he puts on a figure is what ties it to the room."""
    lum, q = np.float32([0.3, 0.59, 0.11]), np.linspace(0.002, 0.998, 48)
    at, base, step, power = np.arange(0, len(film), 4), [], [], []
    for i in at:
        a, b = (x[::4, ::4].reshape(-1, 3).astype(np.float32) / 255 for x in (film[i], guide[i, ..., :3]))
        la, lb = a @ lum, b @ lum
        x = np.quantile(la, q) + np.arange(48) * 1e-5
        base.append(x), step.append(np.quantile(lb, q) - x)
        power.append(np.clip(np.abs(b - lb[:, None]).mean() / max(1e-3, np.abs(a - la[:, None]).mean()), 0.5, 1.1))
    calm = lambda v, s: gaussian_filter1d(np.array(v, np.float32), s, axis=0, mode="nearest")
    base, step, power = calm(base, 2.5), calm(calm(step, 2.5).T, 1.5).T, calm(power, 2.5)
    for i, f in enumerate(film):
        k = min(i / 4, len(at) - 1)
        j, u = int(k), k - int(k)
        mix = lambda v: v[j] * (1 - u) + v[min(j + 1, len(at) - 1)] * u
        x = f.astype(np.float32) / 255
        l = x @ lum
        m = np.maximum(l + amount * np.interp(l, mix(base), mix(step)), 0.004)
        y = x * (m / np.maximum(l, 0.012))[..., None]
        yield (m[..., None] + (y - m[..., None]) * (1 + colour * (float(mix(power)) - 1))).clip(0, 1).astype(np.float32)


def room(take, who, plan, colour=0.9, light=0.15):
    """Place by place the hall goes back to the tone it has in the photograph:
    the painter turns an old brown-red carpet into a crimson one. Only broad
    patches are led back (24 pixels and more); what he drew stays."""
    lum = np.float32([0.3, 0.59, 0.11])
    for y, a, g in zip(take, who, plan):
        h, w = y.shape[:2]
        few = lambda v: cv2.resize(v, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
        p, q = few(y), few(g[..., :3].astype(np.float32) / 255)
        free = 1 - np.maximum(cv2.dilate(few(a), np.ones((3, 3))), few(g[..., 3].astype(np.float32) / 255))
        lp, lq = p @ lum + 0.012, q @ lum + 0.012
        soft = lambda v: cv2.GaussianBlur(v, (0, 0), 6)
        have = soft(free) + 1e-3
        hue = lambda c, l: soft(c * free[..., None]) / (soft(l * free) + 1e-4)[..., None]
        k = np.clip(soft(lq * free) / have / np.maximum(soft(lp * free) / have, 1e-3), 0.5, 1.6) ** light
        big = lambda v: cv2.resize(v, (w, h), interpolation=cv2.INTER_CUBIC)
        out = (y + colour * (y @ lum)[..., None] * big(hue(q, lq) - hue(p, lp))) * big(k)[..., None]
        m = big(a)[..., None].clip(0, 1)
        yield (y * m + out * (1 - m)).clip(0, 1).astype(np.float32)


def robe(take, who, marks, cloth, sash=None, threads=None, hair=None):
    """Same robe, same colour as in the close shots, and steady from step to step.
    take() -> the painted pictures, who: his outline, marks: how high collar, sash
    and hem are.
    The painter lets folds in the light turn grey; here they stay one cloth, and
    a sash given by its colour stays that red. Skin and lamplight on the edges
    are left alone. threads: the weave of the linen, 127 = none, which moves with
    the simulated cloth and which the painter's cloth lacks. hair: where loose
    hair hangs over the robe; it stays black."""
    lum, want = np.float32([0.3, 0.59, 0.11]), np.float32(cloth)
    hue = want / (want @ lum)
    way = want - want @ lum
    way /= np.linalg.norm(way)
    red = None if sash is None else np.float32(sash) / (np.float32(sash) @ lum)

    def masks(y, a, at, locks):
        a = cv2.resize(a, (y.shape[1], y.shape[0]), interpolation=cv2.INTER_LINEAR)
        v = (np.arange(y.shape[0], dtype=np.float32) / y.shape[0])[:, None]
        ramp = lambda q, soft=0.02: np.clip(q / soft + 0.5, 0, 1)
        collar, s0, s1, hem = at
        tint, r = (y - (y @ lum)[..., None]) @ way, (y[..., 0] - y[..., 1]) / (y.max(2) + 0.08)
        warm, band = np.clip((r - 0.36) / 0.14, 0, 1), ramp(v - s0 + 0.03) * ramp(s1 + 0.03 - v)
        body = a * ramp(v - collar + 0.030) * ramp(hem + 0.012 - v)  # below the hem his boots
        if locks is not None:
            locks = cv2.GaussianBlur(cv2.dilate(cv2.resize(locks, (y.shape[1], y.shape[0]), interpolation=cv2.INTER_AREA), np.ones((13, 13), np.uint8)).astype(np.float32) / 255, (0, 0), 2)
            body = body * (1 - (1.3 * locks).clip(0, 1) * np.clip((0.15 - cv2.GaussianBlur(y @ lum, (0, 0), 1.0)) / 0.05, 0, 1))
        return body * (1 - warm) * np.clip((tint + 0.125) / 0.04, 0, 1), body * warm * band, body * warm * (1 - band)

    level, redness, lit = [], [], []
    hair = [None] * len(marks) if hair is None else hair
    for y, a, at, locks in zip(take(), who, marks, hair):
        q = y[::2, ::2]
        m, r, _ = masks(q, a, at, locks)
        level.append(float(np.median((q @ lum)[m > 0.8])))
        seen = (q @ lum)[r > 0.5]
        redness.append(float(np.median(seen)) if len(seen) > 120 else np.nan)
        lit.append(float(np.percentile(seen, 85)) if len(seen) > 120 else np.nan)
    level = gaussian_filter1d(np.array(level, np.float32), 5, mode="nearest")
    if red is not None and np.isfinite(redness).any():
        there = np.flatnonzero(np.isfinite(redness))
        whole = lambda v, s: gaussian_filter1d(np.interp(np.arange(len(v)), there, np.float32(v)[there]), s, mode="nearest")
        gain = np.clip(float(np.float32(sash) @ lum) / whole(redness, 5), 0.25, 1.3)
        top = whole(lit, 0.6) * gain  # the painter lights the sash up and darkens it within a few pictures
        gain = gain * np.minimum(1, 1.15 * np.median(top) / top)
    else:
        red = None
    for i, (y, a, at, now) in enumerate(zip(take(), who, marks, level)):
        m, r, hands = masks(y, a, at, hair[i])
        m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None]
        z = y * float(np.clip(want @ lum / now, 0.35, 1.2))
        l = (z @ lum)[..., None]
        k = 0.62 * (1 - 0.75 * np.clip((l - 0.06) / 0.22, 0, 1))  # dyed cloth: deep blue in the shade, paler where light grazes it
        z = k * l * hue + (1 - k) * z
        z = z + 0.40 * np.clip((l - 0.06) / 0.20, 0, 1) * (l * np.float32([1.30, 0.94, 0.60]) - z)  # and the light in this hall is lamplight
        z = z * np.where(l > 0.40, 0.40 + 0.25 * np.tanh((l - 0.40) / 0.35), l) / np.maximum(l, 1e-3)  # rough linen does not shine
        if threads is not None:
            z = z * (1 + 0.16 * (threads[i].astype(np.float32) / 255 - 0.5))[..., None]
        # Headcloth, hair and boots are black; the painter leaves a green or brown cast.
        a = cv2.resize(a, (y.shape[1], y.shape[0]), interpolation=cv2.INTER_LINEAR)
        v = np.arange(y.shape[0], dtype=np.float32) / y.shape[0]
        up = np.maximum(np.clip((at[0] + 0.10 - v) / 0.03, 0, 1), np.clip((v - at[3]) / 0.02, 0, 1))[:, None]
        l = y @ lum
        k = cv2.GaussianBlur(a * up * np.clip((0.22 - l) / 0.08, 0, 1) * np.clip((0.075 - (y[..., 0] - y[..., 2])) / 0.03, 0, 1) * (1 - m[..., 0]), (0, 0), 0.8)[..., None]
        out = y * (1 - m - k) + z * m + 0.85 * l[..., None] * np.float32([1.03, 1.0, 0.97]) * k
        if red is not None:
            r = cv2.GaussianBlur(r, (0, 0), 1.0)[..., None]
            v = y * float(gain[i])
            out = out * (1 - r) + (0.75 * (v @ lum)[..., None] * red + 0.25 * v) * r
        hands = cv2.GaussianBlur(hands, (0, 0), 1.0)[..., None]  # tanned skin, not the red of the sash
        out = out * (1 - hands) + np.minimum((y @ lum)[..., None], 0.24) * np.float32([1.50, 0.88, 0.62]) * hands
        yield out.clip(0, 1).astype(np.float32)


def crown(take, who, plan):
    """His own headcloth and bun, from the still, in the painter's light. The
    painter was shown them, makes a hat of them all the same and sets it a little
    aside, so his version is taken out of the hall first. The loose hair below,
    the ear and the cheek he paints better than a flat picture shows them.
    Yields the picture and the full outline of the actor."""
    lum, soft, dot = np.float32([0.3, 0.59, 0.11]), S._blur, lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
    for y, a, g in zip(take, who, plan):
        h, w = y.shape[:2]
        a = cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR).clip(0, 1)
        top = g[..., 8]
        if top.max() < 128:
            yield y, a
            continue
        ys, xs = np.nonzero(top > 8)
        box = slice(max(0, ys.min() - 60), ys.max() + 40), slice(max(0, xs.min() - 70), xs.max() + 70)
        v, me, q, t = y[box], a[box], g[box][..., :3].astype(np.float32) / 255, top[box].astype(np.float32) / 255
        end = int(np.flatnonzero((t > 0.5).any(1))[-1])  # the lower edge of the headcloth
        near = cv2.dilate((t > 0.3).astype(np.uint8), dot(57))
        near[end + 3:] = 0
        gone = cv2.dilate(((me > 0.06) & (near > 0)).astype(np.uint8), dot(13))
        gone[end + 5:] = 0
        gone[g[box][..., 6] > 100] = 0  # under the headcloth his own painted hair may stay
        # What the hall looks like there: carried in from around the hole, near before far.
        known = (1 - gone) * (me < 0.06)
        fill, have = v * known[..., None], known.astype(np.float32)
        base = known.astype(np.float32)
        for s in (3, 7, 16, 40):
            k = soft(base, s)
            need = np.clip(1 - have, 0, 1) * np.clip(k / 0.05, 0, 1)
            fill = fill + soft(v * base[..., None], s) / np.maximum(k, 1e-4)[..., None] * need[..., None]
            have = have + need
        hole = soft(gone.astype(np.float32), 2.0)[..., None]
        clean = v * (1 - hole) + fill / np.maximum(have, 1e-3)[..., None] * hole
        light = lambda c: soft((c @ lum) * t, 10) / (soft(t, 10) + 1e-3)
        fine = q @ lum
        broad = soft(fine * t, 5) / (soft(t, 5) + 1e-3)
        tone = (broad + 0.55 * (fine - broad)) * np.clip(light(v) / np.maximum(light(q), 1e-3), 0.5, 1.1) ** 0.6 * 0.80  # the still was lit from the front: flatter folds, darker cloth
        q = tone.clip(0, 1)[..., None] * np.float32([1.03, 1.0, 0.98])
        m = soft(t, 0.7)[..., None]
        y = y.copy()
        y[box] = clean * (1 - m) + q * m
        a[box] = np.maximum(me * (1 - hole[..., 0]), t)
        yield y, a


def rim(me, back):
    """Lamplight on his outline, from above on both sides: amber, stronger where
    the hall behind him glows. It is what parts a dark robe from a dark hall."""
    wide = S._blur(me, 6)
    gx, gy = cv2.Sobel(wide, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(wide, cv2.CV_32F, 0, 1, ksize=3)
    k = np.sqrt(gx * gx + gy * gy) + 1e-5
    side = np.clip(0.70 * np.abs(gx) / k + 0.75 * gy / k, 0, 1)  # the outline looks up or sideways, never down
    thin = me * np.clip(1 - cv2.GaussianBlur(me, (0, 0), 2.4), 0, 1) * 1.2
    broad = me * np.clip(1 - S._blur(me, 9), 0, 1) * 0.35
    glow = S._blur(back, 22)
    return (cv2.GaussianBlur((thin + broad) * side, (0, 0), 0.7)[..., None] * (0.30 * np.float32([0.95, 0.58, 0.28]) + 1.1 * glow)).clip(0, 1).astype(np.float32)


def lens(room, me, coc):
    """Depth of field: the hall softens with its distance from him. He is kept
    out of the blur, or he would bleed into it."""
    keep = 1 - me
    out = room
    for s, a, b in ((0.9, 0.10, 0.45), (1.9, 0.45, 0.90)):
        soft = cv2.GaussianBlur(room * keep, (0, 0), s) / (cv2.GaussianBlur(keep[..., 0], (0, 0), s) + 1e-3)[..., None]
        t = np.clip((coc - a) / (b - a), 0, 1)
        out = out * (1 - t) + soft * t
    return out


def _paint(sp, video, z, kept, look=None, cap=None):
    """look: latent of the first picture, the actor's real back view in the hall.
    cap: how far he may go, place by place."""
    import torch

    painter = video.Painter(sp["models"])
    parts, k, span = [], 0, 31  # up to 121 frames at a time, joined on a shared frame
    while k < z.shape[2] - 1 or k == 0:
        g = z[:, :, k:k + span]
        first = look if k == 0 else parts[-1][:, :, -1:]
        x = painter.sample(np.load(sp["text"]), g.shape[2:], sp["seed"], first=first, guide=g, strength=sp["strength"], steps=sp["paint_steps"], cap=None if cap is None else cap[k:k + span], log=lambda q: print(q, flush=True))
        parts.append(x)
        k += g.shape[2] - 1
        if g.shape[2] == 1:
            break
    x = torch.cat([parts[0]] + [p[:, :, 1:] for p in parts[1:]], 2)
    torch.save(x, kept.with_suffix(".part"))
    kept.with_suffix(".part").replace(kept)


def _who(film, mattes, cut):
    """Per frame, half size: the outline of the painted actor, hair and hem
    included. The cut-out network sees every second picture, optical flow carries
    its answer to the ones between."""
    n, h, w = mattes.shape
    out = [None] * n
    for i in sorted({*range(0, n, 2), n - 1}):
        ys, xs = np.nonzero(mattes[i] > 127)
        g = int(0.14 * (ys[-1] - ys[0]))
        t, d, l, r = max(0, ys.min() - g), min(h, ys.max() + g), max(0, xs.min() - 2 * g), min(w, xs.max() + 2 * g)
        a = np.zeros((h, w), np.float32)
        a[t:d, l:r] = cut.matte(film[i][t:d, l:r].copy())
        near = cv2.GaussianBlur(cv2.dilate(mattes[i], np.ones((71, 71), np.uint8)), (0, 0), 9).astype(np.float32) / 255
        out[i] = cv2.resize(a * near, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    gray = lambda i: cv2.cvtColor(cv2.resize(film[i], (w // 2, h // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    gy, gx = np.mgrid[0:h // 2, 0:w // 2].astype(np.float32)
    for i in range(n):
        if out[i] is None:
            pull = []
            for j in (i - 1, i + 1):
                f = dis.calc(gray(i), gray(j), None)
                pull.append(cv2.remap(out[j], gx + f[..., 0], gy + f[..., 1], cv2.INTER_LINEAR))
            out[i] = (pull[0] + pull[1]) / 2
    return np.stack([_firm(*q) for q in zip(out, film, mattes)])


def _firm(a, y, m):
    """Below the collar he is cloth: it ends sharply and nobody sees through it.
    a: his outline, half size, y: the painted picture, m: his outline in the guide."""
    h, w = a.shape
    half = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    y, m, dot = half(y), half(m), lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
    rows = np.flatnonzero((m > 0.5).any(1))
    if not len(rows):
        return a
    dyed = (cv2.GaussianBlur(y[..., 2] - y[..., 0], (0, 0), 0.8) > 0.012) & (y.max(2) < 0.30) & (cv2.dilate(m, dot(15)) > 0.5)  # the one blue thing in a hall of lamps
    dyed = cv2.morphologyEx(cv2.morphologyEx(dyed.astype(np.uint8), cv2.MORPH_CLOSE, dot(5)), cv2.MORPH_OPEN, dot(5)).astype(np.float32)
    foot = np.arange(h)[:, None] > rows[-1] - 0.20 * np.ptp(rows)  # black boots on a dark carpet: here the guide knows better
    boots = ((y.max(2) < 0.16) & (cv2.dilate(m, dot(7)) > 0.5) & foot).astype(np.uint8)
    boots = cv2.GaussianBlur(np.maximum(cv2.morphologyEx(boots, cv2.MORPH_OPEN, dot(3)).astype(np.float32), cv2.erode(m, dot(3)) * foot), (0, 0), 0.8)
    firm = np.maximum.reduce([np.clip((a - 0.30) / 0.45, 0, 1), cv2.erode(m, dot(9)), cv2.GaussianBlur(dyed, (0, 0), 0.6), boots])
    low = np.clip((np.arange(h) - rows[0] - 0.26 * np.ptp(rows)) / 6, 0, 1)[:, None]  # head and hair stay soft
    return (a * (1 - low) + firm * low).astype(np.float32)


def _free():
    """Give memory back to the machine before the painter asks for it."""
    import ctypes
    import gc

    gc.collect()
    try:
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except OSError:
        pass


def staged(sp, total, lead):
    """Actor, hall and camera of a walking shot, `lead` frames before it begins."""
    c, side = sp["cast_spec"], sp["facing"]
    back, boots, begin = c["plates"].get("back"), False, max(0.0, sp.get("clip_start", 0.0) - lead / FPS)
    if back:
        back = dict(back, rgba=np.asarray(Image.open(HERE / "cast" / f"{back['file']}.webp").convert("RGBA")))
        boots = whole(back)  # seen all the way down
        begin = walk.passing(sp["clip"], begin)
    glance = lambda t: side * float(np.interp(t, *zip(*sp.get("glance", [(0, 0)]))))
    w = walk.Walker(sp["clip"], total / FPS, FPS, start=begin, turn=[side * v for v in sp["turn"]], stout=c.get("stout", 1.2), glance=glance)
    w.n = total
    w.dress(seed=sp["seed"] % 97)
    st = walk.Stage(_set(sp, sp["set_spec"].get("haze", 0), walked=True), dict(robe=c["robe"], sash=c["sash"]), lens=1230.0, yaw=-13.0 * side, eye=222.0 if boots else 300.0, light=0.80, soft=3.2, tail=False)
    # A still that ends at the knees starts close and lets him walk away; with a
    # whole figure the camera keeps its distance, as an operator on a dolly does.
    cam = walk.camera(w, *((4.05, 4.2) if boots else (2.88, 5.05)), side=0.80 * side, seed=sp["seed"])
    st.origin = cam[0] - np.array([0.48 * side, 1.30, 0.95])
    if back:
        st.wear(w, cam[0], back, flip=side != back.get("faces", 1))
    return w, st, cam


def _crisp(film, plan):
    """The decoder works on four pictures at a time and draws the first ones softer:
    carpet and carvings would pulse six times a second. How much fine detail to
    add to or take from each picture, walls and floor apart, so that the whole
    shot is equally sharp."""
    fine = []
    for y, g in zip(film, plan):
        v = cv2.cvtColor(y, cv2.COLOR_RGB2GRAY).astype(np.float32)
        d = np.abs(v - cv2.GaussianBlur(v, (0, 0), 1.6 * v.shape[0] / H))
        free = cv2.resize(g[..., 3], (v.shape[1], v.shape[0]), interpolation=cv2.INTER_AREA) < 20
        n = len(v)
        fine.append([float(d[q][free[q]].mean()) for q in (slice(0, n // 2), slice(int(0.64 * n), n))])
    fine = np.array(fine, np.float32)
    k = np.clip(gaussian_filter1d(fine, 4, axis=0, mode="nearest") / fine, 0.6, 1.6) ** 1.8  # the grade softens the effect
    down = np.clip((np.arange(H, dtype=np.float32) / H - 0.50) / 0.14, 0, 1)[:, None, None]
    return [a * (1 - down) + b * down for a, b in k]


def finish(film, plan, who, marks, sp):
    """From the painter's pictures to the graded shot."""
    from .air import Air

    n, c = len(film), sp["cast_spec"]
    air = Air(n, sp["seed"] + 7)
    comb = np.float32([[0.25], [0.5], [0.25]])  # the decoder leaves a one-line comb
    wide = round(W * H / walk.H)
    x0 = (wide - W) // 2
    fit = lambda q: cv2.resize(q, (wide, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)[:, x0:x0 + W].astype(np.float32)
    take = lambda: room((cv2.filter2D(y, -1, comb) for y in match(film, plan)), who, plan)
    dressed = robe(take, who, marks, c["cloth"], c.get("sash_seen"), plan[..., 7], plan[..., 6] - plan[..., 8]) if c.get("cloth") else take()
    crisp = _crisp(film, plan)
    for i, (y, me) in enumerate(crown(dressed, who, plan)):
        y, me = fit(y), cv2.GaussianBlur(fit(me), (0, 0), 0.8)[..., None]
        y = (y + (crisp[i] - 1) * (y - cv2.GaussianBlur(y, (0, 0), 1.6))).clip(0, 1)
        under = fit(plan[i, ..., 4].astype(np.float32) / 255)[..., None]  # his weight on the carpet
        back = air.haze(air.lamps(y * (1 - 0.60 * under), i, 1.1), i, 0.06, 1.5)
        back = lens(back, me, fit(plan[i, ..., 5].astype(np.float32) / 255)[..., None])
        back = (back + 0.40 * (back - cv2.GaussianBlur(back, (0, 0), 1.6))).clip(0, 1)
        y = y + 0.30 * (y - cv2.GaussianBlur(y, (0, 0), 1.3))  # the painter's cloth and hair are a little soft
        head = fit(plan[i, ..., 6].astype(np.float32) / 255)[..., None]
        y = y.clip(0, 1) + 0.55 * rim(me[..., 0], back) * (1 - 0.30 * head) * (1 - y.clip(0, 1))
        y = air.motes(back * (1 - me) + air.haze(y, i, 0.04, 2.6) * me, i)
        yield S.grade(y, sp["start"] + i, dict(warm=0.05, exposure=1.10))


def walking(sp, out):
    """He turns his back and walks into the hall. Motion: a recorded person.
    Look: the actor's own back view, first picture of the shot. The painter
    carries that look along the motion."""
    import torch

    from . import video
    from .cutout import Cutter

    n, c = sp["frames"], sp["cast_spec"]
    back = c["plates"].get("back")
    lead = 4  # the step from the still to the painter's own light: shoot it, drop it
    pad = (-(n + lead - 1)) % 4
    total = n + lead + pad
    t0 = time.time()
    w, st, cam = staged(sp, total, lead)
    size = sp["paint_size"]
    box = Path(out).with_suffix(".tmp.npy")  # the guide waits on disk while the painter has the memory
    guide = np.lib.format.open_memmap(box, "w+", np.uint8, (total, walk.H, walk.W, 9))
    marks = []
    for i in range(total):
        guide[i, ..., :3] = (st.frame(w, i, cam[i]) * 255).astype(np.uint8)
        marks.append(st.marks(w, i, cam[i]))
        # beside the picture: his outline, his shadow, how far out of focus, his head, the weave, his headcloth
        guide[i, ..., 3:] = np.dstack([st.matte, (st.shade * 255).astype(np.uint8), (st.coc * 255).astype(np.uint8), st.top, st.threads, st.wrap])
    if back:
        guide[0, ..., :3] = (st.stand(w, cam[0]) * 255).astype(np.uint8)
    # Footfalls and cloth for the sound department, from the recording itself.
    steps, m = [], w.m
    f0 = int((w.start + lead / FPS) * m.fps)
    for foot in "lr":
        p = m.planted[foot].astype(int)
        for j in np.flatnonzero((p[1:] == 1) & (p[:-1] == 0)) + 1:
            t = (j - f0) / m.fps - 0.09  # the heel lands this much before the foot lies flat and still
            if 0 <= t < n / FPS:
                steps.append([round(float(t), 3), foot, 1.0])
    sk = np.stack([f["skirt"] for f in w.frames[lead:lead + n]])
    move = np.linalg.norm(np.diff(sk - sk.mean(1, keepdims=True), axis=0), axis=2).mean(1) * FPS
    move = np.r_[move[:1], move]
    del w, st, sk
    t_guide = time.time() - t0
    t0 = time.time()
    fit = lambda v: v if size == [walk.W, walk.H] else np.stack([cv2.resize(q, tuple(size), interpolation=cv2.INTER_AREA) for q in v])
    small = fit(guide[..., :3])
    # The painting is by far the slowest step, so it is kept on its own: a new
    # grade, sound or check never paints again.
    key = hashlib.sha256(small.tobytes() + repr((sp["prompt"], sp["seed"], sp["strength"], sp["paint_steps"], sp["hold"], bool(back))).encode() + (HERE / "engine" / "video.py").read_bytes())
    kept = Path(out).parents[1] / "paint" / f"{key.hexdigest()[:16]}.pt"
    if not kept.exists():
        kept.parent.mkdir(exist_ok=True)
        light = video.Light(sp["models"])
        z, look = light.encode(small), light.encode(small[:1]) if back else None
        del small, light
        guide.flush()
        _free()
        cap = None
        if back:  # his head is only touched up
            cap = np.where(video.tokens(fit(guide[..., 6])), sp["hold"], 1.0).astype(np.float32)
        _paint(sp, video, z, kept, look, cap)
        del z
        _free()
    t_paint = time.time() - t0
    t0 = time.time()
    film = video.Light(sp["models"]).decode(torch.load(kept))[lead:lead + n]
    if size != [walk.W, walk.H]:
        film = np.stack([cv2.resize(f, (walk.W, walk.H), interpolation=cv2.INTER_CUBIC) for f in film])
    t_dec = time.time() - t0
    plan = guide[lead:lead + n]
    t0 = time.time()
    who = _who(film, plan[..., 3], Cutter(sp["models"]))
    t_cut = time.time() - t0
    o = Out(out)
    for f in finish(film, plan, who, marks[lead:], sp):
        o.add(f)
    film = o.done()
    big = [cv2.resize(g[..., :3], (W, H)) for g in plan]
    m = dict(picture=qa.picture(film), follows=round(qa.follows(big, film, plan[..., 3]), 3), steps=sorted(steps), cloth=[round(float(v), 4) for v in (move / move.max())[:n]],
             clip=sp["clip"], device="CPU/bf16", guide_s=round(t_guide, 1), paint_s=round(t_paint, 1), decode_s=round(t_dec, 1), outline_s=round(t_cut, 1), painted_at=f"{size[0]}x{size[1]}",
             s_per_frame=round((t_guide + t_paint + t_dec + t_cut) / n, 2))
    box.unlink()
    return m


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = Path(spec["out"])
    m = dict(close=close, walk=walking)[spec["kind"]](spec, out)
    m["faults"] = qa.verdict(spec["kind"], m)
    import resource

    m["peak_ram_gb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2)
    out.with_suffix(".json").write_text(json.dumps(m, ensure_ascii=False, indent=1))
    print(json.dumps(m["faults"], ensure_ascii=False))
