"""Measures, not opinions. Every number here is read from the finished pixels
or samples. They decide whether a shot is rendered again; they never award a
PASS for looks or acting, which stays a human decision."""

from pathlib import Path

import cv2
import numpy as np


def picture(frames):
    """frames: uint8 (n,h,w,3)."""
    small = np.stack([cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA) for f in frames]).astype(np.float32)
    lum = small @ np.array([0.3, 0.59, 0.11], np.float32)
    d = np.abs(np.diff(lum, axis=0)).mean((1, 2))
    m = lum.mean((1, 2))
    jump = np.abs(m[2:] - 2 * m[1:-1] + m[:-2]) if len(m) > 2 else np.zeros(1)
    return dict(frames=len(frames), mean=round(float(lum.mean()), 1), darkest=round(float(m.min()), 1), frozen=int((d < 0.12).sum()),
                flicker=round(float(np.percentile(jump, 95)), 3), biggest_cut=round(float(d.max() / max(np.median(d), 1e-3)), 1))


class Who:
    """Is this still the same person? OpenCV's SFace (Apache-2.0): cosine of two
    face prints; its authors put the line between two people at 0.363."""

    def __init__(self, models):
        self.net = cv2.FaceRecognizerSF.create(str(Path(models) / "sface" / "face_recognition_sface_2021dec.onnx"), "")

    def print(self, rgb, p):
        five = [p[[0, 6, 12, 18]].mean(0), p[[24, 30, 36, 42]].mean(0), p[202], p[48], p[66]]
        five = sorted(five[:2], key=lambda q: q[0]) + [five[2]] + sorted(five[3:], key=lambda q: q[0])
        lo, hi = p.min(0), p.max(0)
        box = np.array([[*lo, *(hi - lo), *np.concatenate(five), 1.0]], np.float32)
        return self.net.feature(self.net.alignCrop(rgb[..., ::-1].copy(), box)).copy()

    def same(self, a, b):
        return float(self.net.match(a, b, cv2.FaceRecognizerSF_FR_COSINE))


def face(nets, frames, guess, portrait, models, loud=None, stride=1):
    """Eyes, lips and identity read back from the rendered film."""
    eye, lip, ident, pts = [], [], [], None
    who = Who(models)
    still = np.clip(portrait.rgb, 0, 255).astype(np.uint8)
    ref = who.print(still, portrait.pts)
    box = guess
    for j, f in enumerate(frames[::stride]):
        pts = nets.landmarks(f, box, 3 if pts is None else 1)
        c = (pts.max(0) + pts.min(0)) / 2
        box = (c[0], c[1], float(np.ptp(pts[:, 1])) * 0.75)
        d = lambda a, b: np.linalg.norm(pts[a] - pts[b])
        eye.append((d(6, 18) / d(0, 12) + d(30, 42) / d(24, 36)) / 2)
        lip.append(d(90, 102) / d(48, 66))
        if j % 4 == 0:
            ident.append(who.same(ref, who.print(f, pts)))
    eye, lip, ident = np.array(eye), np.array(lip), np.array(ident)
    out = dict(eye_open=round(float(np.median(eye)), 3), blinks=int(((eye[1:] < 0.45 * np.median(eye)) & (eye[:-1] >= 0.45 * np.median(eye))).sum()),
               lip_range=round(float(np.ptp(lip)), 3), same_person=round(float(np.median(ident)), 3), same_person_worst=round(float(ident.min()), 3))
    if loud is not None and loud.max() > 0:
        l = loud[::stride][: len(lip)]
        best = max(((np.corrcoef(np.roll(lip, -k)[8:-8], l[8:-8])[0, 1], k) for k in range(-6, 7)), key=lambda q: q[0])
        out.update(lip_voice_corr=round(float(best[0]), 3), lip_lag_frames=int(best[1] * stride))
    return out, dict(eye=eye, lip=lip)


def follows(guide, film, mattes, stride=2):
    """Does the painted figure move like the recording? Head, back and both
    sides of the hem: median optical flow of each part, compared over time."""
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    size = (640, 360)
    g = lambda f: cv2.cvtColor(cv2.resize(f, size, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    a, b = [], []
    for i in range(0, min(len(guide), len(film)) - 2, stride):
        ys, xs = np.nonzero(cv2.resize(mattes[i], size, interpolation=cv2.INTER_AREA) > 127)
        x0, x1, y0, y1 = *np.percentile(xs, (2, 98)), *np.percentile(ys, (0.5, 99.5))
        w, h, c = x1 - x0, y1 - y0, (x0 + x1) / 2
        parts = ((c - 0.16 * w, c + 0.16 * w, y0, y0 + 0.17 * h), (c - 0.3 * w, c + 0.3 * w, y0 + 0.22 * h, y0 + 0.45 * h), (x0, c, y0 + 0.78 * h, y1), (c, x1, y0 + 0.78 * h, y1))
        u, v = dis.calc(g(guide[i]), g(guide[i + 2]), None), dis.calc(g(film[i]), g(film[i + 2]), None)
        for q, out in ((u, a), (v, b)):
            out.append([np.median(q[int(t):int(d) + 1, int(l):int(r) + 1, k]) for l, r, t, d in parts for k in (0, 1)])
    a, b = np.array(a), np.array(b)
    r = [np.corrcoef(a[:, k], b[:, k])[0, 1] for k in range(a.shape[1]) if a[:, k].std() > 0.12]  # parts that really move
    return round(float(np.mean(r)), 3)


def verdict(kind, m):
    """Technical faults that trigger another take."""
    bad = []
    if m["picture"]["frozen"] > 2:
        bad.append("khung hình đứng")
    if m["picture"]["darkest"] < 6:
        bad.append("hình đen")
    if m["picture"]["flicker"] > 2.5:
        bad.append("nhấp nháy")
    f = m.get("face")
    if f:
        if f.get("same_person", 1) < 0.5 or f.get("same_person_worst", 1) < 0.363:
            bad.append("lệch khuôn mặt")
        if "lip_voice_corr" in f and f["lip_voice_corr"] < 0.25:
            bad.append("môi không theo tiếng")
        if abs(f.get("lip_lag_frames", 0)) > 3:
            bad.append("lệch môi quá 3 khung")
    if kind == "walk" and m.get("follows", 1) < 0.35:
        bad.append("không theo chuyển động người thật")
    return bad


def sound(path):
    """Loudness as a broadcaster would read it."""
    import re
    import subprocess

    t = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    t = t[t.rfind("Summary:"):]
    g = lambda k: float(re.search(k + r":\s*(-?[\d.]+)", t)[1])
    return dict(lufs=g("I"), true_peak=g("Peak"), range=g("LRA"))
