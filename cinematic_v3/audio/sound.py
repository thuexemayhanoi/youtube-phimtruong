"""Offline stereo sound design for the five V3 tests. Time in seconds."""

import argparse
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile

import numpy as np
from scipy import signal, ndimage
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "assets" / "vn-sttt"
RATE = 48000
START = 1.9
TEXT = "Ta không đến đây để tranh giành quyền lực. Ta đến để giữ bình yên cho muôn dân."


def read(path, stretch=Fraction(1)):
    rate, x = wavfile.read(path)
    ratio = Fraction(RATE, rate) * stretch
    assert x.dtype == np.int16 and x.ndim == 1
    return signal.resample_poly(x / 32768.0, ratio.numerator, ratio.denominator)


def dialogue():
    from speech import synth

    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        voice = Path(folder) / "source"
        phones = synth(TEXT, voice)
        stretch = Fraction(113, 100)
        samples = read(voice.with_suffix(".wav"), stretch)
    # Extend only confirmed inter-sentence silence. Move every later viseme with it.
    pause = next(t for t, p in phones if p == "_:")
    split = round((pause + 0.17) * float(stretch) * RATE)
    assert np.max(abs(samples[split - 400 : split + 400])) < 0.001
    extra = round(0.61 * RATE)
    samples = np.r_[samples[:split], np.zeros(extra), samples[split:]]
    events = []
    for t, p in phones:
        i = round(t * float(stretch) * RATE)
        events.append([(i + (extra if i >= split else 0)) / RATE, p])
    data = dict(text=TEXT, start=START, seconds=len(samples) / RATE, phones=events)
    path = HERE / "vi.json"
    tmp = path.with_suffix(".new")
    tmp.write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    tmp.replace(path)
    wavfile.write(
        HERE / "vi.wav",
        RATE,
        np.round(samples * 30000).clip(-32768, 32767).astype(np.int16),
    )
    return samples


def clock(seconds):
    return np.arange(round(RATE * seconds)) / RATE


def rms(x):
    return np.sqrt(np.mean(np.square(x)))


def band(x, lo, hi):
    filt = signal.butter(2, (lo, hi), btype="band", fs=RATE, output="sos")
    return signal.sosfilt(filt, x, axis=0)


def db(x):
    return 10.0 ** (np.asarray(x) / 20.0)


def transient(t, attack, decay):
    return (1 - np.exp(-t / attack)) * np.exp(-t / decay)


class Stage:
    """Mono point sources positioned in a stereo field plus diffuse ambience."""

    def __init__(self, n):
        self.n = n
        self.seconds = 15 if n == 5 else 10
        self.time = clock(self.seconds)
        self.rng = np.random.default_rng(1403 + n)
        self.events = []
        self.buses = {}

    def noise(self, t, lo, hi):
        x = band(self.rng.standard_normal(t.size), lo, hi)
        return x / rms(x)

    def cue(self, bus, name, at, x, gain, pan=0.0, metres=1.0):
        if bus not in self.buses:
            self.buses[bus] = np.zeros((len(self.time), 2))
        i = round(at * RATE)
        assert 0 <= i < len(self.time)
        x = x[: len(self.time) - i]
        # Relative distance absorbs upper partials and attenuates direct sound.
        if metres > 1:
            x = band(x, 32, 17000 / (1 + 0.125 * metres))
        a = (np.clip(pan, -1, 1) + 1) * np.pi / 4
        direct = np.column_stack((np.cos(a) * x, np.sin(a) * x))
        self.buses[bus][i : i + len(x)] += direct * db(gain) / metres
        self.events.append(
            dict(
                bus=bus,
                cue=name,
                start_s=round(at, 6),
                sample=i,
                frame=round(at * 24),
                duration_s=round(len(x) / RATE, 5),
                pan=round(float(pan), 3),
                metres=round(float(metres), 3),
                trim_db=round(float(gain), 2),
            )
        )

    def ambience(self, k, gain, keys=None):
        path = ASSETS / f"VN-STTT-AU-{k:03}-ambience.wav"
        x = read(path)
        env = np.interp(self.time, *zip(*keys)) if keys else 0
        # Separated starting points keep the sides diffuse in stereo.
        for side, offset in [(-0.73, 0.08), (0.73, 1.65)]:
            i = round(RATE * offset)
            a = x[i : i + len(self.time)]
            self.cue("ambience", path.stem, 0, db(env) * a / rms(a), gain - 3, side)

    def bird(self, at, pan):
        # Irregular short mountain bird calls. Frequency follows a narrow glide.
        t = clock(0.49)
        f = self.rng.uniform(2550, 3400) * (1 - 0.38 * t + 0.12 * np.sin(38 * t))
        trill = np.exp(-(((t - 0.091) / 0.05) ** 2)) + 0.73 * np.exp(
            -(((t - 0.248) / 0.045) ** 2)
        )
        chirp = trill * np.sin(np.cumsum(f) * 2 * np.pi / RATE)
        self.cue("wildlife", "canopy", at, chirp, -25 if self.n < 3 else -32, pan, 3.7)

    def breath(self, at, pan, duration, gain):
        t = clock(duration)
        puff = self.noise(t, 425, 1220) + 0.33 * self.noise(t, 1900, 3700)
        puff += 0.70 * self.noise(t, 118, 235)
        u = t / duration
        env = (np.sin(np.pi * u) ** 1.4) * (1.1 - 0.4 * u + 0.11 * np.sin(40 * t))
        self.cue("body", "breathing", at, puff * env, gain - 4.0, pan)

    def cloth(self, at, pan, gain):
        t = clock(self.rng.uniform(0.21, 0.35))
        env = np.sin(np.pi * t / t[-1]) ** 2
        rustle = self.noise(t, 730, 4300) + 0.7 * self.noise(t, 4500, 9300)
        x = rustle * env * (1 + 0.33 * np.sin(107 * t))
        self.cue("body", "cloth", at, x, gain, pan)

    def debris(self, t, count, spread, lo, hi):
        # Individual grains bounce a second time. Delay is related to launch energy.
        x = np.zeros_like(t)
        for _ in range(count):
            i = round(RATE * self.rng.exponential(spread))
            energy = self.rng.uniform(0.25, 1.0)
            length = self.rng.uniform(0.002, 0.015)
            for gain in (1.0, 0.33):
                size = min(len(x) - i, round(5 * length * RATE))
                if size < 2:
                    break
                x[i : i + size] += (
                    energy
                    * gain
                    * self.rng.standard_normal(size)
                    * np.exp(-t[:size] / length)
                )
                i += round(RATE * 0.041 * energy)
        return band(x, lo, hi)

    def step(self, at, x, z, strength):
        run = self.n == 2
        t = clock(0.41)
        u = self.rng.uniform(0.82, 1.21)
        # Heel deceleration, then loaded sole, then settling ground.
        heel = self.noise(t, 87 * u, 215 * u) * transient(
            t, 0.0023, self.rng.uniform(0.027, 0.045)
        )
        toe = self.noise(t, 152, 370) * transient(
            np.maximum(t - (0.048 if run else 0.085), 0), 0.003, 0.033
        )
        granular = self.debris(t, 66 if run else 42, 0.048, 710, 5100 if run else 3850)
        pan = x * 0.77
        gain = -17 + strength + self.rng.uniform(-1.5, 1.5)
        self.cue(
            "foley",
            "heel_rock" if run else "heel_soil",
            at,
            0.67 * heel + self.rng.uniform(0.21, 0.42) * toe,
            gain,
            pan,
        )
        self.events[-1].update(world_x=x, world_z=round(z, 4))
        self.cue(
            "foley",
            "gravel" if run else "leaf_litter",
            at,
            granular,
            gain - self.rng.uniform(4, 9) - (0 if run else 4),
            pan,
        )
        self.cloth(
            at - self.rng.uniform(0.18, 0.285), -pan, gain - self.rng.uniform(21, 31)
        )
        if self.rng.uniform() < 0.27:
            tick = self.noise(t, 1140, 4310) * transient(t, 0.00031, 0.006)
            self.cue(
                "foley",
                "loose_pebble" if run else "twig",
                at + self.rng.uniform(0.02, 0.077),
                tick,
                gain - 8,
                pan,
            )

    def strike(self, at, power, side):
        t = clock(1.83)
        # Metallic inharmonic resonances over a blunt wood impulse.
        damp = self.rng.uniform(0.38, 1.0)
        ring = sum(
            self.rng.uniform(0.4, 1.2)
            * np.sin(2 * np.pi * f * t)
            * np.exp(-t / (d * damp))
            for f, d in [
                (840, 0.18),
                (1363, 0.37),
                (2234, 0.42),
                (3413, 0.21),
                (5990, 0.12),
            ]
        )
        wood = (self.noise(t, 105, 408) + 0.6 * self.noise(t, 955, 6100)) * transient(
            t, 0.00056, 0.036
        )
        self.cue("impact", "bronze_on_wood", at, wood + 0.16 * ring, power - 13)
        self.swipe(at - 0.384, side, power - 18, 0.51)
        self.cloth(at - 0.36, side * 0.35, power - 31)
        self.boom(at, power - 17, self.rng.uniform(0.22, 0.45), 0.08)

    def swipe(self, at, side, gain, length):
        t = clock(length)
        u = t / length
        air = self.noise(t, 140, 690) + 0.18 * self.noise(t, 2250, 6200)
        x = air * np.sin(np.pi * u**1.62) ** 5
        # Move the transient across the frame without shifting its arrival.
        for pan in (side, -side):
            self.cue(
                "foley", "staff_air", at, x * (u if pan != side else 1 - u), gain, pan
            )

    def boom(self, at, gain, decay, pan):
        t = clock(4 * decay)
        thump = np.sin(2 * np.pi * (46 * t + 2.6 * (1 - np.exp(-t / 0.081))))
        x = (
            thump + 0.72 * self.noise(t, 37, 110) + 0.21 * self.noise(t, 134, 430)
        ) * transient(t, 0.008, decay)
        self.cue("impact", "shock", at, x, gain, pan)

    def thunder(self, at, pan, metres):
        # Sound travels after the lightning. A second, diffuse return from the valley.
        t = clock(3.3)
        flash = self.noise(t, 170, 4100) * transient(t, 0.003, 0.06)
        roll = self.noise(t, 49, 265) * transient(t, 0.082, 0.86)
        x = flash + roll * (0.76 + 0.22 * np.cos(18.4 * t))
        self.cue("storm", "thunder", at + metres / 343, x, -17, pan, 1 + metres / 90)
        self.cue(
            "storm",
            "reflection",
            at + metres / 343 + 0.32,
            roll,
            -25,
            -pan,
            1 + metres / 110,
        )

    def swell(self, at, length, gain, pan):
        t = clock(length)
        surf = self.noise(t, 91, 990) + 0.39 * self.noise(t, 1100, 5854)
        foam = self.debris(t, 850, 0.31 * length, 1800, 8800)
        x = (surf + 0.17 * foam) * np.sin(np.pi * (t / length) ** 1.73) ** 2
        self.cue("river", "breaker", at, x, gain, pan)

    def magic(self, at, length, pan):
        t = clock(length)
        u = t / length
        # Broad band-pass sweep leading the impact.
        layers = sum(
            self.noise(t, 80 * 1.5**i, 134 * 1.5**i)
            * np.exp(-(((u - (i + 1) / 13) / 0.106) ** 2))
            for i in range(12)
        )
        self.cue("power", "summon", at, layers * (u**2), -22, pan)

    def room(self):
        # Two independent filtered, sparse-reflection room impulse responses.
        room_time = 0.83 if self.n < 4 else 1.46
        t = clock(room_time)
        local = sum(v for k, v in self.buses.items() if k not in ("ambience", "storm"))
        dry = local.mean(axis=1)
        wet = np.zeros_like(local)
        for i in (0, 1):
            ir = self.noise(t, 175, 5350) * np.exp(-6.9 * t / room_time)
            ir[t < 0.038] = 0
            ir = ir / np.linalg.norm(ir) * (0.094 if self.n == 3 else 0.23)
            for j in range(4):
                ir[int(RATE * (0.024 + 0.014 * j + 0.006 * i))] += 0.068 / (1 + j)
            wet[:, i] = signal.fftconvolve(dry, ir)[: len(dry)]
        self.buses["reflections"] = wet


def scene(n):
    from motion.acting import contacts, HITS

    s = Stage(n)
    if n <= 3:
        s.ambience(3, -36 if n == 3 else -32)
        for t, pan in [(0.27, -0.82), (0.95, 0.62), (3.43, 0.95), (8.83, -0.6)]:
            if n != 3 or t > 8.3:
                s.bird(t, pan)
    if n <= 2:
        for t, x, z in contacts(n):
            force = np.interp(t, [0, 3, 6, 9], [-3, 2.5, 2.5, -2]) if n == 2 else -1
            s.step(t, x, z, force)
        for t in [0.11, 4.17, 8.29] if n == 1 else np.arange(0.13, 9.9, 0.85):
            s.breath(t, -0.08, 0.82 if n == 1 else 0.48, -34 if n == 1 else -28)
        if n == 1:
            s.cloth(8.65, -0.12, -35)
        else:
            t = clock(0.69)
            s.cue("foley", "braking", 7.77, s.debris(t, 215, 0.19, 410, 4320), -31)
    elif n == 3:
        s.breath(0.83, 0.04, 0.88, -35)
        s.breath(4.59, 0.02, 0.74, -35)
        s.breath(8.18, 0.03, 1.26, -36)
        s.cloth(0.06, -0.21, -39)
        s.cloth(8.39, -0.19, -37)
        keys = [
            (0, 0),
            (1.54, 0),
            (1.88, -8),
            (4.48, -8),
            (4.85, -2),
            (5.19, -2),
            (5.52, -8),
            (8.06, -8),
            (8.56, 0),
        ]
        duck = db(np.interp(s.time, *zip(*keys)))
        for stem in s.buses.values():
            stem *= duck[:, None]
        voice = band(dialogue(), 68, 8850)
        # Gentle peak control on the dry voice. Leave timestamps unchanged.
        voice = np.tanh(voice * 1.68)
        s.cue("dialogue", "Son_Tinh_vi", START, voice, -3)
    elif n == 4:
        s.ambience(3, -32)
        s.ambience(2, -32)
        for i, hit in enumerate(HITS[4]):
            side = (-1) ** i
            s.strike(hit, [0, 1, 3][i], side)
            s.breath(hit - 0.58, 0.45 * side, 0.46, -29)
            s.swipe(hit + 0.36, -side, -29, 0.36)
            s.cloth(hit + 0.39, -side * 0.39, -31)
            s.swell(hit + 0.08, 0.53, -32, -side * 0.65)
        s.breath(0.28, -0.36, 0.79, -31)
        s.breath(8.91, 0.39, 0.86, -28)
    elif n == 5:
        s.ambience(1, -32, [(0, -2), (4, 1), (8, -2), (11, 0), (12.6, -12), (13.5, 0)])
        s.ambience(
            2,
            -28,
            [(0, -4), (2, 0), (4.25, 6), (6, -5), (10, -5), (12.35, -13), (13, -3)],
        )
        s.ambience(
            4,
            -28,
            [(0, -30), (4.7, -26), (5.3, -1), (8.5, 5), (11, -9), (12.4, -30), (13, 0)],
        )
        for t, pan, distance in [
            (1.12, 0.72, 71),
            (4.25, -0.65, 35),
            (10.42, -0.95, 45),
            (13, 0.26, 19),
        ]:
            s.thunder(t, pan, distance)
        s.magic(1.81, 2.43, 0.58)
        s.magic(6.29, 2.22, -0.53)
        s.swell(2.79, 2.28, -21, 0.61)
        s.swell(3.7, 1.69, -24, -0.54)
        s.boom(4.25, -18, 0.51, 0.34)
        s.boom(5.71, -19, 0.37, -0.36)
        s.boom(8.5, -15, 1.1, -0.18)
        for t in [5.41, 6.08, 6.91, 7.37, 8.5, 8.83, 9.24, 9.71]:
            pan = s.rng.uniform(-0.92, 0.27)
            crack = s.debris(clock(0.89), 180, 0.17, 121, 1760)
            s.cue("earth", "rock_fracture", t, crack, -16 if t == 8.5 else -20, pan)
            splinters = s.debris(clock(0.82), 64, 0.21, 2010, 5710)
            s.cue("earth", "stone_chips", t + 0.08, splinters, -27, pan * 0.5)
        for hit in HITS[5]:
            s.magic(hit - 1.6, 1.6, 0)
            s.strike(hit, 3, 0.73)
            s.boom(hit, -15, 0.97, -0.11)
            s.swell(hit, 1.91, -24, 0.35)
    s.room()
    return s


def meter(x):
    result = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-f",
            "f32le",
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-i",
            "pipe:0",
            "-af",
            "loudnorm=I=-14:TP=-2:print_format=json",
            "-f",
            "null",
            "-",
        ],
        input=x.astype("<f4").tobytes(),
        stderr=subprocess.PIPE,
        check=True,
    )
    data = json.loads(
        "{" + result.stderr.decode().rsplit("{", 1)[1].split("}", 1)[0] + "}"
    )
    return float(data["input_i"]), float(data["input_tp"])


def master(x, ceiling=-1.8):
    # One linked gain curve preserves stereo balance. Peak in the next 9 ms
    # constrains the attack, with a slower recovery behind the transient.
    fade = np.minimum(
        1, np.minimum(np.arange(len(x)) / 1152, np.arange(len(x))[::-1] / 2976)
    )[:, None]
    mix = band(x, 31, 16800) * fade
    original_i, _ = meter(mix)
    gain = -14 - original_i
    limit = ceiling - 0.7
    for _ in range(6):
        pre = mix * db(gain)
        peak = ndimage.maximum_filter1d(np.max(abs(pre), axis=1), size=1321, origin=201)
        trim = np.minimum(1, db(limit) / np.maximum(peak, 1e-7))
        trim = ndimage.uniform_filter1d(trim, size=785)
        out = pre * trim[:, None]
        level, tp = meter(out)
        if tp <= ceiling and abs(level + 14) <= 0.20:
            return out, level, tp
        if tp > ceiling:
            limit -= tp - ceiling + 0.12
        gain += (-14 - level) * 1.13
    raise RuntimeError(f"Master out of tolerance: {level=} {tp=}")


def write(n, stems=False):
    s = scene(n)
    # The storm has strong transients which need extra AAC headroom.
    out, _, _ = master(sum(s.buses.values()), -2.85 if n == 5 else -1.8)
    target = HERE / f"test-{n:02}.wav"
    assert np.all(np.isfinite(out)) and np.max(abs(out)) < 1
    wavfile.write(target, RATE, np.rint(out * 32767).astype(np.int16))
    rate, data = wavfile.read(target)
    assert data.shape == (RATE * s.seconds, 2) and rate == RATE
    level, tp = meter(data / 32768.0)
    assert tp <= -1.75 and abs(level + 14) < 0.25
    if stems:
        for name, a in s.buses.items():
            wavfile.write(HERE / f"stem-{n:02}-{name}.wav", RATE, a.astype("f"))
    info = dict(
        file=target.name,
        seconds=s.seconds,
        rate_hz=rate,
        channels=2,
        sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        integrated_lufs=level,
        true_peak_dbtp=tp,
        clipped_samples=int(np.sum(np.abs(data.astype(int)) >= 32767)),
        stereo_correlation=round(float(np.corrcoef(data.T)[0, 1]), 4),
        cues=sorted(s.events, key=lambda x: x["sample"]),
    )
    path = HERE / f"test-{n:02}.json"
    path.write_text(
        json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf8"
    )
    print(target.name, level, "LUFS", tp, "dBTP", len(s.events), "cues", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tests", type=int, nargs="*", default=list(range(1, 6)))
    parser.add_argument("--stems", action="store_true")
    args = parser.parse_args()
    for n in args.tests:
        if n not in range(1, 6):
            parser.error("test number must be 1..5")
        write(n, args.stems)
