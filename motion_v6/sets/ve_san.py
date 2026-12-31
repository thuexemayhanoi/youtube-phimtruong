"""Vẽ lại tấm đại điện trống cho cảnh đi: python3 motion_v6/sets/ve_san.py [--out thư-mục]

Cần khoảng 11 GB RAM và 3 phút (lần đầu thêm 1 phút đọc lời mô tả). Địa điểm mới làm theo thứ tự:
1. Viết tay sets/<tên>.json: máy quay đứng đâu (cam, yaw, focal, centre), "stands": {}.
2. Chạy lệnh này với --name <tên>. Chưa có khung cột trong CUT thì chỉ ra ảnh .webp, chưa có viền.
3. Xem ảnh, đo cột, lan can, thảm vào "stands", ghi khung từng cột vào CUT ở dưới.
4. Chạy lại với --cut để cắt viền cột .png, không vẽ lại. Đủ ba tệp thì cảnh đi mới dùng sảnh này."""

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
from living.hall import H, W, rays  # noqa: E402

SEED = 13524
# For every standing thing, in pixels of the still: shaft, foot (x0, x1, y0, y1), what is surely shaft (x0, x1), surely foot.
CUT = {"dai-dien-trai": [((598, 694, 0, 560), (556, 740, 540, 704), (612, 684), (600, 700, 570, 680)),
                         ((832, 896, 0, 520), (808, 926, 480, 586), (846, 884), (838, 900, 528, 572)),
                         ((985, 1050, 395, 560), (968, 1068, 530, 582), (1004, 1034), (990, 1050, 548, 572)),
                         ((1705, 1775, 395, 560), (1688, 1798, 520, 608), (1722, 1758), (1712, 1776, 550, 596))]}


WORDS = ("Photorealistic historical drama film, 35mm, low key lighting. An empty {look}, nobody there. {detail}. "
         "Sharp worn stone slabs with wet reflections, the woven pattern of the carpet, carved wood. Deep shadows, film grain. The camera stands still.")


def words(place):
    return WORDS.format(look=place["look"].removeprefix("a "), detail=place["detail"])


def ground(place, cam, yaw, focal, centre, runner=(-0.80, 1.03)):
    """Pixel by pixel of a view: 1 where bare floor is seen, and where the runner lies.
    A little above the floor too: there the photograph's columns were cut off."""
    rx, ry = rays((W, H), yaw, focal, centre)
    place.view(cam, yaw, focal, (W, H), centre)
    t = place.far
    X, Y, Z = cam[0] + rx * t, cam[1] + ry * t, cam[2] + t
    low = (Y < 0.03) & (Z < place.depth - 0.9)
    carpet = low & (X > runner[0]) & (X < runner[1])
    # The side walls of the box stand on the floor's edge; the painted floor runs on under them.
    edge = (Y < 0.22) & (np.abs(X) > place.half - 0.02)
    return ((low & ~carpet) | edge).astype(np.float32), carpet.astype(np.float32)


def still(models, text, view, free, seed, steps=(800, 600, 400), size=(1920, 1056), floor=0.8, rest=0.2, log=print):
    """The empty hall, one picture (BGR, 0..255). Walls, throne and lanterns are the
    photograph's and stay it: other shots of the scene show the same ones. The painter lays
    a floor where the furniture was wiped out (`free`, 0..1 for every pixel of the view)."""
    import torch

    from engine import video

    small = (cv2.resize(view, size, interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255 + 0.5).astype(np.uint8)
    light = video.Light(models)
    z = light.encode(small[None])
    cap = cv2.resize(cv2.dilate(free, np.ones((25, 25), np.uint8)), (size[0] // 32, size[1] // 32), interpolation=cv2.INTER_AREA)
    cap = np.where(cap > 0.15, floor, rest).astype(np.float32)[None]
    painter = video.Painter(models)
    x = painter.sample(np.load(text), z.shape[2:], seed, guide=z, strength=steps[0] / 1000, steps=list(steps), cap=cap, log=log)
    del painter
    y = light.decode(x)[0].astype(np.float32) / 255
    q = small.astype(np.float32) / 255
    lum = np.float32([0.3, 0.59, 0.11])
    few = lambda v: cv2.GaussianBlur(cv2.resize(v, (size[0] // 8, size[1] // 8), interpolation=cv2.INTER_AREA), (0, 0), 9)
    big = lambda v: cv2.resize(v, size, interpolation=cv2.INTER_CUBIC)
    a, b = few(y), few(q)
    la, lb = a @ lum + 0.01, b @ lum + 0.01
    y = (y + 0.9 * (y @ lum)[..., None] * big(b / lb[..., None] - a / la[..., None])) * big(np.clip(lb / la, 0.5, 2.0) ** 0.7)[..., None]
    m = cv2.GaussianBlur(cv2.resize(cv2.dilate(free, np.ones((15, 15), np.uint8)), size), (0, 0), 9)[..., None]
    y = y * m + q * (1 - m)
    return y[..., ::-1].clip(0, 1) * 255


def outline(im, cut):
    """Columns and lampstands cut out of the still, each with GrabCut from its boxes."""
    out = np.zeros(im.shape[:2], np.uint8)
    for shaft, foot, core, base in cut:
        x0, x1 = max(0, min(shaft[0], foot[0]) - 30), max(shaft[1], foot[1]) + 30
        y0, y1 = shaft[2], foot[3] + 22
        q, m = im[y0:y1, x0:x1], np.full((y1 - y0, x1 - x0), cv2.GC_BGD, np.uint8)
        for (a, b, c, d), v in ((shaft, cv2.GC_PR_FGD), (foot, cv2.GC_PR_FGD), ((*core, *shaft[2:]), cv2.GC_FGD), (base, cv2.GC_FGD)):
            m[max(0, c - y0):d - y0, a - x0:b - x0] = v
        cv2.grabCut(q, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
        a = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
        a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        out[y0:y1, x0:x1] = np.maximum(out[y0:y1, x0:x1], a * 255)
    return out


def main():
    from engine import video, worker as K

    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--name", default="dai-dien-trai")
    p.add_argument("--out", type=Path, default=HERE)
    p.add_argument("--cut", action="store_true", help="chỉ cắt lại viền cột từ ảnh đã có")
    a = p.parse_args()
    if a.cut:
        cv2.imwrite(str(a.out / f"{a.name}.png"), outline(cv2.imread(str(a.out / f"{a.name}.webp")), CUT[a.name]))
        return print("Xong:", a.out / f"{a.name}.png")
    if not (HERE / f"{a.name}.json").exists():
        raise SystemExit(f"Thiếu {a.name}.json. Xem thứ tự làm ở đầu tệp này.")
    models = str(VENV.parent / "models")
    d = json.loads((HERE / f"{a.name}.json").read_text())
    place = json.loads((K.HERE / "sets" / "sets.json").read_text())[a.name.rpartition("-")[0]]
    box = K._set(dict(set_spec=place), place.get("haze", 0), walked=True)
    look = d["cam"], d["yaw"], d["focal"], tuple(d["centre"])
    view = box.view(d["cam"], d["yaw"], d["focal"], (W, H), tuple(d["centre"])).clip(0, 1)
    a.out.mkdir(parents=True, exist_ok=True)
    text = a.out / f"{a.name}.loi.npy"
    np.save(text, video.encode_text(models, [words(place)])[0])
    im = still(models, text, view, ground(box, *look)[0], SEED)
    text.unlink()
    cv2.imwrite(str(a.out / f"{a.name}.webp"), im.astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 94])
    if a.name in CUT:
        cv2.imwrite(str(a.out / f"{a.name}.png"), outline(im.astype(np.uint8), CUT[a.name]))
    print("Xong:", a.out / a.name, "" if a.name in CUT else "| chưa có viền cột: đo cột, ghi vào CUT rồi chạy lại với --cut")


if __name__ == "__main__":
    main()
