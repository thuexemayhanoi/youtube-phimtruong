"""Rà quyền sử dụng và chi phí của tài sản, mã bên thứ ba. Dùng: rights_check.py [manifest ...]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
a = argparse.ArgumentParser(); a.add_argument("manifests", nargs="*"); a.add_argument("--third-party", default=str(REPO / "skills/_vendor")); a.add_argument("--out"); a = a.parse_args()
R = Report("rights_check"); src = {}; paid = 0
BAD = ("cc-by-nc", "non-commercial", "noncommercial", "phi thương mại", "all rights reserved", "unknown", "không rõ")
for m in a.manifests or [REPO / m for m in MANIFESTS if (REPO / m).exists()]:
    d = load_json(m); top = str(d.get("rights", "")) + str(d.get("rights_note", "")) if isinstance(d, dict) else ""; miss = []
    for x in assets(m):
        s = str(x.get("source") or ""); r = str(x.get("rights") or ""); src[s[:40]] = src.get(s[:40], 0) + 1
        if not s: R.err(f"{x['id']}: không ghi nguồn")
        if not r and not top: miss.append(x["id"])
        if any(b in (s + " " + r).lower() for b in BAD): R.err(f"{x['id']}: giấy phép không dùng thương mại được: {r[:60]}")
        c = x.get("cost", 0)
        if isinstance(c, (int, float)) and c > 0: paid += 1; R.err(f"{x['id']}: có chi phí {c}, cần phê duyệt của chủ repo")
    if miss: R.warn(f"{Path(m).name}: {len(miss)} tài sản thiếu trường rights ({miss[0]}…)")
v = Path(a.third_party)
for k in sorted(v.iterdir()) if v.exists() else []:
    if k.is_dir() and not k.name.startswith("__"): R.need(any(k.glob("LICENSE*")), f"{k.name}: mã bên thứ ba thiếu file LICENSE")
R.data = {"sources": len(src), "paid": paid, "vendored": sum(k.is_dir() for k in v.iterdir()) if v.exists() else 0}; R.done(a.out)
