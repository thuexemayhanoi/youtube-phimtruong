"""QA máy trước khi giao: chuẩn file, khung đen, đứng hình, lặng, loudness, chớp, contact sheet. Dùng: film_qa.py film.mp4 [--sheet s.jpg] [--expect 26]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import re
V = Path(__file__).resolve().parents[3] / "_vendor/cinematic-skills"; OK = list(PROFILES.values()) + [(1080, 1920), (720, 1280)]
a = argparse.ArgumentParser(); a.add_argument("film"); a.add_argument("--expect", type=float); a.add_argument("--sheet"); a.add_argument("--no-audio", action="store_true"); a.add_argument("--max-freeze", type=float, default=1.0); a.add_argument("--out"); a = a.parse_args(); R = Report("film_qa"); q = probe(a.film)
if not q["video"]: R.err("không có hình"); R.done()
R.need((q["w"], q["h"]) in OK, f"kích thước {q['w']}x{q['h']} không thuộc profile"); R.need(abs(q["fps"] - FPS) < .01, f"{q['fps']:.2f} fps, chuẩn 24"); R.need(q["pix"] == "yuv420p", f"pixel {q['pix']}")
if a.expect: R.need(abs(q["dur"] - a.expect) < .15, f"dài {q['dur']:.2f}s, cần {a.expect}s")
snd = q["audio"] and not a.no_audio
e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.film, "-vf", f"scale=320:-2,blackdetect=d=0.08:pix_th=0.06,freezedetect=n=0.0008:d={a.max_freeze}"] + (["-af", "silencedetect=n=-55dB:d=1.5,ebur128=peak=true"] if snd else []) + ["-f", "null", "-"]).stderr.decode()
bl = [(float(x), float(y)) for x, y in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)]; fz = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", e)]
for x, y in bl: R.err(f"khung đen {x:.2f}-{y:.2f}s") if .2 < x and y < q["dur"] - .2 else R.warn(f"đen ở đầu/cuối {x:.2f}-{y:.2f}s")
for x in fz: R.err(f"đứng hình từ {x:.2f}s")
D = {"dur_s": round(q["dur"], 2), "size": f"{q['w']}x{q['h']}", "black": len(bl), "freeze": len(fz)}
if not a.no_audio and R.need(q["audio"], "mất âm thanh"):
    for x in re.findall(r"silence_start: ([\d.]+)", e): R.warn(f"lặng từ {float(x):.2f}s, xác nhận có chủ ý")
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); P = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", e)[-1]; P = -99. if P == "-inf" else float(P); R.need(-15 <= I <= -13, f"{I} LUFS, chuẩn -14 ±1"); R.need(P <= -1, f"đỉnh thật {P} dBTP > -1"); D.update(lufs=I, true_peak=P)
fl = [x for x in run([sys.executable, V / "flash_check.py", a.film]).stdout.decode().splitlines() if x.startswith("FLASH")]; D["flashes"] = len(fl); T = [float(x.split()[1][:-1]) for x in fl]
for t in T:
    if sum(t <= u < t + 1 for u in T) > 3: R.err(f"hơn 3 chớp/giây quanh {t:.1f}s"); break
if fl: R.warn(f"{len(fl)} chớp sáng, xác nhận có chủ ý: " + ", ".join(f"{t:.1f}s" for t in T[:6]))
if a.sheet: run([sys.executable, V / "contact_sheet.py", a.film, "--n", "12", "--cols", "4", "--out", a.sheet])
R.data = {**D, "note": "đạt máy chưa phải PASS: phải mở phim xem và nghe"}; R.done(a.out)
