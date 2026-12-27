"""Biên dịch shot đã duyệt thành yêu cầu ảnh→video trung lập, đủ ràng buộc. Dùng: compile_prompt.py shots.json --id SC16_SH002 [--max-dur 10] [--out p.json]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
MV = {"static": "locked-off camera, no camera movement", "dolly_in": "slow dolly in, straight line", "dolly_out": "slow dolly out", "tilt": "slow tilt {d}", "pan": "slow pan {d}", "truck": "camera trucks {d}", "crane": "crane {d}", "orbit": "slow orbit {d}", "follow": "camera follows at constant distance", "pedestal": "pedestal {d}", "handheld": "subtle handheld sway"}
NEG = "no text, no logo, no face change, no costume change, no extra fingers, no flicker, no cut, no zoom unless stated, no slow motion"
a = argparse.ArgumentParser(); a.add_argument("shots"); a.add_argument("--id", nargs="*"); a.add_argument("--max-dur", type=float, default=10); a.add_argument("--max-ref", type=int, default=4); a.add_argument("--out"); a = a.parse_args()
R = Report("compile_prompt"); d = load_json(a.shots); A = all_assets(); out = []
for s in d["shots"]:
    if a.id and s["id"] not in a.id: continue
    i = s["id"]; refs = [("first_frame", s["plate"])] + [("identity", c) for c in s.get("cast", [])] + [("costume", c) for c in s.get("costumes", [])]
    for role, k in refs:
        if k not in A: R.err(f"{i}: tham chiếu {role} {k} không tồn tại")
        elif A[k]["status"] != "PASS": R.err(f"{i}: tham chiếu {k} đang {A[k]['status']}")
    if s["move"] not in MV: R.err(f"{i}: chuyển động {s['move']} chưa có câu lệnh"); continue
    if len(refs) > a.max_ref: R.err(f"{i}: {len(refs)} ảnh tham chiếu > {a.max_ref}")
    parts = max(1, -(-s["dur_s"] // a.max_dur)); parts = int(parts)
    if parts > 1: R.warn(f"{i}: tách {parts} đoạn, khung cuối đoạn trước là khung đầu đoạn sau")
    out.append({"shot": i, "refs": [{"role": r, "id": k, "drive_file_id": A.get(k, {}).get("drive_file_id")} for r, k in refs], "segments": [{"seg": f"{i}_SG{n+1:02d}", "dur_s": round(s["dur_s"] / parts, 2)} for n in range(parts)], "aspect": d.get("aspect", "16:9"), "fps": d["fps"],
        "subject": s["action"], "start_state": s["start"], "end_state": s["end"], "camera": MV[s["move"]].format(d=s.get("move_dir", "")) + f", {s['lens_mm']}mm, {s['size']}, {s['angle']} angle", "light": f"key light from {s['key_light']}, unchanged through the shot", "environment": "wind, water, mist and cloth keep moving with physical weight", "hold": s["holds"], "style": "photorealistic live-action, natural materials, 24 fps motion blur", "negative": NEG})
R.need(out, "không có shot nào khớp"); R.data = {"requests": len(out)}
if a.out: Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
R.done()
