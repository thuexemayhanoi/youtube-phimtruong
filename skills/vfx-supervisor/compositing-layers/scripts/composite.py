"""Ghép nhân vật alpha vào plate: khớp sáng/màu, light wrap, bóng tiếp đất, khử viền, khớp hạt. Dùng: composite.py fg.png bg.jpg --crop x,y,w,h --foot 0.4,0.95 --height 0.7 --out o.png"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np
def comp(fg, bg, foot, height, match=.55, wrap=.25, shadow=.5, light="auto"):
    H, W = bg.shape[:2]; A = fg[..., 3].astype(np.float32) / 255; ys, xs = np.nonzero(A > .5); fg = fg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; s = height * H / fg.shape[0]
    fg = cv2.resize(fg, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); h, w = fg.shape[:2]; x, y = round(foot[0] * W - w / 2), round(foot[1] * H - h)
    C = np.zeros((H, W, 4), np.float32); ax, ay = max(0, x), max(0, y); bx, by = min(W, x + w), min(H, y + h); C[ay:by, ax:bx] = fg[ay - y:by - y, ax - x:bx - x]; al = C[..., 3] / 255
    al = np.clip((cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3), np.uint8)), (0, 0), .8) - .08) / .9, 0, 1)   # co viền 1 px, bỏ quầng tách nền
    rgb = C[..., :3]; core = (al > .97).astype(np.uint8); inn = cv2.erode(core, np.ones((3, 3), np.uint8), iterations=2); num = cv2.GaussianBlur(rgb * inn[..., None], (0, 0), 3); den = cv2.GaussianBlur(inn.astype(np.float32), (0, 0), 3)[..., None]; ed = (inn == 0) & (den[..., 0] > .02); rgb[ed] = (num / np.maximum(den, 1e-3))[ed]   # màu viền lấy từ phía trong
    b = bg.astype(np.float32); pad = int(.35 * h); reg = b[max(0, y - pad // 3):min(H, y + h + pad // 3), max(0, x - pad):min(W, x + w + pad)]; tolab = lambda q: cv2.cvtColor((np.clip(q, 0, 255) / 255).astype(np.float32), cv2.COLOR_RGB2LAB)
    lb = tolab(reg).reshape(-1, 3); lf = tolab(rgb); M = al > .9; mf = lf[M].mean(0); mb = lb.mean(0); lf[..., 1:] += (mb[1:] - mf[1:]) * match; lf[..., 0] = np.clip((lf[..., 0] - mf[0]) * min(1.15, max(.7, lb[:, 0].std() / (lf[M][:, 0].std() + 1e-3))) + mf[0] + (mb[0] - mf[0]) * match, 0, 100)
    rgb = cv2.cvtColor(lf, cv2.COLOR_LAB2RGB) * 255; q = cv2.GaussianBlur(cv2.resize(bg, (W // 4, H // 4)), (0, 0), W / 60); q = cv2.resize(q, (W, H)).astype(np.float32); lum = q.mean(2); X = np.arange(W)
    t = np.percentile(lum, 97); vy, vx = np.nonzero(lum >= t); sx = float(vx.mean()) - (x + w / 2)   # tâm vùng sáng nhất của nền so với nhân vật
    sd = (1 if sx > 0 else -1) if light == "auto" else (1 if light == "right" else -1); g = np.clip((X - (x + w / 2)) / (w / 2), -1, 1) * sd; k = min(.18, abs(sx) / W); rgb *= (1 + k * g)[None, :, None]
    e = np.clip(cv2.GaussianBlur(1 - al, (0, 0), max(1.5, h / 220)) * 2, 0, 1) * al * wrap; rgb = rgb + (np.maximum(q, rgb * .6) - rgb) * e[..., None]
    if shadow:
        S = np.zeros((H, W), np.float32); cv2.ellipse(S, (round(foot[0] * W - sd * w * .1), round(foot[1] * H - h * .012)), (round(w * .55), max(2, round(h * .03))), 0, 0, 360, 1., -1); S = cv2.GaussianBlur(S, (0, 0), max(2, h * .018)); b *= (1 - shadow * S * (1 - al))[..., None]
    hp = lambda z: z - cv2.GaussianBlur(z, (0, 0), 1.2); gs = float(np.median(np.abs(hp(b.mean(2))))) * .6; rgb += np.random.default_rng(1).normal(0, min(3, gs), (H, W, 1)); o = b + (rgb - b) * al[..., None]
    return np.clip(o, 0, 255).astype(np.uint8), al, {"dE_before": round(float(np.linalg.norm(mf - mb)), 1), "dE_after": round(float(np.linalg.norm(tolab(rgb)[M].mean(0) - mb)), 1), "light_from": "phải" if sd > 0 else "trái"}
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("fg"); a.add_argument("bg"); a.add_argument("--crop"); a.add_argument("--foot", default="0.5,0.95"); a.add_argument("--height", type=float, default=.7); a.add_argument("--match", type=float, default=.55); a.add_argument("--wrap", type=float, default=.25); a.add_argument("--shadow", type=float, default=.5); a.add_argument("--light", default="auto", choices=["auto", "left", "right"]); a.add_argument("--profile", default="STANDARD", choices=PROFILES); a.add_argument("--out", required=True); a = a.parse_args(); R = Report("composite")
    f = imread(a.fg)
    if f.ndim != 3 or f.shape[2] != 4: R.err("ảnh tiền cảnh không có kênh alpha"); R.done()
    if a.crop: x, y, w, h = map(int, a.crop.split(",")); f = f[y:y + h, x:x + w]
    o, al, D = comp(f, cover(imread(a.bg)[..., :3], *PROFILES[a.profile]), [float(v) for v in a.foot.split(",")], a.height, a.match, a.wrap, a.shadow, a.light); cv2.imwrite(a.out, o[..., ::-1]); R.need(al.max() > .9, "nhân vật nằm ngoài khung")
    if D["dE_after"] > 35: R.warn("nhân vật vẫn lệch sáng/màu nhiều so với nền")
    R.data = D; R.done()
