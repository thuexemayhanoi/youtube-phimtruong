"""Render numbered demonstrations, pilot and synchronized comparison."""

import sys, subprocess, resource, time, json
from stage import *
from cast import CastStage, funnel
from physics import Dynamics
from props import weapon
from library import CLIPS, pose
from movement import *
from plates import backdrop, V1
from speech import synth, lips
from PIL import ImageDraw, ImageEnhance

OUT = Path("evidence")
OUT.mkdir(exist_ok=True)
FPS = 24
CUTS = [0, 36, 82, 120, 158, 176, 240, 278, 360]
TEXT = "Bà con mau lên núi! Nước đang dâng cao. Mọi người bám vào dây, đừng bỏ ai lại phía sau!"


def chain(ids, t, duration=10, overlap=0.32):
    """Crossfade adjacent control spaces then run IK once, keeping common anchors."""
    step = (duration - overlap) / len(ids)
    index = max(0, min(len(ids) - 1, floor(t / step)))

    def get(i):
        return CLIPS[ids[i] - 1].sample((t - i * step) / (step + overlap))

    a = t - index * step
    return (
        mix(get(index - 1), get(index), ease(a / overlap))
        if index and a < overlap
        else get(index)
    )


def design(n, t, events=None):
    if n == 1:
        c = stride(min(t, 4.16))
        if t > 4.16:
            running = stride(t - 4.16, 14, 0.32, 0.56, run=True)
            running["z"] += 2.8
            for k in "lr":
                running[k + "-foot"][2] += 2.8
            c = running
            # Ease the arm swing and torso into the new stride, retaining foot pins.
            gain = min(ease((t - 4.16) / 0.38), ease((8.64 - t) / 0.37))
            for k in ("l-wrist", "r-wrist", "l-grip", "r-grip", "bend", "twist", "nod"):
                c[k] = np.asarray(c[k]) * gain + np.asarray(REST.get(k, 0)) * (1 - gain)
        if t > 8.64:
            c = turn((t - 8.64) / 1.36, -90)
            c["z"] = 10.08
            for k in "lr":
                c[k + "-foot"][2] += 10.08
    elif n == 2:
        c = sit(min((t - 1) / 2, (8.2 - t) / 2))
        if 3 < t < 6.2:
            c.update(
                look=28 * sin(pi * (t - 3) / 1.6), nod=12 * sin(pi * (t - 3) / 3.2)
            )
    elif n == 3:
        c = (
            stride(t if t < 5 else 10 - t, 8, 0.58, 0.29, 0.122)
            if t < 5
            else stride(t - 5, 8, 0.58, 0.29, -0.122)
        )
    elif n == 4:
        c = chain([363, 373, 381], t)
    elif n == 5:
        c = chain([292, 260, 341, 270], t)
        c.update(brow=-0.57, sad=0.38, nod=3 * sin(4 * t), look=7 * sin(t * 2))
        c.update(lips(events, t - 1.65))
    elif n == 6:
        c = chain([101, 107, 118, 221, 112, 124], t)
    elif n == 7:
        c = chain([131, 133, 137, 145, 149], t)
    elif n == 8:
        c = chain([161, 170, 182] if t < 5 else [191, 204, 219], t % 5, 5)
    elif n == 9:
        c = chain([452, 451, 453], t)
    elif n == 10:
        c = (
            chain([251, 274, 302, 317], t, 7)
            if t < 7
            else CLIPS[430 if t < 8.5 else 434].sample(((t - 7) % 1.5) / 1.5)
        )
        if t >= 8.5:
            c["z"] += 0.52
            for foot in ["l-foot", "r-foot"]:
                c[foot] = np.asarray(c[foot]) + [0, 0, 0.52]
    else:
        if t < 5:
            c = chain([454, 452], t - 1.5, 3.5)
        elif t < 10:
            c = chain([459, 451], t - 5, 5)
        else:
            c = chain([452], t - 11.58, 3.42)
        c.update(
            brow=-0.75,
            squint=0.15,
            jaw=0.15 + 0.13 * sin(t * 4),
            look=14 if t >= 5 else -17,
        )
    return alive(c, t)


def shoot(stage, dyn, n, t, events):
    c = design(n, t, events)
    pilot = n == 11
    shot = np.searchsorted(CUTS, t * 24 + 0.001, side="right") - 1 if pilot else 0
    blue = n in [6, 8, 9] or (pilot and shot in [1, 2])
    z = c.get("z", 0)
    y = c.get("y", 0)
    target = np.array([0, 0.86, z])
    offset = np.array([-2.6, 0.33, 4.42])
    lens = 48
    bg = backdrop("CL-001", sin(t * 0.23), 5)
    if pilot:
        stage.time = t
        stage.storm = 1.0 if blue or shot in (0, 7) else 0.21
        local = (t * 24 - CUTS[shot]) / (CUTS[shot + 1] - CUTS[shot])
        name = [
            "FX-008",
            "FX-002",
            "FX-002",
            "FX-005",
            "FX-005",
            "FX-005",
            "FX-016",
            "FX-019",
        ][shot]
        bg = backdrop(name, 2 * local - 1, 1 if shot in [0, 6, 7] else 3)
        if shot == 6:
            # Foreground fracture and ballistic debris in front of FX-016.
            for j in range(66):
                age = local * 1.62 - 0.55 * ((j * 0.37) % 1)
                if age <= 0:
                    continue
                side = 1 if j % 2 else -1
                p = [
                    0.22 + side * (0.15 + age * (0.75 + 0.84 * sin(j) ** 2)),
                    0.64 + age * (1.41 + 1.8 * cos(j * 3) ** 2) - 2.44 * age**2,
                    -0.82 + 0.68 * cos(j),
                ]
                r = 0.012 + 0.057 * ((j * 0.338) % 1) ** 3
                stage.ell(
                    p,
                    [r, r * 0.78, r * 1.4],
                    [0.236, 0.175, 0.126],
                    angles(age * 243, j * 88, age * 125),
                    3,
                )
        if shot == 7:
            # Both opponents share one depth buffer. Face each other across the river.
            if not hasattr(dyn, "partner"):
                dyn.partner = Dynamics()
            strike = ease(local / 0.38) * (1 - 0.6 * ease((local - 0.64) / 0.36))
            for side, move in [(-1, 452), (1, 453)]:
                a = alive(CLIPS[move - 1].sample(local), t)
                a.update(yaw=-side * 73, x=side * 1.40, brow=-0.7)
                for hand in "lr":
                    key = hand + "-foot"
                    a[key] = angles(0, a["yaw"]) @ a[key] + [a["x"], 0, 0]
                    a[hand + "-turn"] += a["yaw"]
                a["r-grip"] = 0.94
                a["r-wrist"] = [-0.08, -0.08, 0.24 + 0.16 * strike]
                a["twist"] = side * (1 - strike) * 18
                a["bend"] = 7 * strike
                a["blade"] = [24 + 48 * strike, 0]
                tr = stage.actor(a, side > 0)
                (dyn if side < 0 else dyn.partner).costume(stage, tr, t, 10, side > 0)
                weapon(stage, tr, a, "mountain" if side < 0 else "river")
            if 0.38 < local < 0.75:
                for i in range(44):
                    age = (local - 0.38) * 3
                    p = [
                        0.81 * cos(i * 4) * age,
                        1.51 + age * (1.42 * sin(i * 4) - age),
                        0.39 * sin(3 * i) * age,
                    ]
                    stage.ell(p, 0.013 * (1 - 0.65 * age), [1, 0.78, 0.35], n=3)
            dyn.storm(stage, t)
            return stage.draw([0.28, 0.76, 5.28 - local * 0.72], [0, 1.09, 0], 39, bg)
        if shot in [0, 6]:
            if shot == 0:
                funnel(stage, t)
                return stage.draw(
                    [0.04, 2.26, 4.36 - 0.68 * local], [0, 0.77, 0], 38, bg
                )
            dyn.storm(stage, t, False)
            if not stage.v:
                return bg
            return stage.draw([0.3, 0.715, 3.8 - local], [0, 0.94, 0], 42, bg)
        target = np.array([0, [0, 1.433, 1.081, 1.454, 1.23, 1.091][shot], 0])
        offset = np.array(
            [
                [0, 0, 0],
                [0.24, 0.056, 1.60],
                [-0.74, -0.42, 3.60],
                [-0.2, 0.054, 1.29],
                [0.98, -0.05, 2.8],
                [1.24, -0.37, 3.96],
            ][shot]
        ) * (1.04 - 0.12 * local)
        if shot in [1, 3]:
            # Aim at the animated head, leaving room for the eyeline.
            c["look"] = -9 + local * 16 if blue else 12 - local * 18
            c["nod"] = 10 - 18 * local
            c["jaw"] = 0.08 + 0.09 * local
            c["bend"] = 6 - 9 * local
            c["gaze"] = 10 if not blue else -8
            c["l-wrist"] = [0.265, -0.31, 0.214]
            target = point(solve(c)["head"], [0.008, 1.46, 0.069])
        if blue:
            dyn.storm(stage, t)
        else:
            stage.ell([0, -0.57, 0], [1.7, 0.59, 1.45], [0.27, 0.205, 0.158], n=8)
            dyn.storm(stage, t, False)
        c["r-grip"] = 0.93
        c["blade"] = [23 - 22 * sin(pi * local), -44]
        c["r-wrist"] = np.array(
            [
                0.18,
                -0.17
                + 0.36 * sin(pi * (t - (1.5 if blue else 5)) / (3.5 if blue else 5)),
                0.31,
            ]
        )
    if n == 1:
        offset = np.array([4.47, 0.21, 2.48 - 1.8 * sin(t * 0.31)])
    elif n == 2:
        stage.box([0, 0.409, -0.377], [0.30, 0.036, 0.226], [0.32, 0.168, 0.084])
        for side in [-1, 1]:
            for depth in [-0.54, -0.22]:
                stage.box(
                    [side * 0.244, 0.2, depth],
                    [0.034, 0.21, 0.034],
                    [0.28, 0.15, 0.086],
                )
        offset = np.array([3.62, 0.46, 3.43 - t * 0.113])
        target[1] += 0.48 * y
    elif n == 3:
        rise = 0.122 if t < 5 else -0.122
        target[1] += (z / 0.29) * rise
        for i in range(-5, 14):
            top = max(0, min(i, 7)) * rise
            stage.box(
                [0, top - 1.1, 0.29 * i + 0.055],
                [0.78, 1.1, 0.145],
                [0.38, 0.32, 0.256],
            )
        offset = np.array([4.76, 0.43, 1.26])
    elif n in (4, 5):
        target = np.array([0, 1.475, 0.08])
        offset = np.array([0.17 * sin(t * 0.43), 0.014, 1.25 - 0.034 * t])
        lens = 58 if n == 4 else 51
        bg = backdrop("CL-002", sin(t * 0.22), 8)
    elif n in [6, 7, 8]:
        lens = 42 if n == 6 else 29
        offset = np.array(
            [
                -3.68 + 0.3 * sin(t),
                0.44 + 0.023 * sin(13 * t),
                3.13 + 0.03 * cos(17 * t),
            ]
        )
        target += np.array(
            [0.016 * sin(t * 7), 0.015 * cos(t * 9) + (0.31 if n != 6 else 0), 0.22]
        )
        if n == 6:
            # Reverse partner across the action axis. Attack/counter at beat four.
            other = alive(chain([222, 224, 227, 101, 229, 223], t), t + 0.37)
            other.update(yaw=180, z=1.04 + other.get("z", 0) * (-1))
            for side in "lr":
                other[side + "-foot"] = angles(0, 180) @ other[side + "-foot"] + [
                    0,
                    0,
                    1.04,
                ]
                other[side + "-turn"] += 180
            stage.actor(other)
            offset[0] = -4.68 + 0.14 * cos(t)
            offset[2] = 1.15 + 0.86 * cos(t * 0.59)
            target[2] = 0.52
    elif n == 9:
        bg = backdrop("FX-002", sin(t * 0.27), 2)
        dyn.storm(stage, t)
        offset = np.array([sin(t * 0.56) * 2.35, 1.46 - 0.185 * t, 4.83 - 0.13 * t])
        lens = 41
    elif n == 10:
        offset = np.array(
            [3.9 * sin(t * 0.55), 0.23 + 1.64 * sin(t * 0.33) ** 2, 3.9 * cos(t * 0.55)]
        )
        lens = 32 + 7 * sin(t * 0.32)
        target[1] += 0.27 * max(0, y)
    if n not in [3, 4, 5, 9] and not pilot:
        stage.box([0, -0.051, z], [19, 0.05, 19], [0, -1, 0])
    if n in [4, 5]:
        target = point(solve(c)["head"], [0, 1.506, 0.09])
    tr = stage.actor(c, blue)
    dyn.costume(stage, tr, t, 11 if n in [9, 10, 11] else 3, blue)
    if pilot:
        weapon(stage, tr, c, "river" if blue else "mountain")
    if n == 7:
        weapon(stage, tr, c, "sword")
    if n == 8:
        weapon(stage, tr, c, "spear" if t < 5 else "staff")
    return stage.draw(
        target + offset, target, lens, bg, aperture=7 if n in [4, 5, 10, 11] else 0
    )


def render(n):
    start = time.monotonic()
    seconds = 15 if n == 11 else 10
    events = synth(TEXT, OUT / "vi") if n == 5 else []
    stage = CastStage() if n == 11 else Stage()
    dyn = Dynamics()
    file = OUT / ("STTT-V2.mp4" if n == 11 else f"test-{n:02}.mp4")
    sound = []
    if n == 5:
        sound = [
            "-i",
            str(OUT / "vi.wav"),
            "-af",
            "adelay=1650,apad=whole_dur=10,loudnorm=I=-14:TP=-2:LRA=7,volume=3dB",
            "-t",
            "10",
            "-ac",
            "2",
            "-ar",
            "48000",
            "-c:a",
            "aac",
        ]
    if n == 11:
        sound = [
            "-i",
            str(V1),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-af",
            "loudnorm=I=-14:TP=-2:LRA=7",
            "-t",
            "15",
            "-ar",
            "48000",
            "-c:a",
            "aac",
        ]
    pipe = subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "854x480",
            "-r",
            "24",
            "-i",
            "-",
            *sound,
            "-vcodec",
            "libx264",
            "-threads",
            "2",
            "-crf",
            "17",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(file),
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(seconds * 24):
        if n == 11 and i in CUTS:
            dyn = Dynamics()
        if n in [7, 8, 10]:
            from copy import deepcopy

            early = shoot(stage, deepcopy(dyn), n, i / 24, events)
            im = Image.blend(early, shoot(stage, dyn, n, (i + 0.25) / 24, events), 0.5)
        else:
            im = shoot(stage, dyn, n, i / 24, events)
        if n == 11:
            # Foreground weather and brass/cyan impact flare, synchronized to V1 SFX.
            d = ImageDraw.Draw(im, "RGBA")
            for k in range(132):
                u = (k * 0.4142) % 1
                x = (k * 731 - i * (3 + 4 * u)) % 930 - 28
                y = (k * 417 + i * (14 + 19 * u)) % 530 - 25
                d.line(
                    (x, y, x - 4 * u, y + 14 * u),
                    fill=(205, 230, 245, int(23 + 68 * u)),
                    width=1,
                )
            flash = sum(
                0.24 * np.exp(-(((i - j) / 3) ** 2)) for j in (15, 82, 176, 278)
            )
            im = Image.blend(
                im, Image.new("RGB", stage.size, (243, 235, 205)), float(flash)
            )
            if i > 351:
                im = ImageEnhance.Brightness(im).enhance((360 - i) / 9)
        pipe.stdin.write(im.tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise RuntimeError(file)
    metrics = {
        "seconds": seconds,
        "wall_s": round(time.monotonic() - start, 2),
        "peak_MiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024,
    }
    print(file, metrics, flush=True)
    file.with_suffix(".json").write_text(json.dumps(metrics))


if __name__ == "__main__":
    for n in sys.argv[1:]:
        render(int(n))
