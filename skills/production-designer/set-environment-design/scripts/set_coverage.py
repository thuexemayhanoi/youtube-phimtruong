"""Bối cảnh nào đủ/thiếu cỡ toàn-trung-cận, tái dùng được bao nhiêu. Dùng: set_coverage.py scenes.json [--sets sets.json]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
# sets.json (tuỳ chọn): {"VN-STTT-EN-007": {"wide": true, "medium": false, "detail": false, "day": true, "night": false}}
NIGHT = ("đêm", "tối")
a = argparse.ArgumentParser(); a.add_argument("scenes"); a.add_argument("--sets"); a.add_argument("--out"); a = a.parse_args(); R = Report("set_coverage"); S = load_json(a.scenes)["scenes"]; Z = load_json(a.sets) if a.sets else {}; A = all_assets(); U = {}
for s in S:
    L = s["location"]; R.need(L in A, f"{s['id']}: bối cảnh {L} không có trong manifest")
    if L in A: R.need(A[L]["status"] == "PASS", f"{s['id']}: {L} đang {A[L]['status']}")
    U.setdefault(L, []).append(s)
for L, ss in U.items():
    z = Z.get(L); t = sum(s["dur_s"] for s in ss); lights = {("đêm" if s["time"] in NIGHT else s["time"]) for s in ss}
    if a.sets and not z: R.err(f"{L}: chưa khai báo góc quay"); continue
    if z:
        for k in ("wide", "medium", "detail"):
            if not z.get(k): (R.err if t >= 100 else R.warn)(f"{L}: thiếu góc {k} cho {t}s phim")
    elif len(lights) > 1: R.warn(f"{L}: dùng ở {len(lights)} giờ sáng {sorted(lights)}, cần plate riêng từng giờ")
allen = [k for k, x in A.items() if k.startswith(S[0]["location"].rsplit("-", 1)[0]) and x.get("type") == "environment"]
R.data = {"sets_used": len(U), "sets_available": len(allen), "unused": sorted(set(allen) - set(U)), "reused": {k: len(v) for k, v in U.items() if len(v) > 1}}; R.done(a.out)
