"""Native frame rate rig dailies. 25 actions per reel, never time-stretched."""

import json, subprocess, sys, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from stage import Stage
from rig import point
from props import weapon

SIZE = (854, 480)
F = ImageFont.truetype("../skills/_vendor/fonts/Inter.ttf", 16)


def set_pieces(stage, num):
    wood = [0.37, 0.22, 0.138]
    if num in [9, 10]:
        stage.box([0, 0.409, -0.377], [0.30, 0.036, 0.226], wood)
        for side in [-1, 1]:
            for depth in [-0.54, -0.22]:
                stage.box([side * 0.244, 0.2, depth], [0.034, 0.21, 0.034], wood)
    if num in [3, 4]:
        for i in range(-2, 10):
            top = max(0, min(i, 7)) * (0.122 if num == 3 else -0.122)
            stage.box(
                [0, top - 1.1, 0.29 * i + 0.055],
                [0.68, 1.1, 0.145],
                [0.42, 0.366, 0.32],
            )
    elif num <= 10 or 431 <= num <= 450:
        stage.box([0, -0.051, 0], [4, 0.05, 8], [0, -1, 0])


def frame(stage, record, c):
    num = int(record["id"][-3:])
    kind = record["kind"]
    set_pieces(stage, num)
    t = stage.actor(c)
    weapon(stage, t, c, kind)
    if kind == "face":
        focus = point(t["head"], [0, 1.499, 0.092])
        eye = focus + np.array([0.028, 0.024, 1.12])
        return stage.draw(eye, focus, 61)
    focus = np.array([0, 0.86 + 0.78 * c.get("y", 0), c.get("z", 0)])
    offset = [-1.64, 0.36, 4.54]
    lens = 45
    if kind == "travel":
        offset = [4, 0.37, 2.71]
    if "blade" in c:
        lens = 28
        focus[1] = 1.13
        offset = [-3, 0.3, 4.2]
    elif kind == "air":
        lens = 39
    elif kind != "travel":
        # Chest framing for manual action, leave room for overhead sweeps.
        lens = 50
        focus[1] = 1.12 + 0.54 * c.get("y", 0)
    return stage.draw(focus + offset, focus, lens)


def render(stage, n):
    folder = Path("batches") / f"{n:02}"
    rows = json.loads((folder / "manifest.json").read_text())
    path = folder / "motion.mp4"
    stamp = 0
    timeline = {}
    pipe = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "854x480",
            "-r",
            "24",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "1",
            "-preset",
            "veryfast",
            "-crf",
            "22",
            "-g",
            "24",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(path),
        ],
        stdin=subprocess.PIPE,
    )
    for r in rows:
        track = dict(np.load(r["path"], allow_pickle=False))
        count = r["frames"] - 1
        timeline[r["id"]] = [stamp, stamp + count]
        stamp += count
        for i in range(count):
            im = frame(stage, r, {k: v[i] for k, v in track.items()})
            d = ImageDraw.Draw(im)
            d.text((20, 14), r["id"], font=F, fill="#f3c680")
            d.text((20, 38), r["name"], font=F, fill="white")
            d.line((20, 64, 20 + 82 * (i + 1) / count, 64), fill="#f3c680", width=2)
            pipe.stdin.write(im.tobytes())
    pipe.stdin.close()
    if pipe.wait() != 0:
        raise RuntimeError(path)
    (folder / "cuts.json").write_text(json.dumps(timeline, indent=1) + "\n")


if __name__ == "__main__":
    stage = Stage(*SIZE, 0)
    for n in map(int, sys.argv[1:]):
        start = time.monotonic()
        render(stage, n)
        print(n, round(time.monotonic() - start, 2), flush=True)
