"""Làm nước trong ảnh chảy thật bằng flow-map hai pha, giữ nguyên chất ảnh gốc. Dùng: flow_water.py plate.jpg water.json --out w.mp4 [--dur 5]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np, time
# water.json: {"poly": [[[x,y],...]], "hole": [[[x,y],...]], "horizon": 0.53, "speed": 0.05, "dir_deg": 200, "chop": 0.006, "period": 1.8, "feather": 0.012}  toạ độ 0..1; speed = phần bề ngang khung mỗi giây ở mép dưới
class Water:
    def __init__(s, im, c, seed=7):
        s.im = im; h, w = im.shape[:2]; s.T = c.get("period", 1.8); m = np.zeros((h, w), np.uint8)
        for k, v in (("poly", 255), ("hole", 0)):
            for p in c.get(k, []): cv2.fillPoly(m, [np.int32(np.array(p) * [w, h])], v)
        f = max(1.0, c.get("feather", .012) * w); s.m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8), iterations=max(1, int(f))), (0, 0), f).astype(np.float32) / 255
        ys = np.nonzero(m.any(1))[0]; xs = np.nonzero(m.any(0))[0]
        if not len(ys): die("mặt nạ nước rỗng")
        s.y0, s.y1, s.x0, s.x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1; s.m = s.m[s.y0:s.y1, s.x0:s.x1]
        Y, X = np.mgrid[s.y0:s.y1, s.x0:s.x1].astype(np.float32); s.X, s.Y = X, Y; p = np.clip((Y / h - c["horizon"]) / (1 - c["horizon"]), .04, 1); s.p = p
        th = np.radians(c.get("dir_deg", 0)); v = c.get("speed", .05) * w; n = noise(h, w, 128, seed)[s.y0:s.y1, s.x0:s.x1]; g = noise(h, w, 160, seed + 1)[s.y0:s.y1, s.x0:s.x1]
        s.vx = np.cos(th) * v * p * (.6 + .8 * n); s.vy = np.sin(th) * v * p * .45 * (.6 + .8 * n); s.ph = g * .9; s.ch = c.get("chop", .006) * h * p; s.k = 2 * np.pi / (34 * w / 854 * (p + .15)); s.a = m[s.y0:s.y1, s.x0:s.x1]
        s.m3 = cv2.merge([s.m] * 3); s.base = im[s.y0:s.y1, s.x0:s.x1]
    def frame(s, t):
        a = (t / s.T + s.ph) % 1; out = None; lift = s.ch * (np.sin(s.k * s.Y - 5.2 * t + 3 * s.ph) + .6 * np.sin(s.k * .53 * (s.Y + .7 * s.X) - 3.7 * t))
        for q, wt in ((a, 1 - np.abs(2 * a - 1)), ((a + .5) % 1, np.abs(2 * a - 1))):
            u = (q - .5) * s.T; r = cv2.remap(s.im, (s.X - s.vx * u).astype(np.float32), (s.Y - s.vy * u + lift).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32); out = r * wt[..., None] if out is None else out + r * wt[..., None]
        gl = 1 + .10 * np.sin(s.k * s.Y - 5.2 * t + 3 * s.ph + 1.2) * s.p; out *= gl[..., None]; f = s.im.copy()
        f[s.y0:s.y1, s.x0:s.x1] = np.clip(s.base + (out - s.base) * s.m3, 0, 255).astype(np.uint8); return f
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("plate"); a.add_argument("cfg"); a.add_argument("--out", required=True); a.add_argument("--dur", type=float, default=5); a.add_argument("--profile", default="LOW", choices=PROFILES); a = a.parse_args(); R = Report("flow_water"); w, h = PROFILES[a.profile]
    c = load_json(a.cfg); [die(f"cấu hình thiếu {k}") for k in ("poly", "horizon") if k not in c]
    if c.get("speed", .05) > .2: R.warn("speed > 0.2 nước chảy như tua nhanh")
    q = Water(cover(imread(a.plate)[..., :3], w, h), c); W = Writer(a.out, w, h); N = round(a.dur * FPS); t0 = time.time(); D = []; S = []; prev = None; mk = cv2.resize((q.m > .9).astype(np.uint8), None, fx=1, fy=1).astype(bool)
    for i in range(N):
        f = q.frame(i / FPS); W.write(f); r = f[q.y0:q.y1, q.x0:q.x1]
        if prev is not None: D.append(float(cv2.absdiff(r, prev)[mk].mean())); S.append(float(cv2.absdiff(f[:q.y0], pf[:q.y0]).max(initial=0)))
        prev, pf = r, f
    W.close(); D = np.array(D); R.need(D.min() > .3, "có khung nước đứng im"); R.need(max(S, default=0) == 0, "vùng ngoài nước bị xê dịch"); R.need(D.std() / D.mean() < .35, "nước giật nhịp (pulsing)")
    R.data = {"frames": N, "s_per_frame": round((time.time() - t0) / N, 3), "water_motion": round(float(D.mean()), 2), "pulse_cv": round(float(D.std() / D.mean()), 3)}; R.done()
