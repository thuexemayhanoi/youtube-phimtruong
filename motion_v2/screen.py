"""Review real-time cuts, excluding captions. Technical tests never award acting approval."""

import json, hashlib, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def check_batch(n):
    root = Path("batches") / f"{n:02}"
    cuts = json.loads((root / "cuts.json").read_text())
    joints = json.loads((root / "joints.json").read_text())
    rows = json.loads((root / "manifest.json").read_text())
    video = root / "motion.mp4"
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)]
        )
    )["streams"]
    v = streams[0]
    assert (v["width"], v["height"], v["r_frame_rate"], v["pix_fmt"]) == (
        854,
        480,
        "24/1",
        "yuv420p",
    )
    assert int(v["nb_frames"]) == sum(r["frames"] - 1 for r in rows)
    pipe = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "1",
            "-i",
            str(video),
            "-vf",
            "scale=320:180",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=subprocess.PIPE,
    )
    offset = 0
    metrics = {}
    contact = Image.new("RGB", (5 * 192, 5 * 110))
    for j, r in enumerate(rows):
        key = r["id"]
        start, end = cuts[key]
        assert start == offset and end - start == r["frames"] - 1
        offset = end
        assert hashlib.sha256(Path(r["path"]).read_bytes()).hexdigest() == r["sha256"]
        raw = pipe.stdout.read((end - start) * 320 * 180 * 3)
        images = np.frombuffer(raw, np.uint8).reshape(end - start, 180, 320, 3)
        # Restrict to the central 50% horizontally to exclude all labels.
        lum = images[:, :, 80:240, 1].astype(np.int16)
        lum[:, :28, :60] = 0
        motion = np.abs(np.diff(lum, axis=0))
        span = int((np.ptp(lum, axis=0) > 18).sum())
        moving = int((motion.max((1, 2)) > 9).sum())
        step = int((motion > 22).sum((1, 2)).max())
        m = joints[key]
        measures = [
            m["rotation_deg"] < 45,
            m["hand_step_mm"] < 150,
            span > 12,
            moving >= 4,
            m["ankle_mm"] <= 2,
            m["rotation_deg"] < 65,
            m["hand_step_mm"] < 230,
            m["separation_mm"] > 55,
            step < 9000,
            lum.max(axis=(1, 2)).min() > 75,
        ]
        details = dict(
            start=start,
            end_exclusive=end,
            changed_pixels=span,
            moving_intervals=moving,
            max_step_pixels=step,
            technical_score=sum(map(bool, measures)),
            **m,
        )
        metrics[key] = details
        idx = (
            int(0.61 * (end - start))
            if r["kind"] == "face"
            else np.argmax(np.sum(np.abs(lum - lum[:1]), axis=(1, 2)))
        )
        # overview of a representative decoded frame per ID, for manual follow-up
        pic = Image.fromarray(images[idx, :, 64:256])
        pic = pic.resize((116, 109))
        x = j % 5 * 192
        y = j // 5 * 110
        contact.paste(pic, (x + 54, y))
        ImageDraw.Draw(contact).text((x + 5, y + 3), key[-3:], fill="white")
    assert not pipe.stdout.read(1) and pipe.wait() == 0
    (root / "screening.json").write_text(json.dumps(metrics, indent=1) + "\n")
    contact.save(root / "sheet.jpg", quality=92)
    print(
        n,
        min(r["technical_score"] for r in metrics.values()),
        sum(r["moving_intervals"] for r in metrics.values()),
        flush=True,
    )


if __name__ == "__main__":
    for n in map(int, sys.argv[1:]):
        check_batch(n)
