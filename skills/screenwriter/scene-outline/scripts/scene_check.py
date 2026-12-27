"""Mỗi cảnh phải đổi giá trị và có xung đột. Dùng: scene_check.py scenes.json"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
a = argparse.ArgumentParser(); a.add_argument("scenes"); a.add_argument("--out"); a = a.parse_args(); R = Report("scene_check"); S = load_json(a.scenes)["scenes"]
for s in S:
    for k in ("goal", "obstacle", "value_in", "value_out", "cast", "location"):
        if not s.get(k): R.err(f"{s['id']}: thiếu {k}")
    if s.get("value_in") and s.get("value_in", "").strip().lower() == s.get("value_out", "").strip().lower(): R.err(f"{s['id']}: vào và ra cùng giá trị “{s['value_in']}”, cảnh không xảy ra gì")
    if s.get("goal") and s.get("goal") == s.get("obstacle"): R.err(f"{s['id']}: mục tiêu trùng trở lực")
    if not 45 <= s.get("dur_s", 0) <= 240: R.warn(f"{s['id']}: dài {s.get('dur_s')}s, ngoài 45-240s")
for x, y in zip(S, S[1:]):
    if x.get("value_out") and x.get("value_out") == y.get("value_out"): R.warn(f"{x['id']}→{y['id']}: hai cảnh liền kề kết thúc cùng giá trị")
    if x["location"] == y["location"] and x["time"] == y["time"]: R.warn(f"{x['id']}→{y['id']}: cùng nơi cùng giờ, cân nhắc gộp")
R.data = {"scenes": len(S), "turns": sum(s.get("value_in") != s.get("value_out") for s in S)}; R.done(a.out)
