"""Kiểm kỹ thuật ảnh tài sản: kích thước, tỷ lệ, nét, cháy/bết, viền alpha. Dùng: image_qa.py *.jpg [--min 1920x1080]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np
a = argparse.ArgumentParser(); a.add_argument("images", nargs="+"); a.add_argument("--min", default="1920x1080"); a.add_argument("--aspect", type=float, default=16 / 9); a.add_argument("--out"); a = a.parse_args(); R = Report("image_qa"); mw, mh = map(int, a.min.split("x")); D = {}
for p in a.images:
    im = imread(p); n = Path(p).name; h, w = im.shape[:2]; rgb = im[..., :3]; g = cv2.cvtColor(cv2.resize(rgb, (1024, round(1024 * h / w)), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    L = cv2.Laplacian(g, cv2.CV_32F); bl = [L[y:y + 64, x:x + 64].var() for y in range(0, g.shape[0] - 63, 64) for x in range(0, 961, 64)]; sharp = float(np.percentile(bl, 90))
    R.need(w >= mw and h >= mh, f"{n}: {w}x{h} nhỏ hơn {a.min}"); R.need(abs(w / h - a.aspect) < .02, f"{n}: tỷ lệ {w/h:.2f}"); R.need(sharp > 60, f"{n}: vùng nét nhất chỉ {sharp:.0f}, ảnh mờ")
    c = float((rgb.min(2) >= 253).mean() * 100); b = float((rgb.max(2) <= 2).mean() * 100); alpha = im.ndim == 3 and im.shape[2] == 4
    if not alpha: R.need(c < 3, f"{n}: cháy {c:.1f}%"); R.need(b < 15, f"{n}: bết {b:.1f}%")
    D[n] = {"size": f"{w}x{h}", "sharp": round(sharp), "clip": round(c, 2), "crush": round(b, 2)}
    if alpha:
        A = im[..., 3]; soft = float(((A > 8) & (A < 247)).mean() * 100); op = float((A >= 247).mean() * 100); R.need(op > 2, f"{n}: alpha gần như rỗng"); R.need(op < 98, f"{n}: alpha đặc, chưa tách nền"); D[n].update(opaque=round(op, 1), soft_edge=round(soft, 1))
        if soft > 6: R.warn(f"{n}: viền mềm {soft:.1f}% diện tích, dễ lộ quầng khi ghép")
R.data = {"images": D, "note": "đạt kỹ thuật chưa phải đạt thẩm mỹ; vẫn phải mở ảnh xem"}; R.done(a.out)
