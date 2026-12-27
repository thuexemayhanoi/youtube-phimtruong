"""Biến một plate thành shot 2.5D có thị sai thật theo bản đồ độ sâu, CPU. Dùng: parallax.py plate.jpg --out s.mp4 --tz 0.12 [--depth d.png | --model depth_s_int8.onnx | --horizon 0.5] [--water water.json]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np, time
def estimate(im, model):
    import onnxruntime as ort
    h, w = 294, 518; x = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; x = ((x - [.485, .456, .406]) / [.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]
    s = ort.InferenceSession(str(model), providers=["CPUExecutionProvider"]); d = s.run(None, {s.get_inputs()[0].name: x})[0].squeeze(); return d
def prepare(d, w, h):
    d = cv2.resize(d.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); lo, hi = np.percentile(d, [1, 99]); d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)
    k = max(3, w // 160 | 1); d = cv2.dilate(d, np.ones((k, k), np.uint8)); return cv2.GaussianBlur(d, (0, 0), w / 420)   # nở cạnh gần để không xé viền
def ground(w, h, hz):
    y = np.linspace(0, 1, h)[:, None]; d = np.where(y > hz, (y - hz) / (1 - hz), 0); return np.repeat(d.astype(np.float32), w, 1)
def fill(im, hole):
    """Lấp vùng khuất bằng kim tự tháp trung bình có trọng số (nhanh, mịn)."""
    a, k = im.astype(np.float32), (hole == 0).astype(np.float32); P = [(a * (k[..., None] if a.ndim == 3 else k), k)]
    while min(P[-1][1].shape) > 4: P.append(tuple(cv2.resize(x, (max(1, P[-1][1].shape[1] // 2), max(1, P[-1][1].shape[0] // 2)), interpolation=cv2.INTER_AREA) for x in P[-1]))
    f = P[-1][0] / np.maximum(P[-1][1][..., None] if a.ndim == 3 else P[-1][1], 1e-4)
    for x, w in reversed(P[:-1]):
        up = cv2.resize(f, (w.shape[1], w.shape[0]), interpolation=cv2.INTER_LINEAR); ww = np.clip(w, 0, 1); q = ww[..., None] if a.ndim == 3 else ww; f = x + up * (1 - q)
    return f
class Cam:
    """Tách lớp gần/xa rồi mới dịch theo độ sâu, để viền nhân vật không bị xé."""
    def __init__(s, d, im, split=None, anchor=(.5, .5)):
        d = d.astype(np.float32)
        s.h, s.w = d.shape; s.X, s.Y = np.meshgrid(np.arange(s.w, dtype=np.float32), np.arange(s.h, dtype=np.float32)); s.cx, s.cy = s.w * anchor[0], s.h * anchor[1]; u8 = (d * 255).astype(np.uint8)
        th = split * 255 if split is not None else cv2.threshold(u8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0]; m = (u8 > th).astype(np.uint8); gx, gy = cv2.Sobel(d, cv2.CV_32F, 1, 0), cv2.Sobel(d, cv2.CV_32F, 0, 1); edge = np.hypot(gx, gy)[cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0]
        s.edge = float(np.percentile(edge, 40)) if len(edge) else 0; s.two = split is not None or s.edge > .12 and .02 < m.mean() < .9; k = max(3, s.w // 210) | 1; E = np.ones((k, k), np.uint8); sm = lambda x: cv2.GaussianBlur(x, (0, 0), s.w / 90)
        if s.two:
            s.a = cv2.GaussianBlur(cv2.dilate(m, E).astype(np.float32), (0, 0), k / 3); s.hole = (s.a > .02).astype(np.uint8); s.df = sm(fill(d, 1 - cv2.erode(m, E))); s.db = sm(fill(d, s.hole))
        else: s.db = sm(d)
    def prep(s, im): s.bg = fill(im, s.hole).clip(0, 255).astype(np.uint8) if s.two else im; s.im = im
    def warp(s, d, tx, ty, tz, over):
        gx = (s.X - s.cx) / over + s.cx; gy = (s.Y - s.cy) / over + s.cy; mx, my = gx, gy
        for _ in range(3):
            q = cv2.remap(d, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = 1 / (1 + tz * (.25 + .75 * q)); mx = (s.cx + (gx - s.cx) * k + tx * s.w * (q - .3)).astype(np.float32); my = (s.cy + (gy - s.cy) * k + ty * s.h * (q - .3)).astype(np.float32)
        return mx, my
    def view(s, tx, ty, tz, over=1.06):
        g = lambda i, M: cv2.remap(i, *M, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); B = g(s.bg, s.warp(s.db, tx, ty, tz, over))
        if not s.two: return B
        M = s.warp(s.df, tx, ty, tz, over); a = g(s.a, M)[..., None]; return (B + (g(s.im, M).astype(np.float32) - B) * a).astype(np.uint8)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("plate"); a.add_argument("--out", required=True); a.add_argument("--dur", type=float, default=5); a.add_argument("--profile", default="LOW", choices=PROFILES); a.add_argument("--tx", type=float, default=0); a.add_argument("--ty", type=float, default=0); a.add_argument("--tz", type=float, default=.1)
    a.add_argument("--depth"); a.add_argument("--model"); a.add_argument("--horizon", type=float); a.add_argument("--water"); a.add_argument("--anchor", default="0.5,0.5", help="điểm đứng yên khi đẩy máy, đặt vào mặt nhân vật"); a.add_argument("--split", type=float, help="ngưỡng độ sâu tách tiền cảnh 0..1, mặc định tự tìm"); a.add_argument("--save-depth"); a = a.parse_args(); R = Report("parallax"); w, h = PROFILES[a.profile]
    if abs(a.tx) > .05 or abs(a.ty) > .04 or not -.35 <= a.tz <= .35: R.err("quãng máy quá lớn, sẽ xé hình: |tx| ≤ 0.05, |ty| ≤ 0.04, |tz| ≤ 0.35"); R.done()
    im = cover(imread(a.plate)[..., :3], w, h)
    if a.depth: d = prepare(imread(a.depth).astype(np.float32).reshape(*imread(a.depth).shape[:2], -1)[..., 0], w, h)
    elif a.model: d = prepare(estimate(im, a.model), w, h)
    elif a.horizon is not None: d = ground(w, h, a.horizon)
    else: die("cần --depth, --model hoặc --horizon")
    if a.save_depth: cv2.imwrite(a.save_depth, (d * 255).astype(np.uint8))
    live = None
    if a.water:
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "vfx-supervisor/water-flood-sim-spec/scripts")); from flow_water import Water; live = Water(im, load_json(a.water))
    c = Cam(d, im, a.split, [float(v) for v in a.anchor.split(',')]); c.prep(im); W = Writer(a.out, w, h); N = round(a.dur * FPS); t0 = time.time(); prev = None; mv = []
    for i in range(N):
        u = i / max(1, N - 1); e = u ** 3 * (u * (6 * u - 15) + 10) if u not in (0, 1) else u
        live and c.prep(live.frame(i / FPS)); f = c.view(a.tx * (e - .5) * 2, a.ty * (e - .5) * 2, a.tz * e); W.write(f)
        if prev is not None: mv.append(float(cv2.absdiff(f, prev).mean()))
        prev = f
    W.close(); R.data = {"frames": N, "size": f"{w}x{h}", "s_per_frame": round((time.time() - t0) / N, 3), "depth_std": round(float(d.std()), 3), "edge": round(c.edge, 3), "layers": 2 if c.two else 1, "motion_mean": round(float(np.mean(mv)), 2)}
    if d.std() < .05: R.warn("độ sâu gần phẳng, kết quả chỉ như zoom"); 
    R.done()
