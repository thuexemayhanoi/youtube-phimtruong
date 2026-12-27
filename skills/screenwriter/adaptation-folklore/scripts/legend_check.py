"""Đối chiếu dàn cảnh với mô-típ cốt lõi của truyền thuyết, tách phần hư cấu. Dùng: legend_check.py scenes.json [--motifs motifs.json]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
MOTIFS = {"kén rể": ["kén rể", "cầu hôn", "cưới"], "tài dời núi": ["dời núi", "nâng đất"], "tài gọi nước": ["gọi nước", "gọi mưa"], "sính lễ": ["sính lễ"], "voi, gà, ngựa": ["CH-012", "CH-013", "CH-014"],
          "đến trước/đến sau": ["đến trước", "đến sau"], "dâng nước đánh": ["nước vào làng", "đòi lại"], "nước cao đất cao": ["cao bấy nhiêu"], "rút quân": ["rút quân"], "lũ hằng năm": ["mỗi năm"]}
a = argparse.ArgumentParser(); a.add_argument("scenes"); a.add_argument("--motifs"); a.add_argument("--max-invented", type=float, default=.35); a.add_argument("--out"); a = a.parse_args()
R = Report("legend_check"); S = load_json(a.scenes)["scenes"]; M = load_json(a.motifs) if a.motifs else MOTIFS; T = sum(s["dur_s"] for s in S); hit = {}
for s in S:
    if s.get("origin") not in ("legend", "invented"): R.err(f"{s['id']}: chưa ghi origin legend/invented")
for k, words in M.items():
    hit[k] = [s["id"] for s in S if s.get("origin") == "legend" and any(w.lower() in json.dumps(s, ensure_ascii=False).lower() for w in words)]
    R.need(hit[k], f"mất mô-típ cốt lõi “{k}”")
inv = sum(s["dur_s"] for s in S if s.get("origin") == "invented") / T
R.need(inv <= a.max_invented, f"phần hư cấu {inv:.0%} vượt {a.max_invented:.0%}")
R.data = {"motifs": f"{sum(map(bool, hit.values()))}/{len(M)}", "invented_pct": round(100 * inv, 1), "map": hit}; R.done(a.out)
