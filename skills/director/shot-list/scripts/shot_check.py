"""Kiểm danh sách shot: đủ trường, một chuyển động chính, có điểm đầu/cuối, đủ thời lượng. Dùng: shot_check.py shots.json"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import re
MOVES = "static pan tilt dolly_in dolly_out truck pedestal crane orbit follow handheld zoom_in zoom_out dolly_zoom rack_focus".split()
SIZES = "EWS WS MWS MS MCU CU ECU INSERT".split()
VAGUE = ["đẹp", "hoành tráng", "điện ảnh", "ấn tượng", "cinematic", "epic", "beautiful"]
a = argparse.ArgumentParser(); a.add_argument("shots"); a.add_argument("--out"); a = a.parse_args(); R = Report("shot_check"); d = load_json(a.shots); S = d["shots"]; seen = set(); A = all_assets()
for s in S:
    i = s.get("id", "?")
    R.need(re.fullmatch(r"SC\d+_SH\d+", i), f"{i}: mã phải dạng SC01_SH001"); R.need(i not in seen, f"{i}: trùng mã"); seen.add(i)
    for k in ("purpose", "action", "start", "end", "holds", "cut_cue", "plate"): R.need(s.get(k), f"{i}: thiếu {k}")
    R.need(s.get("size") in SIZES, f"{i}: cỡ cảnh {s.get('size')} lạ"); mv = str(s.get("move", ""))
    R.need(mv in MOVES, f"{i}: chuyển động “{mv}” phải là đúng MỘT trong {', '.join(MOVES)}")
    R.need(mv == "static" or s.get("move_dir") not in (None, "", "none"), f"{i}: {mv} thiếu hướng"); R.need(s.get("start") != s.get("end"), f"{i}: khung đầu trùng khung cuối")
    if not 1 <= s.get("dur_s", 0) <= 12: R.err(f"{i}: {s.get('dur_s')}s ngoài 1-12s")
    if mv in ("orbit", "crane", "dolly_zoom") and s.get("dur_s", 0) < 4: R.warn(f"{i}: {mv} dưới 4s sẽ gấp")
    v = [w for w in VAGUE if w in (s.get("purpose", "") + s.get("action", "")).lower()]
    if v: R.err(f"{i}: tính từ rỗng {v}, thay bằng hành động nhìn thấy được")
    for k in [s.get("plate")] + s.get("cast", []) + s.get("costumes", []) + s.get("vfx", []) + s.get("audio", []):
        if k and k not in A: R.err(f"{i}: tài sản {k} không có trong manifest")
        elif k and A[k]["status"] != "PASS": R.err(f"{i}: tài sản {k} đang {A[k]['status']}")
for x, y in zip(S, S[1:]):
    if x["scene"] == y["scene"] and x["size"] == y["size"] and x.get("cast") == y.get("cast"): R.warn(f"{x['id']}→{y['id']}: cùng cỡ cảnh, cùng nhân vật, dễ giật hình")
R.data = {"shots": len(S), "dur_s": sum(s["dur_s"] for s in S), "moves": {m: sum(s["move"] == m for s in S) for m in {s["move"] for s in S}}}; R.done(a.out)
