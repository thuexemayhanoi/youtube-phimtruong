"""Chạy kiểm thử thật cho mọi công cụ trong skills/*/*/scripts và ghi qa/TOOL_MATRIX.csv.

Thang 10 = 5 trục × 2 điểm. Bốn trục đầu máy tự chấm, trục E lấy từ người/agent đã mở kết quả (qa/tool_reviews.json).
  A tài liệu   TOOL.md đủ mục, link sống, lệnh trỏ đúng file
  B chạy sạch  ca đúng trả mã 0
  C dữ liệu    2 = tài sản/manifest thật của repo; 1 = bản nháp hoặc dữ liệu giả lập; 0 = chưa có
  D bắt lỗi    ca cố ý sai phải bị từ chối
  E kết quả    2 = đã mở xem/đối chiếu độc lập, đạt; 1 = đạt có hạn chế; 0 = chưa kiểm hoặc chưa đạt
PASS khi tổng ≥ 7 VÀ không trục nào bằng 0. Còn lại HOLD.

Dùng: python3 qa/run_tool_tests.py --media thư_mục [--model depth.onnx] [--only tên]
Thư mục media lấy từ Drive theo qa/tool_fixtures/media.json (không commit media).
"""
import argparse, csv, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; SK = R / "skills"; F = R / "qa/tool_fixtures/sttt"
a = argparse.ArgumentParser(); a.add_argument("--media", required=True); a.add_argument("--model"); a.add_argument("--only"); a = a.parse_args()
M = Path(a.media).resolve(); T = Path(tempfile.mkdtemp(prefix="skilltest_")); mdl = ["--model", str(Path(a.model).resolve())] if a.model else ["--horizon", "0.5"]
J = lambda n: json.loads((F / n).read_text(encoding="utf-8"))
def mut(name, src, fn):
    d = src if isinstance(src, (dict, list)) else J(src); d = json.loads(json.dumps(d)); r = fn(d); p = T / name; p.write_text(json.dumps(d if r is None else r, ensure_ascii=False), encoding="utf-8"); return p
def ff(*x): subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, x)], check=True, capture_output=True)
SC, SH = F / "scenes.json", F / "shots.json"; VN = "docs/pilots/manifest-vn-sttt.json"; ST = "VN-STTT-"
# dữ liệu cho ca sai
bad_sc = mut("sc_bad.json", "scenes.json", lambda d: d["scenes"].__setitem__(slice(0, 12), []))
flat = mut("flat.json", "scenes.json", lambda d: d["scenes"][3].update(value_out=d["scenes"][3]["value_in"]))
nomotif = mut("nomotif.json", "scenes.json", lambda d: {**d, "scenes": [s for s in d["scenes"] if s["id"] not in ("SC10",)]})
nocos = mut("nocos.json", "scenes.json", lambda d: d["scenes"][1].update(costumes=[]))
noset = mut("noset.json", "scenes.json", lambda d: d["scenes"][1].update(location=ST + "EN-099"))
nopal = mut("nopal.json", "scenes.json", lambda d: d["scenes"][1].update(palette=["#000000"]))
badfx = mut("badfx.json", "scenes.json", lambda d: d["scenes"][1].update(vfx=[ST + "FX-077"]))
vague = mut("vague.json", "shots.json", lambda d: d["shots"][0].update(purpose="cảnh hoành tráng", move="dolly_in + orbit"))
hold = mut("hold.json", "shots.json", lambda d: d["shots"][0].update(cast=[ST + "CH-012"]))
stiff = mut("stiff.json", "shots.json", lambda d: d["shots"][3].update(action="Thủy Tinh rất giận"))
jump = mut("jump.json", "shots.json", lambda d: d["shots"][3].update(axis="A", key_light="left"))
broken = mut("broken_manifest.json", {"assets": [{"id": "X-1", "status": "PASS", "qa_total": 6.5, "source": "x", "cost": 0}, {"id": "X-1", "status": "PASS", "qa_total": 9, "source": "", "cost": 5, "rights": "CC-BY-NC", "drive_file_id": "a"}]}, lambda d: None)
gate = lambda **k: {"stage": "test-30s", "cost": 0, "checks": [{"axis": x, "score": 8, "evidence": "e", "viewed_by": "t", **(k.get(x) or {})} for x in "realism camera lighting motion vfx continuity audio cpu".split()]}
rev = [{"shot": "SC16_SH001", "take": "storm.mp4", "decision": "selected", "viewed": True, "scores": {k: 8 for k in "identity motion continuity composition technical".split()}, "reasons": []}, {"shot": "SC16_SH002", "take": "cl7.mp4", "decision": "revise", "viewed": True, "scores": {"motion": 5}, "reasons": ["motion"], "note": "mặt không chuyển động"}]
badrev = [{**rev[0], "scores": {**rev[0]["scores"], "identity": 5}}, {**rev[0], "take": "b.mp4", "viewed": False}]
(T / "bad.fountain").write_text("Title: x\n\nNỘI. NHÀ\n\nAN\n" + "Ta rất giận vì hệ thống " * 9 + "\n", encoding="utf-8")
up = lambda **k: mut("up_%d.json" % (abs(hash(str(k))) % 9999), "upload.json", lambda d: d.update(k))
curve = lambda bad: "\n".join(f"{i},{(100 - i * .55 - (18 if bad and i > 60 else 0)):.1f}" for i in range(101))
(T / "ret.csv").write_text("pos,ret\n" + curve(True)); (T / "ret_short.csv").write_text("pos,ret\n1,2\n")
(T / "bad.srt").write_text("1\n00:00:01,000 --> 00:00:01,500\nMột dòng phụ đề dài quá mức cho phép và hiện trong nửa giây thì ai đọc kịp\n\n2\n00:00:01,200 --> 00:00:03,000\nChồng giờ\n", encoding="utf-8")
lines = [{"start": 2.6, "end": 6.2, "text": "Vậy thì cho nước dâng. Đến khi nào núi biết cúi đầu."}, {"start": 7, "end": 13.4, "text": "Mỗi năm, khi mây đen kéo về, người Văn Lang lại nhớ kẻ đã đến muộn một nén hương."}]; (T / "lines.json").write_text(json.dumps(lines, ensure_ascii=False), encoding="utf-8")
ff("-f", "lavfi", "-i", "color=c=gray:s=640x360:r=30:d=4", "-f", "lavfi", "-i", "sine=f=300:d=4", "-shortest", T / "bad.mp4"); ff("-f", "lavfi", "-i", "color=c=gray:s=320x240", "-frames:v", "1", T / "small.png"); ff("-f", "lavfi", "-i", "anullsrc=r=48000:d=2", T / "silent.wav"); ff("-f", "lavfi", "-i", "color=c=white:s=1920x1080", "-frames:v", "1", T / "white.jpg")
bible = T / "bible.json"; shutil.copy(F / "bible.json", bible); badbible = mut("bb.json", "bible.json", lambda d: d["characters"][0].update(hair="tóc ngắn"))
have = lambda *n: all((M / x).exists() for x in n); O = lambda n: str(T / n); m = lambda n: str(M / n)
mix = {"dur": 12, "tracks": [{"src": m("AU-001.wav"), "bus": "amb"}, {"src": O("thunder.wav"), "bus": "sfx", "at": 1}, {"src": m("voice1.wav"), "bus": "voice", "at": 2.5}]}; (T / "mix.json").write_text(json.dumps(mix))
(T / "edl.json").write_text(json.dumps({"profile": "LOW", "audio": "mix.wav", "clips": [{"src": "storm_g.mp4", "in": 0, "out": 4, "why": "thiết lập giông"}, {"src": "cl7.mp4", "in": 0, "out": 4.5, "xfade": .5, "why": "gương mặt Thủy Tinh"}, {"src": "par.mp4", "in": 0, "out": 4, "why": "người giữ núi"}]}, ensure_ascii=False))
(T / "edl_bad.json").write_text(json.dumps({"clips": [{"src": "khong_co.mp4", "in": 0, "out": 4, "why": "x"}, {"src": "storm_g.mp4", "in": 0, "out": 99}]}))
badwater = mut("wbad.json", "water_EN-014.json", lambda d: d.update(poly=[]))
def P(s, *x): return [s, *map(str, x)]
g1 = mut("g_ok.json", gate(), lambda d: None); g2 = mut("g_bad.json", gate(motion={"score": 4}, audio={"viewed_by": ""}), lambda d: None); r1 = mut("r_ok.json", rev, lambda d: None); r2 = mut("r_bad.json", badrev, lambda d: None)
bd = str(T / "BOARD.json"); board = lambda c, who, *ids: ["checkpoint.py", c, "--board", bd, "--agent", who, "--batch", "L1", "--ids", *ids]
# skill: (ca đúng, ca sai, mức dữ liệu C, media cần)
C = {
"producer/production-planning|plan_budget.py": ([P("plan_budget.py", SC, "--sec-per-frame", .03)], [P("plan_budget.py", bad_sc, "--sec-per-frame", .03)], 1, []),
"producer/asset-library-governance|asset_audit.py": ([P("asset_audit.py", R / VN, "--bible", R / "docs/pilots/SON_TINH_THUY_TINH_ASSETS.md")], [P("asset_audit.py", broken)], 2, []),
"producer/checkpoint-manifest|checkpoint.py": ([board("claim", "claude", "KR-CH-001", "KR-CH-002"), board("status", "claude")], [board("claim", "codex", "KR-CH-002"), board("release", "muse")], 1, []),
"producer/rights-license-clearance|rights_check.py": ([P("rights_check.py")], [P("rights_check.py", broken)], 2, []),
"producer/qa-gate-review|gate.py": ([P("gate.py", g1)], [P("gate.py", g2)], 1, []),
"screenwriter/structure-45min|beats_check.py": ([P("beats_check.py", SC)], [P("beats_check.py", bad_sc)], 1, []),
"screenwriter/scene-outline|scene_check.py": ([P("scene_check.py", SC)], [P("scene_check.py", flat)], 1, []),
"screenwriter/script-format|fountain_parse.py": ([P("fountain_parse.py", F / "sc16.fountain")], [P("fountain_parse.py", T / "bad.fountain")], 1, []),
"screenwriter/dialogue-vietnamese|dialogue_check.py": ([P("dialogue_check.py", F / "sc16.fountain")], [P("dialogue_check.py", T / "bad.fountain")], 1, []),
"screenwriter/adaptation-folklore|legend_check.py": ([P("legend_check.py", SC)], [P("legend_check.py", nomotif)], 1, []),
"director/shot-list|shot_check.py": ([P("shot_check.py", SH)], [P("shot_check.py", vague), P("shot_check.py", hold)], 2, []),
"director/performance-direction|acting_check.py": ([P("acting_check.py", SH)], [P("acting_check.py", stiff)], 1, []),
"director/continuity-direction|continuity_check.py": ([P("continuity_check.py", SH, "--scenes", SC)], [P("continuity_check.py", jump)], 1, []),
"director/animatic-review|animatic.py": ([P("animatic.py", SH, "--media", M, "--out", O("an.mp4"), "--allow-missing")], [P("animatic.py", SH, "--media", T, "--out", O("an2.mp4"))], 2, ["CL-001.jpg", "CL-004.jpg", "CL-007.jpg", "EN-014.jpg"]),
"director/director-qa|take_review.py": ([P("take_review.py", r1, "--shots", SH)], [P("take_review.py", r2)], 1, []),
"cinematographer/camera-movement-cpu|camera_path.py": ([P("camera_path.py", "--move", v, "--dur", 6, "--dist", q, "--out", O("cam.json")) for v, q in (("dolly_in", 3), ("orbit", 40), ("dolly_zoom", 4), ("crane", 3), ("handheld", 0))], [P("camera_path.py", "--move", "orbit", "--dur", 1, "--dist", 90)], 1, []),
"cinematographer/lens-focal-choice|lens_calc.py": ([P("lens_calc.py", "--size", "CU", "--lens", 85, "--f", 2.8), P("lens_calc.py", "--size", "EWS", "--lens", 24)], [P("lens_calc.py", "--size", "WS", "--lens", 135, "--room", 5)], 1, []),
"cinematographer/lighting-design|light_measure.py": ([P("light_measure.py", m("CL-001.jpg"), m("CL-007.jpg"))], [P("light_measure.py", m("CL-001.jpg"), m("CL-004.jpg"), "--match"), P("light_measure.py", T / "white.jpg")], 2, ["CL-001.jpg", "CL-004.jpg", "CL-007.jpg"]),
"vfx-supervisor/keyframe-motion-package|compile_prompt.py": ([P("compile_prompt.py", SH, "--out", O("p.json"))], [P("compile_prompt.py", hold)], 2, []),
"production-designer/character-identity-sheet|identity_lock.py": ([P("identity_lock.py", "verify", bible), P("identity_lock.py", "compare", m("CH-001.jpg"), m("CL-004.jpg"), "--ref-box", "1500,150,360,480", "--box", "690,70,105,135")], [P("identity_lock.py", "verify", badbible), P("identity_lock.py", "compare", m("CH-001.jpg"), m("CL-007.jpg"), "--ref-box", "1500,150,360,480", "--box", "780,120,400,540")], 2, ["CH-001.jpg", "CL-004.jpg", "CL-007.jpg"]),
"production-designer/costume-design|wardrobe_matrix.py": ([P("wardrobe_matrix.py", SC, "--map", F / "costume_map.json")], [P("wardrobe_matrix.py", nocos, "--map", F / "costume_map.json")], 2, []),
"production-designer/set-environment-design|set_coverage.py": ([P("set_coverage.py", SC)], [P("set_coverage.py", noset)], 2, []),
"cinematographer/color-script|color_script.py": ([P("color_script.py", SC, "--png", O("cs.png"), "--image", m("EN-014.jpg"), "--scene", "SC16")], [P("color_script.py", nopal), P("color_script.py", SC, "--image", m("CL-004.jpg"), "--scene", "SC05", "--max-de", 28)], 2, ["EN-014.jpg", "CL-004.jpg"]),
"production-designer/alpha-cutout-spec|image_qa.py": ([P("image_qa.py", *[m(x) for x in ("CH-001.jpg", "CL-001.jpg", "CL-004.jpg", "CL-007.jpg", "EN-014.jpg", "CH-001-alpha.png")])], [P("image_qa.py", T / "small.png")], 2, ["CH-001-alpha.png", "CH-001.jpg"]),
"vfx-supervisor/vfx-shot-planning|vfx_check.py": ([P("vfx_check.py", SC, "--csv", O("vfx.csv"))], [P("vfx_check.py", badfx)], 1, []),
"production-designer/layered-background|parallax.py": ([P("parallax.py", m("CL-004.jpg"), *mdl, "--tx", .015, "--tz", .12, "--anchor", "0.36,0.12", "--dur", 4, "--out", O("par.mp4")), P("parallax.py", m("CL-007.jpg"), *mdl, "--tx", .008, "--tz", .08, "--anchor", "0.45,0.35", "--out", O("cl7b.mp4"))], [P("parallax.py", m("CL-004.jpg"), "--horizon", .5, "--tx", .3, "--out", O("x.mp4"))], 2, ["CL-004.jpg", "CL-007.jpg"]),
"vfx-supervisor/water-flood-sim-spec|flow_water.py": ([P("flow_water.py", m("EN-014.jpg"), F / "water_EN-014.json", "--dur", 4, "--out", O("water.mp4"))], [P("flow_water.py", m("EN-014.jpg"), badwater, "--out", O("x.mp4"))], 2, ["EN-014.jpg"]),
"vfx-supervisor/weather-effects|atmosphere.py": ([P("atmosphere.py", O("water.mp4"), "--rain", .7, "--fog", .35, "--lightning", "1.0,2.8", "--wind", -.25, "--out", O("storm.mp4")), P("atmosphere.py", O("cl7b.mp4"), "--rain", .5, "--fog", .2, "--lightning", 1.5, "--out", O("cl7.mp4"))], [P("atmosphere.py", m("EN-014.jpg"), "--lightning", "1,1.2,1.4,1.6", "--out", O("x.mp4"))], 2, ["EN-014.jpg"]),
"vfx-supervisor/compositing-layers|composite.py": ([P("composite.py", m("CH-001-alpha.png"), m("CL-001.jpg"), "--crop", "820,0,400,1150", "--foot", "0.36,0.93", "--height", .42, "--out", O("comp.png"))], [P("composite.py", m("CH-001.jpg"), m("CL-001.jpg"), "--out", O("x.png"))], 2, ["CH-001-alpha.png", "CL-001.jpg"]),
"vfx-supervisor/particle-effects-cpu|rockfall.py": ([P("rockfall.py", m("CL-004.jpg"), "--slope", "0,0.72,0.45,1.05", "--tex", "0.02,0.8,0.2,0.16", "--size", .06, "--height-m", 9, "--light", "0.8,-0.5,-0.3", "--out", O("rock.mp4"))], [P("rockfall.py", m("CL-004.jpg"), "--slope", "0,0.9,0.5,0.2", "--out", O("x.mp4"))], 2, ["CL-004.jpg"]),
"post-production/sound-design|sfx_synth.py": ([P("sfx_synth.py", k, "--out", O(k + ".wav")) for k in "drum thunder step river wind bronze quake".split()], [P("sfx_synth.py", "laser", "--out", O("x.wav"))], 1, []),
"post-production/voice-dialogue-mix|voice_check.py": ([P("voice_check.py", m("voice1.wav"), "--text", lines[0]["text"], "--slot", 6), P("voice_check.py", m("voice2.wav"), "--text", lines[1]["text"], "--slot", 9)], [P("voice_check.py", T / "silent.wav", "--text", "một hai ba"), P("voice_check.py", m("voice2.wav"), "--text", "Mỗi năm", "--slot", 2)], 2, ["voice1.wav", "voice2.wav"]),
"post-production/voice-dialogue-mix|mix_master.py": ([P("mix_master.py", T / "mix.json", "--out", O("mix.wav"))], [P("mix_master.py", mut("mixbad.json", {"dur": 5, "tracks": [{"src": "khong.wav", "bus": "loa"}]}, lambda d: None), "--out", O("x.wav"))], 2, ["AU-001.wav", "voice1.wav"]),
"post-production/color-grade|grade.py": ([P("grade.py", "--in", O("storm.mp4"), "--look", "storm", "--out", O("storm_g.mp4")), P("grade.py", "--match", m("CL-007.jpg"), m("EN-014.jpg"), "--cube", O("m.cube"))], [P("grade.py", "--in", O("storm.mp4"), "--look", "storm", "--strength", 3, "--out", O("x.mp4"))], 2, ["EN-014.jpg", "CL-007.jpg"]),
"post-production/edit-assembly|assemble.py": ([P("assemble.py", T / "edl.json", "--out", O("seg.mp4"))], [P("assemble.py", T / "edl_bad.json", "--check")], 2, ["EN-014.jpg", "voice1.wav"]),
"post-production/export-delivery-spec|film_qa.py": ([P("film_qa.py", O("seg.mp4"), "--expect", 12, "--sheet", O("sheet.jpg"))], [P("film_qa.py", m("animatic.mp4")), P("film_qa.py", T / "bad.mp4")], 2, ["animatic.mp4", "voice1.wav"]),
"distribution/youtube-seo|yt_meta.py": ([P("yt_meta.py", F / "upload.json", "--dur", 2700, "--txt", O("d.txt"))], [P("yt_meta.py", up(title="x" * 120)), P("yt_meta.py", up(ai_disclosure=False)), P("yt_meta.py", up(chapters=[["0:05", "Phần 1"], ["0:09", "a"]]))], 1, []),
"distribution/title-thumbnail|thumbnail.py": ([P("thumbnail.py", m("CL-007.jpg"), "--text", "ĐẾN MUỘN", "--focus", "0.38,0.5", "--zoom", 1.05, "--out", O("th.jpg"), "--preview", O("tp.png"))], [P("thumbnail.py", m("CL-007.jpg"), "--text", "một hai ba bốn năm sáu bảy", "--out", O("x.jpg"))], 2, ["CL-007.jpg"]),
"post-production/subtitles-srt|srt_tool.py": ([P("srt_tool.py", "make", T / "lines.json", "--out", O("a.srt")), P("srt_tool.py", "check", O("a.srt"), "--dur", 14)], [P("srt_tool.py", "check", T / "bad.srt")], 1, []),
"distribution/shorts-trailer|reframe.py": ([P("reframe.py", O("seg.mp4"), "--start", 0, "--end", 11, "--x", "0:0.4,4:0.5,8:0.36", "--out", O("short.mp4"))], [P("reframe.py", O("seg.mp4"), "--start", 5, "--end", 50, "--out", O("x.mp4"))], 2, ["EN-014.jpg", "voice1.wav"]),
"distribution/analytics-review|retention.py": ([P("retention.py", T / "ret.csv", "--dur", 2700, "--scenes", SC)], [P("retention.py", T / "ret_short.csv", "--dur", 100)], 0, []),
}
def doc(k):
    d, f = k.split("|"); p = SK / d / "TOOL.md"; e = []
    if not p.exists(): return ["thiếu TOOL.md", "x"]
    t = p.read_text(encoding="utf-8"); f"## `{f}`" in t or e.append("thiếu mục " + f); "TOOL.md" in (SK / d / "SKILL.md").read_text(encoding="utf-8") or e.append("SKILL.md chưa trỏ tới TOOL.md")
    for u in re.findall(r"\]\((?!http)([^)#]+)", t): (p.parent / u).exists() or e.append("link " + u)
    for u in re.findall(r"python3 (skills/\S+\.py)", t): (R / u).exists() or e.append("lệnh " + u)
    return e
def call(k, c):
    t0 = time.time(); p = subprocess.run([sys.executable, str(SK / k.split("|")[0] / "scripts" / c[0]), *c[1:]], capture_output=True, text=True, cwd=R, timeout=600); last = [x for x in p.stdout.splitlines() if x.startswith("{")]
    return p.returncode, (last[-1] if last else p.stderr.strip()[-300:]), round(time.time() - t0, 2), "Traceback" in p.stderr
V = json.loads((R / "qa/tool_reviews.json").read_text(encoding="utf-8")) if (R / "qa/tool_reviews.json").exists() else {}
found = {f"{p.parents[1].relative_to(SK)}|{p.name}" for p in SK.glob("*/*/scripts/*.py")}; assert found == set(C), found ^ set(C)
old = {r["skill"] + "|" + r["tool"]: r for r in csv.DictReader(open(R / "qa/TOOL_MATRIX.csv", encoding="utf-8"))} if (R / "qa/TOOL_MATRIX.csv").exists() else {}
rows = []; ev = {}
for k, (good, bad, c, need) in C.items():
    (sk_, n), dep = k.split("|"), k.split("/")[0]
    if a.only and a.only not in k: k in old and rows.append(old[k]); continue
    if not have(*need): print("BỎ QUA (thiếu media)", k); k in old and rows.append(old[k]); continue
    e = doc(k); G = [call(k, x) for x in good]; B = [call(k, x) for x in bad]; ok = sum(x[0] == 0 for x in G); caught = sum(x[0] in (1, 2) and not x[3] for x in B)
    A = 0 if len(e) > 1 else 1 if e else 2; b = 2 if ok == len(G) else 0; d = 2 if caught == len(B) else 1 if caught else 0; v = V.get(n, {}); E = v.get("score", 0); tot = A + b + c + d + E; st = "PASS" if tot >= 7 and min(A, b, c, d, E) > 0 else "HOLD"
    rows.append({"tool": n, "skill": sk_, "department": dep, "A_doc": A, "B_run": b, "C_real_data": c, "D_negative": d, "E_output": E, "total": tot, "status": st, "positive": f"{ok}/{len(G)}", "negative": f"{caught}/{len(B)}", "seconds": round(sum(x[2] for x in G + B), 1), "note": v.get("note", "chưa có người/agent mở kết quả")})
    ev[k] = {"doc_errors": e, "positive": [{"cmd": x[0], "exit": g[0], "result": g[1].replace(str(T), "TMP").replace(str(M), "MEDIA")} for x, g in zip(good, G)], "negative": [{"cmd": x[0], "exit": g[0], "result": g[1].replace(str(T), "TMP").replace(str(M), "MEDIA")} for x, g in zip(bad, B)]}
    print(f"{st} {tot:2d} {A}{b}{c}{d}{E} {k} +{ok}/{len(G)} -{caught}/{len(B)}", *(e + [g[1][:300] for g in G if g[0]] + [("KHÔNG BẮT: " + g[1][:200]) for g in B if g[0] == 0 or g[3]]))
with open(R / "qa/TOOL_MATRIX.csv", "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
ep = R / "qa/evidence/tools/tool_tests.json"; ep.parent.mkdir(exist_ok=True, parents=True); prev = json.loads(ep.read_text(encoding="utf-8")) if ep.exists() else {}; ep.write_text(json.dumps({**prev, **ev}, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({"tools": len(rows), "PASS": sum(r["status"] == "PASS" for r in rows), "HOLD": sum(r["status"] == "HOLD" for r in rows), "outputs": str(T)}, ensure_ascii=False))
