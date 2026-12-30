"""Vẽ sẵn phần cổ và ve áo mà râu, cằm che mất trên ảnh diễn viên:
python3 motion_v6/cast/ve_ao.py [hung-dao-close ...] [--out thư-mục]

Chạy một lần cho mỗi ảnh diễn viên, xem bằng mắt rồi cất vào kho. Cần khoảng 11 GB RAM,
khoảng 2 phút mỗi ảnh. Ra <ảnh>-ao.webp: lớp áo nằm sau đầu, cùng cỡ với ảnh gốc."""

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENV = Path(os.environ.get("V5_HOME", Path.home() / ".cache" / "motion_v5")) / "venv"
if __name__ == "__main__" and Path(sys.prefix) != VENV and (VENV / "bin" / "python").exists():
    os.execv(VENV / "bin" / "python", [str(VENV / "bin" / "python"), "-W", "ignore", *sys.argv])

import cv2  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(HERE.parent))
from living import close as C  # noqa: E402

WORDS = ("Photorealistic historical drama film still, 35mm, low key warm lantern light. Close portrait of a clean-shaven man without any beard, dressed in {wears}. "
         "Smooth bare chin, his whole bare neck is visible down to the collar, natural skin in the shade under the jaw. Both lapels cross over the chest in a V, "
         "a thin inner collar follows each lapel down to where they cross. Coarse linen weave, sharp focus.")
SEED = 4711


def undress(models, text, actor, steps=(930, 757, 522), log=print):
    """What beard and jaw hide of neck and collar. His face stays in the picture and is not
    touched: given the robe alone the painter put another head on it. -> robe, what he was given, what he made"""
    from engine import video

    h, w, fh = actor.h, actor.w, actor.face_h
    rows = np.arange(h)[:, None]
    hair = (1 - actor.t) * actor.a * actor.mine
    free = cv2.dilate((hair > 0.04).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(0.05 * fh) | 1,) * 2)).astype(np.float32)
    free = free * (rows > actor.chin_y - 0.16 * fh) * (actor.lining < 0.3)
    top, end = max(0, int(actor.chin_y - 1.25 * fh)), min(h, int(actor.tip + 0.75 * fh))
    W_, H_ = w, end - top
    k = (1500 * 1024 / (W_ * H_)) ** 0.5
    size = max(32, round(W_ * k / 32) * 32), max(32, round(H_ * k / 32) * 32)
    pic = (actor.rgb * actor.a[..., None] + np.float32([0.13, 0.095, 0.07]) * (1 - actor.a[..., None]))[top:end]
    seen = free[top:end, :, None]
    given = pic * (1 - cv2.GaussianBlur(seen, (0, 0), 0.02 * fh)[..., None]) + actor.robe[top:end] * cv2.GaussianBlur(seen, (0, 0), 0.02 * fh)[..., None]
    small = (cv2.resize(given, size, interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255 + 0.5).astype(np.uint8)
    light = video.Light(models)
    z = light.encode(small[None])
    cap = cv2.resize(free[top:end], (size[0] // 32, size[1] // 32), interpolation=cv2.INTER_AREA)
    cap = np.where(cap > 0.10, steps[0] / 1000, 0.0).astype(np.float32)[None]
    painter = video.Painter(models)
    x = painter.sample(np.load(text), z.shape[2:], SEED, guide=z, strength=steps[0] / 1000, steps=list(steps), cap=cap, log=log)
    del painter
    y, same = (light.decode(q)[0].astype(np.float32) / 255 for q in (x, z))
    y = y - (cv2.GaussianBlur(same, (0, 0), 6) - cv2.GaussianBlur(small.astype(np.float32) / 255, (0, 0), 6))  # what the small decoder alone does to colours
    y = cv2.resize(y, (W_, H_), interpolation=cv2.INTER_AREA)
    return quiet(actor, y), given, y


def quiet(actor, y):
    """Under a beard it is dark. The painter lit the bared neck like a face: here it gets the
    brightness and the colour of the neck that is seen beside it, and right under the chin,
    where he drew another chin, the plain shade stays. y: his picture of the rows undress() gave him"""
    h, w, fh = actor.h, actor.w, actor.face_h
    top = max(0, int(actor.chin_y - 1.25 * fh))
    end = top + len(y)
    rows, lum = np.arange(h)[top:end, None], np.float32([0.3, 0.59, 0.11])
    hair = ((1 - actor.t) * actor.a * actor.mine)[top:end]
    robe, neck = actor.robe[top:end], actor.neck[top:end]
    l = y @ lum
    seen = (neck > 0.5) & (hair < 0.02) & (l > 0.02)
    skin = np.median(robe[seen], 0) if seen.sum() > 200 else np.float32([0.16, 0.085, 0.05])
    L0 = float(skin @ lum)
    warm = np.maximum(np.clip(((y[..., 0] - y[..., 2]) / (l + 0.02) - 0.75) / 0.3, 0, 1), np.clip(l / (1.5 * L0) - 1, 0, 1))  # skin, and light too bright for cloth
    warm = cv2.GaussianBlur(warm.astype(np.float32), (0, 0), 0.01 * fh)[..., None]
    his = np.where(l > 0.5 * L0, 0.5 * L0 * (l / (0.5 * L0)) ** 0.35, l)
    y = y * (1 - warm) * 0.9 + warm * (his[..., None] * (0.15 * y / np.maximum(l, 0.01)[..., None] + 0.85 * skin / L0))
    low = np.clip((rows - actor.chin_y - 0.24 * fh) / (0.16 * fh), 0, 1) if actor.long else np.clip((rows - actor.chin_y + 0.02 * fh) / (0.10 * fh), 0, 1)
    m = cv2.GaussianBlur(cv2.dilate((hair > 0.04).astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), max(1.0, 0.008 * fh)) * low * (1 - actor.lining[top:end])  # the inner collar that is seen stays
    out = actor.robe.copy()
    out[top:end] = robe * (1 - m[..., None]) + y * m[..., None]
    return out.clip(0, 1)


def main():
    from engine import face, video, worker as K

    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("names", nargs="*", default=["hung-dao-close", "hung-dao-medium", "lao-than-close", "lao-than-medium"])
    p.add_argument("--out", type=Path, default=HERE)
    a = p.parse_args()
    models = str(VENV.parent / "models")
    cast = json.loads((K.HERE / "cast" / "cast.json").read_text())
    a.out.mkdir(parents=True, exist_ok=True)
    who = {n: next((c, s) for c in cast.values() for s, q in c["plates"].items() if q["file"] == n) for n in a.names}
    texts = video.encode_text(models, [WORDS.format(wears=c["wears"]) for c, _ in who.values()])
    C.AO = None  # as the still shows it, not as an earlier run left it
    for (n, (c, size)), t in zip(who.items(), texts):
        text = a.out / f"{n}.loi.npy"
        np.save(text, t)
        actor = C.Actor(face.Networks(models), C.plate(c, size, c["plates"][size].get("faces", 1)))
        out, pic, raw = undress(models, text, actor)
        text.unlink()
        cv2.imwrite(str(a.out / f"{n}-ao.webp"), (out[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 96])
        cv2.imwrite(str(a.out / f"{n}-ao.xem.jpg"), (np.hstack([pic, raw])[..., ::-1].clip(0, 1) * 255).astype(np.uint8))
        print("Xong:", a.out / f"{n}-ao.webp", flush=True)


if __name__ == "__main__":
    main()
