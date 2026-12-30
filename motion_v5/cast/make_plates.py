"""Cuts the cast out of the P01 character sheets. Run from motion_v5/:

    python cast/make_plates.py <models> [folder with VN-WC-CH-0001-B.webp]

Each sheet holds a full figure (left) and a close-up (right). Both become
plates: "medium" and "close". For a new character see add_actor.py."""

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
P01 = HERE.parent / "assets" / "vn-daiviet"
TOP, LEFT = 150, 170


def save(name, rgba, torso, cloth):
    d = HERE / "cast"
    Image.fromarray(rgba, "RGBA").save(d / f"{name}.webp", quality=96, exact=True)
    Image.fromarray(np.dstack([torso, cloth, torso]), "RGB").save(d / f"{name}.parts.webp", quality=90)
    print(name, rgba.shape)


def general(models, cut):
    """The close-up stops at the hair tie, so the topknot is carried over from
    the full figure, lined up on the face."""
    from engine.cutout import actor
    from engine.face import Networks

    nets = Networks(models)
    s = np.asarray(Image.open(P01 / "VN-WC-CH-0001.webp").convert("RGB"))
    big, small = s[:, 640:].copy(), s[:, :640].copy()
    pb, ps = nets.landmarks(big, (390, 300, 240)), nets.landmarks(small, (320, 120, 62), 8)
    A, B = actor(cut, big), actor(cut, small)
    save("hung-dao-medium", *B)
    m, _ = cv2.estimateAffinePartial2D(ps.astype(np.float32), pb.astype(np.float32), method=cv2.LMEDS)
    m[:, 2] += (LEFT, TOP)
    h, w = big.shape[0] + TOP, big.shape[1] + LEFT
    up = [cv2.warpAffine(q, m, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) for q in B]
    full = []
    for q in A:
        c = np.zeros((h, w) + q.shape[2:], np.float32)
        c[TOP:, LEFT:] = q
        full.append(c)
    y, x = np.arange(h, dtype=np.float32)[:, None], np.arange(w, dtype=np.float32)[None]
    ramp = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
    k = ramp((y - TOP - 6) / 34) * ramp((x - LEFT - 6) / 40)  # inside: the close-up, outside: the full figure
    band = slice(TOP + 4, TOP + 44)  # match the light where the two halves meet
    on = (up[0][band][..., 3] > 200) & (full[0][band][..., 3] > 200)
    up[0][..., :3] *= np.clip(full[0][band][..., :3][on].mean(0) / np.maximum(up[0][band][..., :3][on].mean(0), 1), 0.6, 1.5)
    r = np.random.default_rng(1).normal(0, 1, (h, w)).astype(np.float32)
    up[0][..., :3] += (cv2.GaussianBlur(r, (0, 0), 0.8) * 5)[..., None] * (up[0][..., 3:] > 128)
    mixd = [(a * (k[..., None] if a.ndim == 3 else k) + b * (1 - (k[..., None] if a.ndim == 3 else k))).clip(0, 255).astype(np.uint8) for a, b in zip(full, up)]
    save("hung-dao-close", *mixd)


def courtier(folder, cut):
    from engine.cutout import actor

    s = np.asarray(Image.open(Path(folder) / "VN-WC-CH-0001-B.webp").convert("RGB"))
    save("lao-than-medium", *actor(cut, s[:, :560].copy()))
    save("lao-than-close", *actor(cut, s[:, 500:1220].copy()))


if __name__ == "__main__":
    from engine.cutout import Cutter

    cutter = Cutter(sys.argv[1])
    general(sys.argv[1], cutter)
    if len(sys.argv) > 2:
        courtier(sys.argv[2], cutter)
