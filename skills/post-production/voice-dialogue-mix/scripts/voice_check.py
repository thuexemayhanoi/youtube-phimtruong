"""Kiểm lời thoại hoặc lời dẫn đã thu/TTS: tốc độ, vỡ tiếng, khoảng lặng, vừa shot. Dùng: voice_check.py line.wav --text LỜI [--slot 6]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import re, numpy as np
a = argparse.ArgumentParser(); a.add_argument("wav"); a.add_argument("--text", required=True); a.add_argument("--slot", type=float, help="giây có trong shot"); a.add_argument("--rate", default="2.8,5.6"); a.add_argument("--out"); a = a.parse_args(); R = Report("voice_check"); p = probe(a.wav); p["audio"] or die("không có âm thanh")
x = np.frombuffer(run(["ffmpeg", "-v", "error", "-i", a.wav, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]).stdout, np.float32); fr = x[:len(x) // 160 * 160].reshape(-1, 160); e = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-7); top = np.percentile(e, 95); on = e > top - 32
if not on.any() or top < -45: R.err("file gần như im lặng"); R.done()
i = np.nonzero(on)[0]; s0, s1 = i[0] / 100, (i[-1] + 1) / 100; sil = k = 0
for v in on[i[0]:i[-1]]: k = 0 if v else k + 1; sil = max(sil, k)
syl = len(re.findall(r"[0-9A-Za-zÀ-ỹ]+", a.text)); gaps = (~on[i[0]:i[-1]]).sum() / 100; rate = syl / max(.1, s1 - s0 - gaps * .6); lo, hi = map(float, a.rate.split(",")); clip = float((abs(x) > .995).mean() * 100)
R.need(lo <= rate <= hi, f"tốc độ {rate:.1f} âm tiết/s ngoài {lo}-{hi} (thiếu/thừa chữ?)"); R.need(clip < .01, f"vỡ tiếng {clip:.3f}%"); R.need(sil / 100 < 1.5, f"lặng giữa câu {sil/100:.2f}s")
if a.slot: R.need(s1 - s0 <= a.slot, f"lời dài {s1-s0:.2f}s, shot chỉ có {a.slot}s")
R.data = {"speech_s": round(s1 - s0, 2), "syl_per_s": round(rate, 2), "noise_floor_db": round(float(np.percentile(e, 5)), 1), "max_pause_s": sil / 100, "note": "không thay cho nghe kiểm thanh điệu và cảm xúc"}; R.done(a.out)
