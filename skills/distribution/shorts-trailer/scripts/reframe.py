"""Cắt đoạn phim ngang thành Shorts dọc 9:16, giữ chủ thể trong khung. Dùng: reframe.py film.mp4 --start 5 --end 20 --x 0:0.36,8:0.5 --out s.mp4 [--mode crop|blur]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
a = argparse.ArgumentParser(); a.add_argument("film"); a.add_argument("--start", type=float, default=0); a.add_argument("--end", type=float); a.add_argument("--x", default="0:0.5", help="giây:vị trí ngang chủ thể 0..1"); a.add_argument("--mode", choices=["crop", "blur"], default="crop"); a.add_argument("--size", default="720x1280"); a.add_argument("--out", required=True); a = a.parse_args(); R = Report("reframe"); q = probe(a.film); end = a.end or q["dur"]; w, h = map(int, a.size.split("x")); D = end - a.start
R.need(0 <= a.start < end <= q["dur"] + .05, "mốc cắt ngoài phim"); R.need(3 <= D <= 180, f"Shorts dài {D:.0f}s, phải 3-180s"); K = [tuple(map(float, k.split(":"))) for k in a.x.split(",")]; R.need(all(0 <= x <= 1 for _, x in K), "vị trí x phải 0..1")
if R.errors: R.done()
e = f"{K[-1][1]}"
for (t0, x0), (t1, x1) in reversed(list(zip(K, K[1:]))): e = f"if(lt(t,{t1}),{x0}+({x1}-{x0})*(3*pow(clip((t-{t0})/{t1-t0},0,1),2)-2*pow(clip((t-{t0})/{t1-t0},0,1),3)),{e})"
if a.mode == "crop": f = f"[0:v]crop=w='ih*{w}/{h}':h=ih:x='clip(({e})*iw-ow/2,0,iw-ow)':y=0,scale={w}:{h}:flags=lanczos,format=yuv420p[v]"
else: f = f"[0:v]split[a][b];[a]scale={w//4}:{h//4}:force_original_aspect_ratio=increase,crop={w//4}:{h//4},gblur=sigma=12,eq=brightness=-0.12,scale={w}:{h}[bg];[b]scale={w}:-2[fg];[bg][fg]overlay=0:(H-h)/2,format=yuv420p[v]"
p = run(["ffmpeg", "-y", "-v", "error", "-ss", a.start, "-t", D, "-i", a.film, "-filter_complex", f, "-map", "[v]", "-map", "0:a?", "-r", FPS, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "160k", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a.out]); R.need(p.returncode == 0, p.stderr.decode()[-300:])
if not p.returncode:
    r = probe(a.out); R.need((r["w"], r["h"]) == (w, h), "sai kích thước"); R.need(abs(r["dur"] - D) < .15, "sai thời lượng"); up = h / q["h"] if a.mode == "crop" else w / q["w"]; R.data = {"dur_s": round(r["dur"], 2), "size": f"{r['w']}x{r['h']}", "upscale": round(up, 2)}
    if up > 1.6: R.warn(f"phóng {up:.1f} lần, hình mềm; nên render riêng bản dọc từ plate gốc")
R.done()
