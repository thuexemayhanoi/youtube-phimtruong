"""Đo cấu trúc ba hồi theo phần trăm thời lượng. Dùng: beats_check.py scenes.json"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
a = argparse.ArgumentParser(); a.add_argument("scenes"); a.add_argument("--out"); a = a.parse_args(); R = Report("beats_check"); d = load_json(a.scenes); S = d["scenes"]; T = sum(s["dur_s"] for s in S)
t = 0; first = {}; pos = []
for s in S:
    if s["act"] not in first: first[s["act"]] = 100 * t / T
    pos.append((s["id"], 100 * t / T)); t += s["dur_s"]
R.need([s["act"] for s in S] == sorted(s["act"] for s in S), "các hồi không liền mạch"); R.need(set(first) == {1, 2, 3}, "cần đủ ba hồi")
if 2 in first: (R.need(15 <= first[2] <= 32, f"hồi 2 vào ở {first[2]:.0f}% (nên 15-32%)"))
if 3 in first: (R.need(48 <= first[3] <= 80, f"hồi 3 vào ở {first[3]:.0f}% (nên 48-80%)"))
big = max(S, key=lambda s: s["dur_s"]); bp = dict(pos)[big["id"]]
if bp < 60: R.warn(f"cảnh dài nhất {big['id']} ở {bp:.0f}%, cao trào nên nằm sau 60%")
for x, y, z in zip(S, S[1:], S[2:]):
    if x["dur_s"] == y["dur_s"] == z["dur_s"]: R.warn(f"{x['id']}-{z['id']}: ba cảnh dài bằng nhau, nhịp đều đều")
if S[0]["location"] != S[-1]["location"]: R.warn("cảnh đầu và cuối không soi chiếu nhau về nơi chốn")
R.data = {"scenes": len(S), "total_s": T, "act2_pct": round(first.get(2, 0), 1), "act3_pct": round(first.get(3, 0), 1), "climax": f"{big['id']}@{bp:.0f}%"}; R.done(a.out)
