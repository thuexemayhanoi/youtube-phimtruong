"""Mountain sun and river dragon: carved reliefs on turned hardwood staves.

Control points describe the silhouette of the principal carving in each
reference, in a 448×448 working square. The pole is measured along local Y.
Both front and back carry relief with closed side walls and open cut-outs.
"""

from functools import lru_cache

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from plates import ROOT
from rig import I, J, angles, frame, point, unit
from stage import surface

MOUNTAIN = [
    [
        (22, 252),
        (34, 247),
        (46, 202),
        (58, 174),
        (67, 130),
        (91, 94),
        (126, 64),
        (166, 43),
        (185, 44),
        (210, 21),
        (235, 45),
        (250, 45),
        (292, 63),
        (325, 93),
        (346, 133),
        (355, 171),
        (380, 223),
        (383, 258),
        (394, 260),
        (382, 304),
        (356, 352),
        (317, 387),
        (271, 404),
        (156, 404),
        (95, 381),
        (60, 345),
        (33, 293),
    ]
]
RIVER = [
    [
        (52, 189),
        (61, 155),
        (78, 130),
        (104, 109),
        (93, 99),
        (100, 79),
        (127, 75),
        (140, 43),
        (169, 34),
        (210, 43),
        (225, 34),
        (233, 49),
        (246, 30),
        (261, 24),
        (276, 30),
        (282, 48),
        (272, 53),
        (253, 49),
        (249, 72),
        (276, 88),
        (299, 69),
        (312, 74),
        (306, 93),
        (337, 107),
        (346, 127),
        (365, 145),
        (366, 165),
        (358, 172),
        (376, 184),
        (402, 198),
        (396, 227),
        (378, 234),
        (369, 250),
        (345, 263),
        (343, 277),
        (354, 292),
        (370, 291),
        (386, 306),
        (383, 318),
        (367, 320),
        (347, 360),
        (320, 382),
        (292, 390),
        (185, 390),
        (154, 371),
        (128, 346),
        (111, 307),
        (87, 303),
        (82, 286),
        (100, 255),
        (70, 234),
        (59, 213),
    ],
    [
        (231, 214),
        (264, 219),
        (280, 225),
        (297, 221),
        (317, 230),
        (329, 244),
        (307, 269),
        (277, 278),
        (257, 257),
    ],
    [
        (126, 185),
        (135, 171),
        (154, 165),
        (168, 182),
        (159, 192),
        (138, 184),
        (127, 195),
    ],
]


def inside(x, y, polygon):
    mask = np.zeros(x.shape, bool)
    for (a, b), (u, v) in zip(polygon, polygon[1:] + polygon[:1]):
        if b != v:
            mask ^= ((y > b) != (y > v)) & (x < a + (y - b) * (u - a) / (v - b))
    return mask


@lru_cache(None)
def crest(blue):
    code = "002" if blue else "001"
    source = Image.open(ROOT / f"VN-STTT-PR-{code}.jpg").convert("RGB")
    if source.size != (2048, 1152):
        raise ValueError("Staff reference changed")
    crop = source.crop((1152, 0, 2048, 896))
    tex = np.array(crop.resize((97, 97), Image.Resampling.LANCZOS)) / 255.0
    y, x = np.mgrid[0:448:97j, 0:448:97j]
    outline = RIVER if blue else MOUNTAIN
    mask = inside(x, y, outline[0])
    for cutout in outline[1:]:
        mask &= ~inside(x, y, cutout)
    distance = distance_transform_edt(mask)
    thickness = 0.003 + 0.020 * np.sqrt(np.minimum(distance * 0.10, 1))
    luminance = tex.mean(2)
    if blue:
        # Jaw, eye ridge and scrolls carry the strongest relief.
        ridge = np.exp(-(((y - 167 - 0.46 * (x - 289)) / 30) ** 2))
        thickness += 0.009 * ridge
    else:
        # The lower folded mountain silhouette stands proud of the sun wheel.
        mountains = np.maximum(0.0, 1.0 - abs(x - 208) / 203)
        thickness += 0.018 * mountains * np.clip((y - 135) / 95, 0, 1)
    thickness += 0.017 * (luminance - gaussian_filter(luminance, 2.4))
    thickness = gaussian_filter(thickness, 0.55)
    x0 = 236 if blue else 210
    # A slightly tapered neck fits the cast collar at 0.86 m.
    u = (x - x0) * 0.00064
    v = (390 - y) * 0.000655 + 0.868
    p = np.stack((u, v, thickness), -1)
    f = surface(p, False)
    f = f[mask.ravel()[f].all(axis=1)][:, ::-1]
    keep, inv = np.unique(f, return_inverse=True)
    f = inv.reshape(-1, 3)
    p = p.reshape(-1, 3)[keep]
    colours = tex.reshape(-1, 3)[keep] * 1.12
    # Only unmatched directed edges form the side walls.
    edges = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    _, indices, count = np.unique(
        np.sort(edges, axis=1), axis=0, return_index=True, return_counts=True
    )
    a, b = edges[indices[count == 1]].T
    n = len(p)
    walls = np.stack([b, a, a + n, b, a + n, b + n], 1).reshape(-1, 3)
    f = np.concatenate([f, f[:, ::-1] + n, walls]).astype("i")
    p = np.concatenate([p, p * [1, 1, -1]])
    colours = np.tile(colours, (2, 1))
    return p, f, colours


@lru_cache(None)
def shaft(blue):
    profile = [
        (-0.531, 0.0),
        (-0.519, 0.028),
        (-0.507, 0.032),
        (-0.497, 0.031),
        (-0.480, 0.022),
        (-0.468, 0.025),
        (-0.457, 0.019),
        (-0.432, 0.016),
    ]
    for pos, width in [
        (-0.379, 0.059),
        (-0.134, 0.006),
        (0.157, 0.011),
        (0.525, 0.013),
        (0.719, 0.012),
    ]:
        profile.extend(
            [
                (pos - width - 0.004, 0.016),
                (pos - width, 0.021),
                (pos + width, 0.021),
                (pos + width + 0.004, 0.016),
            ]
        )
    profile.extend(
        [
            (0.774, 0.017),
            (0.779, 0.024),
            (0.799, 0.025),
            (0.807, 0.029),
            (0.813, 0.032),
            (0.823, 0.032),
            (0.83, 0.028),
            (0.844, 0.033),
            (0.853, 0.043),
            (0.872, 0.045),
            (0.884, 0.035),
            (0.887, 0.0),
        ]
    )
    y, r = np.array(profile).T[:, :, None]
    a = np.linspace(0, 2 * np.pi, 21, endpoint=False)[None, :]
    p = np.stack((r * np.sin(a), y + 0 * a, r * np.cos(a)), -1)
    wood = (
        np.array([0.177, 0.115, 0.078])
        * (0.88 + 0.12 * np.sin(7 * a + y * 1.47))[..., None]
    )
    bronze = (
        np.array([0.499, 0.319, 0.164])
        * (0.91 + 0.09 * np.cos(15 * a + y * 117))[..., None]
    )
    metal = ((r > 0.017) | (y < -0.479) | (y > 0.772))[..., None]
    col = np.where(metal, bronze, wood)
    return p.reshape(-1, 3), surface(p), col.reshape(-1, 3)


def weapon(stage, tr, c, kind):
    if kind not in ("mountain", "river"):
        raise ValueError(kind)
    blue = kind == "river"
    center = point(tr["r-hand"], 0.25 * J["r-hand"] + 0.75 * J["r-finger-3-1"])
    pitch, yaw = c["blade"]
    orient = tr["spine-3"][0] @ angles(pitch, yaw)
    if abs(c.get("yaw", 0)) > 65:
        target = np.array([0.069 * np.sign(c["x"]), 1.51, 0.0])
        w = (pitch - 24) / 48
        direction = unit((1 - w) * orient[:, 1] + w * unit(target - center))
        orient = frame(direction, I[2])
    for part in [crest, shaft]:
        p, f, col = part(blue)
        stage.mesh(p @ orient.T + center, f, col)
    return center + 1.038 * orient[:, 1]
