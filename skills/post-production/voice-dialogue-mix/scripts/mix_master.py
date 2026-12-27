"""Trộn stem, tự hạ nhạc dưới lời, master −14 LUFS / ≤ −1 dBTP. Dùng: mix_master.py mix.json --out mix.wav"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
# mix.json: {"dur":26,"tracks":[{"src":"a.wav","bus":"voice|music|sfx|amb","at":0,"gain_db":0,"loop":false}]}
LV = {"voice": 0, "music": -9, "sfx": -5, "amb": -13}; RATIO = {"music": 6, "amb": 3, "sfx": 2}
def loud(p):
    e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr.decode(); return json.loads(e[e.rindex("{"):e.rindex("}") + 1])
a = argparse.ArgumentParser(); a.add_argument("cfg"); a.add_argument("--out", required=True); a.add_argument("--lufs", type=float, default=-14); a = a.parse_args(); R = Report("mix_master"); c = load_json(a.cfg); root = Path(a.cfg).parent; D = c["dur"]; cmd = ["ffmpeg", "-y", "-v", "error"]; F = []; B = {}
for n, t in enumerate(c["tracks"]):
    p = root / t["src"]; at = t.get("at", 0); R.need(p.exists(), f"thiếu {t['src']}"); R.need(t.get("bus") in LV, f"bus lạ {t.get('bus')}"); R.need(at < D, f"{t['src']} bắt đầu sau khi phim hết")
    if R.errors: continue
    cmd += (["-stream_loop", "-1"] if t.get("loop") else []) + ["-i", str(p)]; ms = int(at * 1000); F.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{D - at},volume={LV[t['bus']] + t.get('gain_db', 0)}dB,adelay={ms}|{ms},apad=whole_dur={D},atrim=0:{D}[t{n}]"); B.setdefault(t["bus"], []).append(f"[t{n}]")
if R.errors: R.done()
for b, L in B.items(): F.append(f"{''.join(L)}amix=inputs={len(L)}:normalize=0:duration=longest[{b}]")
if "voice" in B and len(B) > 1:
    dk = [b for b in RATIO if b in B]; F.append(f"[voice]asplit={len(dk)+1}[vo]" + "".join(f"[k{b}]" for b in dk)); O = ["[vo]"]
    for b in dk: F.append(f"[{b}][k{b}]sidechaincompress=threshold=0.02:ratio={RATIO[b]}:attack=60:release=500[d{b}]"); O.append(f"[d{b}]")
else: O = [f"[{b}]" for b in B]
tmp = Path(a.out).with_suffix(".pre.wav"); F.append(f"{''.join(O)}amix=inputs={len(O)}:normalize=0:duration=longest[m]"); p = run(cmd + ["-filter_complex", ";".join(F), "-map", "[m]", "-c:a", "pcm_f32le", str(tmp)])
if p.returncode: R.err("ffmpeg: " + p.stderr.decode()[-300:]); R.done()
g = a.lufs - float(loud(tmp)["input_i"]); lim = 10 ** (-1.6 / 20)
for k in range(4):   # nâng rồi chặn đỉnh có oversample, lặp cho hội tụ
    run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", f"volume={g}dB,aresample=192000,alimiter=limit={lim}:level=false:attack=3:release=60,aresample=48000", "-c:a", "pcm_s16le", a.out]); q = loud(a.out); d = a.lufs - float(q["input_i"])
    if abs(d) < .2: break
    g += d
tmp.unlink(); I, TP = float(q["input_i"]), float(q["input_tp"]); R.need(abs(I - a.lufs) <= .7, f"độ ồn {I} LUFS, cần {a.lufs}"); R.need(TP <= -1, f"đỉnh thật {TP} dBTP > -1"); R.data = {"lufs": I, "true_peak": TP, "lra": float(q["input_lra"]), "gain_db": round(g, 1), "buses": {k: len(v) for k, v in B.items()}}; R.done()
