"""Kiểm EDL và ghép phim 24 fps, cắt thẳng hoặc hoà hình. Dùng: assemble.py edl.json --out rough.mp4 [--check]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
# edl.json: {"profile":"LOW","clips":[{"src":"a.mp4","in":0,"out":4,"xfade":0.5,"why":"..."}],"audio":"mix.wav"}
a = argparse.ArgumentParser(); a.add_argument("edl"); a.add_argument("--out"); a.add_argument("--check", action="store_true"); a = a.parse_args(); R = Report("assemble"); E = load_json(a.edl); w, h = PROFILES[E.get("profile", "LOW")]; root = Path(a.edl).parent; tot = 0; L = []
for n, c in enumerate(E["clips"]):
    p = root / c["src"]; t = f"clip {n+1}"
    if not p.exists(): R.err(f"{t}: không thấy {c['src']}"); continue
    q = probe(p); ln = c["out"] - c["in"]; R.need(ln > 0, f"{t}: out ≤ in"); R.need(c["out"] <= q["dur"] + .05, f"{t}: out {c['out']} vượt nguồn {q['dur']:.2f}s"); R.need(c.get("why"), f"{t}: thiếu lý do cắt"); x = c.get("xfade", 0) if n else 0; R.need(x < ln, f"{t}: hoà hình dài hơn clip"); tot += ln - x; L.append((p, c, ln, x))
    if abs(q["fps"] - FPS) > .01: R.warn(f"{t}: nguồn {q['fps']:.2f} fps, sẽ quy về 24")
for x, y, z in zip(L, L[1:], L[2:]):
    if x[2] == y[2] == z[2]: R.warn("ba clip liên tiếp dài bằng nhau, nhịp đều"); break
R.data = {"clips": len(E["clips"]), "dur_s": round(tot, 3)}
if a.check or R.errors: R.done()
a.out or die("cần --out"); cmd = ["ffmpeg", "-y", "-v", "error"]; F = []
for p, c, ln, x in L: cmd += ["-ss", str(c["in"]), "-t", str(ln), "-i", str(p)]
for i in range(len(L)): F.append(f"[{i}:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,format=yuv420p,settb=1/{FPS},setpts=PTS-STARTPTS[v{i}]")
cur, t = "v0", L[0][2]
for i in range(1, len(L)):
    x = L[i][3]; F.append(f"[{cur}][v{i}]xfade=transition=fade:duration={x}:offset={t - x:.4f}[x{i}]" if x else f"[{cur}][v{i}]concat=n=2:v=1:a=0,settb=1/{FPS}[x{i}]"); cur = f"x{i}"; t += L[i][2] - x
if E.get("audio"): cmd += ["-i", str(root / E["audio"])]
cmd += ["-filter_complex", ";".join(F), "-map", f"[{cur}]"] + (["-map", f"{len(L)}:a", "-c:a", "aac", "-b:a", "192k", "-t", f"{tot:.3f}"] if E.get("audio") else []) + ["-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a.out]
p = run(cmd); R.need(p.returncode == 0, "ffmpeg: " + p.stderr.decode()[-300:])
if not p.returncode: q = probe(a.out); R.need(abs(q["dur"] - tot) < .1, f"ra {q['dur']:.2f}s, cần {tot:.2f}s"); R.data.update(size=f"{q['w']}x{q['h']}", fps=q["fps"], audio=bool(q["audio"]))
R.done()
