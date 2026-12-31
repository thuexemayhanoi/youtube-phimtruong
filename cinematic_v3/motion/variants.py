"""Reusable terrain retargeting, fall recovery and facial layers.

Separate from the five locked timelines. Functions sample from absolute seconds
and do not mutate the V2 library. The surface returned by ground() is the one
the environment must actually model.
"""

from math import atan, degrees, sin, pi
import numpy as np
from scipy.interpolate import PchipInterpolator
from rig import angles
from library import CLIPS, FACE_KEYS
from movement import REST
from motion.acting import _reach, _track, _travel, _face, _SOLE, rise, beat

# Temporal scale, distance scale, extra toe clearance, forward pitch and
# counterbalance. Sprint has a longer airborne stride, wading raises knees,
# and rocky ground widens placement. These are controls, not new library IDs.
GAITS = {
    "slow": (1, 1.28, 0.78, 0.004, -1.0, 0.84),
    "walk": (1, 1.0, 1.0, 0.0, 0.0, 1.0),
    "brisk": (1, 0.85, 1.06, 0.009, 3.0, 1.14),
    "run": (2, 1.0, 1.0, 0.0, 0.0, 1.0),
    "sprint": (2, 0.86, 1.13, 0.022, 5.0, 1.16),
    "brake": (2, 1.0, 1.0, 0.0, 0.0, 1.0),
    "uphill": (1, 1.15, 0.80, 0.025, 7.0, 1.11),
    "downhill": (1, 1.18, 0.76, 0.021, -3.0, 1.10),
    "stairs": (1, 1.21, 0.74, 0.046, 9.0, 1.18),
    "descend": (1, 1.25, 0.74, 0.046, -2.0, 1.15),
    "stones": (1, 1.27, 0.79, 0.086, 5.0, 1.19),
    "wade": (1, 1.39, 0.76, 0.125, 5.0, 1.23),
}
# Horizontal stepping stones centred at each contact. Last two feet gather
# on the same slab.
STONE_Y = np.array(
    [
        0,
        0.026,
        0.064,
        0.039,
        0.091,
        0.084,
        0.132,
        0.114,
        0.086,
        0.123,
        0.189,
        0.143,
        0.157,
        0.124,
    ]
)
EMOTIONS = {
    "joy": 352,
    "sadness": 381,
    "anger": 372,
    "pain": 391,
    "disappointment": 426,
    "worry": 367,
    "resolve": 425,
    "surprise": 363,
    "listen": 422,
}


def ground(style, z):
    """Height of the terrain at world coordinate z. Works on arrays too."""
    z = np.asarray(z)
    if style in ("uphill", "downhill"):
        return z * (0.127 if style == "uphill" else -0.116)
    if style in ("stairs", "descend", "stones"):
        i = np.clip(np.floor((z + 0.102) / 0.33).astype(int), 0, 13)
        return (
            STONE_Y[i]
            if style == "stones"
            else (0.122 if style == "stairs" else -0.122) * i
        )
    return z * 0.0


def _remap(style, z, anchors, scale):
    if style in ("stairs", "descend", "stones"):
        return float(np.interp(z, anchors, np.r_[np.arange(14) * 0.33, 4.334]))
    if style == "brake":
        # Plant, catch on a shorter step, recover without drifting the root.
        return float(
            np.interp(
                z,
                anchors,
                np.r_[
                    anchors[:16],
                    anchors[15] + 0.424,
                    anchors[15] + 0.54 + np.arange(8) * 0.002,
                ],
            )
        )
    return z * scale


def gait(style, t):
    n, stretch, length, lift, lean, balance = GAITS[style]
    times, _, z, *_ = _track(n)
    u = max(0.0, t / stretch)
    if style == "brake":
        u = min(u, times[17])
    heights = ground(style, np.array([_remap(style, zz, z, length) for zz in z]))
    c = _travel(n, u, heights=heights, wade=lift)
    c["z"] = _remap(style, c["z"], z, length)
    aim = float(ground(style, 1.0)) if style in ("uphill", "downhill") else 0.0
    gain = beat(u, 0.17, 0.89, times[-2], times[-1] + 0.17)
    c["bend"] += lean * gain
    c["nod"] += (
        -0.42 * lean + (7.0 if style in ("stairs", "stones", "descend") else 0.0)
    ) * gain
    for k, side in (("l-", 1), ("r-", -1)):
        foot = c[k + "foot"]
        foot[2] = _remap(style, foot[2], z, length)
        if style == "stones":
            foot[0] += side * 0.034
        c[k + "toe"] -= degrees(atan(aim))
        local = _SOLE.copy()
        local[:, 0] *= side
        offsets = local @ angles(c[k + "toe"], c[k + "turn"]).T
        support = (
            float(np.max(ground(style, foot[2] + offsets[:, 2]) - offsets[:, 1]))
            + 0.00045
        )
        foot[1] = max(support, foot[1])
        if style in ("uphill", "downhill"):
            foot[1] = support + max(
                0.0, foot[1] - float(ground(style, foot[2])) - 0.089
            )
        c[k + "wrist"][0] *= balance
        if style in ("wade", "stones"):
            c[k + "wrist"][0] += 0.142 * gain
            c[k + "wrist"][1] += 0.115 * gain
    if style == "brake":
        absorb = beat(t, times[15], times[16], times[17], times[17] + 0.36)
        settle = rise(t, times[17], times[17] + 0.47)
        c["bend"] = (c["bend"] - 27 * absorb) * (1 - settle)
        c["twist"] *= 1 - settle
        c["y"] = (c["y"] - 0.116 * absorb) * (1 - settle)
        for k in ("twist", "yaw", "lean", "nod", "look"):
            c[k] *= 1 - settle
        landing = rise(t, times[17], times[17] + 0.147)
        c["r-toe"] *= 1 - landing
        c["r-foot"] = (1 - landing) * c["r-foot"] + landing * np.array(
            [-0.118, 0.067, c["z"] - 0.086]
        )
        for k in ("r-wrist", "l-wrist"):
            c[k] += np.array([0.098, 0.178, 0.12]) * absorb
            c[k] = (1 - settle) * c[k] + settle * np.array(REST[k])
    return _face(_reach(c), t, blink_times=(0.68, 3.91, 7.32))


# Impact spreads over a short compression beat, then a low seated recovery.
_KNOTS = np.array(
    [
        # t, pelvis height delta, root z, trunk pitch, head pitch, wrist y/z
        (0, 0, 0, 1, 1, -0.441, 0.115),
        (0.38, -0.025, 0.046, 9, -4, -0.387, 0.137),
        (0.68, -0.087, 0.012, -8, 7, -0.126, 0.217),
        (0.97, -0.346, -0.168, -19, 11, 0.098, 0.314),
        (1.19, -0.681, -0.334, -34, 18, -0.159, 0.173),
        (1.33, -0.649, -0.349, -42, 8, -0.249, -0.12),
        (1.53, -0.686, -0.353, -39, 11, -0.291, -0.20),
        (1.99, -0.678, -0.338, -32, 4, -0.306, -0.206),
        (2.34, -0.642, -0.304, 23, -11, -0.31, 0.177),
        (2.89, -0.515, -0.154, 43, -22, -0.17, 0.317),
        (3.47, -0.145, -0.031, 31, -13, -0.31, 0.19),
        (3.92, -0.012, 0, 3, -3, -0.432, 0.119),
        (4.5, 0, 0, 1, 1, -0.441, 0.115),
    ]
)
_FALL = PchipInterpolator(_KNOTS[:, 0], _KNOTS[:, 1:])


def slip(t, recovery_lift=0.026):
    y, z, bend, nod, arm, reach = _FALL(np.clip(t, 0, 4.5))
    c = dict(REST, y=y, z=z, bend=bend, nod=nod)
    for k, s in (("l-", 1), ("r-", -1)):
        launch = rise(t, 0.39, 0.97)
        recover = rise(t, 1.91 + s * 0.18, 2.42 + s * 0.18)
        slide = launch - recover
        c[k + "foot"] = np.array(
            [
                s * (0.125 + 0.041 * slide),
                0.067 + recovery_lift * sin(pi * recover) ** 2,
                (0.31 + s * 0.059) * slide,
            ]
        )
        c[k + "wrist"] = [0.064 + 0.179 * beat(t, 0.57, 1.0, 1.95, 2.39), arm, reach]
    c.update(
        squint=0.7 * beat(t, 1.12, 1.18, 1.28, 1.72),
        jaw=0.31 * beat(t, 0.67, 0.82, 1.59, 2.13),
    )
    return _face(_reach(c), t, blink_times=(0.41, 1.18, 3.42))


def locomotion(style, t):
    if style == "slip":
        return slip(t)
    if style in ("turn", "jump"):
        clip = CLIPS[6 if style == "turn" else 436]
        return _reach(clip.sample(t / clip.seconds))
    return gait(style, t)


def expression(controls, intent, t, weight=1.0, speaking=False):
    """Overlay V2 face channels while preserving voiced jaw and lip controls."""
    clip = CLIPS[EMOTIONS[intent] - 1]
    face = clip.sample(t / clip.seconds)
    c = dict(controls)
    w = min(1.0, max(0.0, weight))
    for key in FACE_KEYS:
        if key not in face:
            continue
        if speaking and key in (
            "jaw",
            "round",
            "press",
            "wide",
            "smile",
            "snarl",
            "frown",
        ):
            continue
        c[key] = (1 - w) * controls.get(key, 0.0) + w * face[key]
    return c
