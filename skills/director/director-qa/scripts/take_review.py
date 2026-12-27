"""Sổ duyệt take: chọn/loại có lý do, không chọn take lỗi chặn. Dùng: take_review.py reviews.json --shots shots.json"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
# reviews.json: [{"shot":"SC01_SH001","take":"t1.mp4","decision":"selected|rejected|revise","scores":{"identity":8,...},"reasons":["code"],"note":"","viewed":true}]
CODES = "identity hands feet flicker continuity lighting composition motion physics audio story technical".split(); AX = "identity motion continuity composition technical".split()
a = argparse.ArgumentParser(); a.add_argument("reviews"); a.add_argument("--shots"); a.add_argument("--out"); a = a.parse_args(); R = Report("take_review"); V = load_json(a.reviews); sel = {}
for v in V:
    t = f"{v.get('shot')}/{v.get('take')}"; dec = v.get("decision"); sc = v.get("scores", {})
    R.need(dec in ("selected", "rejected", "revise"), f"{t}: decision sai"); R.need(v.get("viewed") is True, f"{t}: chưa mở xem mà đã duyệt")
    if dec == "selected":
        sel.setdefault(v["shot"], []).append(v["take"]); lo = {k: sc.get(k) for k in AX if not isinstance(sc.get(k), (int, float)) or sc[k] < 7}
        R.need(not lo, f"{t}: chọn khi trục chưa đạt {lo}")
    elif not v.get("reasons"): R.err(f"{t}: {dec} mà không ghi mã lý do")
    for c in v.get("reasons", []): R.need(c in CODES, f"{t}: mã lý do lạ “{c}”")
for s, t in sel.items(): R.need(len(t) == 1, f"{s}: chọn {len(t)} take, chỉ được 1")
todo = []
if a.shots: todo = [s["id"] for s in load_json(a.shots)["shots"] if s["id"] not in sel]; [R.warn(f"{t}: chưa có take được chọn") for t in todo]
R.data = {"reviews": len(V), "selected": len(sel), "open_shots": len(todo)}; R.done(a.out)
