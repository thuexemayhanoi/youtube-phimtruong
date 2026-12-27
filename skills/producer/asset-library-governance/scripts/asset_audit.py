"""Kiểm toán manifest tài sản. Dùng: asset_audit.py [manifest.json ...] [--bible file.md] [--out r.json]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import re
a = argparse.ArgumentParser(); a.add_argument("manifests", nargs="*"); a.add_argument("--bible", nargs="*", default=[]); a.add_argument("--out"); a = a.parse_args()
R = Report("asset_audit"); seen = {}; drive = {}; n = {"PASS": 0, "HOLD": 0, "KHÁC": 0}; motion_hold = 0
for m in a.manifests or [REPO / m for m in MANIFESTS if (REPO / m).exists()]:
    d = load_json(m); L = assets(m)
    for x in L:
        i = x.get("id", "?")
        if i in seen: R.err(f"{i}: trùng ID")
        seen[i] = x
        st, q = x.get("status"), x.get("qa_total"); n[st if st in n else "KHÁC"] += 1
        if st == "PASS" and (q is None or q < 7): R.err(f"{i}: PASS nhưng điểm {q}")
        if st == "PASS" and not x.get("drive_file_id"): R.err(f"{i}: PASS nhưng không có đường dẫn media")
        if st == "PASS" and not (x.get("qa_scores") or x.get("qa_axes") or x.get("audio_qa") or x.get("qa")): R.warn(f"{i}: PASS nhưng không có điểm từng trục")
        for f in ("source", "cost"):
            if x.get(f) in (None, ""): R.err(f"{i}: thiếu {f}")
        q6 = x.get("qa_scores") or x.get("qa_axes") or {}; ax = [v for v in (q6.values() if isinstance(q6, dict) else q6 if isinstance(q6, list) else [q6]) if isinstance(v, (int, float))]
        if isinstance(q6, (int, float)): R.warn(f"{i}: qa_axes chỉ là một số, không phải điểm từng trục")
        if st == "PASS" and ax and min(ax) < 7: R.err(f"{i}: PASS nhưng có trục {min(ax)} < 7 (AGENTS.md mục 4)")
        f = x.get("drive_file_id")
        if f and f in drive: R.err(f"{i}: dùng chung file Drive với {drive[f]}")
        drive[f] = i
        if "HOLD" in str(x.get("motion_status", "")) + str((x.get("motion_package") or {}).get("status", "") if isinstance(x.get("motion_package"), dict) else ""): motion_hold += 1
    if isinstance(d, dict):
        for k, s in (("pass_count", "PASS"), ("hold_count", "HOLD")):
            c = sum(y.get("status") == s for y in L)
            if k in d and d[k] != c: R.err(f"{Path(m).name}: {k}={d[k]} nhưng đếm thật {c}")
for b in a.bible:
    for i, st, q in re.findall(r"\|\s*([A-Z]{2}(?:-[A-Z]+)?-[A-Z]{2}-\d{3})\s*\|[^|]*\|\s*(PASS|HOLD|QUEUED)\s*\|\s*([\d.]+|—)", Path(b).read_text(encoding="utf-8")):
        x = seen.get(i)
        if not x: R.err(f"{i}: có trong {Path(b).name}, không có trong manifest"); continue
        if x["status"] != st: R.err(f"{i}: Bible {st} khác manifest {x['status']}")
        if q != "—" and abs(float(q) - float(x.get("qa_total") or 0)) > .051: R.warn(f"{i}: điểm Bible {q} khác manifest {x.get('qa_total')}")
R.data = {"assets": len(seen), **n, "motion_hold": motion_hold}; R.done(a.out)
