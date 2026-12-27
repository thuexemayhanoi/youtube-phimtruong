"""Cổng GO/HOLD trước khi mở rộng sản xuất. Dùng: gate.py gate.json"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
# gate.json: {"stage":"test-30s","checks":[{"name":"...","axis":"motion","score":8,"evidence":"đường/dẫn hoặc ID Drive","viewed_by":"..."}],"cost":0,"cost_approved":false}
AXES = {"test-30s": ["realism", "camera", "lighting", "motion", "vfx", "continuity", "audio", "cpu"], "scene": ["realism", "motion", "continuity", "audio"], "release": ["picture", "audio", "captions", "rights", "disclosure"]}
a = argparse.ArgumentParser(); a.add_argument("gate"); a.add_argument("--out"); a = a.parse_args(); R = Report("gate"); g = load_json(a.gate)
if g.get("stage") not in AXES: die("stage phải là " + ", ".join(AXES))
have = {}
for c in g.get("checks", []):
    have.setdefault(c.get("axis"), []).append(c)
for x in AXES[g["stage"]]:
    if x not in have: R.err(f"trục {x}: chưa kiểm"); continue
    for c in have[x]:
        if not isinstance(c.get("score"), (int, float)): R.err(f"trục {x}: chưa có điểm")
        elif c["score"] < 7: R.err(f"trục {x}: {c['score']} < 7")
        if not c.get("evidence"): R.err(f"trục {x}: có điểm mà không có bằng chứng")
        if not c.get("viewed_by"): R.err(f"trục {x}: chưa ghi ai đã xem/nghe")
if g.get("cost", 0) > 0 and not g.get("cost_approved"): R.err("có chi phí chưa được chủ repo duyệt")
R.data = {"stage": g["stage"], "decision": "HOLD" if R.errors else "GO"}; R.done(a.out)
