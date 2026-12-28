"""Foreground meshes stay fixed in world space as the performer passes."""

from functools import lru_cache
from math import sin, pi, exp

import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageOps

from stage import sphere
from plates import ROOT
from motion.acting import contacts


@lru_cache(15)
def base(code, size, blur):
    w, h = size
    with Image.open(ROOT / f"VN-STTT-{code}.jpg") as src:
        # Overscan for restrained parallax. Source images never move a limb.
        im = ImageOps.fit(src.convert("RGB"), (w + w // 10, h + h // 10))
    return im.filter(ImageFilter.GaussianBlur(blur * w / 1280))


def valley(n, t, size, flash):
    code = {1: "EN-010", 2: "EN-012", 3: "FX-005", 4: "EN-014", 5: "FX-002"}[n]
    blur = {1: 2.1, 2: 2.2, 3: 9, 4: 1.8, 5: 1.6}[n]
    w, h = size
    im = base(code, size, blur)
    x = round(w * (0.05 + 0.041 * sin(0.206 * t - 1.2)))
    y = round(h * (0.05 + 0.018 * sin(0.39 * t)))
    bg = im.crop((x, y, x + w, y + h))
    if flash > 0.005:
        bg = ImageEnhance.Brightness(bg).enhance(1 + 0.45 * flash)
    return bg


def pebbles(stage, centers, radii, colors, n=3, noise=None):
    pts, tri = sphere(n)
    vertices = centers[:, None, :] + radii[:, None, :] * pts[None, :, :]
    if noise is not None:
        vertices += (vertices - centers[:, None, :]) * noise
    faces = tri[None] + (np.arange(len(centers)) * len(pts))[:, None, None]
    stage.mesh(
        vertices.reshape(-1, 3),
        faces.reshape(-1, 3),
        np.repeat(colors, len(pts), axis=0),
    )


@lru_cache(4)
def floor_cache(n):
    rng = np.random.default_rng(n + 155)
    k = 2100
    x = rng.uniform(-4.2, 4.2, k)
    z = rng.uniform(-5, 20, k)
    if n == 4:
        z = rng.uniform(-5, 3, k)
        x, z = z, x
    edge = np.abs(z if n == 4 else x)
    # Reserve a clear corridor, avoiding obstacles at foot strikes.
    r = (0.012 + 0.036 * rng.random(k) ** 2 + 0.171 * rng.random(k) ** 8) * (
        edge > 0.40
    )
    if n == 4:
        r *= 0.68
    center = np.stack([x, -0.007 - 0.092 * r, z], -1)
    scale = r[:, None] * rng.uniform([0.6, 0.28, 0.6], [1.28, 0.84, 1.38], (k, 3))
    colors = rng.uniform(0.48, 1.34, (k, 1)) * np.array([0.283, 0.251, 0.211])
    noise = rng.normal(0, 0.244, (k, len(sphere(3)[0]), 1))
    # Small clusters of grass are actual geometry, lit in the same shadow pass.
    k = 5200
    x = rng.uniform(-3, 3, k)
    z = rng.uniform(-4, 20, k)
    if n == 4:
        x, z = rng.uniform(-5, 5, k), rng.uniform(-4, 4, k)
    edge = np.abs(z if n == 4 else x)
    length = rng.uniform(0.043, 0.29, k) * np.clip((edge - 0.47) * 1.85, 0, 1)
    width = rng.uniform(0.002, 0.014, k)
    pin = np.stack([x, np.zeros_like(x) - 0.002, z], -1)
    tip = pin + np.stack(
        [length * 0.18, length, length * rng.uniform(-0.5, 0.5, k)], -1
    )
    right = width[:, None] * [0.58, 0, 0.92]
    grass = rng.uniform(0.41, 1.34, (k, 1)) * np.array([0.20, 0.261, 0.09])
    if n != 1:
        grass *= np.array([1.25, 0.89, 0.94])
    return center, scale, colors, noise, pin, tip, right, grass


def trail(stage, n, t, z):
    stage.box([0, -0.102, z], [7, 0.101, 7], [0, -1, 0])
    center, scale, colors, noise, pin, tip, right, grass = floor_cache(n)
    mask = (np.abs(center[:, 2] - z) < 5.2) & (scale[:, 0] > 0.005)
    pebbles(stage, center[mask], scale[mask], colors[mask], noise=noise[mask])
    mask = (np.abs(pin[:, 2] - z) < 4.4) & (tip[:, 1] > 0.009)
    p = pin[mask]
    r = right[mask]
    end = tip[mask].copy()
    end[:, 0] += 0.025 * np.sin(4 * t + p[:, 2] * 2.63)
    vertices = np.stack([p - r, p + r, end], 1).reshape(-1, 3)
    faces = np.arange(len(vertices)).reshape(-1, 3)
    stage.mesh(vertices, faces, np.repeat(grass[mask], 3, 0))
    if n not in (1, 2):
        return
    for j, (start, x, at) in enumerate(contacts(n)):
        age = t - start
        if not 0 <= age < 0.46:
            continue
        rng = np.random.default_rng(j + 320)
        count = 23 if n == 2 else 6
        speed = rng.uniform([-0.47, 0.44, -0.77], [0.47, 2.25, 0.13], (count, 3))
        pos = speed * age + np.array([x, -4.905 * age * age, at])
        pos[:, 0] += rng.uniform(-0.04, 0.04, count)
        mask = pos[:, 1] > 0.003
        if not mask.any():
            continue
        radius = rng.uniform(0.002, 0.009, (mask.sum(), 3))
        pebbles(
            stage,
            pos[mask],
            radius,
            rng.uniform(0.57, 1.12, (mask.sum(), 1)) * [0.50, 0.383, 0.24],
            2,
        )
