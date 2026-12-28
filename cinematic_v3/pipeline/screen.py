"""Frame-wise decode and lossless measurements on the actual 24 fps deliveries."""

import csv, json, hashlib, subprocess as sp, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from camera.direction import CUTS

DIR = Path("evidence")
QA = DIR / "qa"
TITLE = ["", "Sương sớm", "Đường đá", "Lời hứa", "Đối đầu", "Núi ngăn nước"]


def timing(path, count):
    streams = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )["streams"]
    video, audio = streams
    assert (
        video["codec_name"] == "h264"
        and audio["codec_name"] == "aac"
        and audio["channels"] == 2
    )
    assert video["r_frame_rate"] == "24/1" and video["pix_fmt"] == "yuv420p"
    assert int(video["nb_frames"]) == count and int(audio["sample_rate"]) == 48000
    assert all(
        abs(float(s["duration"]) - count / 24) < 0.011
        and abs(float(s["start_time"])) < 0.0001
        for s in streams
    )
    raw = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v",
            "-show_entries",
            "packet=pts_time",
            "-of",
            "csv=p=0",
            str(path),
        ]
    )
    stamps = sorted(float(s) for s in raw.splitlines())
    drift = max(abs(x - i / 24) for i, x in enumerate(stamps))
    assert len(stamps) == count and drift < 0.00001
    return dict(
        file=str(path),
        frames=count,
        fps=24,
        seconds=count / 24,
        dimensions=[video["width"], video["height"]],
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        max_pts_error_us=round(drift * 1e6, 2),
    )


def contact(n):
    movie = DIR / f"test-{n:02}.mp4"
    cuts = CUTS[n]
    row = timing(movie, cuts[-1])
    render = json.loads(movie.with_suffix(".json").read_text())
    assert row["sha256"] == render["sha256"]
    row.update(
        wall_s=round(sum(x["wall_s"] for x in render["segments"]), 3),
        python_peak_MiB=max(x["python_peak_MiB"] for x in render["segments"]),
    )
    indices = [f for a, b in zip(cuts, cuts[1:]) for f in (a, (a + b) // 2, b - 1)]
    if len(indices) == 3:
        indices = [0, 30, 60, 90, 120, 150, 180, 210, 239]
    sheet = Image.new("RGB", (1320, 86 + len(indices) // 3 * 273), "#12191c")
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (18, 14),
        f"{n:02}   /   {TITLE[n]}",
        font=ImageFont.truetype("DejaVuSans.ttf", 30),
        fill="#efdfbe",
    )
    draw.text(
        (20, 57),
        "V3     •     24 fps     /     1280 × 720     /     Khung hình tính từ 0",
        font=ImageFont.truetype("DejaVuSans.ttf", 15),
        fill="#acbfbe",
    )
    strip = Image.new("RGB", (16 * 104, ((cuts[-1] + 15) // 16) * 59), "#12191c")
    special = {1: 41, 2: 109, 3: 161, 4: 54, 5: 69}
    pipe = sp.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "2",
            "-i",
            str(movie),
            "-an",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=sp.PIPE,
    )
    digests = set()
    prev = None
    metrics = []
    for i in range(cuts[-1]):
        raw = pipe.stdout.read(1280 * 720 * 3)
        assert len(raw) == 1280 * 720 * 3
        digests.add(hashlib.blake2b(raw, digest_size=16).digest())
        im = Image.frombytes("RGB", (1280, 720), raw)
        if i == special[n]:
            im.save(QA / f"frame-{n:02}-{i:03}.jpg", quality=97)
        if i in indices:
            j = indices.index(i)
            x = 16 + j % 3 * 435
            y = 85 + j // 3 * 273
            sheet.paste(im.resize((420, 236), Image.Resampling.LANCZOS), (x, y))
            draw.text(
                (x, y + 240),
                f'S{np.searchsorted(cuts,i,side="right"):02}   /   F{i:03}    ·    {i/24:.3f} s',
                fill="#afc2c1",
                font=ImageFont.truetype("DejaVuSansMono.ttf", 14),
            )
        strip.paste(
            im.resize((103, 58), Image.Resampling.BOX), (i % 16 * 104, i // 16 * 59)
        )
        light = np.asarray(
            im.convert("L").resize((320, 180), Image.Resampling.BOX), dtype=np.int16
        )
        diff = np.abs(light - prev) if prev is not None else light * 0
        metrics.append(
            [
                n,
                i,
                int(i in cuts),
                round(float(np.mean(light)), 3),
                round(float(diff.mean()), 4),
                int((diff > 10).sum()),
            ]
        )
        prev = light
    assert not pipe.stdout.read(1) and pipe.wait() == 0
    sheet.save(QA / f"contact-{n:02}.jpg", quality=92)
    strip.save(QA / f"timeline-{n:02}.jpg", quality=93)
    inside = [line for line in metrics if not line[2]]
    row.update(
        unique_frames=len(digests),
        sampled=indices,
        lowest_mean_luma=min(m[3] for m in metrics),
        largest_change=max(inside, key=lambda line: line[4])[1],
    )
    assert len(digests) == cuts[-1]
    return row, metrics


if __name__ == "__main__":
    QA.mkdir(parents=True, exist_ok=True)
    report = []
    with (QA / "frames.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(
            "scene frame cut mean_luma mean_absolute_change changed_pixels_320x180".split()
        )
        for n in CUTS:
            row, data = contact(n)
            report.append(row)
            w.writerows(data)
            print(row["file"], row["unique_frames"], row["largest_change"], flush=True)
    for name, frames in [
        ("five-tests", 1320),
        ("compare-v1-v2-v3", 360),
        ("final/test-03", 240),
    ]:
        movie = DIR / (name + ".mp4")
        report.append(timing(movie, frames))
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-threads",
                "2",
                "-i",
                str(movie),
                "-f",
                "null",
                "-",
            ],
            check=True,
        )
    (QA / "movies.json").write_text(json.dumps(report, indent=2) + "\n")
