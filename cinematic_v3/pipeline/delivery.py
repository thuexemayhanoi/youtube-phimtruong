"""Build 720p review copies and a 15-second triple comparison at the same frame indices."""

import subprocess as sp
import argparse, json, hashlib
from pathlib import Path
from plates import V1

HERE = Path("evidence")
FF = [
    "ffmpeg",
    "-nostdin",
    "-v",
    "error",
    "-xerror",
    "-y",
    "-filter_complex_threads",
    "2",
]
ENC = [
    "-c:v",
    "libx264",
    "-preset",
    "veryfast",
    "-crf",
    "17",
    "-threads",
    "2",
    "-pix_fmt",
    "yuv420p",
    "-movflags",
    "+faststart",
]
V2 = Path("../motion_v2/evidence/STTT-V2.mp4")


def write(movie, args):
    tmp = movie.with_suffix(".work.mp4")
    sp.run(FF + args + ENC + [str(tmp)], check=True)
    tmp.replace(movie)


def dialogue():
    old = HERE / "review/03-before.mp4"
    full = HERE / "final/test-03.mp4"
    preview = HERE / "test-03.mp4"
    write(
        preview,
        ["-i", str(full), "-vf", "scale=1280:720:flags=lanczos", "-c:a", "copy"],
    )
    report = json.loads(full.with_suffix(".json").read_text())
    report["parent_sha256"] = report["sha256"]
    report["sha256"] = hashlib.sha256(preview.read_bytes()).hexdigest()
    report["profile"] = "preview from final"
    preview.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    if old.exists():
        panels(old, preview, HERE / "review/03-change.jpg", [61, 115, 161, 229])


def panels(before, after, out, indices):
    select = "+".join(f"eq(n,{i})" for i in indices)
    sp.run(
        FF
        + [
            "-i",
            str(before),
            "-i",
            str(after),
            "-filter_complex",
            f"[0:v]select='{select}',crop=680:720,scale=425:450[a];[1:v]select='{select}',crop=680:720,scale=425:450[b];[a][b]hstack,tile=1x{len(indices)}",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(out),
        ],
        check=True,
    )


def reel():
    args = []
    for i in range(1, 6):
        args += ["-i", str(HERE / f"test-{i:02}.mp4")]
    # Trim AAC padding per scene. Concatenate decoded streams at the sample boundary.
    vf = "".join(
        f"[{i}:v]setpts=PTS-STARTPTS,setsar=1[v{i}];[{i}:a]atrim=end_sample={48000*(15 if i==4 else 10)},asetpts=PTS-STARTPTS[a{i}];"
        for i in range(5)
    )
    vf += "".join(f"[v{i}][a{i}]" for i in range(5)) + "concat=n=5:v=1:a=1[v][a]"
    write(
        HERE / "five-tests.mp4",
        args
        + [
            "-filter_complex",
            vf,
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-r",
            "24",
            "-fps_mode",
            "cfr",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
        ],
    )


def compare():
    args = ["-i", str(V1), "-i", str(V2), "-i", str(HERE / "test-05.mp4")]
    filters = []
    for i, title in enumerate(["V1   /   2.5D", "V2.1   /   3D", "V3   /   HYBRID"]):
        filters.append(
            f"[{i}:v]scale=640:360:flags=lanczos,setsar=1,pad=640:416:0:56:color=0x111819,drawtext=text='{title}':fontsize=24:fontcolor=0xF4E6C8:x=22:y=14[p{i}]"
        )
    write(
        HERE / "compare-v1-v2-v3.mp4",
        args
        + [
            "-filter_complex",
            ";".join(filters) + ";[p0][p1][p2]hstack=inputs=3[v]",
            "-map",
            "[v]",
            "-map",
            "2:a",
            "-c:a",
            "copy",
            "-t",
            "15",
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    tasks = {"dialogue": dialogue, "reel": reel, "compare": compare}
    parser.add_argument("steps", nargs="+", choices=tasks)
    for name in parser.parse_args().steps:
        tasks[name]()
