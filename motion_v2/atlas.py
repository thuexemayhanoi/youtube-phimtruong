"""Rapid visual index. Each tile scrubs one normalized score in two seconds."""

from stage import *
from library import CLIPS
from props import weapon
from PIL import ImageDraw
import subprocess, time, sys

s = Stage(170, 96, 0)
for batch in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    start = time.monotonic()
    folder = Path("batches") / f"{batch:02}"
    clips = CLIPS[(batch - 1) * 25 : batch * 25]
    pipe = subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "854x480",
            "-r",
            "12",
            "-i",
            "-",
            "-vcodec",
            "libx264",
            "-threads",
            "2",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            str(folder / "index.mp4"),
        ],
        stdin=subprocess.PIPE,
    )
    for frame_no in range(24):
        canvas = Image.new("RGB", (854, 480))
        for i, clip in enumerate(clips):
            c = clip.sample(frame_no / 23)
            t = s.actor(c)
            weapon(s, t, c, clip.kind)
            target = np.array([0, 0.87 + c.get("y", 0) * 0.7, c.get("z", 0)])
            if clip.kind == "face":
                im = s.draw([0, 1.49, 1.14], [0, 1.46, 0.08], 67)
            else:
                eye = [3.3, 0.44, 3.66] if clip.kind == "travel" else [-1.92, 0.4, 4.49]
                im = s.draw(target + eye, target, 37 if "blade" in c else 45)
            d = ImageDraw.Draw(im)
            d.text((4, 2), clip.id[-3:], fill="#fbd39b")
            d.line((0, 95, 169, 95), fill="#18232d")
            canvas.paste(im, ((i % 5) * 171, (i // 5) * 96))
        pipe.stdin.write(canvas.tobytes())
    pipe.stdin.close()
    assert pipe.wait() == 0
    print(batch, time.monotonic() - start, flush=True)
