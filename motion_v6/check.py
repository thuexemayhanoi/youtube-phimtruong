#!/usr/bin/env python3
"""Look for faults in a finished film, not in the numbers that made it:

    python3 motion_v6/check.py phim.mp4 [--work ~/.cache/motion_v6/work]

Reads the MP4 back (and its .qa.json for which shot is where) and measures: frozen
pictures, sudden flashes, folds that do not live, boots that slide once the camera's
own movement is taken out, footsteps that are heard at another moment than they are
seen. What cannot be seen is written down as not measurable, never as good.
It finds technical faults only. Whether the acting is any good is for eyes to say."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENV = Path(os.environ.get("V5_HOME", Path.home() / ".cache" / "motion_v5")) / "venv"
if __name__ == "__main__" and Path(sys.prefix) != VENV and (VENV / "bin" / "python").exists():
    os.execv(VENV / "bin" / "python", [str(VENV / "bin" / "python"), "-W", "ignore", *sys.argv])
for p in (str(HERE), str(HERE.parent / "motion_v5")):
    if p not in sys.path:
        sys.path.append(p)

import numpy as np  # noqa: E402

from living import measure  # noqa: E402


def read(path, a, n, size=(1280, 720)):
    w, h = size
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"select=between(n\\,{a}\\,{a + n - 1}),scale={w}:{h}:flags=area", "-fps_mode", "passthrough", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def hear(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32), sr


def ground(note, W, H):
    """floor(i, j, xy): the place on the floor seen at xy in picture i, looked for in
    picture j. Lens and camera path as the engine wrote them down."""
    L, cam = note["lens"], np.array(note["camera"])
    kx, ky, (c, s) = W / L["size"][0], H / L["size"][1], L["turn"]

    def floor(i, j, xy):
        u, v = xy[0] / kx, xy[1] / ky
        q = -L["f"] * (0 - cam[i][1]) / (v - L["v0"])
        side = (u - L["u0"]) * q / L["f"]
        x, z = side * c + q * s + cam[i][0], -side * s + q * c + cam[i][2]
        x, y, z = np.array([x, 0, z]) - cam[j]
        q = x * s + z * c
        return (L["u0"] + L["f"] * (x * c - z * s) / q) * kx, (L["v0"] - L["f"] * y / q) * ky

    return floor


def standing(foot):
    """The point he stands on, in the picture: the heel until the ball is down too."""
    heel, ball = np.array(foot["heel_px"], float), np.array(foot["ball_px"], float)
    on = np.array(foot["ball_on"], bool)
    return np.where(on[:, None], ball, heel), np.array(foot["heel_on"], bool) | on


def sash(v, note):
    """Brightness of the red sash, picture by picture, looked for where a man standing
    on those feet has his waist. V5's went from bright to nearly black in two pictures."""
    L, cam = note["lens"], np.array(note["camera"])
    kx, ky = v.shape[2] / L["size"][0], v.shape[1] / L["size"][1]
    out = np.full(len(v), np.nan)
    for i, f in enumerate(v):
        at = []
        for foot in (note["l"], note["r"]):
            spot, on = standing(foot)
            if on[i]:
                at.append((spot[i][0], L["f"] * cam[i][1] / (spot[i][1] - L["v0"])))
        if not at:
            continue
        u, q = np.mean(at, 0)
        px = L["f"] / q
        y0, y1 = (L["v0"] - px * (h - cam[i][1]) for h in (1.10, 0.88))
        x0, x1 = u - 0.22 * px, u + 0.22 * px
        r = f[max(0, int(y0 * ky)):int(y1 * ky), max(0, int(x0 * kx)):int(x1 * kx)].reshape(-1, 3).astype(np.float32)
        red = r[r[:, 0] > 1.9 * np.maximum(r[:, 1], r[:, 2]) + 3]
        if len(red) > 0.05 * len(r):
            out[i] = np.percentile(red[:, 0], 75)
        elif len(r):
            out[i] = np.percentile(r[:, 0], 90)  # nearly gone: that, too, is an answer
    return out


def blinks(x, within=3, twice=1.8):
    """Pictures where a brightness doubles or halves within `within` pictures."""
    ok = np.flatnonzero(np.isfinite(x))
    if len(ok) < 5:
        return []
    y = np.log(np.maximum(np.interp(np.arange(len(x)), ok, x[ok]), 6.0))
    d = np.abs(y[within:] - y[:-within])
    return [int(i) + within for i in np.flatnonzero(d > np.log(twice))]


def steps_heard(x, sr, down, near=0.15):
    """For every step that is seen: when is the nearest knock heard, and how clearly?"""
    from scipy.signal import butter, sosfiltfilt

    y = sosfiltfilt(butter(3, [180, 1900], "bandpass", fs=sr, output="sos"), x)
    k = sr // 200  # 5 ms
    e = np.sqrt(np.add.reduceat(y ** 2, np.arange(0, len(y) - k, k)) / k) + 1e-7
    rise = np.maximum(0, np.diff(np.log(e), prepend=np.log(e[0])))
    rise = np.convolve(rise, np.ones(3), "same")
    out = []
    for t in down:
        a, b = max(0, int((t - near) * 200)), int((t + near) * 200) + 1
        i = a + int(np.argmax(rise[a:b]))
        out.append(dict(seen=round(t, 3), heard=round(i / 200, 3), frames30=round((i / 200 - t) * 30, 2), clear=round(float(rise[i] / (np.median(rise[max(0, a - 200):b + 200]) + 0.05)), 1)))
    return out


def check(film, work):
    qa = json.loads(film.with_suffix(".qa.json").read_text())
    x, sr = hear(film)
    out, at = dict(file=film.name, shots=[], faults=[]), 0
    for s in qa["shots"]:
        n = round(s["seconds"] * 24)
        v = read(film, at, n)
        r = dict(id=s["id"], frames=len(v), frozen=measure.stuck(v))
        if len(v) != n:
            out["faults"].append(f"{s['id']}: thiếu khung {len(v)}/{n}")
        if r["frozen"]:
            out["faults"].append(f"{s['id']}: hình đứng ở khung {r['frozen'][:6]}")
        feet = work / "shots" / f"{s['key']}.feet.json"
        if feet.exists():
            note = json.loads(feet.read_text())
            floor = ground(note, v.shape[2], v.shape[1])
            red = sash(v, note)
            r["sash"], r["sash_blinks"] = [None if np.isnan(q) else round(float(q)) for q in red], blinks(red)
            if r["sash_blinks"]:
                out["faults"].append(f"{s['id']}: đai đỏ sáng tối đột ngột ở khung {r['sash_blinks'][:6]}")
            r["slip"] = {}
            for side in "lr":
                k = np.array([v.shape[2] / note["lens"]["size"][0], v.shape[1] / note["lens"]["size"][1]])
                spot, on = standing(note[side])
                r["slip"][side] = measure.tracked_slip(v, spot * k, floor, on)
                for q in r["slip"][side]:
                    if q["px"] is not None and q["sure"] >= 0.55 and q["px"] > 2.0:
                        out["faults"].append(f"{s['id']}: chân {'trái' if side == 'l' else 'phải'} trượt {q['px']} px ở khung {q['a']}–{q['b']}")
            r["steps"] = steps_heard(x, sr, sorted(at / 24 + t for side in "lr" for t in note[side]["lands"]))
            for q in r["steps"]:
                if abs(q["frames30"]) > 2 and q["clear"] > 3:
                    out["faults"].append(f"{s['id']}: tiếng chân lệch {q['frames30']} khung ở giây {q['seen']}")
        out["shots"].append(r)
        at += n
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("film")
    p.add_argument("--work", default=str(Path.home() / ".cache" / "motion_v6" / "work"))
    a = p.parse_args()
    f = Path(a.film)
    m = check(f, Path(a.work))
    f.with_suffix(".check.json").write_text(json.dumps(m, ensure_ascii=False, indent=1))
    for s in m["shots"]:
        print(json.dumps(s, ensure_ascii=False))
    print("LỖI: " + "; ".join(m["faults"]) if m["faults"] else "Không thấy lỗi kỹ thuật.")
