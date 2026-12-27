"""Vẽ dải màu phim theo thời lượng và đo ảnh có đúng bảng màu cảnh không. Dùng: color_script.py scenes.json --png dai.png | --image x.jpg --scene SC16"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np
a = argparse.ArgumentParser(); a.add_argument("scenes"); a.add_argument("--png"); a.add_argument("--image"); a.add_argument("--scene"); a.add_argument("--max-de", type=float, default=28); a.add_argument("--out"); a = a.parse_args(); R = Report("color_script"); S = load_json(a.scenes)["scenes"]
def lab(h): return cv2.cvtColor(np.uint8([[[int(h[i:i + 2], 16) for i in (1, 3, 5)]]]).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)[0, 0]
P = {}
for s in S:
    if not 3 <= len(s.get("palette", [])) <= 5: R.err(f"{s['id']}: bảng màu cần 3-5 màu"); continue
    P[s["id"]] = [lab(c) for c in s["palette"]]
for x, y in zip(S, S[1:]):
    if x["id"] in P and y["id"] in P and x["location"] != y["location"] and np.linalg.norm(P[x["id"]][0] - P[y["id"]][0]) < 5: R.warn(f"{x['id']}→{y['id']}: đổi nơi chốn mà màu chủ đạo gần như y hệt")
if a.png:
    W, H = 1280, 240; im = np.zeros((H, W, 3), np.uint8); T = sum(s["dur_s"] for s in S); t = 0
    for s in S:
        x0, x1 = round(W * t / T), round(W * (t + s["dur_s"]) / T); t += s["dur_s"]; n = len(s["palette"])
        for k, c in enumerate(s["palette"]): im[H * k // n:H * (k + 1) // n, x0:x1] = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    cv2.imwrite(a.png, im[..., ::-1])
R.data = {"scenes": len(S)}
if a.image:
    if a.scene not in P: die("cần --scene đúng mã")
    im = cv2.resize(imread(a.image)[..., :3], (160, 90), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; X = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).reshape(-1, 3); cv2.setRNGSeed(1)
    _, lb, C = cv2.kmeans(X, 5, None, (3, 40, .5), 3, cv2.KMEANS_PP_CENTERS); share = np.bincount(lb.ravel(), minlength=5) / len(X); de = [min(np.linalg.norm(c - p) for p in P[a.scene]) for c in C]; m = float(np.dot(share, de))
    R.need(m <= a.max_de, f"ảnh lệch bảng màu {a.scene}: ΔE trung bình {m:.0f} > {a.max_de}"); R.data["mean_dE"] = round(m, 1)
R.done(a.out)
