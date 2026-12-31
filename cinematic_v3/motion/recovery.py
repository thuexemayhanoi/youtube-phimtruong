"""Render the leg IK regression on identical cameras, before and after the fix."""

from pathlib import Path
import subprocess
from PIL import Image, ImageDraw
import numpy as np
from motion.variants import slip
from characters.actor import ActorStage


def film():
    s = ActorStage(576, 324, 2)
    frames = 108
    path = "evidence/review/slip.mp4"
    ff = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-f",
            "rawvideo",
            "-s",
            "1152x360",
            "-pix_fmt",
            "rgb24",
            "-r",
            "24",
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-threads",
            "2",
            "-crf",
            "17",
            "-movflags",
            "+faststart",
            "-pix_fmt",
            "yuv420p",
            path,
        ],
        stdin=subprocess.PIPE,
    )
    target = np.array([0, 0.795, 0.0])
    for i in range(frames):
        card = Image.new("RGB", (1152, 360), "#192022")
        stamp = ImageDraw.Draw(card)
        for x, lift in ((0, 0.091), (576, 0.026)):
            t = i / 24
            s.time = t
            s.actor(slip(t, lift))
            s.box([0, -0.081, 0], [5, 0.081, 5], [0, -1, 0])
            im = s.draw(
                target + [-3.53, 0.205, 1.74],
                target,
                35,
                Image.new("RGB", s.size, "#455758"),
            )
            card.paste(im, (x, 36))
            stamp.text(
                (x + 13, 10),
                f"{i:03d}    /    {'A   91 mm' if x==0 else 'B   26 mm'}",
                fill="white",
            )
        ff.stdin.write(card.tobytes())
    ff.stdin.close()
    assert ff.wait() == 0


if __name__ == "__main__":
    film()
