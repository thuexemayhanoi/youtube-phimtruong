"""Dựng animatic 24 fps từ plate theo shot list, luôn gắn nhãn ANIMATIC. Dùng: animatic.py shots.json --media thư_mục --out a.mp4 [--profile LOW]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np
a = argparse.ArgumentParser(); a.add_argument("shots"); a.add_argument("--media", required=True); a.add_argument("--out", required=True); a.add_argument("--profile", default="LOW", choices=PROFILES); a.add_argument("--allow-missing", action="store_true"); a = a.parse_args()
R = Report("animatic"); d = load_json(a.shots); w, h = PROFILES[a.profile]; W = None; miss = 0; n = 0
M = {}
for s in d["shots"]:
    k = s["plate"].split("-", 2)[-1]; f = next((p for p in Path(a.media).glob(f"*{k}.jpg")), None)
    if not f: miss += 1; (R.warn if a.allow_missing else R.err)(f"{s['id']}: thiếu plate {s['plate']}")
    M[s["id"]] = f
if R.errors: R.done()
W = Writer(a.out, w, h, crf=21)
for s in d["shots"]:
    im = cover(imread(M[s["id"]]), int(w * 1.12), int(h * 1.12)) if M[s["id"]] else np.full((int(h * 1.12), int(w * 1.12), 3), 40, np.uint8)
    H, V = im.shape[:2]; N = round(s["dur_s"] * d["fps"])
    for i in range(N):
        e = i / max(1, N - 1); e = e * e * (3 - 2 * e); z, ox, oy = 1., 0., 0.; m = s["move"]
        if m in ("dolly_in", "zoom_in", "follow"): z = 1 + .1 * e
        elif m in ("dolly_out", "zoom_out"): z = 1.1 - .1 * e
        elif m in ("pan", "truck", "orbit"): ox = (e - .5) * .1 * V * (1 if s["move_dir"] == "right" else -1)
        elif m in ("tilt", "crane", "pedestal"): oy = (.5 - e) * .1 * H * (1 if s["move_dir"] == "up" else -1)
        cw, ch = w / z, h / z; mx, my = (V - cw) / 2, (H - ch) / 2; x, y = mx + np.clip(ox, -mx, mx), my + np.clip(oy, -my, my)
        f = cv2.warpAffine(im, np.float32([[z, 0, -x * z], [0, z, -y * z]]), (w, h), flags=cv2.INTER_LINEAR)
        cv2.putText(f, f"ANIMATIC {s['id']} {s['size']} {s['lens_mm']}mm {m}  {i/d['fps']:4.1f}s", (12, h - 14), cv2.FONT_HERSHEY_SIMPLEX, .45 * w / 854, (255, 235, 120), 1, cv2.LINE_AA)
        W.write(f); n += 1
W.close(); p = probe(a.out); R.need(abs(p["dur"] - sum(s["dur_s"] for s in d["shots"])) < .1, "thời lượng ra sai")
R.data = {"frames": n, "dur_s": p["dur"], "size": f"{p['w']}x{p['h']}", "missing_plates": miss, "note": "ANIMATIC, không tính là chuyển động đạt"}; R.done()
