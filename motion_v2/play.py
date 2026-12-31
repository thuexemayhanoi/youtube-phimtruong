"""Render one baked track at native speed. Uses only the 3D data."""

from pathlib import Path
import json, sys, subprocess
from stage import Stage
from props import weapon
from physics import Dynamics
from rig import point, J
import numpy as np


def play(source, destination):
    manifest = json.loads(source.with_name("manifest.json").read_text())
    record = next(r for r in manifest if r["id"] == source.stem)
    kind = record["kind"]
    track = dict(np.load(source, allow_pickle=False))
    stage = Stage()
    sim = Dynamics()
    pipe = subprocess.Popen(
        [
            "ffmpeg",
            "-n",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-s",
            "854x480",
            "-pix_fmt",
            "rgb24",
            "-r",
            "24",
            "-i",
            "-",
            "-vcodec",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(destination),
        ],
        stdin=subprocess.PIPE,
    )
    try:
        for i in range(record["frames"] - 1):
            c = {k: a[i] for k, a in track.items()}
            t = stage.actor(c)
            weapon(stage, t, c, kind)
            sim.costume(stage, t, i / 24)
            if kind == "face":
                focus = point(t["head"], [0, 1.50, 0.09])
                offset = [0.05, 0, 1.06]
                lens = 59
            else:
                focus = np.array([0, 0.93 + c.get("y", 0) * 0.7, c.get("z", 0)])
                offset = [3.5, 0.45, 3.3] if kind == "travel" else [-1.86, 0.52, 4.74]
                lens = 31 if "blade" in c else 43
            pipe.stdin.write(stage.draw(focus + offset, focus, lens).tobytes())
    finally:
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError("encode failed")


if __name__ == "__main__":
    play(Path(sys.argv[1]), Path(sys.argv[2]))
