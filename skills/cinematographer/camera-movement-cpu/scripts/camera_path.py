"""Sinh khoá camera 3D có gia tốc êm, xuất JSON cho Blender/Three/parallax. Dùng: camera_path.py --move dolly_in --dur 5 --dist 3 [--subject 0,0,10] --out cam.json"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import numpy as np
a = argparse.ArgumentParser(); a.add_argument("--move", required=True, choices="static pan tilt dolly_in dolly_out truck pedestal crane orbit dolly_zoom handheld".split()); a.add_argument("--dur", type=float, required=True); a.add_argument("--dist", type=float, default=2, help="mét; với pan/tilt/orbit là độ")
a.add_argument("--subject", default="0,1.5,10"); a.add_argument("--height", type=float, default=1.6); a.add_argument("--lens", type=float, default=35); a.add_argument("--fps", type=int, default=FPS); a.add_argument("--max-speed", type=float, default=2.5, help="m/s hoặc 25 độ/s"); a.add_argument("--seed", type=int, default=1); a.add_argument("--out"); a = a.parse_args()
R = Report("camera_path"); N = round(a.dur * a.fps) + 1; u = np.linspace(0, 1, N); e = u ** 3 * (u * (6 * u - 15) + 10)   # quintic: vận tốc và gia tốc đầu/cuối = 0
T = np.array([float(x) for x in a.subject.split(",")]); P = np.tile([0., a.height, 0.], (N, 1)); L = np.tile(T, (N, 1)); f = np.full(N, a.lens); D = np.linalg.norm(T - P[0]); m = a.move; ang = m in ("pan", "tilt", "orbit")
fw = (T - P[0]) / D
if m in ("dolly_in", "dolly_zoom"): P += np.outer(e * a.dist, fw); R.need(a.dist < D * .85, "máy quay đâm vào chủ thể")
if m == "dolly_out": P -= np.outer(e * a.dist, fw)
if m == "dolly_zoom": f = a.lens * np.linalg.norm(T - P, axis=1) / D
if m == "truck": P[:, 0] += e * a.dist; L[:, 0] += e * a.dist
if m == "pedestal": P[:, 1] += e * a.dist; L[:, 1] += e * a.dist
if m == "crane": P[:, 1] += e * a.dist
if m == "pan": th = np.radians(a.dist) * (e - .5); r = np.hypot(T[0], T[2]); b = np.arctan2(T[0], T[2]); L[:, 0], L[:, 2] = r * np.sin(b + th), r * np.cos(b + th)
if m == "tilt": L[:, 1] = P[:, 1] + D * np.tan(np.radians(a.dist) * (e - .5))
if m == "orbit": th = np.radians(a.dist) * e; o = P[0] - T; c, s = np.cos(th), np.sin(th); P = np.c_[T[0] + o[0] * c + o[2] * s, np.full(N, a.height), T[2] - o[0] * s + o[2] * c]
if m == "handheld":
    r = np.random.default_rng(a.seed); t = u * a.dur
    for k in range(3): P[:, k] += sum(.012 / q * np.sin(2 * np.pi * q * t + r.uniform(0, 6.28)) for q in (.4, .9, 1.7))
sp = np.linalg.norm(np.diff(P, axis=0), axis=1) * a.fps; v = max(sp.max(initial=0), 0); lim = a.max_speed
if ang: v = 1.875 * a.dist / a.dur; lim = 25
R.need(v <= lim, f"tốc độ đỉnh {v:.2f} vượt {lim} ({'độ' if ang else 'm'}/s), kéo dài shot hoặc giảm quãng")
jerk = np.abs(np.diff(P, 3, axis=0)).max(initial=0) * a.fps ** 3
if a.out: Path(a.out).write_text(json.dumps({"fps": a.fps, "axes": "x phải, y lên, z tới; mét", "keys": [{"f": i, "pos": P[i].round(4).tolist(), "look": L[i].round(4).tolist(), "lens_mm": round(float(f[i]), 3)} for i in range(N)]}), encoding="utf-8")
R.data = {"move": m, "frames": N, "peak_speed": round(float(v), 3), "max_jerk": round(float(jerk), 2), "start_v": round(float(sp[0]), 5), "end_v": round(float(sp[-1]), 5), "lens": [round(float(f[0]), 1), round(float(f[-1]), 1)]}; R.done()
