"""Ma trận nhân vật × cảnh × trang phục, phát hiện thiếu đồ hoặc đổi đồ vô cớ. Dùng: wardrobe_matrix.py scenes.json --map map.json [--csv m.csv]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import csv
# map.json: {"VN-STTT-CO-002": "VN-STTT-CH-001", ...} trang phục thuộc nhân vật nào (chấp nhận danh sách)
a = argparse.ArgumentParser(); a.add_argument("scenes"); a.add_argument("--map", required=True); a.add_argument("--csv"); a.add_argument("--out"); a = a.parse_args(); R = Report("wardrobe_matrix"); S = load_json(a.scenes)["scenes"]; M = load_json(a.map); A = all_assets(); last = {}; rows = []
own = {}
for co, ch in M.items():
    for c in ch if isinstance(ch, list) else [ch]: own.setdefault(c, set()).add(co)
    R.need(co in A, f"{co} không có trong manifest")
for s in S:
    for c in s["cast"]:
        A.get(c) or R.err(f"{s['id']}: {c} không có trong manifest")
        if A.get(c, {}).get("type") == "creature": continue
        w = sorted(set(s["costumes"]) & own.get(c, set()))
        if c not in own: R.warn(f"{c}: chưa có trang phục riêng trong map") if c not in last else None; last.setdefault(c, None); continue
        if len(w) != 1: R.err(f"{s['id']}: {c} có {len(w)} bộ đồ (cần đúng 1)"); continue
        ch = last.get(c) not in (None, w[0]); rows.append([s["id"], c, A[c]["name"], w[0], "ĐỔI" if ch else ""]); last[c] = w[0]
    for co in s["costumes"]:
        if co in M and not (set(M[co] if isinstance(M[co], list) else [M[co]]) & set(s["cast"])): R.err(f"{s['id']}: {co} không ai mặc")
if a.csv:
    with open(a.csv, "w", newline="", encoding="utf-8") as f: csv.writer(f).writerows([["scene", "char", "name", "costume", "change"]] + rows)
R.data = {"rows": len(rows), "changes": sum(r[4] == "ĐỔI" for r in rows), "unused_costumes": sorted(set(M) - {r[3] for r in rows})}; R.done(a.out)
