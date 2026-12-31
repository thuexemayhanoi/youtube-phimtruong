#!/usr/bin/env python3
"""Look for faults in a finished film, not in the numbers that made it:

    python3 motion_v6/check.py phim.mp4 [--work ~/.cache/motion_v6/work]

Reads the MP4 back (and its .qa.json for which shot is where) and measures: frozen
pictures, jerks, black or white pictures, black dots, the red sash going on and off, folds
that do not live, boots that slide once the camera's own movement is taken out, footsteps
that are heard at another moment than they are seen. What cannot be seen is listed as not
measured, never as good. It finds technical faults only. Whether the acting is any good is
for eyes to say. Ends with 0 when no fault was found, 1 when there are some, 2 when it was
called wrongly (something not measured is no fault, but it is said)."""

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


def frames(path, a, n, size=(1280, 720)):
    """Pictures a to a + n of a film, one after the other."""
    w, h = size
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"select=between(n\\,{a}\\,{a + n - 1}),scale={w}:{h}:flags=area", "-fps_mode", "passthrough", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    try:
        for _ in range(n):
            f = q.stdout.read(h * w * 3)
            if len(f) < h * w * 3:
                break
            yield np.frombuffer(f, np.uint8).reshape(h, w, 3)
    finally:
        q.stdout.close()
        q.wait()
    if q.returncode > 0:
        raise subprocess.CalledProcessError(q.returncode, "ffmpeg")


def read(path, a, n, size=(1280, 720)):
    """The same all at once, straight into their place: held twice, a shot of five seconds took
    close to a gigabyte."""
    out, k = np.empty((n, size[1], size[0], 3), np.uint8), 0
    for k, f in enumerate(frames(path, a, n, size), 1):
        out[k - 1] = f
    return out[:k]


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


STRIPS = 6


def _waist(f, i, note):
    """The sash in a note of before "belt" was written down: one figure, the red of what is at waist
    height over his feet. That box is too loose to be cut into strips, so half a shadow stays unseen."""
    L, cam = note["lens"], np.array(note["camera"])
    k, cut = shown(note, f.shape[1], f.shape[0])
    at = [(spot[i][0], L["f"] * cam[i][1] / (spot[i][1] - L["v0"])) for spot, on in map(standing, (note["l"], note["r"])) if on[i]]
    if not at:
        return np.nan
    u, q = np.mean(at, 0)
    px = L["f"] / q
    y0, y1, x0, x1 = (max(0, int(e)) for e in (*(k * (L["v0"] - px * (h - cam[i][1])) for h in (1.10, 0.88)), k * (u - 0.22 * px) - cut, k * (u + 0.22 * px) - cut))
    r = f[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    red = r[r[:, 0] > 1.9 * np.maximum(r[:, 1], r[:, 2]) + 3]
    if len(red) > 0.05 * len(r):
        return np.percentile(red[:, 0], 75)
    return np.percentile(r[:, 0], 90) if len(r) else np.nan  # nearly gone: that, too, is an answer


def sash(v, note):
    """Brightness of the red sash in STRIPS upright strips, picture by picture, where the engine
    drew it. One figure for all of it hid the fault this engine really had: the arm's shadow over
    half of the sash for two pictures. -> (n, STRIPS); nan where a sleeve is before it. Gone black,
    though, is an answer. An old note without "belt": (n, 1)."""
    if "belt" not in note:
        return np.array([[_waist(f, i, note)] for i, f in enumerate(v)])
    out = np.full((len(v), STRIPS), np.nan)
    for i, f in enumerate(v):
        (x0, y0), (x1, y1) = in_film(np.reshape(note["belt"][i], (2, 2)), note, v.shape[2], v.shape[1])
        high = (y1 - y0) / 5  # neither the robe above it nor the one below
        r = f[max(0, int(y0 + high)):max(0, int(y1 - high)), max(0, int(x0)):max(0, int(x1))].astype(np.float32)
        if len(r) < 3 or r.shape[1] < 2 * STRIPS:
            continue
        for j, q in enumerate(np.array_split(r, STRIPS, axis=1)):
            other = (q[..., 1:].max(2) > 0.75 * q[..., 0]) & (q.max(2) > 18)  # light, and not red
            if other.mean() < 0.3:
                out[i, j] = np.median(q[~other][:, 0])
    return out


def specks(v, low=60, rim=140, most=110):
    """Pictures with dark dots in what is bright all round: numbers that ran over their end and
    began again at 0. Every colour runs over by itself: over a dark-haired man's skin the dot is
    bright green. A dot is at most `most` pixels, and what lies two pixels round it is bright and
    more than three times as light: blue goes down to 50 between the hairs of a white beard, too.
    Black in all colours is no colour of skin: such a dot is found on a cheek of middling
    brightness, too, where the first rule sees nothing. -> [(picture, how many)]"""
    out = []
    for i, f in enumerate(v):
        n, top = 0, f.max(2)
        black = (top < 20).astype(np.uint8)
        if black.any():
            _, lab, st, _ = cv2.connectedComponentsWithStats(black, connectivity=8)
            small = ((st[:, 4] < 80) & (np.arange(len(st)) > 0))[lab]
            # A mouth or a sleeve is one large dark, and between the hairs of a white beard one sees the robe: much dark all round.
            k = int((small & (cv2.medianBlur(top, 7) > 110) & (cv2.boxFilter((top < 90).astype(np.float32), -1, (15, 15)) < 0.20)).sum())
            n = k if k >= 6 else 0
        for g in cv2.split(f):
            dark = ((g < low) & (cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8)) > rim)).astype(np.uint8)
            _, lab, st, _ = cv2.connectedComponentsWithStats(dark, connectivity=8)
            for q in np.flatnonzero(st[:, 4] <= most):
                x, y, w, h = st[q, :4]
                at = slice(max(0, y - 2), y + h + 2), slice(max(0, x - 2), x + w + 2)
                on = (lab[at] == q).astype(np.uint8)
                edge = np.percentile(g[at][cv2.dilate(on, np.ones((5, 5), np.uint8)) > on], 10)
                n += edge > rim and g[at][on > 0].min() < 0.3 * edge
        if n:
            out.append((i, int(n)))
    return out


def blinks(x, back=1.35, stays=1.75, whole=1.55):
    """Pictures in which half of the sash goes dark or light with no reason: `back` times and
    returning within three pictures, or `stays` times within two; `whole` times is enough when it is
    all of it. x: (n,) or (n, strips); half is half of the strips, side by side, all the same way.
    S04 as it is now has 1.18, 1.45 and 1.34 at most; V5's blink 2.3 and 1.8, S04 of before 2.0 to 2.2 and 1.6 to 1.8."""
    x = np.asarray(x, float)
    y = np.log((x[:, None] if x.ndim == 1 else x) + 8)  # 8: in the black a level or two is nothing
    n, k = y.shape
    half, came, went = max(1, k // 2), np.zeros((n, k)), np.zeros((n, k))
    went[2:] = np.nan_to_num(y[2:] - y[:-2])
    for i in range(1, n - 1):
        for q in range(k):
            a, b = (z[np.isfinite(z)] for z in (y[max(0, i - 3):i, q], y[i + 1:i + 4, q]))
            if len(a) and len(b) and np.isfinite(y[i, q]):
                dark, light = min(a.max(), b.max()) - y[i, q], y[i, q] - max(a.min(), b.min())
                came[i, q] = -dark if dark > max(light, 0) else max(light, 0)
    both = lambda d: np.max([np.maximum(d[:, q:q + half].min(1), (-d[:, q:q + half]).min(1)) for q in range(k - half + 1)], 0)
    all_ = np.abs(np.median(went, 1)) > np.log(whole if k > 1 else stays)
    return [int(i) for i in np.flatnonzero((both(came) > np.log(back)) | (both(went) > np.log(stays)) | all_)]


LOOSE = dict(back=1.8, stays=1.8)  # for the one figure of an old note, which goes up and down 1.6 times by itself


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
ONLY_EYES = "biến dạng mặt và tay, nhấp nháy cục bộ (một mảng nhỏ sáng tối), râu tóc và mép viền, diễn xuất: phải xem bằng mắt"


def spans(on):
    """Pictures as one says them: '3–7, 12'."""
    return ", ".join(f"{a}–{b - 1}" if b - a > 1 else str(a) for a, b in measure.runs(on, 1))


def listed(pictures, n=6):
    """The first few of a list of pictures, and how many more there are."""
    return f"{list(pictures[:n])}" + (f" và {len(pictures) - n} khung nữa" if len(pictures) > n else "")


def whole_picture(s, v, who, lossless, bad, blind):
    """What needs no knowledge of the shot: frozen pictures, jerks, black ones, dots. Only for a man
    who stops dead while the hall goes on his outline is needed; that of a close shot is kept
    small, and he is looked at in the shot as it was drawn: compressed he is hardly more alive than grain."""
    r = dict(frozen=measure.stuck(v, who), leaps=measure.leaps(v), specks=specks(v))
    small = lossless.with_suffix(".him.npz")
    if who is None and small.exists() and lossless.exists():
        him = np.load(small)["him"]
        r["frozen"] = sorted({*r["frozen"], *measure.stuck(frames(lossless, 0, min(len(v), len(him))), lambda i: (him[i] / 255).astype(np.float32), close=True)})
    elif who is None:
        blind(f"{s['id']}: người đứng hình trong lúc nền vẫn chạy (không có viền người của cảnh này)")
    if r["frozen"]:
        bad(f"{s['id']}: hình đứng ở khung {listed(r['frozen'])}")
    says = dict(odd="ảnh lạc chỗ, khác hẳn cả hai ảnh bên cạnh, ở khung", jump="cả hình nhảy đột ngột ở khung", light="hình đen, trắng hoặc loé sáng ở khung")
    for k, what in says.items():
        if r["leaps"][k]:
            bad(f"{s['id']}: {what} {listed(r['leaps'][k])}")
    # The film's compression washes single dots away: of the 72 pictures that really had them it showed 2.
    if lossless.exists():
        r["specks"] = sorted({**dict(r["specks"]), **dict(specks(frames(lossless, 0, len(v))))}.items())
    else:
        blind(f"{s['id']}: chấm li ti và chấm lệch một màu, vì chỉ soi được phim đã nén (thiếu tệp gốc {lossless.name})")
    if r["specks"]:
        bad(f"{s['id']}: chấm đen hoặc chấm lạc màu trên nền sáng ở khung {listed([q[0] for q in r['specks']])}")
    return r


def folds(s, bad, blind):
    """Taken over from the making of the shot, where it was known what is robe: the film alone does
    not say. Living robes have 32 to 37, one picture of a robe that slides about 7 to 20; in its
    poorest second 21 to 29 against 7 to 14."""
    cloth = s.get("cloth")
    if not isinstance(cloth, dict) or cloth.get("folds") is None:  # of a walk only the swing of the hem is noted, for the sound
        blind(f"{s['id']}: nếp vải" + (" (cảnh đi, phải xem bằng mắt)" if s.get("kind") == "walk" else ""))
        return None
    if "lowest" not in cloth:  # as it was measured until now
        if cloth["folds"] < 15:
            bad(f"{s['id']}: nếp áo gần như không đổi ({cloth['folds']}, đo lúc dựng cảnh, không đo trên phim)")
        else:
            blind(f"{s['id']}: nếp vải (số {cloth['folds']} đo kiểu cũ lúc dựng cảnh, có thể tính cả tay và ánh đèn vào nếp; cần dựng lại cảnh hoặc xem bằng mắt)")
    elif cloth["folds"] < 20 or cloth["lowest"] < 17:
        bad(f"{s['id']}: nếp áo gần như không đổi (trung bình {cloth['folds']}, giây kém nhất {cloth['lowest']}; đo lúc dựng cảnh, không đo trên phim)")
    return cloth


def heads(s, note, bad, blind, much=0.15):
    """A second head beside his own: what the painter put above the shoulders away from the head that was
    staged, measured when the shot was made. S04 has 0.09 of a head at most, the T02 that had two
    up to 0.24."""
    two = note.get("second_head")
    if two is None:
        blind(f"{s['id']}: đầu thứ hai cạnh đầu thật (ghi chép cũ không đo)")
        return None
    hit = [i for i, q in enumerate(two) if q > much]
    if len(hit) > 1:
        bad(f"{s['id']}: có thêm một phần đầu bên cạnh đầu thật, tới {max(two):.0%} một cái đầu, ở khung {listed(hit)}")
    return max(two, default=0.0)


def soles_in(s, note, path, bad, blind):
    """Do his boots end inside the picture? The painter makes his legs longer than they were staged. Before a
    camera on a tripod that is a shot of the whole man, and then it is a fault."""
    if not path.exists():
        return None
    low = np.load(path)["who"]
    cut = [i for i, a in enumerate(low) if (a[-2:] > 128).any(0).sum() > 3]
    still = np.ptp(np.array(note["camera"], float), axis=0).max() < 1e-6
    if len(cut) > 1:
        (bad if still else blind)(f"{s['id']}: ủng bị mép dưới khung hình cắt mất ở khung {listed(cut)}")
    return cut


def slides(s, v, note, who, bad, blind, drawn=None):
    """Both boots, contact by contact. What was not seen is said, also beside a good number:
    that is where a slide would hide. drawn: the shot before it was compressed. The figure is good to a
    pixel or two (the same contact read 3.1 in the film and 1.4 in the shot, another 0.5 and 3.3), so
    both are measured: what slides in both is a fault, what slides in one is named, for eyes."""
    H, W = v.shape[1:3]
    floor, out = ground(note, W, H), {}
    if who is None:
        blind(f"{s['id']}: trượt chân đo khi không có viền người, thảm đứng yên cạnh ủng có thể bị nhận là ủng")
    for side in "lr":
        out[side] = []
        spot, on = standing(note[side])
        both = flat(note[side])
        both[len(v):] = on[len(v):] = False  # a film cut short has no such pictures
        look = lambda pics: measure.tracked_slip(pics, in_film(spot, note, W, H), floor, both, who=who, **SOLE)
        again = {q["a"]: q["px"] for q in look(drawn)} if drawn is not None and len(drawn) == len(v) else {}
        for q in look(v):
            out[side].append(q)
            where = f"{s['id']}: chân {SIDE[side]} ở khung {q['a']}–{q['b'] - 1}"
            if q["a"] in again:
                q["drawn_px"] = again[q["a"]]
            read = [p for p in (q["px"], q.get("drawn_px")) if p is not None]
            if read and min(read) > LEAST:
                bad(where + f" trượt {q['px'] or read[0]} px" + (f", đo trên cảnh gốc {q['drawn_px']} px" if q.get("drawn_px") else "") + f" (tính ở khung cao 512; trên phim {(q['px'] or read[0]) * H / 512:.1f} px)")
            elif read and max(read) > LEAST:
                blind(where + f": trượt {read[0]} px đo trên phim, {read[1]} px trên cảnh gốc chưa nén, chưa chắc là lỗi, phải xem bằng mắt")
            if q["px"] is not None and q.get("floor") is None and who is not None:
                blind(where + ": không bám được mặt sàn cạnh ủng, chỉ so với đường máy quay đã tính")
            if q["px"] is None or q["lost"]:
                lost, why = spans(np.isin(np.arange(q["b"]), [i for p in q["lost"] for i in range(*p)])), [q["why"]] if q.get("why") else []
                if q.get("off_floor") and q["px"] is not None:
                    why.append(f"mặt sàn cạnh ủng không bám được ở khung {spans(np.isin(np.arange(q['b']), q['off_floor']))}")
                blind(where + f": không đo được khung {lost}" + (f" ({'; '.join(why)})" if why else "") + (f", có thể đã trượt {q['elsewhere']} px" if "elsewhere" in q else ""))
        rolls, short = on & ~both, both.copy()
        for a, b in measure.runs(both, 3):
            short[a:b] = False
        if rolls.any():
            blind(f"{s['id']}: chân {SIDE[side]} ở khung {spans(rolls)} chỉ chạm bằng gót hoặc mũi, ủng đang lăn nên không đo trượt")
        if short.any():
            blind(f"{s['id']}: chân {SIDE[side]} ở khung {spans(short)} đặt cả bàn nhưng dưới 3 khung, quá ngắn để đo trượt")
        if not on.any():
            blind(f"{s['id']}: chân {SIDE[side]} không có lần chạm sàn nào được ghi, không đo trượt")
    return out


def steps(s, x, sr, down, bad, blind):
    """The sound of his steps against the picture. Under music one step cannot be timed by itself:
    of S04's five, all put where the heel lands, one was read 4 pictures early. Shifted as a whole,
    the row is read right. So one step is never a fault, but every one that is off or not clear is
    named: where a step was left out of the mix the next noise had 2.5 to 2.7, clear steps 4.9 to 5.7."""
    one, row = steps_heard(x, sr, down), walk_heard(x, sr, down)
    if not down:
        blind(f"{s['id']}: tiếng chân, vì không có lần đặt chân nào được ghi")
    elif len(down) < 3:
        blind(f"{s['id']}: chỉ có {len(down)} bước, quá ít để so cả hàng bước với tiếng")
    elif row["sure"] < 5.5:
        blind(f"{s['id']}: không nghe ra tiếng chân trong bản trộn")
    elif abs(row["frames30"]) > 2:
        bad(f"{s['id']}: tiếng chân lệch {row['frames30']} khung so với hình")
    for q in one:
        if q["clear"] <= 3:
            blind(f"{s['id']}: tiếng chân ở giây {q['seen']} không nghe rõ (có thể thiếu, muộn hoặc chìm trong tiếng nền), cần nghe lại bằng tai")
        elif abs(q["frames30"]) > 2:
            blind(f"{s['id']}: tiếng chân ở giây {q['seen']} nghi lệch {q['frames30']} khung, cần nghe lại bằng tai")
    return one, row


class Unreadable(Exception):
    """Nothing says which shot is where: that is no film without faults."""


def check(film, work):
    """faults: seen and wrong. blind: not seen, so nobody may call it good."""
    try:
        qa = json.loads(film.with_suffix(".qa.json").read_text())
        assert qa["shots"] and all(s["id"] and s["seconds"] > 0 for s in qa["shots"])
    except (ValueError, KeyError, TypeError, AssertionError) as e:
        raise Unreadable(f"{film.with_suffix('.qa.json').name} hỏng hoặc không ghi cảnh nào ({type(e).__name__})") from None
    x, sr = hear(film)
    out, at = dict(file=film.name, shots=[], faults=[], blind=[]), 0
    bad, blind = out["faults"].append, out["blind"].append
    for s in qa["shots"]:
        n = round(s["seconds"] * 24)
        v = read(film, at, n)
        r = dict(id=s["id"], frames=len(v))
        out["shots"].append(r)
        if len(v) != n:
            bad(f"{s['id']}: thiếu khung {len(v)}/{n}")
        if not len(v):
            at += n
            continue
        feet = work / "shots" / f"{s.get('key')}.feet.json"
        note = json.loads(feet.read_text()) if feet.exists() else None
        who = note and outline(feet.with_name(f"{s.get('key')}.who.npz"), note, v.shape[2], v.shape[1])
        r.update(whole_picture(s, v, who, work / "shots" / f"{s.get('key')}.mkv", bad, blind), cloth=folds(s, bad, blind))
        if s.get("kind") == "walk" and note is None:
            blind(f"{s['id']}: trượt chân, đai lưng và tiếng chân (thiếu {feet.name})")
        if note:
            r["second_head"] = heads(s, note, bad, blind)
            r["soles_cut"] = soles_in(s, note, feet.with_name(f"{s.get('key')}.who.npz"), bad, blind)
            red = sash(v, note)
            seen, need = np.isfinite(red).sum(1), red.shape[1] // 2 + 1
            r["sash"], r["sash_blinks"] = [round(float(np.nanmedian(q))) if k else None for q, k in zip(red, seen)], blinks(red, **({} if "belt" in note else LOOSE))
            if (seen < need).any():
                blind(f"{s['id']}: đai lưng ở {int((seen < need).sum())}/{len(red)} khung ({spans(seen < need)}), bị che hoặc ngoài khung")
            if red.shape[1] < STRIPS:
                blind(f"{s['id']}: đai lưng tối sáng một phần (ghi chép cũ không có chỗ của đai, chỉ đo gộp cả dải)")
            if r["sash_blinks"]:
                bad(f"{s['id']}: đai đỏ sáng tối đột ngột (từ nửa đai trở lên) ở khung {listed(r['sash_blinks'])}")
            own = work / "shots" / f"{s.get('key')}.mkv"
            r["slip"] = slides(s, v, note, who, bad, blind, read(own, 0, n) if own.exists() else None)
            r["steps"], r["walk"] = steps(s, x, sr, sorted(at / 24 + t for side in "lr" for t in note[side]["lands"]), bad, blind)
        at += n
    rest = len(read(film, at, 24 * 60, (64, 36)))
    if rest:
        blind(f"{rest} khung cuối phim (từ khung {at}) không thuộc cảnh nào, không soi")
    return out


def main(argv=None):
    """-> 0 no fault found, 1 faults, 2 called wrongly, as every tool of this repository."""
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("film")
    p.add_argument("--work", default=str(Path(os.environ.get("V6_HOME", Path.home() / ".cache" / "motion_v6")) / "work"))
    a = p.parse_args(argv)  # ends with 2 by itself
    f = Path(a.film)
    for need in (f, f.with_suffix(".qa.json")):
        if not need.exists():
            print(f"Gọi sai: không có tệp {need}", file=sys.stderr)
            return 2
    try:
        m = check(f, Path(a.work))
    except Unreadable as e:
        print(f"Gọi sai: {e}", file=sys.stderr)
        return 2
    f.with_suffix(".check.json").write_text(json.dumps(m | dict(not_looked_for=ONLY_EYES), ensure_ascii=False, indent=1))
    for s in m["shots"]:
        print(json.dumps(s, ensure_ascii=False))
    if m["faults"]:
        print("LỖI: " + "; ".join(m["faults"]))
    if m["blind"]:
        print("CHƯA ĐO ĐƯỢC: " + "; ".join(m["blind"]))
    if not m["faults"]:
        print("Không thấy lỗi kỹ thuật" + (" trong những gì đo được." if m["blind"] else "."))
    print(f"PHÉP KIỂM NÀY KHÔNG TÌM {ONLY_EYES}. Số nếp vải lấy từ lúc dựng cảnh, không đo trên phim.")
    return 1 if m["faults"] else 0


if __name__ == "__main__":
    sys.exit(main())
