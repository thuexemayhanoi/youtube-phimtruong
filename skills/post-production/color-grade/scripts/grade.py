"""Tạo LUT .cube theo look, áp lên phim, kiểm cháy/bết; khớp shot về shot chuẩn. Dùng: grade.py --look storm --cube l.cube | --in /đủ/đường/dẫn.mp4 --look dawn --out g.mp4 | --match ref.jpg shot.jpg --cube m.cube"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np
LOOKS = {"neutral": (0, 0, 1, 1), "dawn": (.018, -.012, 1.06, 1.05), "storm": (-.022, .006, 1.10, .82), "court": (.012, -.004, 1.05, .95), "water": (-.030, .012, 1.08, .86), "after": (.006, -.006, .97, .88)}   # ấm, xanh lá, tương phản, bão hoà
K = np.float32([.2126, .7152, .0722])
def look(x, L, k=1):
    w, g, c, s = L; w, g, c, s = w * k, g * k, 1 + (c - 1) * k, 1 + (s - 1) * k; Y = x @ K; y = np.clip(.42 + (x - .42) * c, 0, None); y = np.where(y > .85, .85 + (1 - np.exp(-(y - .85) / .15)) * .15, y) if c != 1 else y; Y2 = (y @ K)[..., None]; y = Y2 + (y - Y2) * s
    mid = np.exp(-((Y - .4) / .33) ** 2)[..., None]; lo = np.exp(-(Y / .22) ** 2)[..., None]; return np.clip(y + mid * np.float32([w, g, -w]) + lo * np.float32([-.35 * abs(w), 0, .5 * abs(w)]), 0, 1)
def cube(p, f, n=33):
    v = np.linspace(0, 1, n, dtype=np.float32); b, g, r = np.meshgrid(v, v, v, indexing="ij"); o = f(np.stack([r, g, b], -1).reshape(-1, 3)); Path(p).write_text(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(q) for q in o) + "\n")
def lab(p): return cv2.cvtColor(cv2.resize(imread(p)[..., :3], (480, 270), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.COLOR_RGB2LAB).reshape(-1, 3)
a = argparse.ArgumentParser(); a.add_argument("--in", dest="src"); a.add_argument("--out"); a.add_argument("--look", choices=LOOKS); a.add_argument("--strength", type=float, default=1); a.add_argument("--cube"); a.add_argument("--match", nargs=2); a = a.parse_args(); R = Report("grade"); C = a.cube or (str(Path(a.out).with_suffix(".cube")) if a.out else die("cần --cube hoặc --out"))
if not 0 <= a.strength <= 1.3: R.err("strength phải trong 0..1.3"); R.done()
if a.match:
    A, B = map(lab, a.match); m0, s0, m1, s1 = A.mean(0), A.std(0), B.mean(0), B.std(0); k = np.clip(s0 / (s1 + 1e-3), .75, 1.3)
    def f(x): L = cv2.cvtColor(x[None].astype(np.float32), cv2.COLOR_RGB2LAB)[0]; q = (L - m1) * (1 + (k - 1) * .6) + m1 + (m0 - m1) * .75; q[:, 0] = np.clip(q[:, 0], 0, 100); return np.clip(cv2.cvtColor(q[None].astype(np.float32), cv2.COLOR_LAB2RGB)[0], 0, 1)
    cube(C, f); G = cv2.cvtColor(f(cv2.cvtColor(B[None], cv2.COLOR_LAB2RGB)[0])[None].astype(np.float32), cv2.COLOR_RGB2LAB)[0]; b, e = float(np.linalg.norm(m0 - m1)), float(np.linalg.norm(m0 - G.mean(0))); R.need(e < max(3, b * .6), f"khớp chưa đủ: ΔE {b:.1f}→{e:.1f}"); R.data = {"dE_before": round(b, 1), "dE_after": round(e, 1), "cube": Path(C).name}
    if b > 25: R.warn("hai shot khác nhau nhiều, kiểm lại màu da sau khi khớp")
else:
    a.look or die("cần --look"); cube(C, lambda x: look(x, LOOKS[a.look], a.strength)); R.data = {"look": a.look, "cube": Path(C).name}
if a.src and not R.errors:
    p = run(["ffmpeg", "-y", "-v", "error", "-i", str(Path(a.src).resolve()), "-vf", f"lut3d=file={Path(C).name}:interp=tetrahedral,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "copy", str(Path(a.out).resolve())], cwd=str(Path(C).resolve().parent))
    if p.returncode: R.err(p.stderr.decode()[-200:]); R.done()
    q = probe(a.out); X = []
    for k in (.1, .5, .9): b = run(["ffmpeg", "-v", "error", "-ss", f"{q['dur']*k:.2f}", "-i", a.out, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]).stdout; im = np.frombuffer(b, np.uint8).reshape(q["h"], q["w"], 3); X.append([(im.min(2) >= 253).mean() * 100, (im.max(2) <= 3).mean() * 100])
    X = np.array(X); R.need(X[:, 0].max() < 2, f"cháy {X[:,0].max():.1f}%"); R.need(X[:, 1].max() < 12, f"bết {X[:,1].max():.1f}%"); R.need(q["video"].get("color_space") == "bt709", "thiếu thẻ bt709"); R.data.update(clip_pct=round(float(X[:, 0].max()), 2), crush_pct=round(float(X[:, 1].max()), 2))
R.done()
