"""Three-shot test and old/new comparison. From motion_v4: python demo.py film|compare"""

import subprocess as sp
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
from stage4 import LiveStage, ROOT  # noqa: E402  (sets the import path)

import live  # noqa: E402
import environment.trail as trail_module  # noqa: E402
from clips import load  # noqa: E402
from measure import point  # noqa: E402
from plates import ROOT as PLATES  # noqa: E402
from skeleton import J  # noqa: E402

FPS = 24
OUT = HERE / "evidence"
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, x)))


class Plate:
    """Far background that travels against the camera, unlike the fixed V3 plates."""

    def __init__(self, code, size, over=1.12, blur=2.0):
        w, h = size
        with Image.open(PLATES / f"VN-STTT-{code}.jpg") as im:
            self.im = ImageOps.fit(im.convert("RGB"), (int(w * over), int(h * over)))
        self.im = self.im.filter(ImageFilter.GaussianBlur(blur))
        self.size = size

    def at(self, x, y=0.5):
        w, h = self.size
        W, H = self.im.size
        a = (W - w) * min(1, max(0, x))
        b = (H - h) * min(1, max(0, y))
        # Sub-pixel shift keeps slow moves from stepping.
        return self.im.transform((w, h), Image.Transform.AFFINE, (1, 0, a, 0, 1, b), Image.Resampling.BICUBIC)


def steps(motion):
    out = []
    for s in "lr":
        m = motion.planted[s].astype(int)
        for i in np.flatnonzero(np.diff(m) == 1) + 1:
            p = motion.pos[s + "-toe"][min(i + 3, len(m) - 1)]
            out.append((i / motion.fps, float(p[0]), float(p[2])))
    return sorted(out)


def sound(shots, path):
    """Ambience from the library, steps from real contacts, air from staff speed."""
    from scipy.io import wavfile
    from scipy.signal import butter, sosfilt

    rate = 48000
    total = sum(s.seconds for s in shots)
    mix = np.zeros((int(total * rate), 2))
    rng = np.random.default_rng(5)
    at = 0.0
    band = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "band", fs=rate, output="sos"), x)
    for s in shots:
        a, b = int(at * rate), int((at + s.seconds) * rate)
        r, x = wavfile.read(PLATES / f"VN-STTT-{s.ambience}-ambience.wav")
        x = x.astype(float) / 32768
        x = x if x.ndim == 1 else x.mean(1)
        x = np.interp(np.arange(b - a) / rate, np.arange(len(x)) / r, x)
        fade = np.clip(np.minimum(np.arange(b - a), np.arange(b - a)[::-1]) / (0.12 * rate), 0, 1)
        mix[a:b] += (x * fade * 0.5)[:, None]
        for t, *_ in s.steps:
            n = int(0.22 * rate)
            i = a + int(t * rate)
            if i + n < len(mix) and s.step_gain:
                k = np.arange(n) / rate
                g = band(rng.normal(size=n), 120, 900) * np.exp(-k / 0.035) + 0.5 * band(rng.normal(size=n), 1500, 6000) * np.exp(-k / 0.05)
                mix[i : i + n] += (g * s.step_gain * rng.uniform(0.7, 1.1))[:, None]
        if s.staff:
            m = s.motion
            tip = m.report["grip"] + m.report["staff"]
            v = np.linalg.norm(np.gradient(tip, 1 / m.fps, axis=0), axis=1)
            v = np.interp(np.arange(b - a) / rate + s.start, np.arange(len(v)) / m.fps, v)
            mix[a:b] += (band(rng.normal(size=b - a), 250, 1700) * np.clip((v - 2.5) / 9, 0, 1) ** 1.6 * 0.6)[:, None]
        at += s.seconds
    mix *= 0.7 / np.abs(mix).max()
    wavfile.write(path, rate, (mix * 32767).astype(np.int16))


class Shot:
    staff = False
    step_gain = 0.0
    start = 0.0
    fast = False

    def __init__(self, stage):
        self.stage = stage
        self.setup()
        self.steps = [(t - self.start, x, z) for t, x, z in steps(self.motion) if self.start < t < self.start + self.seconds]

    def world(self, t):
        pass


class Forest(Shot):
    ambience, seconds, step_gain = "AU-003", 7.1, 0.5

    def setup(self):
        self.motion = load("st-di-rung")
        self.plate = Plate("EN-010", self.stage.size, 1.5, 2.2)

    def draw(self, t):
        st = self.stage
        st.time, st.storm, st.warmth, st.flash = t, 0.16, 0.41, 0.0
        st.perform(self.motion, t, face=dict(brow=-0.12 + 0.3 * ease((t - 5.6) / 0.7)))
        i = min(int(t * self.motion.fps), len(self.motion) - 1)
        smooth = self.motion.pos["pelvis"][max(0, i - 8) : i + 9].mean(0)
        z = smooth[2]
        trail_module.contacts = lambda n: self.steps
        trail_module.trail(st, 1, t, z)
        a = 1.12 - 0.62 * ease((t - 3.6) / 3.2)
        d = 5.5 - 0.45 * ease((t - 4.0) / 3.0)
        focus = np.array([smooth[0] * 0.6, 0.86 + 0.02 * ease((t - 4.4) / 2.4), z + 0.12])
        eye = focus + [d * np.sin(a), 0.30 - 0.16 * ease(t / 7), d * np.cos(a)]
        return st.draw(eye, focus, 50, self.plate.at(0.95 - 0.13 * z), 1.3)


class Cliff(Shot):
    ambience, seconds = "AU-003", 4.6

    def setup(self):
        self.motion = load("st-dung-nhin")
        self.plate = Plate("EN-012", self.stage.size, 1.14, 6)

    def draw(self, t):
        st = self.stage
        st.time, st.storm, st.warmth, st.flash = t + 3, 0.34, 0.45, 0.0
        worry = ease((t - 2.2) / 1.4)
        pose, _ = st.perform(self.motion, t, face=dict(brow=0.1 - 0.45 * worry, sad=0.25 * worry, press=0.25 * worry, squint=0.10 * worry))
        head = self.motion.pos["head"][:60].mean(0)
        now = point(pose["head"], [0, 1.48, 0.1])
        focus = 0.75 * (head + [0, 0.0, 0.05]) + 0.25 * now + [0, -0.06, 0]
        u = ease(t / self.seconds)
        eye = focus + [0.62 + 0.25 * u, 0.02, 2.45 - 0.35 * u]
        return st.draw(eye, focus, 62, self.plate.at(0.35 + 0.3 * u), 5)


class River(Shot):
    ambience, seconds, staff, start, fast = "AU-001", 8.9, True, 0.0, True

    def setup(self):
        self.motion = load("st-mua-truong")
        self.plate = Plate("EN-014", self.stage.size, 1.2, 1.8)

    def draw(self, t):
        st = self.stage
        m = self.motion
        flash = sum(np.exp(-(((t - k) / 0.09) ** 2)) for k in (2.55, 6.6))
        st.time, st.storm, st.warmth, st.flash = t, 0.57, 0.12, 0.8 * float(flash)
        effort = 0.5 + 0.5 * np.sin(t * 2.1)
        st.perform(m, t, grip=dict(l=0.93, r=0.93), face=dict(brow=-0.62, squint=0.2, snarl=0.08 + 0.08 * effort, jaw=0.05))
        st.staff(m, t)
        trail_module.trail(st, 4, t, 0)
        u = ease(t / self.seconds)
        a = 0.62 - 0.95 * u
        focus = np.array([0.05, 1.02, 0.0])
        eye = focus + [5.3 * np.sin(a), 0.05 + 0.35 * np.sin(np.pi * u) - 0.35, 5.3 * np.cos(a)]
        return st.draw(eye, focus, 35, self.plate.at(0.2 + 0.6 * u), 1.4)


def encode(frames, size, path, audio=None):
    cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}",
           "-r", str(FPS), "-i", "-"]
    if audio:
        cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-movflags", "+faststart", str(path)]
    p = sp.Popen(cmd, stdin=sp.PIPE)
    for im in frames:
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("encode failed")


def average(images):
    if len(images) == 1:
        return images[0]
    return Image.fromarray(np.mean([np.asarray(i, "f4") for i in images], 0).round().astype("u1"))


def film(size=(1280, 720)):
    st = LiveStage(*size, samples=4)
    shots = [Forest(st), Cliff(st), River(st)]
    wav = OUT / "demo.wav"
    sound(shots, wav)

    def frames():
        for s in shots:
            for k in range(round(s.seconds * FPS)):
                now = s.start + k / FPS
                # 180 degree shutter: more samples the faster the staff travels.
                n = 1
                if s.fast:
                    m = s.motion
                    i = min(int(now * m.fps), len(m) - 2)
                    tip = m.report["grip"][i : i + 2] + m.report["staff"][i : i + 2]
                    n = 1 + min(5, int(np.linalg.norm(tip[1] - tip[0]) * m.fps / 1.6))
                yield average([s.draw(now + 0.5 * j / n / FPS) for j in range(n)])
            print(type(s).__name__, "done", flush=True)

    encode(frames(), size, OUT / "v4-demo.mp4", wav)
    wav.unlink()


def compare(size=(640, 720)):
    from characters.regalia import weapon
    from motion.acting import pose

    st = LiveStage(*size, samples=4)
    font = lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n)
    walk, staff = load("st-di-rung"), load("st-mua-truong")

    def label(im, text, color):
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, size[0], 46], fill=(12, 16, 20))
        d.text((14, 10), text, font=font(21), fill=color)
        return im

    def ground(o):
        st.box(o * [1, 0, 1] + [0, -0.102, 0], [6, 0.101, 6], [0.30, 0.29, 0.26])

    def frames():
        for k in range(round(5.5 * FPS)):
            t = k / FPS
            pair = []
            for new in (False, True):
                st.time, st.storm, st.warmth, st.flash = t, 0.15, 0.3, 0.0
                if new:
                    st.perform(walk, t)
                    o = walk.pos["pelvis"][min(int(t * walk.fps), len(walk) - 1)]
                else:
                    c = pose(1, t + 0.9)
                    st.actor(c)
                    o = np.array([c["x"], 0, c["z"]])
                ground(o)
                f = np.array([0, 0.88, o[2]])
                pair.append(st.draw(f + [3.7, 0.25, 2.2], f, 52))
            yield join(pair)
        for k in range(round(6.5 * FPS)):
            t = k / FPS
            pair = []
            for new in (False, True):
                st.time, st.storm, st.warmth, st.flash = t, 0.4, 0.3, 0.0
                if new:
                    st.perform(staff, t + 1.2, grip=dict(l=0.93, r=0.93), face=dict(brow=-0.5, squint=0.15))
                    st.staff(staff, t + 1.2)
                    f, e = np.array([0.0, 1.0, 0]), [1.6, 0.2, 4.6]
                else:
                    c = pose(4, t + 1.2)
                    tr = st.actor(c)
                    weapon(st, tr, c, "mountain")
                    f, e = np.array([c["x"] + 0.1, 1.0, 0]), [1.6, 0.2, 4.6]
                ground(np.zeros(3))
                pair.append(st.draw(f + e, f, 42))
            yield join(pair)

    def join(pair):
        out = Image.new("RGB", (1280, 720))
        out.paste(label(pair[0], "CŨ: viết tay bằng công thức", (255, 176, 120)), (0, 0))
        out.paste(label(pair[1], "MỚI: người thật diễn", (150, 235, 170)), (640, 0))
        return out

    encode(frames(), (1280, 720), OUT / "v4-so-sanh.mp4")


if __name__ == "__main__":
    {"film": film, "compare": compare}[sys.argv[1]]()
