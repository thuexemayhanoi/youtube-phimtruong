"""Đọc CSV giữ chân người xem, tìm chỗ rơi và đối chiếu cảnh. Dùng: retention.py retention.csv --dur 2700 [--scenes scenes.json]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import csv
a = argparse.ArgumentParser(); a.add_argument("csv", help="cột: vị trí (%% hoặc 0..1), tỷ lệ còn xem (%%)"); a.add_argument("--dur", type=float, required=True); a.add_argument("--scenes"); a.add_argument("--drop", type=float, default=3, help="điểm %% rơi trong 30 giây"); a.add_argument("--out"); a = a.parse_args(); R = Report("retention")
if not Path(a.csv).exists(): die("không thấy CSV")
rows = []
for r in csv.reader(open(a.csv, encoding="utf-8-sig")):
    try: rows.append((float(r[0].strip("%")), float(r[1].strip("%"))))
    except (ValueError, IndexError): continue
if not R.need(len(rows) >= 10, "ít hơn 10 điểm dữ liệu"): R.done()
mx = max(x for x, _ in rows); rows = sorted((x / (100 if mx > 1.5 else 1) * a.dur, y) for x, y in rows); sc = load_json(a.scenes)["scenes"] if a.scenes else []
def at(t):
    for (x0, y0), (x1, y1) in zip(rows, rows[1:]):
        if x0 <= t <= x1: return y0 + (y1 - y0) * (t - x0) / max(1e-9, x1 - x0)
    return rows[-1][1]
def where(t):
    u = 0
    for s in sc:
        u += s["dur_s"]
        if t < u: return f"{s['id']} {s['title']}"
    return ""
base = (at(30) - rows[-1][1]) / max(1, (a.dur - 30) / 30); D = []; t = 30
while t < a.dur - 30:
    d = at(t) - at(t + 30)
    if d > max(a.drop, 2 * base): D.append({"at_s": round(t), "drop": round(d, 1), "scene": where(t)})
    t += 30
R.data = {"at_30s": round(at(30), 1), "avg_pct": round(sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(rows, rows[1:])) / (rows[-1][0] - rows[0][0]), 1), "drops": sorted(D, key=lambda x: -x["drop"])[:5]}
if at(30) < 60: R.warn(f"chỉ còn {at(30):.0f}% sau 30 giây: sửa cảnh mở đầu trước")
R.done(a.out)
