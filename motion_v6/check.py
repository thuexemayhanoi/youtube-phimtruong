#!/usr/bin/env python3
"""Look for faults in a finished film, not in the numbers that made it:

    python3 motion_v6/check.py phim.mp4 [--work ~/.cache/motion_v6/work]

Reads the MP4 back (and its .qa.json for which shot is where) and measures: frozen
pictures, the red sash going on and off, folds that do not live, boots that slide once
the camera's own movement is taken out, footsteps that are heard at another moment than
they are seen. What cannot be seen is listed as not measured, never as good.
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

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from living import measure  # noqa: E402


SOLE = dict(lift=6, box=16)  # a boot is looked for by its sole: the creases at the ankle sink while the foot comes down flat, and that is no slip


def read(path, a, n, size=(1280, 720)):
    w, h = size
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"select=between(n\\,{a}\\,{a + n - 1}),scale={w}:{h}:flags=area", "-fps_mode", "passthrough", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def hear(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32), sr


def shown(note, W, H):
    """From the picture as staged (1280x704) to the film: enlarged to its height, a strip
    cut off on either side. -> scale, pixels cut off on the left"""
    w, h = note["lens"]["size"]
    k = H / h
    return k, (round(w * k) - W) // 2


def in_film(p, note, W, H):
    k, x0 = shown(note, W, H)
    return np.asarray(p, float) * k - [x0, 0]


def ground(note, W, H):
    """floor(i, j, xy): the place on the floor seen at xy in picture i, looked for in
    picture j. Lens and camera path as the engine wrote them down."""
    L, cam = note["lens"], np.array(note["camera"])
    (k, x0), (c, s) = shown(note, W, H), L["turn"]

    def floor(i, j, xy):
        u, v = (xy[0] + x0) / k, xy[1] / k
        q = -L["f"] * (0 - cam[i][1]) / (v - L["v0"])
        side = (u - L["u0"]) * q / L["f"]
        x, z = side * c + q * s + cam[i][0], -side * s + q * c + cam[i][2]
        x, y, z = np.array([x, 0, z]) - cam[j]
        q = x * s + z * c
        return (L["u0"] + L["f"] * (x * c - z * s) / q) * k - x0, (L["v0"] - L["f"] * y / q) * k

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
    k, cut = shown(note, v.shape[2], v.shape[1])
    out = np.full(len(v), np.nan)
    for i, f in enumerate(v):
        if "belt" in note:
            (x0, y0), (x1, y1) = in_film(np.reshape(note["belt"][i], (2, 2)), note, v.shape[2], v.shape[1])
            r = f[max(0, int(y0) + 2):int(y1) - 2, max(0, int(x0)):int(x1)].reshape(-1, 3).astype(np.float32)
            if len(r):
                out[i] = np.percentile(r[:, 0], 75)
            continue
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
        r = f[max(0, int(y0 * k)):int(y1 * k), max(0, int(x0 * k) - cut):max(0, int(x1 * k) - cut)].reshape(-1, 3).astype(np.float32)
        red = r[r[:, 0] > 1.9 * np.maximum(r[:, 1], r[:, 2]) + 3]
        if len(red) > 0.05 * len(r):
            out[i] = np.percentile(red[:, 0], 75)
        elif len(r):
            out[i] = np.percentile(r[:, 0], 90)  # nearly gone: that, too, is an answer
    return out


def specks(v, least=6):
    """Pictures with black dots in what is bright all round: numbers that ran over their end
    and began again at 0. -> [(picture, how many)]"""
    out = []
    for i, f in enumerate(v):
        top = f.max(2)
        _, lab, st, _ = cv2.connectedComponentsWithStats((top < 20).astype(np.uint8), connectivity=8)
        n = int((((st[:, 4] < 80) & (np.arange(len(st)) > 0))[lab] & (cv2.medianBlur(top, 7) > 110) & (cv2.boxFilter((top < 90).astype(np.float32), -1, (15, 15)) < 0.20)).sum())
        # A mouth or a sleeve is one large dark, and between the hairs of a white beard one sees the robe: much dark all round.
        if n >= least:
            out.append((i, n))
    return out


def blinks(x, within=3, twice=1.8):
    """Pictures where a brightness doubles or halves within `within` pictures."""
    ok = np.flatnonzero(np.isfinite(x))
    if len(ok) < 5:
        return []
    y = np.log(np.maximum(np.interp(np.arange(len(x)), ok, x[ok]), 6.0))
    d = np.abs(y[within:] - y[:-within])
    return [int(i) + within for i in np.flatnonzero(d > np.log(twice))]


def _rise(x, sr):
    """How suddenly it gets louder, 200 times a second: a footstep is a jump."""
    from scipy.signal import butter, sosfiltfilt

    y = sosfiltfilt(butter(3, [180, 1900], "bandpass", fs=sr, output="sos"), x)
    k = sr // 200  # 5 ms
    e = np.sqrt(np.add.reduceat(y ** 2, np.arange(0, len(y) - k, k)) / k) + 1e-7
    rise = np.maximum(0, np.diff(np.log(e), prepend=np.log(e[0])))
    return np.convolve(rise, np.ones(3), "same")


def steps_heard(x, sr, down, near=0.15):
    """For every step that is seen: when is the nearest knock heard, and how clearly?"""
    rise, out = _rise(x, sr), []
    for t in down:
        a, b = max(0, int((t - near) * 200)), int((t + near) * 200) + 1
        # A boot knocks twice, heel and then ball: the first clear knock is the one.
        i = a + int(np.argmax(rise[a:b] >= 0.6 * rise[a:b].max()))
        while i + 1 < b and rise[i + 1] > rise[i]:
            i += 1
        out.append(dict(seen=round(t, 3), heard=round(i / 200, 3), frames30=round((i / 200 - t) * 30, 2), clear=round(float(rise[i] / (np.median(rise[max(0, a - 200):b + 200]) + 0.05)), 1)))
    return out


def walk_heard(x, sr, down, far=0.35):
    """The whole row of steps against the whole row of sounds. One step alone cannot
    tell a late sound from some other noise; five of them together can.
    -> dict(frames30: how late, sure: how far the best fit stands out)"""
    if len(down) < 3:
        return dict(frames30=None, sure=0.0)
    rise, lags = _rise(x, sr), np.arange(round(-far * 200), round(far * 200) + 1)
    at = np.round(np.asarray(down) * 200).astype(int)
    fit = np.array([rise[np.clip(at + k, 0, len(rise) - 1)].mean() for k in lags])
    best, rest = int(fit.argmax()), np.median(fit)
    return dict(frames30=round(float(lags[best] / 200 * 30), 2), sure=round(float((fit[best] - rest) / (1.4826 * np.median(np.abs(fit - rest)) + 1e-6)), 1))


def flat(foot):
    """Heel and ball down together: only then does all of a boot stand still."""
    return np.array(foot["heel_on"], bool) & np.array(foot["ball_on"], bool)


LEAST = 2.0  # pixels of a picture 512 high from one end of a slide to the other: more is a fault


def outline(path, note, W, H):
    """His outline as the engine cut him out, below the hem, brought to the film. -> who(i) or None"""
    if not path.exists():
        return None
    q = np.load(path)
    low, top = q["who"], int(q["top"])
    w, h = note["lens"]["size"]
    k, x0 = shown(note, W, H)

    def who(i):
        a = np.zeros((h // 2, w // 2), np.float32)
        a[top:] = low[i] / 255
        return cv2.resize(a, (round(w * k), H), interpolation=cv2.INTER_LINEAR)[:, x0:x0 + W]

    return who


SIDE = dict(l="trái", r="phải")


def check(film, work):
    """faults: seen and wrong. blind: not seen, so nobody may call it good."""
    qa = json.loads(film.with_suffix(".qa.json").read_text())
    x, sr = hear(film)
    out, at = dict(file=film.name, shots=[], faults=[], blind=[]), 0
    bad, blind = out["faults"].append, out["blind"].append
    for s in qa["shots"]:
        n = round(s["seconds"] * 24)
        v = read(film, at, n)
        r = dict(id=s["id"], frames=len(v), frozen=measure.stuck(v))
        if len(v) != n:
            bad(f"{s['id']}: thiếu khung {len(v)}/{n}")
        if r["frozen"]:
            bad(f"{s['id']}: hình đứng ở khung {r['frozen'][:6]}")
        r["specks"] = specks(v)
        if r["specks"]:
            bad(f"{s['id']}: chấm đen trên nền sáng ở khung {[q[0] for q in r['specks']][:6]}")
        cloth = s.get("cloth")
        if not isinstance(cloth, dict):  # of a walk only the swing of the hem is noted, for the sound
            blind(f"{s['id']}: nếp vải" + (" (cảnh đi, phải xem bằng mắt)" if s.get("kind") == "walk" else ""))
        if isinstance(cloth, dict):  # measured while the shot was made: the film alone does not say where the robe is
            r["cloth"] = cloth
            if cloth.get("folds") is None:
                blind(f"{s['id']}: nếp vải")
            elif cloth["folds"] < 15:  # V5's robe, one picture sliding about, stays below 12
                bad(f"{s['id']}: nếp áo gần như không đổi ({cloth['folds']})")
        feet = work / "shots" / f"{s.get('key')}.feet.json"
        if s.get("kind") == "walk" and not feet.exists():
            blind(f"{s['id']}: trượt chân, đai lưng và tiếng chân (thiếu {feet.name})")
        if feet.exists():
            note = json.loads(feet.read_text())
            floor = ground(note, v.shape[2], v.shape[1])
            red = sash(v, note)
            r["sash"], r["sash_blinks"] = [None if np.isnan(q) else round(float(q)) for q in red], blinks(red)
            if np.isfinite(red).sum() < 0.5 * len(red):
                blind(f"{s['id']}: đai lưng ở {int(np.isnan(red).sum())}/{len(red)} khung")
            if r["sash_blinks"]:
                bad(f"{s['id']}: đai đỏ sáng tối đột ngột ở khung {r['sash_blinks'][:6]}")
            r["slip"] = {}
            who = outline(feet.with_name(feet.name.replace(".feet.json", ".who.npz")), note, v.shape[2], v.shape[1])
            if who is None:
                blind(f"{s['id']}: trượt chân đo khi không có viền người, thảm đứng yên cạnh ủng có thể bị nhận là ủng")
            for side in "lr":
                r["slip"][side] = []
                spot, on = standing(note[side])
                spot = in_film(spot, note, v.shape[2], v.shape[1])
                both = flat(note[side])
                both[len(v):] = on[len(v):] = False  # a film cut short has no such pictures
                for q in measure.tracked_slip(v, spot, floor, both, who=who, **SOLE):
                    r["slip"][side].append(q)
                    where = f"{s['id']}: chân {SIDE[side]} ở khung {q['a']}–{q['b'] - 1}"
                    if q["px"] is not None and q["px"] > LEAST:
                        bad(where + f" trượt {q['px']} px (tính ở khung cao 512; trên phim {q['px'] * v.shape[1] / 512:.1f} px)")
                    if q["px"] is not None and q.get("floor") is None and who is not None:
                        blind(where + ": không bám được mặt sàn cạnh ủng, chỉ so với đường máy quay đã tính")
                    # What was not seen is said, also beside a good number: that is where a slide would hide.
                    if q["px"] is None or q["lost"]:
                        lost = ", ".join(f"{a}–{b - 1}" if b - a > 1 else str(a) for a, b in q["lost"])
                        blind(where + f": không đo được khung {lost}" + (f" ({q['why']})" if q.get("why") else "") + (f", có thể đã trượt {q['elsewhere']} px" if "elsewhere" in q else ""))
                rolls = on.copy()
                for a, b in measure.runs(both, 3):
                    rolls[a:b] = False
                if rolls.any():
                    lost = ", ".join(f"{a}–{b - 1}" if b - a > 1 else str(a) for a, b in measure.runs(rolls, 1))
                    blind(f"{s['id']}: chân {SIDE[side]} ở khung {lost} chỉ chạm bằng gót hoặc mũi, ủng đang lăn nên không đo trượt")
            down = sorted(at / 24 + t for side in "lr" for t in note[side]["lands"])
            r["steps"], r["walk"] = steps_heard(x, sr, down), walk_heard(x, sr, down)
            if down and r["walk"]["sure"] < 5.5:
                blind(f"{s['id']}: không nghe ra tiếng chân trong bản trộn")
            elif down and abs(r["walk"]["frames30"]) > 2:
                bad(f"{s['id']}: tiếng chân lệch {r['walk']['frames30']} khung so với hình")
            for q in r["steps"]:
                # Under music one step cannot be timed by itself: of S04's five, all put where the
                # heel lands, one was read 4 pictures early. Shifted as a whole, the row is read right.
                if abs(q["frames30"]) > 2 and q["clear"] > 3:
                    blind(f"{s['id']}: tiếng chân ở giây {q['seen']} nghi lệch {q['frames30']} khung, cần nghe lại bằng tai")
                elif q["clear"] <= 2:
                    blind(f"{s['id']}: tiếng chân ở giây {q['seen']} chìm trong tiếng nền")
        out["shots"].append(r)
        at += n
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("film")
    p.add_argument("--work", default=str(Path(os.environ.get("V6_HOME", Path.home() / ".cache" / "motion_v6")) / "work"))
    a = p.parse_args()
    f = Path(a.film)
    m = check(f, Path(a.work))
    f.with_suffix(".check.json").write_text(json.dumps(m, ensure_ascii=False, indent=1))
    for s in m["shots"]:
        print(json.dumps(s, ensure_ascii=False))
    if m["faults"]:
        print("LỖI: " + "; ".join(m["faults"]))
    if m["blind"]:
        print("CHƯA ĐO ĐƯỢC: " + "; ".join(m["blind"]))
    if not m["faults"] and not m["blind"]:
        print("Không thấy lỗi kỹ thuật.")
