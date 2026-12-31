"""Measure pose controls, solved joints, shoe vertices and prop contact at 24 fps."""

from pathlib import Path
from math import acos, degrees
import json
import numpy as np
from rig import J, V, point, solve, skin, unit, angles
from motion.acting import pose, HITS, START, contacts
from characters.actor import bind
from characters.regalia import weapon
from scipy.spatial import cKDTree


class Geometry:
    """Capture the real regalia positions rather than comparing pivot markers."""

    def __init__(self):
        self.vertices = []

    def mesh(self, v, *args):
        self.vertices.append(v)


def impact(n, t):
    crests = []
    for blue in (False, True):
        c = pose(n, t, blue)
        tr, _ = weapon_pose(c)
        capture = Geometry()
        weapon(capture, tr, c, "river" if blue else "mountain")
        crests.append(capture.vertices[0])
    a, b = crests
    dist = float(np.min(cKDTree(a).query(b)[0]))
    return dict(
        frame=round(24 * t),
        nearest_vertex_mm=round(dist * 1000, 3),
        signed_x_gap_mm=round(float((b[:, 0].min() - a[:, 0].max()) * 1000), 3),
    )


def mass(tr):
    """Simple segment mass estimate, without clothes or the staff."""

    def pt(k):
        return point(tr[k], J[k])

    cog = 0.50 * (pt("pelvis") * 0.46 + pt("neck") * 0.54) + 0.08 * pt("head")
    for s in ("l-", "r-"):
        for a, b, w in [
            ("upper-leg", "knee", 0.10),
            ("knee", "ankle", 0.047),
            ("ankle", "ankle", 0.013),
            ("shoulder", "elbow", 0.028),
            ("elbow", "hand", 0.016),
            ("hand", "hand", 0.006),
        ]:
            cog += w * (0.55 * pt(s + a) + 0.45 * pt(s + b))
    return cog


def weapon_pose(c):
    # Match characters.actor.ActorStage.actor and characters.regalia.weapon without a GL context.
    tr = solve(c)
    pitch, yaw = c["blade"]
    weight = (pitch - 24) / 48
    orient = tr["spine-3"][0] @ angles(pitch, yaw)[:, 1]
    target = np.array([np.sign(c["x"]) * 0.069, 1.51, 0.0])

    def aim(p):
        return unit((1 - weight) * orient + weight * unit(target - p))

    wrist = point(tr["r-hand"], J["r-hand"])
    tr = solve(dict(c, **{"r-shaft": aim(wrist)}))
    center = point(tr["r-hand"], J["r-hand"] * 0.25 + J["r-finger-3-1"] * 0.75)
    return tr, center + 1.038 * aim(center)


def evaluate(n, blue, events):
    previous = None
    last = {}
    minima, errors, slips, rotations, translations = [], [], [], [], []
    tips = []
    cog = []
    clearance = []
    torso_gaps = []
    for i in range((15 if n == 5 else 10) * 24):
        c = pose(n, i / 24, blue, events)
        if n >= 4:
            tr, tip = weapon_pose(c)
            tips.append(tip)
            grip = point(tr["r-hand"], J["r-hand"] * 0.25 + J["r-finger-3-1"] * 0.75)
            samples = grip + (tip - grip) * np.linspace(-0.531, 1, 64)[:, None] / 1.038
            chest = (samples - tr["spine-3"][1]) @ tr["spine-3"][0]
            v = chest[(chest[:, 1] >= 0.94) & (chest[:, 1] < 1.37)]
            if len(v):
                norm = np.hypot(v[:, 0] / 0.224, (v[:, 2] - 0.025) / 0.19)
                clearance.append((norm.min(), i, "spine-3"))

        else:
            tr = solve(c)
        cog.append(mass(tr))
        v = skin(tr, c, bind(blue))
        assert np.isfinite(v).all()
        if n >= 4:
            recorder = Geometry()
            weapon(recorder, tr, c, "river" if blue else "mountain")
            chest = v[(V[:, 1] > 0.94) & (V[:, 1] < 1.37) & (abs(V[:, 0]) < 0.21)]
            gap = cKDTree(chest).query(recorder.vertices[1])[0].min()
            torso_gaps.append((1000.0 * gap, i, "spine-3"))
        for side, s in (("l", 1), ("r", -1)):
            k = side + "-ankle"
            target = c[side + "-foot"]
            actual = point(tr[k], J[k])
            low = v[(V[:, 0] * s > 0) & (V[:, 1] < 0.070), 1].min()
            minima.append((low * 1000, i, side))
            errors.append((np.linalg.norm(actual - target) * 1000, i, side))
            if (
                last.get(side) is not None
                and target[1] <= 0.067
                and last[side][1] <= 0.067
            ):
                slips.append((np.linalg.norm(last[side] - actual) * 1000, i, side))
            last[side] = actual
        for k in ["r-hand", "l-hand", "head", "r-ankle", "l-ankle"]:
            if previous is not None:
                a = previous[k][0].T @ tr[k][0]
                rotations.append(
                    (degrees(acos(np.clip((np.trace(a) - 1) * 0.5, -1.0, 1.0))), i, k)
                )
                translations.append(
                    (
                        1000
                        * np.linalg.norm(point(tr[k], J[k]) - point(previous[k], J[k])),
                        i,
                        k,
                    )
                )
        previous = tr

    def result(data):
        v, i, k = data
        return [round(float(v), 3), i, k]

    report = dict(
        frames=i + 1,
        lowest_sole_mm=result(min(minima)),
        anchor_error_mm=result(max(errors)),
        planted_drift_mm=result(max(slips)),
        rotation_per_frame_deg=result(max(rotations)),
        displacement_per_frame_mm=result(max(translations)),
    )
    if clearance:
        report["min_shaft_chest_vertex_mm"] = result(min(torso_gaps))
        report["minimum_shaft_torso_ellipse_radius"] = result(min(clearance))
    report["mass_y_range_m"] = np.round(
        [np.min(np.array(cog)[:, 1]), np.max(np.array(cog)[:, 1])], 4
    ).tolist()
    report["mass_peak_forward_mps"] = round(
        float(np.gradient(np.array(cog)[:, 2], 1 / 24).max()), 3
    )
    assert min(minima)[0] > -0.1 and max(errors)[0] < 2 and max(slips)[0] < 2
    assert max(rotations)[0] < 50
    return report, np.array(tips)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    events = json.loads((base.parent / "audio/vi.json").read_text())["phones"]
    data = {}
    for n in range(1, 6):
        a, ap = evaluate(n, False, events)
        row = {"son_tinh": a}
        if n in (1, 2):
            row["footfalls"] = [
                dict(frame=round(24 * t), x_m=round(x, 3), z_m=round(z, 3))
                for t, x, z in contacts(n)
            ]
        if n == 3:
            row["bilabials"] = []
            for t, phone in events:
                if phone not in ("b", "p", "m"):
                    continue
                frame = round(24 * (t + START))
                c = pose(3, frame / 24, events=events)
                assert c["jaw"] < 0.02
                row["bilabials"].append(
                    dict(
                        phone=phone,
                        frame=frame,
                        jaw=round(float(c["jaw"]), 3),
                        press=round(float(c["press"]), 3),
                        abs_error_ms=round(abs(frame / 24 - t - START) * 1000, 2),
                    )
                )
        if n >= 4:
            b, bp = evaluate(n, True, events)
            row["thuy_tinh"] = b
            gap = np.linalg.norm(ap - bp, axis=1) * 1000
            row["crest_contacts"] = [impact(n, t) for t in HITS[n]]
            row["staff_centers_mm"] = [
                round(float(gap[round(24 * t)]), 2) for t in HITS[n]
            ]
            row["closest_mm_frame"] = [round(float(gap.min()), 2), int(gap.argmin())]
        print(n, row.get("crest_contacts", []), flush=True)
        data[n] = row
    (base / "measurements.json").write_text(json.dumps(data, indent=2) + "\n")
