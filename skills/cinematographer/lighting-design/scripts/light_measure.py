"""Đo sáng trên khung hình: hướng sáng chính, tương phản, cháy/bết, nhiệt màu; so hai khung. Dùng: light_measure.py a.jpg [b.jpg --match]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np
def m(p):
    im = cv2.resize(imread(p)[..., :3], (480, 270), interpolation=cv2.INTER_AREA); f = (im / 255.) ** 2.2; Y = f @ [.2126, .7152, .0722]; g = cv2.GaussianBlur(Y, (0, 0), 25); q = np.percentile(Y, [5, 50, 95])
    X, Z = g.mean(0), g.mean(1); lr = (X[240:].mean() - X[:240].mean()) / (g.mean() + 1e-6); ud = (Z[:135].mean() - Z[135:].mean()) / (g.mean() + 1e-6); c = f.reshape(-1, 3).mean(0); hi = f[Y > np.percentile(Y, 90)].mean(0); lo = f[Y < np.percentile(Y, 40)].mean(0)
    return {"side": "phải" if lr > .08 else "trái" if lr < -.08 else "giữa", "lr": round(float(lr), 2), "top": round(float(ud), 2), "contrast_stops": round(float(np.log2((q[2] + 1e-3) / (q[0] + 1e-3))), 1), "mean": round(float((Y.mean()) ** (1 / 2.2) * 255), 1),
            "clip_pct": round(float((im.min(2) >= 253).mean() * 100), 2), "crush_pct": round(float((im.max(2) <= 3).mean() * 100), 2), "warm": round(float(np.log2((c[0] + 1e-4) / (c[2] + 1e-4))), 2), "hi_warm": round(float(np.log2((hi[0] + 1e-4) / (hi[2] + 1e-4))), 2), "lo_warm": round(float(np.log2((lo[0] + 1e-4) / (lo[2] + 1e-4))), 2)}
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("images", nargs="+"); a.add_argument("--match", action="store_true"); a.add_argument("--out"); a = a.parse_args(); R = Report("light_measure"); M = {Path(p).name: m(p) for p in a.images}
    for k, v in M.items():
        if v["clip_pct"] > 2: R.err(f"{k}: cháy sáng {v['clip_pct']}%")
        if v["crush_pct"] > 15: R.err(f"{k}: bết đen {v['crush_pct']}%")
        if v["contrast_stops"] < 2: R.warn(f"{k}: tương phản {v['contrast_stops']} stop, phẳng")
    if a.match:
        L = list(M.items())
        for (n, x), (k, y) in zip(L, L[1:]):
            if x["side"] != y["side"] and "giữa" not in (x["side"], y["side"]): R.err(f"{n}→{k}: sáng chính đổi bên {x['side']}→{y['side']}")
            if abs(x["warm"] - y["warm"]) > .6: R.err(f"{n}→{k}: lệch nhiệt màu {abs(x['warm']-y['warm']):.2f} stop đỏ/lam")
            if abs(np.log2(x["mean"] / y["mean"])) * 2.2 > 1: R.err(f"{n}→{k}: lệch phơi sáng {abs(np.log2(x['mean']/y['mean']))*2.2:.1f} stop")
    R.data = {"frames": M}; R.done(a.out)
