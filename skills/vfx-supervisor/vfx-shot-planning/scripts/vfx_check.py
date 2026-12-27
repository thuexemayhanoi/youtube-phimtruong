"""Bóc tách shot VFX: lớp, kỹ thuật, ước tính CPU, cờ rủi ro. Dùng: vfx_check.py shots.json [--rates rates.json] [--csv v.csv]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import csv
TECH = {"water": ("water-flood-sim-spec", .012), "rain": ("weather-effects", .029), "fog": ("weather-effects", .029), "lightning": ("weather-effects", .029), "rock": ("particle-effects-cpu", .03), "parallax": ("layered-background", .03), "comp": ("compositing-layers", .25), "glow": ("compositing-layers", .05), "leaf": ("particle-effects-cpu", .03), "sim3d": ("CHƯA CÓ", None)}
FX = {"FX-001": ["fog"], "FX-002": ["lightning"], "FX-003": ["rain"], "FX-004": ["rain"], "FX-005": ["fog"], "FX-006": ["leaf"], "FX-007": ["water"], "FX-008": ["water"], "FX-009": ["sim3d"], "FX-010": ["sim3d"], "FX-011": ["sim3d"], "FX-012": ["water"], "FX-013": ["rock"], "FX-014": ["rock"], "FX-015": ["rock"], "FX-016": ["sim3d"], "FX-017": ["glow"], "FX-018": ["glow"], "FX-019": ["sim3d", "glow"], "FX-020": ["fog"]}
a = argparse.ArgumentParser(); a.add_argument("shots", help="shots.json hoặc scenes.json"); a.add_argument("--rates"); a.add_argument("--csv"); a.add_argument("--out"); a = a.parse_args(); R = Report("vfx_check"); d = load_json(a.shots); S = d.get("shots") or d["scenes"]
if a.rates: TECH.update({k: tuple(v) for k, v in load_json(a.rates).items()})
rows = []; cpu = 0; gap = {}
for s in S:
    for v in s.get("vfx", []):
        k = "-".join(v.split("-")[-2:])
        if k not in FX: R.err(f"{s['id']}: {v} chưa có cách làm"); continue
        for t in FX[k]:
            sk, r = TECH[t]
            if r is None: gap.setdefault(k, []).append(s["id"]); rows.append([s["id"], v, t, sk, "CAO", ""]); continue
            c = r * s["dur_s"] * FPS; cpu += c; rows.append([s["id"], v, t, sk, "TB" if t in ("water", "rock", "comp") else "THẤP", round(c, 1)])
for k, L in gap.items(): R.warn(f"{k}: cần mô phỏng hoặc footage, bộ công cụ CPU chưa làm được ({', '.join(L)})")
if a.csv:
    with open(a.csv, "w", newline="", encoding="utf-8") as f: csv.writer(f).writerows([["shot", "fx", "technique", "skill", "risk", "cpu_s_480p"]] + rows)
R.data = {"vfx_items": len(rows), "cpu_min_480p": round(cpu / 60, 1), "blocked": len(gap)}; R.done(a.out)
