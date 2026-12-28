"""Quantify contact and speech timing separately from visual approval."""

from pathlib import Path
from scipy.signal import correlate
import subprocess, json, numpy as np
from film import design
from rig import J, point, solve
from speech import lips


def decoded(f):
    return np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(f),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-f",
                "f32le",
                "-",
            ]
        ),
        dtype="f",
    )


def evaluate():
    sound = decoded("evidence/vi.wav")
    film = decoded("evidence/test-05.mp4")
    delay = int(correlate(film, sound, mode="valid").argmax())
    assert abs(delay / 16000 - 1.65) < 1 / 24
    evt = json.loads(Path("evidence/vi.json").read_text())["phones"]
    closed = [a for a, b in evt if b in ("m", "p", "b")]
    assert all(lips(evt, a)["jaw"] == 0 for a in closed)
    data = dict(
        delay_s=delay / 16000,
        expected_s=1.65,
        phoneme_events=len(evt),
        bilabial_onsets=closed,
    )
    tracks = {}
    for n in range(1, 11):
        error = 0
        anchors = []
        contact = []
        for frame in range(240):
            c = design(n, frame / 24, evt)
            t = solve(c)
            pair = []
            for side in "lr":
                key = side + "-ankle"
                p = point(t[key], J[key])
                pair.append(p)
                error = max(error, float(np.linalg.norm(p - c[side + "-foot"])))
            anchors.append(pair)
        assert error < 0.002
        shifts = np.linalg.norm(np.diff(anchors, axis=0), axis=-1)
        if n == 3:
            shifts = np.delete(shifts, 119, axis=0)
        tracks[n] = dict(
            max_ankle_error_mm=round(error * 1000, 5),
            both_feet_moving_intervals=int((shifts.min(axis=1) > 0.002).sum()),
        )
    data["clips"] = tracks
    Path("evidence/timing.json").write_text(json.dumps(data, indent=1) + "\n")


if __name__ == "__main__":
    evaluate()
