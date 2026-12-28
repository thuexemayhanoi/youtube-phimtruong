"""Render one deterministic sample. Coordinates in metres; clocks in seconds."""

import json
from math import exp
from pathlib import Path

import numpy as np
from PIL import Image

from characters.actor import ActorStage
from motion.acting import pose, HITS
from camera.direction import camera
from environment.trail import valley, trail, pebbles


class World(ActorStage):
    # Fade the far edge before the fixed geometry reaches the background.
    fragment_shader = ActorStage.fragment_shader.replace(
        "vec2 u=P.xz;",
        """alpha=1.-smoothstep(1.52,3.92,length(P.xz-root.xz));
        if(storm>.5)alpha=1.-smoothstep(1.8,3.94,length(vec2(P.x*.58,P.z)));
        vec2 u=P.xz;""",
    ).replace("float clock=Q.y;", "alpha=1.-smoothstep(4.1,6.47,length(P.xz));float clock=Q.y;")


EVENTS = json.loads(Path("audio/vi.json").read_text())["phones"]


def impacts(stage, n, t):
    for k in HITS[n]:
        a = t - k
        if not 0 <= a < 0.63:
            continue
        rng = np.random.default_rng(int(k * 24))
        d = rng.normal(0, 1, (83, 3))
        pos = (
            np.array([0, 1.51 - 4.905 * a * a, 0]) + np.array([2.0, 1.25, 0.66]) * d * a
        )
        size = 0.011 * (1 - a / 0.63) * rng.uniform(0.39, 1.46, (83, 3))
        pebbles(stage, pos, size, np.tile([1.0, 0.87, 0.58], (83, 1)), 2)


def weather(stage, t):
    # World-space, depth-tested rain. Constant velocities over the shutter.
    rng = np.random.default_rng(412)
    xyz = rng.uniform([-4, 0, -3], [4, 5, 3], (1800, 3))
    vel = rng.uniform(6.6, 8.5, (len(xyz), 1))
    xyz[:, 1] = (xyz[:, 1] - vel[:, 0] * t) % 5
    xyz[:, 0] = (xyz[:, 0] + 2.45 * t + 4) % 8 - 4
    length = vel / 120
    end = xyz + length * [-0.29, 1.0, 0.0]
    right = np.array([0.0016, 0.0002, 0])
    verts = np.stack([xyz - right, xyz + right, end], 1).reshape(-1, 3)
    stage.mesh(verts, np.arange(len(verts)).reshape(-1, 3), [0.64, 0.74, 0.81])


def sample(stage, n, t):
    solo = n == 5 and 1.5 <= t < 10
    roles = (t < 5,) if solo else ((False, True) if n >= 4 else (False,))
    flash = (
        sum(exp(-(((t - k) / 0.091) ** 2)) for k in (1.12, 4.25, 10.42, 13.0))
        if n == 5
        else 0.0
    )
    impact = max([0.0] + [exp(-(((t - k) / 0.094) ** 2)) for k in HITS.get(n, ())])
    stage.time = t
    stage.storm = {1: 0.16, 2: 0.08, 3: 0.19, 4: 0.57, 5: 0.96}[n]
    stage.warmth = min(
        1.0,
        impact
        + (0.41 if n <= 3 else 0.0)
        + (0.68 * exp(-(((t - 8.5) / 0.79) ** 2)) if n == 5 else 0.0),
    )
    stage.flash = flash + 0.36 * impact
    bg = valley(n, t, stage.size, flash)
    for index, blue in enumerate(roles):
        c = pose(n, t, blue, EVENTS)
        tr = stage.actor(c, blue)
        if index == 0:
            cam = camera(n, t, c, tr)
        if n >= 4:
            from characters.regalia import weapon

            weapon(stage, tr, c, "river" if blue else "mountain")
    if n in (1, 2, 4):
        trail(stage, n, t, c.get("z", 0) if n < 4 else 0)
    if n == 5:
        from vfx.tempest import surface

        surface(stage, t)
        weather(stage, t)
    if n >= 4:
        impacts(stage, n, t)
    im = stage.draw(cam.eye, cam.target, cam.lens, bg, cam.aperture)
    return im


def render(stage, n, frame):
    t = frame / 24
    im = sample(stage, n, t)
    if (n == 2 and 1.2 < t < 8.4) or any(abs(t - k) < 0.3 for k in HITS.get(n, ())):
        # Short shutter for high-speed motion only. All joints and VFX resampled.
        im = Image.blend(im, sample(stage, n, t + 1 / 96), 0.5)
    return im
