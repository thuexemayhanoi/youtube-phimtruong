from rig import *
from math import pi


def weapon(s, t, c, kind):
    if kind not in ["sword", "spear", "staff", "river", "mountain"]:
        return
    h = t["r-hand"]
    center = point(h, J["r-hand"] * 0.25 + J["r-finger-3-1"] * 0.75)
    pitch, yaw = c["blade"]
    orientation = t["spine-3"][0] @ angles(pitch, yaw)
    if kind in ("mountain", "river") and abs(c.get("yaw", 0)) > 65:
        # Bring the two finials to opposite sides of a common impact point.
        hit = np.array([0.069 * np.sign(c["x"]), 1.51, 0])
        w = (pitch - 24) / 48
        direction = unit((1 - w) * orientation[:, 1] + w * unit(hit - center))
        orientation = frame(direction, I[2])
    axis = orientation[:, 1]
    gold = [0.76, 0.47, 0.17]
    steel = [0.68, 0.79, 0.85]
    wood = [0.29, 0.147, 0.072]

    def part(offset, w, length, col):
        s.box(center + axis * offset, [w, length, w * 0.55], col, orientation)

    part(-0.04, 0.018, 0.175, wood)
    if kind == "sword":
        part(0.128, 0.099, 0.014, gold)
        part(0.47, 0.03, 0.34, steel)
        s.ell(center + 0.81 * axis, [0.025, 0.092, 0.011], steel, orientation)
    else:
        part(0.225, 0.021, 0.74, wood)
        for d in [-0.45, 0.18, 0.79, 0.9]:
            part(d, 0.024, 0.029, gold)
        if kind in ("mountain", "river"):
            tip = center + axis * 0.965
            s.ell(tip, [0.093, 0.122, 0.093], gold, orientation, 12)
            s.ell(
                tip + axis * 0.073,
                [0.076, 0.087, 0.076],
                [0.06, 0.72, 0.89] if kind == "river" else [0.99, 0.41, 0.09],
                orientation,
                12,
            )
            for a in range(0, 360, 45):
                ray = orientation @ angles(0, a)[:, 0]
                s.rod(tip + ray * 0.076, tip + axis * 0.141 + ray * 0.116, 0.017, gold)
        if kind == "spear":
            s.ell(center + axis * 1.03, [0.047, 0.14, 0.016], steel, orientation)
    s.ell(center - axis * 0.198, 0.028, gold)
