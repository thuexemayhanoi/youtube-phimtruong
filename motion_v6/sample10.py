#!/usr/bin/env python3
"""Cut the 15 s Hưng Đạo master to 10 s without speeding up speech or motion."""
import argparse
import json
import subprocess
from pathlib import Path

FPS, RATE = 24, 48000
# Half-open intervals. Leave a breath on both sides of each complete sentence.
CUTS = ((4, 72), (90, 138), (158, 238), (264, 308))


def filters():
    elements, inputs = [], []
    for i, (a, b) in enumerate(CUTS):
        elements.append(f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}]")
        lo, hi = a * (RATE // FPS), b * (RATE // FPS)
        fade = 9600 if i == len(CUTS) - 1 else 720
        elements.append(f"[0:a]atrim=start_sample={lo}:end_sample={hi},asetpts=PTS-STARTPTS,"
                        f"afade=t=in:ss=0:ns=720,afade=t=out:ss={hi-lo-fade}:ns={fade}[a{i}]")
        inputs.append(f"[v{i}][a{i}]")
    elements.append("".join(inputs) + f"concat=n={len(CUTS)}:v=1:a=1[v][a]")
    return ";".join(elements)


def streams(path):
    data = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)])
    return {s["codec_type"]: s for s in json.loads(data)["streams"]}


def cut(src, dest):
    if src.resolve() == dest.resolve():
        raise ValueError("Choose a separate output path")
    s = streams(src)
    video = s["video"]
    if (video["avg_frame_rate"], int(video["nb_frames"]), int(s["audio"]["sample_rate"])) != ("24/1", 360, RATE):
        raise ValueError("Expected Hưng Đạo 15 s, 360 frames and 48 kHz audio")
    dest.parent.mkdir(exist_ok=True, parents=True)
    part = dest.with_suffix(".part.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-filter_complex", filters(),
                    "-map", "[v]", "-map", "[a]", "-map_metadata", "0",
                    "-metadata", "title=Hưng Đạo Đại Vương • Motion V6 • 10 giây",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-r", "24", "-c:a", "aac", "-ar", str(RATE), "-b:a", "192k",
                    "-movflags", "+faststart", str(part)], check=True)
    final = streams(part)
    if int(final["video"]["nb_frames"]) != 240 or any(
            abs(float(final[k]["duration"]) - 10) > 0.001 for k in ("video", "audio")):
        raise RuntimeError("Unexpected frame count or duration")
    part.replace(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    cut(args.master, args.out)
