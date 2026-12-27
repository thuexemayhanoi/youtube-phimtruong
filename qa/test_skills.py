"""Emit reproducible CSV on stdout. Each failed check is blocking."""
import csv
import json
import sys
from pathlib import Path
from check import sample, valid

cases = {
    "producer": dict(fps=25, frames=64799, cost=1, device="cuda", studios={"US":800}),
    "screenwriter": dict(acts=[8,12,16,8], goal="", obstacle="", turn="", line=" "),
    "director": dict(shots=["S01"]*3, sizes=["wide"]*3, axis=["right","left","right"],
                     actions=["same"]*3, extra_missing_axis=None),
    "cinematographer": dict(size=[3840,2160], lens_mm=[0,40,85], key=["left","right","left"],
                            moves=["zoom"]*3, extra_missing_size=None),
    "production-designer": dict(locks={"CH-012":"v1","CO-001":"v1","PR-001":"v1","EN-001":"v1"},
                                hand=["left","right"], fabric="", extra_missing_hand=None,
                                extra_missing_locks=None),
    "vfx-supervisor": dict(contact=120, debris=295, motion="PASS", layers=[], cache=""),
    "post-production": dict(cuts=[0,144,408,625], impact=297, dub=[380,450], audio=[], grade=""),
    "distribution": dict(query="unrelated", title="x"*101, visibility="public", rights="", teaser="")
}
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["skill","scope","score_10","status","rejected_mutations","failed_checks"])
bad = set(sample) != set(cases)
for role, changes in cases.items():
    path = Path("skills",role,"SKILL.md")
    doc = path.read_text()
    checks = {
        "header": doc.startswith(f"---\nname: {role}\ndescription: "),
        "route": str(path) in Path("docs/SKILL_REGISTRY.md").read_text(),
        "example": json.loads(doc.split("```json")[1].split("```")[0]) == sample[role],
        "plan": valid(sample,role),
        "empty": not valid({role:{}},role)
    }
    for key,value in changes.items():
        block = sample[role].copy()
        if value is None:
            del block[key.split("extra_missing_")[1]]
        else:
            block[key] = value
        checks[key] = not valid({**sample,role:block},role)
    errors = [k for k,v in checks.items() if not v]
    score = sum(checks.values())
    ok = score >= 7 and not errors
    bad |= not ok
    writer.writerow([role,"pilot-plan",score,"PASS" if ok else "HOLD",
                     " ".join(k for k in changes if checks[k])," ".join(errors)])
sys.exit(int(bad))
