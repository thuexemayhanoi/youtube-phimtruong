"""Giữ chỗ lô việc để nhiều agent không giẫm chân nhau. Dùng: checkpoint.py claim|release|status --board qa/BOARD.json --agent X --ids A B --batch L1"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import time
a = argparse.ArgumentParser(); a.add_argument("cmd", choices=["claim", "release", "status"]); a.add_argument("--board", default=str(REPO / "qa/BOARD.json"))
a.add_argument("--agent"); a.add_argument("--batch"); a.add_argument("--ids", nargs="*", default=[]); a.add_argument("--note", default=""); a.add_argument("--ttl-h", type=float, default=24); a = a.parse_args()
R = Report("checkpoint"); p = Path(a.board); b = load_json(p) if p.exists() else {"claims": [], "log": []}; now = time.time()
live = [c for c in b["claims"] if now - c["at"] < a.ttl_h * 3600]
if a.cmd != "status" and not (a.agent and a.batch): die("cần --agent và --batch")
if a.cmd == "claim":
    if not 1 <= len(a.ids) <= 30: R.err("mỗi lô 1-30 ID (AGENTS.md mục 4)")
    for c in live:
        x = set(c["ids"]) & set(a.ids)
        if x and c["agent"] != a.agent: R.err(f"{c['agent']} đang giữ {', '.join(sorted(x))} (lô {c['batch']})")
    if not R.errors: live = [c for c in live if not (c["agent"] == a.agent and c["batch"] == a.batch)] + [{"agent": a.agent, "batch": a.batch, "ids": sorted(a.ids), "at": now}]
if a.cmd == "release":
    k = [c for c in live if c["agent"] == a.agent and c["batch"] == a.batch]
    if R.need(k, f"{a.agent} không giữ lô {a.batch}"):
        live = [c for c in live if c not in k]; b["log"].append({"agent": a.agent, "batch": a.batch, "ids": k[0]["ids"], "note": a.note, "done": time.strftime("%Y-%m-%d %H:%M")})
if a.cmd != "status" and not R.errors:
    b["claims"] = live; p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix(".tmp"); t.write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(t, p)
R.data = {"open": {f"{c['agent']}/{c['batch']}": len(c["ids"]) for c in live}, "done": len(b["log"])}; R.done()
