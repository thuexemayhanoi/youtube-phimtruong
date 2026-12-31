"""Decode every frame, hash each movie and run repository delivery checks."""

import hashlib, subprocess, sys, json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent


def inspect(path):
    expected = 360 if path.stem in ("compare", "STTT-V2") else 240
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )["streams"]
    v = streams[0]
    assert int(v["nb_frames"]) == expected and v["r_frame_rate"] == "24/1"
    assert (v["width"], v["height"]) == (1708 if path.stem == "compare" else 854, 480)
    audio = path.stem in ("compare", "STTT-V2", "test-05")
    assert len(streams) == 1 + audio
    for s in streams:
        assert abs(float(s["duration"]) - expected / 24) < 0.01
    result = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-map",
            "0:v",
            "-f",
            "framemd5",
            "-",
        ]
    ).decode()
    digests = [
        line.split(",")[-1].strip()
        for line in result.splitlines()
        if line and not line.startswith("#")
    ]
    assert len(digests) == expected
    row = dict(
        path=str(path),
        frames=len(digests),
        distinct=len(set(digests)),
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        fps=24,
        seconds=expected / 24,
        audio=audio,
    )
    if path.stem != "compare":
        qa = path.with_suffix(".qa.json")
        subprocess.run(
            [
                sys.executable,
                str(
                    ROOT.parent
                    / "skills/post-production/export-delivery-spec/scripts/film_qa.py"
                ),
                str(path),
                "--expect",
                str(expected / 24),
                "--out",
                str(qa),
            ]
            + ([] if audio else ["--no-audio"]),
            check=True,
        )
        row.update(json.loads(path.with_suffix(".json").read_text()))
        row["qa"] = str(qa)
    return row


def verify_library():
    names = set()
    counts = Counter()
    for i in range(1, 21):
        folder = Path("batches") / f"{i:02}"
        records = json.loads((folder / "manifest.json").read_text())
        for r in records:
            assert (r["group"], r["name"]) not in names
            names.add((r["group"], r["name"]))
            counts[r["group"]] += 1
            assert r["id"] == f"MV2-{len(names):03}"
            assert (
                hashlib.sha256(Path(r["path"]).read_bytes()).hexdigest() == r["sha256"]
            )
    assert counts == dict(daily=100, combat=150, social=100, face=80, special=70)


if __name__ == "__main__":
    verify_library()
    files = sorted(Path("evidence").glob("*.mp4"))
    assert len(files) == 12
    report = [inspect(f) for f in files]
    Path("evidence/videos.json").write_text(json.dumps(report, indent=2) + "\n")
