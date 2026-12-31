"""S05. Deterministic, seekable shallow water, exposed rock and ballistic spray.

Coordinates are metres in ActorStage. The moving crest is a parametric wave,
not a fluid-volume solve. No weather, camera shake or screen-space particles.
"""

from functools import lru_cache
from math import pi
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from plates import ROOT
from stage import surface as faces


def smooth(a, b, t):
    u = np.clip((t - a) / (b - a), 0, 1)
    return u * u * (3.0 - 2.0 * u)


def bell(x):
    return np.exp(-x * x)


def uplift(t):
    return smooth(5.92, 8.63, t)


@lru_cache(None)
def terrain():
    # Fractures and weathering belong to the material, not the current frame.
    z, x = np.mgrid[-3.6:-0.39:99j, -3.33:2.35:166j]
    rng = np.random.default_rng(309)
    h = np.zeros_like(x)
    for i in range(5):
        u = 2**i
        noise = rng.normal(size=(19 * u, 15 * u))
        h += map_coordinates(
            noise, [(z + 3.7) * (3.1 * u), (x + 3.41) * (2.35 * u)], order=1
        ) * (0.083 / u**0.62)
    k = x + 0.56 + 0.13 * (z + 1.86) + h * 0.84
    d = z + 1.86
    radius = np.hypot(k / 0.93, d / 0.78)
    # A fractured ridge propagates to smaller foothills. Offset fault lines
    # keep the silhouette irregular, even when viewed along the attack axis.
    height = np.maximum.reduce(
        [
            2.26 * np.maximum(0, 1 - 0.53 * radius) ** 1.08,
            1.34 * bell((k + 0.86) / 0.59) * bell((d - 0.09) / 0.76),
            1.51 * bell((k - 0.68) / 0.57) * bell((d + 0.02) / 0.61),
            1.18 * bell((k - 1.1) / 0.36) * bell((d + 0.23) / 0.64),
        ]
    )
    fault = np.abs(np.sin(k * 9.1 + np.sin(d * 4.78) + h * 3.4))
    strength = smooth(0.01, 0.37, height)
    height += strength * (h * 1.26 + 0.22 * (fault - 0.5) - 0.14 * (fault < 0.086))
    height *= smooth(0.32, 0.73, -z)
    # Sample V1 stone albedo only. Geometry, positions and normals above are
    # procedurally defined, so this remains valid from an oblique camera.
    with Image.open(ROOT / "VN-STTT-FX-016.jpg") as im:
        img = np.asarray(im.convert("RGB"), float) / 255.0
    u = 0.548 + 0.149 * np.abs(np.mod(k * 0.85 + 0.25 * h, 2) - 1)
    v = 0.372 + 0.274 * np.abs(np.mod(height * 0.68 + 0.21 * d, 2) - 1)
    c = img[(v * img.shape[0]).astype(int), (u * img.shape[1]).astype(int)]
    c = (0.63 * c + np.array([0.136, 0.108, 0.073])) * (0.65 + 0.39 * fault[..., None])
    return x, z, height, c.reshape(-1, 3), faces(c, False)[:, ::-1]


@lru_cache(None)
def water_grid():
    z, x = np.mgrid[-7:3.9:146j, -6.7:6.7:196j]
    return x, z, faces(x, False)[:, ::-1]


def crest(x, t):
    # The surge travels from Thủy Tinh towards screen left. Displaced mass
    # splits over both shoulders of the rising rock, spilling back behind it.
    barrier = uplift(t) * bell((x + 0.45) / 1.26)
    front = -3.95 + 2.36 * smooth(0.95, 5.1, t) - 1.38 * barrier
    front += 0.20 * np.sin(1.66 * x + t) + 0.16 * np.cos(2.9 * x - 2.3 * t)
    weight = 0.086 + 0.92 * smooth(1.11, 4.31, t) - 0.33 * smooth(4.45, 6.8, t)
    weight += 0.24 * smooth(7.0, 8.86, t) - 0.43 * smooth(10.0, 14.88, t)
    height = weight * (
        0.62
        + 1.32 * bell((x - 2.26 + 4.32 * smooth(2.0, 6.58, t)) / 2.06)
        + 0.18 * np.sin(4.1 * x + 2.26 * t)
        + 0.089 * np.sin(13 * x - 3.9 * t)
    )
    return front, height * (1 - 0.61 * barrier)


def water(stage, t):
    x, z, indices = water_grid()
    front, amp = crest(x, t)
    local = z - front
    runup = bell(local / (0.79 - 0.293 * np.tanh(4.0 * local)))
    level = 0.079 + 0.114 * smooth(1.33, 5.0, t) - 0.055 * smooth(7.15, 11.0, t)
    chop = (
        0.028 * np.sin(6.76 * z - 4.37 * t + 1.73 * x)
        + 0.021 * np.sin(8.12 * x + 4.22 * z + 5.81 * t)
        + 0.014 * np.cos(14.7 * z - 3.5 * t + np.sin(9 * x + 2.4 * t))
    )
    ripples = np.zeros_like(chop)
    for x0, z0, start, speed, k, fall in [
        (-0.53, -1.82, 6.51, 1.6, 0.089, 0.43),
        (0.0, -1.25, 8.47, 2.21, 0.142, 0.41),
        (0.0, 0.0, 12.97, 3.74, 0.125, 0.32),
        (-1.46, 0.13, 11.03, 1.78, 0.063, 0.21),
        (1.46, -0.08, 11.03, 1.78, 0.063, 0.21),
    ]:
        if t > start:
            d = np.hypot(x - x0, z - z0)
            s = d - speed * (t - start)
            ripples += (
                k
                * np.cos(11 * s)
                * bell(s / fall)
                * np.exp(-0.36 * d)
                * smooth(start, start + 0.085, t)
            )
    # Overhanging wave lip and crest breaking into foam.
    rough = 0.028 * np.sin(17 * x + 25 * z - 4.27 * t) + 0.012 * np.sin(
        29 * x - 22 * z + t * 5
    )
    swell = amp * runup
    turbulence = 0.027 * np.cos(25 * x - 19 * z + 3.8 * t + np.sin(12 * x + 5.43 * t))
    y = level + swell + chop * (1 + runup) + (rough + turbulence) * swell + ripples
    zz = z + np.minimum(0.46, 0.356 * swell) * bell((local - 0.02) / 0.333)
    world = np.stack((x, y, zz), -1).reshape(-1, 3)
    foam = (
        0.86 * chop
        + np.abs(ripples) * 0.98
        + np.maximum(0.0, swell - 0.63 * amp) * 0.186
    )
    foam += 0.44 * rough * runup + 0.019 * runup + 0.87 * turbulence * swell
    foam += 0.042 * bell((local - 0.33) / 0.13) * runup + 0.018 * runup
    c = np.stack(
        (foam, np.clip(swell * 0.61 + 0.12 * runup, 0, 1), -np.ones_like(x)), -1
    )
    # Tangents of the continuous patches, including curled lip underside.
    dz, dx = np.gradient(world.reshape(x.shape + (3,)), axis=(0, 1))
    stage.mesh(
        world,
        indices,
        c.reshape(-1, 3),
        n=np.cross(dz, dx).reshape(-1, 3),
        rest=[0, t, 0],
    )


# Compact octahedra for spray, deformed into asymmetric fragments for rocks.
_OCT = np.array(
    [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float
)
_FACES = np.array(
    [
        [0, 2, 4],
        [2, 1, 4],
        [1, 3, 4],
        [3, 0, 4],
        [0, 5, 2],
        [2, 5, 1],
        [1, 5, 3],
        [3, 5, 0],
    ]
)


def shards(stage, xyz, size, rgb, spin=None):
    m = len(xyz)
    if not m:
        return
    points = _OCT[None, :, :] * size[:, None, :]
    if spin is not None:
        s, c = np.sin(spin)[:, None], np.cos(spin)[:, None]
        points[:, 0, 1] += 0.45 * size[:, 0]
        points[:, 4, 0] -= 0.57 * size[:, 2]
        x, y = points[:, :, 0], points[:, :, 1]
        points[:, :, 0], points[:, :, 1] = c * x + s * y, c * y - s * x
    pts = (points + xyz[:, None, :]).reshape(-1, 3)
    idx = (_FACES[None, :, :] + 6 * np.arange(m)[:, None, None]).reshape(-1, 3)
    # Diffracted skylight on the mist. The droplets are deliberately soft
    # while debris retains hard-edged shadows from its actual facets.
    n = (
        None
        if spin is not None
        else np.tile(np.array([-0.36, 0.87, 0.44]), (len(pts), 1))
    )
    stage.mesh(pts, idx, np.repeat(rgb, 6, axis=0), n=n)


@lru_cache(None)
def seeds(n):
    return np.random.default_rng(n).random((8, n))


def spray(stage, t):
    a, b, c, d, e, f, g, h = seeds(1930)
    age = (t + 0.61 * a) % 0.61
    x = -4.37 + 8.74 * b
    z, amp = crest(x, t - age)
    height = 0.117 + amp + age * (0.42 + 2.28 * c) - 4.905 * age**2
    q = (
        amp
        * smooth(0.12, 0.31, amp)
        * smooth(0.0, 0.066, age)
        * smooth(0.61, 0.39, age)
    )
    sz = (0.0022 + 0.0105 * e**2) * np.minimum(1.0, q)
    mask = (sz > 0.0015) & (height > 0.12)
    pos = np.stack(
        (x + age * (d - 1.48), height, z + 0.3 * amp + age * (0.68 + 1.46 * f)), axis=-1
    )
    size = sz[:, None] * [1.0, 1.75, 0.89]
    rgb = (0.71 + 0.24 * h[:, None]) * [0.82, 0.95, 0.99]
    shards(stage, pos[mask], size[mask], rgb[mask])


def eruption(stage, t):
    x, z, h, c, idx = terrain()
    strength = uplift(t)
    y = -0.094 + strength * (h + 0.043 * np.sin(t * 16.0 + x * 3.0) * (1.0 - strength))
    pts = np.stack((x + 0.043 * strength * h, y, z + 0.035 * h * strength), -1).reshape(
        -1, 3
    )
    stage.mesh(pts, idx, [-3.0, 0.0, 0.0], rest=c)
    a, b, c, d, e, f, g, h = seeds(538)
    # Bursts at first fracture, main emergence and final collision.
    start = np.where(a < 0.37, 6.48, np.where(a < 0.85, 8.11, 13.01)) + 0.88 * b
    age = t - start
    side = np.where(d > 0.45, 1.0, -1.0)
    x0 = -0.46 + side * (0.21 + 0.57 * e)
    y0 = 0.126 + uplift(start) * (1.18 - 0.33 * e)
    z0 = -1.36 + 0.38 * f
    vy = 1.55 + 3.27 * c
    x = x0 + age * side * (0.49 + 2.08 * h)
    y = y0 + age * vy - 4.905 * age**2
    z = z0 + age * (g - 0.32) * 1.42
    pos = np.stack((x, y, z), -1)
    sz = (0.009 + 0.083 * e**6) * smooth(0.0, 0.081, age)
    mask = (age > 0) & (y > 0.114)
    shards(
        stage,
        pos[mask],
        sz[mask, None] * [0.86, 1.3, 1.0],
        (0.52 + 0.57 * f[mask, None]) * [0.362, 0.29, 0.211],
        (7.0 * age + 8.0 * g)[mask],
    )
    # Ejected stones re-enter the river. Splash on the positive ballistic root.
    flight = (vy + np.sqrt(vy * vy + 19.62 * (y0 - 0.118))) / 9.81
    sub = age - flight
    mask = (sub > 0.0) & (sub < 0.37)
    pos[:, 1] = 0.121 + (1.54 + 0.67 * d) * sub - 4.905 * sub**2
    sz = 0.016 * smooth(0.364, 0.108, sub)
    shards(
        stage,
        pos[mask],
        sz[mask, None] * [1.2, 3.7, 1.0],
        (0.67 + 0.3 * f[mask, None]) * [0.74, 0.888, 0.927],
    )


def surface(stage, t):
    """Submit surfaces to the actor depth and light passes, before draw()."""
    water(stage, t)
    spray(stage, t)
    if t >= 5.9:
        eruption(stage, t)
