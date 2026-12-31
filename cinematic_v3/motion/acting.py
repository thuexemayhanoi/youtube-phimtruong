"""World-anchored V3 performance controls for motion_v2.rig, metres, seconds, degrees."""

from functools import lru_cache
from math import sin, cos, pi, sqrt, exp
import numpy as np
from scipy.interpolate import PchipInterpolator

from movement import REST, ease, turn, leap
from rig import angles, J, V, point, solve
from speech import lips

START = 1.9
HITS = {4: (2.25, 5.0, 7.75), 5: (13.0,)}
# Heel-strike spacings, in frames. Distances vary deliberately during
# gathering, acceleration and check steps. The last step gathers the rear foot.
STEPS = {
    1: (
        [16, 14, 13, 13, 12, 13, 12, 12, 13, 12, 13, 13, 14, 16],
        [
            0.337,
            0.439,
            0.464,
            0.481,
            0.488,
            0.494,
            0.478,
            0.473,
            0.482,
            0.490,
            0.466,
            0.449,
            0.330,
            0.053,
        ],
    ),
    2: (
        [13, 11, 10, 9, 8, 8, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 9, 10, 11, 13],
        [
            0.28,
            0.42,
            0.53,
            0.576,
            0.651,
            0.714,
            0.742,
            0.762,
            0.776,
            0.776,
            0.792,
            0.784,
            0.781,
            0.800,
            0.781,
            0.796,
            0.779,
            0.764,
            0.715,
            0.667,
            0.610,
            0.449,
            0.311,
            0.082,
        ],
    ),
}


@lru_cache(None)
def _track(n):
    spacing, strides = STEPS[n]
    frame = np.cumsum([7, *spacing])
    z = np.cumsum([0, *strides])
    phase = np.arange(len(frame), dtype=float)
    # Midway through weight transfer the hips trail the new contact. During
    # running flight the foot lands closer to the mass centre than half a step.
    fraction = 0.50 if n == 1 else 0.365
    zroot = z.copy()
    zroot[1:-1] -= fraction * np.minimum(strides[:-1], np.array(strides[1:]) + 0.18)
    zroot[-1] -= 0.5 * strides[-1]
    phase_clock = PchipInterpolator(frame / 24, phase)
    root = PchipInterpolator(phase, zroot)
    width = 0.089 if n == 1 else 0.071
    x = np.array(
        [
            (-1) ** (i + 1) * (width if 1 < i < len(frame) - 2 else 0.118)
            for i in range(len(frame))
        ]
    )
    return frame / 24, x, z, phase_clock, root


def contacts(n):
    """(heel strike in seconds, world x, world z) pairs for footsteps and dust."""
    times, x, z, *_ = _track(n)
    return [(float(t), float(a), float(b)) for t, a, b in zip(times[1:], x[1:], z[1:])]


def rise(t, a, b):
    return ease((t - a) / (b - a))


def beat(t, start, peak, release, end):
    return rise(t, start, peak) * (1.0 - rise(t, release, end))


# Sole support under toe roll. Work in ankle-local coordinates, retaining the
# low heel and toe vertices. No proxy ball radius that can puncture the floor.
_SOLE = V[(V[:, 0] > 0) & (V[:, 1] < 0.074)] - J["l-ankle"]
_ANGLES = np.arange(-30, 71)
_RADIANS = np.deg2rad(_ANGLES[:, None])
_HEIGHT = np.max(
    np.sin(_RADIANS) * _SOLE[:, 2] - np.cos(_RADIANS) * _SOLE[:, 1], axis=1
)


def sole(pitch):
    return float(np.interp(pitch, _ANGLES, _HEIGHT)) + 0.00045


def _foot(q, side, lane, z, h, running, extra_lift=0.0):
    count = len(z) - 1
    # Odd numbered landings belong to left, even to right.
    old = int(q)
    if old % 2 != (side == 1):
        old -= 1
    new = old + 2
    old = max(0, old)
    x0 = side * 0.118 if old == 0 else lane[old]
    angle = 4 * side
    foot = np.array([x0, sole(0) + h[old], z[old]])
    if new > count:
        return foot, 0.0, angle
    # Trade double support for a flight interval only when at speed.
    gait = running * rise(old, 1, 5) * rise(count - old, 1, 4)
    end = old + 1.092 - 0.406 * gait if new > 1 else 0.08
    if q < end:
        return foot, 0.0, angle
    u = min(1.0, (q - end) / (new - end))
    # Push from a fixed point on the ball of the foot before lifting the toes.
    roll = (19.0 + 16.0 * gait) * beat(u, 0, 0.225, 0.28, 0.715) if old else 0.0
    angle_toe = roll - (7.0 + 3.0 * gait) * beat(u, 0.6, 0.78, 0.81, 1.0)
    pivot = np.array([0.0, -sole(0), 0.17])
    toe_shift = angles(0, angle) @ (pivot - angles(roll) @ pivot)
    travel = rise(u, 0.10, 1.0)
    foot += toe_shift
    foot[0] += (lane[new] - x0) * travel
    foot[2] += (z[new] - z[old]) * travel
    # Clear an ascending step before advancing. Delay lowering on descent.
    ground = h[old] + (h[new] - h[old]) * (
        rise(u, 0, 0.41) if h[new] > h[old] else rise(u, 0.59, 1.0)
    )
    lift = (0.065 + 0.125 * gait + extra_lift) * sin(pi * u) ** 2
    foot[1] = ground + sole(angle_toe) + lift
    return foot, angle_toe, angle


def _reach(c):
    """Cap pelvis height so a planted ankle stays reachable on uneven ground."""
    yaw = angles(0, c.get("yaw", 0))
    root = np.array([c.get("x", 0), 0.825 + c.get("y", 0.0), c.get("z", 0)])
    for s in "lr":
        hip = root + yaw @ (J[s + "-upper-leg"] - J["pelvis"])
        d = hip - c[s + "-foot"]
        limit = sqrt(max(0.0, 0.789**2 - d[0] ** 2 - d[2] ** 2))
        root[1] -= max(0.0, d[1] - limit)
    c["y"] = root[1] - 0.825
    return c


def _travel(n, t, heights=None, wade=0.0):
    times, lane, z, clock, root = _track(n)
    q = float(clock(np.clip(t, times[0], times[-1])))
    count = len(z) - 1
    gain = rise(q, 0, 1.25) * rise(count - q, 0.15, 1.7)
    run = (n == 2) * rise(q, 0.0, 4.5) * rise(count - q, 0.0, 4.0)
    theta = q * pi
    if heights is None:
        heights = np.zeros_like(z)
    floor = float(np.interp(float(root(q)), z, heights))
    c = dict(REST)
    # Counter-rotate hips and shoulders. Accelerate the shoulders slightly
    # ahead of the first step, then catch residual momentum on the final plant.
    anticip = beat(t, 0, 0.24, 0.28, 0.66)
    stop = beat(t, times[-1] - 0.37, times[-1], times[-1] + 0.08, times[-1] + 0.45)
    c.update(
        x=-0.028 * anticip - (0.037 - 0.018 * run) * gain * sin(theta),
        y=floor
        - 0.029 * anticip
        - 0.021 * stop
        + gain
        * (0.009 - 0.017 * cos(2 * theta) - run * (0.034 + 0.024 * sin(2 * theta))),
        z=float(root(q)),
        yaw=5 * gain * cos(theta),
        twist=-gain * (12 + 8 * run) * cos(theta - 0.157),
        lean=2.8 * gain * sin(theta - 0.36),
        bend=5 * anticip + gain * (3 + 10 * run) + 4 * stop,
        nod=-gain * (1 + 10 * run) + 2 * stop,
        look=-0.71 * gain * (5 * cos(theta) - (12 + 8 * run) * cos(theta - 0.157)),
    )
    for k, s in (("l-", 1), ("r-", -1)):
        foot, pitch, yaw = _foot(q, s, lane, z, heights, n == 2, wade)
        c[k + "foot"], c[k + "toe"], c[k + "turn"] = foot, pitch, yaw
        arm = s * cos(theta - 0.26)
        walk = np.array([0.059, -0.422 + 0.067 * max(0.0, arm), 0.088 + 0.20 * arm])
        runner = np.array(
            [0.060 - 0.066 * arm, -0.188 + 0.158 * arm, 0.183 + 0.222 * arm]
        )
        c[k + "wrist"] = (1 - gain) * np.array(REST[k + "wrist"]) + gain * (
            (1 - run) * walk + run * runner
        )
        c[k + "grip"] = 0.19 + 0.41 * run + 0.05 * anticip
        c[k + "flare"] = 0.38 + 0.08 * run
    _reach(c)
    return c


def _face(c, t, blue=False, blink_times=()):
    # Deliberately asymmetric lid velocity and aperiodic gaze corrections.
    c["blink"] = max(
        (beat(t, a - 0.063, a, a + 0.018, a + 0.142) for a in blink_times), default=0.0
    )
    d = t + 0.23 * blue
    correction = sum(
        a * beat(d, k, k + 0.05, k + 0.34, k + 0.42)
        for k, a in (
            (0.42, 0.6),
            (1.69, -0.8),
            (3.09, 0.56),
            (6.27, 0.64),
            (7.01, -0.9),
            (9.86, 0.53),
            (12.2, -0.66),
        )
    )
    c["gaze"] = c.get("gaze", 0) + correction + 0.20 * sin(4 * d)
    c["gazeY"] = c.get("gazeY", 0.0) - 0.38 * correction + 0.23 * cos(3 * d)
    c["r-brow"] = c.get("r-brow", 0.0) + 0.027 * sin(3 * d)
    c["nod"] = c.get("nod", 0.0) + 0.32 * sin(1.71 * d)
    c["tilt"] = c.get("tilt", 0.0) + 0.59 * cos(1.27 * d)
    c["bend"] = c.get("bend", 0.0) - 0.52 * sin(1.71 * d)
    return c


def _dialogue(t, events):
    # An initial glance, speaking to one listener, the pause between clauses,
    # then a held look on the promise. Eyes lead head, chest follows last.
    c = dict(REST)
    deny = beat(t, 1.65, 2.22, 3.99, 4.67)
    promise = beat(t, 5.14, 5.91, 7.93, 9.31)
    pause = beat(t, 4.23, 4.73, 4.95, 5.43)
    swallow = beat(t, 4.67, 4.79, 4.87, 5.02)
    c.update(
        x=0.015 * sin(t * 1.28),
        y=0.005 * sin(2 * t),
        z=0.012 * promise,
        look=-8
        + 11 * rise(t, 0.47, 1.26)
        - 5.5 * rise(t, 4.61, 5.53)
        + 4 * rise(t, 7.21, 7.84)
        + deny * 3.4 * sin(6 * (t - 2.14)) * beat(t, 1.97, 2.19, 2.84, 3.11),
        gaze=8 * beat(t, 0.24, 0.34, 0.53, 1.23)
        - 2 * deny
        - 5 * beat(t, 4.45, 4.59, 4.78, 5.4)
        + 4.5 * beat(t, 7.01, 7.14, 7.32, 7.91),
        gazeY=-6 * pause - 2.9 * (1 - rise(t, 0.18, 0.42)),
        bend=0.8 * deny + 2.1 * promise + 1.6 * pause,
        twist=-4 + 6 * rise(t, 0.88, 1.75) - 3 * rise(t, 4.74, 5.9),
        nod=4 * (1 - rise(t, 0.32, 1.03))
        + 2.6 * pause
        - 2.7 * promise
        - 1.4 * swallow
        + 2.9 * beat(t, 5.86, 6.06, 6.15, 6.53)
        + 3.0 * beat(t, 7.54, 7.89, 7.92, 8.54),
        tilt=1.8 * deny - 1.7 * promise,
        brow=-0.18 - 0.26 * deny + 0.20 * pause - 0.19 * promise,
        sad=0.13 * promise + 0.26 * pause,
        squint=0.09 + 0.13 * deny + 0.08 * promise,
        press=0.22 * swallow + 0.14 * rise(t, 8.10, 8.46),
        jaw=0.06 * beat(t, 1.37, 1.66, 1.79, 1.92),
    )
    c["r-wrist"] = np.array([0.059, -0.425, 0.135]) + promise * np.array(
        [-0.12, 0.181, 0.186]
    )
    c["r-grip"] = 0.19 + 0.49 * deny + 0.11 * promise
    if events:
        art = lips(events, t - START)
        c.update(art)
        if art.get("press", 0) == 0:
            c["press"] += 0.22 * swallow
    return _face(c, t, blink_times=(1.31, 4.59, 5.24, 8.57))


def _face_off(n, t, blue):
    side = 1 if blue else -1
    anticipation = strike = push = rebound = 0.0
    for i, impact in enumerate(HITS[n]):
        dt = t - impact
        lead = blue == (i % 2 == 0)
        # The weapon first withdraws, accelerates, meets the counter, bounces
        # and returns to guard. Stagger the attackers' preparation and recovery.
        preparation = 0.84 if lead else 0.53
        anticipation += beat(dt, -preparation, -0.36, -0.27, 0.0)
        strike += beat(dt, -0.32 if lead else -0.235, 0, 0.065, 0.53 if lead else 0.38)
        push += beat(dt, -0.50, -0.013, 0.067, 0.49)
        rebound += beat(dt, 0.069, 0.35, 0.42, 1.06) * (0.61 if lead else 1.0)
    evade = 0.0
    if n == 4:
        evade = (
            beat(t, 5.91, 6.24, 6.42, 7.03) if blue else beat(t, 3.07, 3.40, 3.58, 4.21)
        )
    invoke = beat(t, 0.51, 2.68, 3.34, 4.39) if n == 5 and blue else 0.0
    lift = beat(t, 6.11, 8.50, 9.36, 10.81) if n == 5 and not blue else 0.0
    crouch = beat(t, 5.11, 5.94, 6.32, 8.05) if n == 5 and not blue else 0.0
    wave = beat(t, 3.22, 4.25, 4.40, 5.64) if n == 5 and blue else 0.0
    brace = beat(t, 3.95, 4.60, 4.78, 5.78) if n == 5 and not blue else 0.0
    quake = beat(t, 8.31, 8.92, 9.37, 10.44) if n == 5 and blue else 0.0
    t0 = 0.50 if n == 4 else 10.49
    left = rise(t, t0, t0 + 0.57)
    right = rise(t, t0 + 0.61, t0 + 1.04)
    step = rise(t, t0 + 0.16, t0 + 0.94)
    yaw = -side * 72.0
    orient = angles(0, yaw)
    # Front and rear anchors move separately. The centre of mass transfers
    # only after the front foot has started its lunge.
    dx = 0.207
    x = side * (
        1.616
        - dx * step
        + 0.063 * anticipation
        + (0.06 if blue else -0.027) * push
        + 0.09 * rebound
        + 0.09 * evade
    )
    c = dict(REST, x=x, z=0.034 * sin(t * 1.8) * (0.5 - 0.5 * strike), yaw=yaw)
    for s, k, v, d in [(1, "l-", left, 0.163), (-1, "r-", right, -0.163)]:
        c[k + "foot"] = orient @ [s * 0.154, sole(0) + 0.071 * sin(pi * v), d] + [
            side * (1.616 - dx * v),
            0,
            0,
        ]
        c[k + "turn"] = yaw + s * 12
    c.update(
        y=-0.046
        - 0.031 * anticipation
        - 0.018 * push
        - 0.054 * rebound
        - 0.155 * evade
        - 0.121 * crouch
        + 0.051 * lift
        - 0.05 * (brace + quake)
        - 0.027 * wave
        + 0.011 * sin(t * 3.31),
        bend=4
        + 5 * push
        - 8 * rebound
        + 24 * evade
        - 7 * invoke
        - 8 * lift
        + 21 * crouch
        + 13 * wave
        + 10 * brace
        - 12 * quake,
        twist=side * (5 + 17 * anticipation - 5 * strike + 10 * rebound)
        + 12 * evade
        - 8 * invoke
        + 6 * lift,
        lean=-side * (3 * anticipation + 17 * evade - 8 * quake + 7 * brace),
        nod=-3
        - 5 * push
        + 4 * anticipation
        - 17 * evade
        - 9 * invoke
        - 10 * lift
        + 4 * crouch
        + 9 * wave
        - 7 * brace,
        look=-side * (8 - 3 * strike - 9 * anticipation + 9 * evade),
        gaze=-side * (4 + 3 * evade),
        gazeY=4 * invoke + 4 * lift + 6 * brace,
        brow=-0.39 - 0.28 * strike - 0.18 * anticipation - 0.18 * lift,
        squint=0.12 + 0.15 * anticipation + 0.22 * strike + 0.15 * brace,
        jaw=0.07 + 0.16 * rebound + 0.23 * wave + 0.19 * lift + 0.26 * quake,
        press=0.19 * anticipation,
        snarl=0.21 * strike + 0.18 * lift,
    )
    c["r-wrist"] = np.array([0.078, -0.094, 0.306]) + (
        np.array([0.133, 0.17, -0.105]) * anticipation
        + np.array([-0.146, 0.021, 0.09]) * strike
        + np.array([0.093, -0.042, -0.077]) * rebound
        + np.array([0.051, -0.069, -0.13]) * evade
        + np.array([-0.045, 0.384, -0.078]) * invoke
        + np.array([-0.058, 0.423, -0.081]) * lift
        + np.array([0.044, -0.201, -0.025]) * crouch
        + np.array([-0.104, 0.091, 0.105]) * wave
        + np.array([-0.067, 0.178, 0.032]) * brace
    )
    c["l-wrist"] = np.array([0.071, -0.216, 0.288]) + (
        np.array([-0.064, 0.246, 0.107]) * anticipation
        + np.array([0.131, -0.032, -0.31]) * strike
        + np.array([0.17, 0.111, -0.081]) * rebound
        + np.array([-0.128, 0.322, -0.026]) * evade
        + np.array([0.147, 0.453, -0.12]) * invoke
        + np.array([-0.172, 0.492, 0.033]) * lift
        + np.array([-0.193, -0.026, 0.011]) * crouch
        + np.array([-0.091, 0.222, 0.103]) * wave
        + np.array([-0.116, 0.387, -0.043]) * brace
        + np.array([0.161, 0.324, -0.117]) * quake
    )
    c["r-flare"] = 1.48
    c["r-grip"] = 0.915 + 0.046 * push
    c["l-grip"] = 0.24 + 0.49 * strike + 0.18 * crouch - 0.18 * invoke
    c["blade"] = [
        24
        + 48 * strike
        - 6 * anticipation
        + 16 * evade
        - 5 * lift
        + 7 * wave
        + 12 * brace,
        -27 + 16 * push,
    ]
    # Clearance for the pommel where a shaft is presented across the body.
    c["blade"][1] += 70 * max(invoke, lift, wave, brace)
    c["r-wrist"][0] += 0.083 * max(invoke, lift, wave, brace)
    c["r-wrist"][2] -= sum(
        d * beat(t - k, -0.33, 0, 0.065, 0.43)
        for k, d in zip(HITS[n], (0.0255, 0.017, 0.024) if n == 4 else (0.015,))
    )
    if blue:
        c["r-wrist"][0] += 0.251 * strike
        c["blade"][1] += 43 * strike
    _reach(c)
    return _face(
        c,
        t,
        blue,
        (
            (1.03, 3.74, 6.77, 8.89, 12.01, 14.44)
            if blue
            else (0.47, 2.84, 5.25, 7.16, 9.68, 11.21, 13.45)
        ),
    )


def pose(n, t, blue=False, events=()):
    """Return controls at arbitrary subframes. No retained simulation state."""
    if n in (1, 2):
        c = _travel(n, t)
        if n == 1:
            c["gaze"] = 12 * rise(t, 7.39, 7.57) - 7 * rise(t, 7.96, 8.36)
            c["look"] += 32 * rise(t, 7.65, 8.50)
            c["twist"] += 11 * rise(t, 8.05, 8.85)
            c["nod"] -= 4 * rise(t, 7.88, 8.64)
            c["brow"] = 0.33 * rise(t, 7.51, 7.99) - 0.54 * rise(t, 8.42, 9.34)
            c["l-grip"] += 0.27 * rise(t, 8.23, 8.85)
        else:
            exert = rise(t, 1, 5)
            c["jaw"] = exert * (0.135 + 0.055 * cos(6 * t))
            c["squint"] = 0.17 * exert
            c["brow"] = -0.34 * exert
            c["bend"] += exert * (1.9 + 1.52 * sin(6 * t))
        return _face(
            c,
            t,
            blink_times=(
                (1.41, 4.93, 7.55, 9.25) if n == 1 else (0.64, 3.87, 6.18, 8.94)
            ),
        )
    if n == 3:
        return _dialogue(t, events)
    if n in (4, 5):
        return _face_off(n, t, blue)
    raise ValueError("Expected V3 scene 1 to 5")
