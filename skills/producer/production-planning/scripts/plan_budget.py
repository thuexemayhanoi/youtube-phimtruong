"""Quy đổi danh sách cảnh thành khung hình, giờ render CPU và số ngày. Dùng: plan_budget.py scenes.json --sec-per-frame 0.35 [--shot-len 5]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
a = argparse.ArgumentParser(); a.add_argument("scenes"); a.add_argument("--sec-per-frame", type=float, required=True, help="đo thật từ một shot thử")
a.add_argument("--shot-len", type=float, default=5); a.add_argument("--retake", type=float, default=1.5); a.add_argument("--hours-day", type=float, default=20); a.add_argument("--out")
a = a.parse_args(); R = Report("plan_budget"); d = load_json(a.scenes)
fps, target = d.get("fps", FPS), d["target_s"]; total = sum(s["dur_s"] for s in d["scenes"])
R.need(abs(total - target) <= .02 * target, f"tổng {total}s lệch mục tiêu {target}s quá 2%")
R.need(a.sec_per_frame > 0, "sec-per-frame phải > 0")
acts = {}
for s in d["scenes"]: acts[s["act"]] = acts.get(s["act"], 0) + s["dur_s"]
fr = total * fps; h = fr * a.sec_per_frame * a.retake / 3600
if h / a.hours_day > 30: R.warn("render quá 30 ngày: hạ profile LOW, tăng tái dùng plate hoặc thêm máy")
R.data = {"total_s": total, "frames": fr, "shots_est": round(total / a.shot_len), "act_pct": {k: round(100 * v / total, 1) for k, v in acts.items()},
          "cpu_hours": round(h, 1), "days": round(h / a.hours_day, 1)}
R.done(a.out)
