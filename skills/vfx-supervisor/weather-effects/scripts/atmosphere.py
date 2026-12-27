"""Mưa nhiều lớp, sương trôi, chớp an toàn mắt, hạt phim phủ lên ảnh hoặc video. Dùng: atmosphere.py in.(jpg|mp4) --out o.mp4 --rain 0.7 --fog 0.4 --lightning 1.2,3.6 [--wind -0.25]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np, time
class Atmos:
    def __init__(s, w, h, rain=0, fog=0, wind=-.2, bolts=(), grain=.012, seed=3, fog_y=.55):
        s.w, s.h, s.rain, s.fog, s.wind, s.bolts, s.grain = w, h, rain, fog, wind, list(bolts), grain; r = np.random.default_rng(seed); s.L = []
        for n, ln, th, v, al in ((900, .035, 1, 1.5, .20), (380, .075, 1, 2.3, .32), (70, .16, 2, 3.4, .30)):
            tl = np.zeros((h, w), np.uint8); n = int(n * rain); L = ln * h
            for x, y, k in zip(r.random(n) * w, r.random(n) * h, .5 + .5 * r.random(n)):
                for ox in (-w, 0, w):
                    for oy in (-h, 0): cv2.line(tl, (int((x + ox) * 8), int((y + oy) * 8)), (int((x + ox + wind * L) * 8), int((y + oy + L) * 8)), int(255 * k), th, cv2.LINE_AA, 3)
            s.L.append((cv2.GaussianBlur(tl, (0, 0), .7 if th == 1 else 1.4).astype(np.float32) / 255 * al, v * h))
        s.F = [noise(h, w, c, seed + c) for c in (256, 96)] if fog else []; y = np.linspace(0, 1, h, dtype=np.float32)[:, None]; s.fm = np.exp(-((y - fog_y) / .2) ** 2) * fog; s.g = [r.normal(0, 255 * grain, (h, w)).astype(np.float32) for _ in range(6)] if grain else []; s.sky = np.clip(1.3 - 1.6 * y, .15, 1)
    def flash(s, t):
        v = 0
        for b in s.bolts:
            d = t - b
            if d >= 0: v = max(v, min(1, d / .06) * np.exp(-max(0, d - .06) * 4.5))   # một chớp, lên 60 ms, tắt dần
        return v
    def apply(s, f, t, i):
        o = f.astype(np.float32); amb = cv2.blur(cv2.resize(f, (32, 18), interpolation=cv2.INTER_AREA), (9, 9)).astype(np.float32); amb = cv2.resize(amb, (s.w, s.h), interpolation=cv2.INTER_LINEAR); fl = s.flash(t)
        if fl: o *= (1 + .55 * fl * s.sky)[..., None]; o += np.float32([10, 14, 26]) * fl * s.sky[..., None]
        if s.F:
            n = np.roll(s.F[0], int(s.wind * 40 * t * s.w / 854), 1) * .65 + np.roll(s.F[1], int(s.wind * 85 * t * s.w / 854), 1) * .35; k = np.clip((n - .3) * 1.8, 0, 1) * s.fm; o += (amb * .55 + 88 - o) * k[..., None]
        if s.rain:
            li = np.clip(amb.mean(2) * .9 + 60, 0, 235)
            for k, (tl, v) in enumerate(s.L): dy = int(v * t) % s.h; dx = int(v * t * s.wind) % s.w; q = np.roll(tl, (dy, dx), (0, 1)); o += ((li * (1 + .6 * fl))[..., None] - o) * q[..., None]
        if s.g: o += np.roll(s.g[i % 6], (i * 37 % s.h, i * 91 % s.w), (0, 1))[..., None]
        return np.clip(o, 0, 255).astype(np.uint8)
def frames(src, w, h, dur):
    if str(src).lower().endswith((".jpg", ".png", ".jpeg")):
        im = cover(imread(src)[..., :3], w, h)
        for _ in range(round(dur * FPS)): yield im
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"scale={w}:{h}", "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while len(b := p.stdout.read(w * h * 3)) == w * h * 3: yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("src"); a.add_argument("--out", required=True); a.add_argument("--rain", type=float, default=0); a.add_argument("--fog", type=float, default=0); a.add_argument("--fog-y", type=float, default=.55); a.add_argument("--wind", type=float, default=-.2); a.add_argument("--lightning", default=""); a.add_argument("--grain", type=float, default=.012); a.add_argument("--dur", type=float, default=5); a.add_argument("--profile", default="LOW", choices=PROFILES); a = a.parse_args(); R = Report("atmosphere"); w, h = PROFILES[a.profile]
    B = sorted(float(x) for x in a.lightning.split(",") if x)
    for x in B:
        if sum(x <= y < x + 1 for y in B) > 3: R.err("quá 3 chớp trong 1 giây, nguy hiểm cho người động kinh"); R.done()
    if not Path(a.src).exists(): die(f"không thấy {a.src}")
    A = Atmos(w, h, a.rain, a.fog, a.wind, B, a.grain, fog_y=a.fog_y); W = Writer(a.out, w, h); t0 = time.time(); n = 0; Y = []
    for i, f in enumerate(frames(a.src, w, h, a.dur)): g = A.apply(f, i / FPS, i); W.write(g); Y.append(float(g[::4, ::4].mean())); n += 1
    W.close(); n > 1 or die(f"{a.src} không có khung hình đọc được"); R.data = {"frames": n, "s_per_frame": round((time.time() - t0) / max(n, 1), 3), "flashes": len(B), "luma_peak_jump": round(max(abs(x - y) for x, y in zip(Y, Y[1:])), 1)}; R.done()
