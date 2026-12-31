"""Check view frusta on the solved animation, not just on storyboard poses."""

from pathlib import Path
import json, csv
import numpy as np
from rig import solve, point, unit
from motion.acting import pose
from camera.direction import camera, CUTS, LENSES


def project(cam, pts):
    forward = unit(cam.target - cam.eye)
    right = unit(np.cross(forward, [0, 1, 0]))
    up = np.cross(right, forward)
    p = np.asarray(pts) - cam.eye
    depth = p @ forward
    assert np.min(depth) > 0.03
    return (
        0.5 + (p @ np.stack((right, -up)).T) * cam.lens / [36, 20.25] / depth[:, None]
    )


def inspect():
    events = json.loads(Path("audio/vi.json").read_text())["phones"]
    rows = []
    primes = set()
    for n, cuts in CUTS.items():
        for i, (a, b) in enumerate(zip(cuts, cuts[1:]), 1):
            eyes = []
            margins = []
            for frame in range(a, b):
                t = frame / 24
                c = pose(n, t, n == 5 and 36 <= frame < 120, events)
                tr = solve(c)
                cam = camera(n, t, c, tr)
                primes.add(cam.lens)
                assert np.all(np.isfinite(cam.eye))
                if n >= 4:
                    assert cam.eye[2] > 0, "Crossed action axis"
                eyes.append(cam.eye)
                if n <= 3:
                    if n == 3:
                        pts = [
                            point(tr["head"], [x, y, 0.136])
                            for x in (-0.038, 0.038)
                            for y in (1.44, 1.53)
                        ]
                    else:
                        pts = [point(tr["head"], [0, 1.695, 0.018])]
                        for side in ("l", "r"):
                            foot = np.asarray(c[side + "-foot"])
                            pts.extend([foot + [0, -0.065, z] for z in (-0.055, 0.149)])
                    uv = project(cam, pts)
                    margins.append(float(np.minimum(uv, 1 - uv).min()))
            pos = np.array(eyes)
            speed = np.linalg.norm(np.diff(pos, axis=0), axis=1) * 24
            rows.append(
                [
                    n,
                    i,
                    a,
                    b,
                    cam.lens,
                    *np.round(pos[0], 3),
                    *np.round(pos[-1], 3),
                    round(max(speed), 4),
                    round(min(margins) * 100, 2) if margins else "",
                ]
            )
    assert primes == set(LENSES)
    with open("evidence/camera.csv", "w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(
            "scene shot in_frame end_exclusive lens_mm start_x start_y start_z end_x end_y end_z peak_m_s min_margin_pct".split()
        )
        w.writerows(rows)
    print(
        len(rows),
        "shots",
        sorted(primes),
        "border margins for 01..03",
        [r[-1] for r in rows[:3]],
    )
    assert len(rows) == 15 and min(r[-1] for r in rows[:3]) > 0


if __name__ == "__main__":
    inspect()
