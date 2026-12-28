"""AAC dry-run and sample-accurate cue checks. Optionally inspect delivered MP4s."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy import signal
from scipy.io import wavfile

from motion.acting import contacts, HITS, START
from sound import HERE, RATE, meter, TEXT


def samples(path):
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-f", "f32le", "-"]
    )
    return np.frombuffer(data, "<f4").reshape(-1, 2).astype("d")


def audit(n, movie=None):
    base = HERE / f"test-{n:02}"
    cue = json.loads(base.with_suffix(".json").read_text())
    path = base.with_suffix(".wav")
    rate, pcm = wavfile.read(path)
    assert cue["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert rate == RATE and pcm.shape == (RATE * cue["seconds"], 2)
    assert not (np.abs(pcm.astype(int)) >= 32767).any()
    with tempfile.TemporaryDirectory(dir=HERE) as d:
        if not movie:
            movie = Path(d) / "dryrun.m4a"
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    str(path),
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    str(movie),
                ],
                check=True,
            )
        meta = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-of",
                    "json",
                    "-show_streams",
                    "-select_streams",
                    "a:0",
                    str(movie),
                ]
            )
        )["streams"][0]
        assert int(meta["sample_rate"]) == RATE and meta["channels"] == 2
        assert meta["codec_name"] == "aac"
        assert abs(float(meta["duration"]) - cue["seconds"]) < 1 / 24
        assert abs(float(meta["start_time"])) < 1 / 24
        x = samples(movie)
        # AAC decoders may return up to one trailing padded packet.
        assert len(pcm) <= len(x) < len(pcm) + 1024
        x = x[: len(pcm)]
    level, tp = meter(x)
    assert abs(level + 14) < 0.7 and tp <= -1, (n, level, tp)
    mono = x.mean(axis=1)
    corr = signal.correlate(mono, pcm.mean(axis=1))
    offset = int(corr.argmax() + 1 - len(pcm))
    assert abs(offset) <= 2
    info = dict(
        test=n,
        codec=meta["codec_name"],
        duration=float(meta["duration"]),
        integrated_lufs=level,
        true_peak_dbtp=tp,
        wav_offset_samples=offset,
    )
    if n < 3:
        expected = [round(t * RATE) for t, _, _ in contacts(n)]
        actual = [a["sample"] for a in cue["cues"] if a["cue"].startswith("heel_")]
        assert actual == expected
        info["heel_contacts"] = len(actual)
    elif n == 3:
        vi = json.loads((HERE / "vi.json").read_text())
        assert vi["text"] == TEXT and vi["start"] == START
        assert all(0 <= t <= vi["seconds"] for t, _ in vi["phones"])
        assert all(t <= u for (t, _), (u, _) in zip(vi["phones"], vi["phones"][1:]))
        rate, voice = wavfile.read(HERE / "vi.wav")
        assert rate == RATE
        pos = int(signal.correlate(mono, voice, mode="valid").argmax())
        assert abs(pos - round(START * RATE)) <= 4
        info["dry_voice_offset_samples"] = pos
        info["phones"] = len(vi["phones"])
    else:
        expected = [round(t * RATE) for t in HITS[n]]
        actual = [a["sample"] for a in cue["cues"] if a["cue"] == "bronze_on_wood"]
        assert actual == expected
        info["hits"] = len(actual)
    return info


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("movies", nargs="*", type=Path)
    args = p.parse_args()
    if len(args.movies) not in (0, 5):
        p.error("supply either zero paths or five MP4s in test order")
    rows = [audit(n, args.movies[n - 1] if args.movies else None) for n in range(1, 6)]
    print(
        json.dumps(
            dict(mode="delivery" if args.movies else "AAC 192k dry run", results=rows),
            indent=1,
        )
    )
