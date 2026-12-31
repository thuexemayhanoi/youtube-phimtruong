"""Check support geometry of every additional profile. No automatic visual grade."""

from pathlib import Path
import json
import numpy as np
from rig import J, V, skin, solve, point, expression as blendshapes
from motion.variants import ground, GAITS, EMOTIONS, locomotion, expression
from motion.acting import _track


def examine(name):
    if name in GAITS:
        n, stretch, *_ = GAITS[name]
        seconds = (_track(n)[0][-1] + 0.6) * stretch
    else:
        seconds = {"turn": 1.72, "slip": 4.5, "jump": 1.484}[name]
    minimum, error, ankle, height = [], [], [], []
    for i in range(int(seconds * 24) + 1):
        c = locomotion(name, i / 24)
        tr = solve(c)
        v = skin(tr, c)
        assert np.isfinite(v).all()
        gap = v[:, 1] - ground(name, v[:, 2])
        minimum.append(float(gap.min()))
        z = []
        last = []
        for s, m in (("l", 1), ("r", -1)):
            joint = s + "-ankle"
            actual = point(tr[joint], J[joint])
            d = np.linalg.norm(actual - c[s + "-foot"])
            error.append(float(d))
            z.append(actual[1])
            last.append(float(gap[(V[:, 1] < 0.075) & (V[:, 0] * m > 0)].min()))
        ankle.append(z)
        height.append(max(last))
    return dict(
        frames=len(minimum),
        min_clearance_mm=round(min(minimum) * 1000, 2),
        max_ik_error_mm=round(max(error) * 1000, 2),
        max_ankle_dy_mm=round(float(abs(np.diff(ankle, axis=0)).max() * 1000), 2),
        final_support_gap_mm=round(height[-1] * 1000, 2),
    )


if __name__ == "__main__":
    report = {}
    for name in (*GAITS, "turn", "slip", "jump"):
        report[name] = examine(name)
        print(name, *report[name].values(), flush=True)
        assert report[name]["min_clearance_mm"] >= 0, "body crossed floor: " + name
        assert report[name]["max_ik_error_mm"] < 2, "anchor missed: " + name
    for name in EMOTIONS:
        c = expression({"jaw": 0.314}, name, 1.8, speaking=True)
        assert c["jaw"] == 0.314 and np.isfinite(blendshapes(c)).all()
    Path(__file__).with_name("variants.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
