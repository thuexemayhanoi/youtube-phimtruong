"""Ảnh nhìn từ sau lưng của một diễn viên, cần cho cảnh quay lưng bước đi. Chạy trong motion_v5/.

Đã có ảnh sau lưng (tốt nhất, ví dụ Muse làm thêm một góc cho bảng nhân vật): toàn thân từ đỉnh đầu tới
giày, đứng thẳng, hai tay buông. Ảnh chỉ tới đầu gối vẫn dùng được nhưng kém giống hơn:

    python cast/make_back.py hung-dao --picture sau-lung.webp [--crop x,y,rộng,cao]

Chưa có thì máy cho nhân vật tự quay lưng từ ảnh nửa người, rồi vẽ vài bản cho bạn chọn:

    python cast/make_back.py hung-dao --turn              # khoảng 4 phút, xem out/back-hung-dao/turn.jpg
    python cast/make_back.py hung-dao --frame 36 --takes 4 # khoảng 30 giây mỗi bản, xem takes.jpg
    python cast/make_back.py hung-dao --keep 2             # tách nền, lưu vào kho

Nhìn kỹ trước khi giữ: mô hình hay vẽ sai mũ, búi tóc và quên râu. Sửa ảnh takes/<số>.png bằng tay rồi --picture cũng được."""

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
LOOK = "Photorealistic historical drama film still, 35mm, natural muted colours. "


def sheet(path, pictures, names, width=480, across=4):
    cells = []
    for im, name in zip(pictures, names):
        im = cv2.resize(im, (width, round(width * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA).copy()
        cv2.putText(im, str(name), (8, 24), 0, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
        cells.append(im)
    while len(cells) % across:
        cells.append(np.zeros_like(cells[0]))
    Image.fromarray(np.concatenate([np.concatenate(cells[i:i + across], 1) for i in range(0, len(cells), across)])).save(path, quality=90)
    print("Xem:", path)


def colours(rgba, marks):
    """Colour of robe and sash on the back view, as they look in the light of a hall."""
    a, (x, y), p = rgba.astype(np.float32) / 255, marks["collar"], marks["ppm"]
    part = lambda u, v, half: a[int(y + u * p):int(y + v * p), max(0, int(x - half * p)):int(x + half * p)].reshape(-1, 4)
    robe = np.concatenate([part(0.20, 0.36, 0.10), part(0.75, 1.10, 0.12)])
    robe = np.median(robe[robe[:, 3] > 0.95][:, :3], 0)
    strip = a[int(y + 0.30 * p):int(y + 0.72 * p), int(x - 0.05 * p):int(x + 0.05 * p), :3].mean(1)
    sash = strip[np.abs(strip - robe).max(1) > 0.09]
    out = dict(cloth=[round(float(v), 3) for v in robe * 1.05])
    if len(sash) > 0.05 * p:
        out["sash_seen"] = [round(float(v), 3) for v in np.median(sash, 0) * 0.65]
    return out


def paint(models, prompt, pictures, first=None, steps=None, seed=1):
    from engine import video

    z = video.Light(models).encode(pictures)
    look = video.Light(models).encode(first[None]) if first is not None else None
    text = video.encode_text(models, [prompt])[0]
    painter = video.Painter(models)
    x = painter.sample(text, z.shape[2:], seed, first=look, guide=None if first is not None else z, strength=(steps or video.STEPS)[0] / 1000, steps=steps or video.STEPS)
    del painter
    return video.Light(models).decode(x)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("who")
    p.add_argument("--models", default=str(Path.home() / ".cache" / "motion_v5" / "models"))
    p.add_argument("--picture")
    p.add_argument("--crop")
    p.add_argument("--turn", action="store_true")
    p.add_argument("--frame", type=int)
    p.add_argument("--takes", type=int, default=4)
    p.add_argument("--keep", type=int)
    a = p.parse_args()
    f = HERE / "cast" / "cast.json"
    cast = json.loads(f.read_text())
    if a.who not in cast:
        sys.exit(f"Chưa có “{a.who}” trong kho. Đang có: {', '.join(cast)}.")
    c, box = cast[a.who], HERE / "out" / f"back-{a.who}"
    (box / "takes").mkdir(parents=True, exist_ok=True)
    wears = c.get("wears", c["look"])
    if a.turn:
        from engine import walk

        place = next(iter(json.loads((HERE / "sets" / "sets.json").read_text()).values()))
        hall = walk.Set3D(HERE / "sets" / place["plate"], place["horizon"], place["vanish"])
        back = hall.view((0.6, 1.30, 1.2), -13, 1350, (walk.W, walk.H)).clip(0, 1) * 0.8
        rgba = np.asarray(Image.open(HERE / "cast" / f"{c['plates']['medium']['file']}.webp").convert("RGBA")).astype(np.float32) / 255
        k = 0.98 * walk.H / rgba.shape[0]
        m = np.float32([[k, 0, 0.36 * walk.W - 0.5 * k * rgba.shape[1]], [0, k, walk.H - k * rgba.shape[0] + 1]])
        q = cv2.warpAffine(np.dstack([rgba[..., :3] * rgba[..., 3:], rgba[..., 3]]), m, (walk.W, walk.H), flags=cv2.INTER_AREA)
        first = cv2.resize(((q[..., :3] + back * (1 - q[..., 3:])).clip(0, 1) * 255).astype(np.uint8), (832, 480), interpolation=cv2.INTER_AREA)
        film = paint(a.models, LOOK + f"{c['look']}, dressed in {wears}, stands in {place['look']}. He turns around, turning his back to the camera, and walks away into the hall. "
                     "His robe and long sleeves swing as he turns. The camera follows slowly behind him.", np.repeat(first[None], 49, 0), first=first)
        np.save(box / "turn.npy", film)
        pick = range(16, 49, 4)
        sheet(box / "turn.jpg", [film[i] for i in pick], pick)
    elif a.frame is not None:
        g = np.load(box / "turn.npy", mmap_mode="r")[a.frame]
        g = cv2.resize(np.asarray(g), (1280, 738), interpolation=cv2.INTER_LANCZOS4)[17:721]
        out = []
        for s in range(1, a.takes + 1):
            out.append(paint(a.models, LOOK + f"Rear view of {c['look']}, seen from behind, from head to knees, in a dim hall. He wears {wears}. Warm lantern light, rim light on the shoulders.", g[None], steps=[757, 522], seed=s)[0])
            Image.fromarray(out[-1]).save(box / "takes" / f"{s}.png")
        sheet(box / "takes.jpg", out, range(1, a.takes + 1), 640, 2)
    elif a.keep is not None or a.picture:
        from engine.cutout import Cutter, back_marks, clean

        rgb = np.asarray(Image.open(a.picture or box / "takes" / f"{a.keep}.png").convert("RGB"))
        if a.crop:
            x, y, w, h = map(int, a.crop.split(","))
            rgb = rgb[y:y + h, x:x + w]
        al = Cutter(a.models).matte(rgb.copy())
        n, lab, st, _ = cv2.connectedComponentsWithStats((al > 0.25).astype(np.uint8))
        x, y, w, h, _ = st[1 + int(st[1:, 4].argmax())]
        cut = slice(max(0, y - 12), y + h), slice(max(0, x - 12), x + w + 12)
        rgba = np.dstack([clean(rgb, al), (al * 255 + 0.5).astype(np.uint8)])[cut]
        name = f"{a.who}-back"
        Image.fromarray(rgba, "RGBA").save(HERE / "cast" / f"{name}.webp", quality=96, exact=True)
        c["plates"]["back"] = dict(file=name, **back_marks(rgba[..., 3] / 255))
        for k, v in colours(rgba, c["plates"]["back"]).items():
            c.setdefault(k, v)  # a colour set by hand stays
        f.write_text(json.dumps(cast, ensure_ascii=False, indent=2) + "\n")
        print("Đã lưu", name, c["plates"]["back"])
    else:
        p.print_help()


if __name__ == "__main__":
    main()
