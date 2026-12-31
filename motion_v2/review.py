"""Decode batch contact videos before recording any evidence."""

from pathlib import Path
import json, hashlib, subprocess, sys
import numpy as np
from PIL import Image


def review(index):
    folder = Path("batches") / f"{index:02}"
    path = folder / "index.mp4"
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    frames = np.frombuffer(raw, np.uint8).reshape(24, 480, 854, 3)
    rows = json.loads((folder / "manifest.json").read_text())
    assert len(rows) == 25
    stats = []
    for i, row in enumerate(rows):
        f = Path(row["path"])
        assert hashlib.sha256(f.read_bytes()).hexdigest() == row["sha256"]
        with np.load(f) as clip:
            assert all(
                len(clip[k]) == row["frames"] and np.isfinite(clip[k]).all()
                for k in clip
            )
        x, y = (i % 5) * 171, (i // 5) * 96
        cell = frames[:, y : y + 94, x : x + 170]
        delta = np.ptp(cell, axis=0).max(axis=-1)
        stats.append((row["id"], int((delta > 22).sum())))
    print(index, min(stats, key=lambda k: k[1]), flush=True)
    (folder / "pixels.json").write_text(json.dumps(dict(stats), indent=1) + "\n")
    return Image.fromarray(frames[13]).resize((342, 192))


if __name__ == "__main__":
    lo, hi = map(int, sys.argv[1:])
    im = Image.new("RGB", (1026, 192 * ((hi - lo) // 3 + 1)))
    for i in range(lo, hi + 1):
        im.paste(review(i), ((i - lo) % 3 * 342, (i - lo) // 3 * 192))
    im.save(f"/tmp/grid{lo}.jpg", quality=92)
