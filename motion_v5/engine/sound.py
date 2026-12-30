"""Everything heard. All synthesised here (no samples), 48 kHz stereo.

Dialogue in a wooden hall, footsteps and cloth taken from the motion capture's
own contacts, lamps and distant birds, and a low score: drum, bowed strings on
the Vietnamese "nam ai" steps. The score is original."""

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000


def _bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def _lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def _hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def hall(seconds=1.5, seed=1):
    """Impulse response of a big timber hall, open at the sides."""
    r = np.random.default_rng(seed)
    n = int(SR * seconds)
    t = np.arange(n) / SR
    ir = np.stack([r.normal(0, 1, n) for _ in "lr"], 1) * np.exp(-t * 5.2)[:, None]
    ir = np.stack([_lp(ir[:, k], 3800) * 0.8 + _lp(ir[:, k], 900) * 0.6 for k in range(2)], 1)
    ir[: int(0.018 * SR)] = 0
    for d, g, p in ((0.019, 0.5, 0.3), (0.027, 0.42, 0.7), (0.041, 0.33, 0.4), (0.058, 0.22, 0.6)):
        i = int(d * SR)
        ir[i] += np.array([1 - p, p]) * g * 9
    return ir / np.sqrt((ir ** 2).sum(0)).max()


def put(mix, x, at, pan=0.5, gain=1.0):
    i = int(at * SR)
    if x.ndim == 1:
        x = np.stack([x * np.cos(pan * np.pi / 2), x * np.sin(pan * np.pi / 2)], 1) * 1.414
    if i < 0:
        x, i = x[-i:], 0
    x = x[: max(0, len(mix) - i)]
    mix[i:i + len(x)] += x * gain


def step(r, weight=1.0):
    """A boot on carpet over wood: heel, then sole, then the hem brushing past."""
    t = np.arange(int(0.42 * SR)) / SR
    body = np.sin(2 * np.pi * (74 - 40 * t) * t) * np.exp(-t * 26) * 0.65
    wood = np.sin(2 * np.pi * r.uniform(150, 175) * t) * np.exp(-t * 45) * 0.35 + np.sin(2 * np.pi * r.uniform(310, 390) * t) * np.exp(-t * 60) * 0.20
    n = r.normal(0, 1, len(t))
    heel = _bp(n, 250, 1900) * np.exp(-t * 70) * 0.85
    sole = _bp(np.roll(n, 991), 500, 3200) * np.exp(-((t - 0.095) / 0.035) ** 2) * 0.24
    hem = _bp(np.roll(n, 3301), 1800, 6500, 1) * np.exp(-((t - 0.21) / 0.07) ** 2) * 0.09
    return (body + wood + heel + sole + hem) * weight


def rustle(r, env):
    n = _bp(r.normal(0, 1, len(env)), 700, 4200, 1)
    flut = np.abs(_lp(r.normal(0, 1, len(env)), 14)) * 40
    return n * env * (0.35 + 0.65 * np.clip(flut, 0, 1.5))


# Average spectrum of clear speech close to a microphone, dB against its loudest band.
SPEECH = ((140, -3.0), (500, 0.0), (1700, -9.0), (3200, -15.0), (5000, -20.0), (8000, -27.0), (12000, -36.0))


def presence(x, most=10.0):
    """Synthetic voices come out dull. Lift the consonants to where a real close
    microphone has them, never by more than `most` dB, and never add rumble."""
    from scipy.signal import firwin2, welch

    f, p = welch(x, SR, nperseg=4096)
    edge = [80, 280, 1000, 2500, 4000, 6300, 10000, 15000]
    have = np.array([10 * np.log10(p[(f >= a) & (f < b)].mean() + 1e-15) for a, b in zip(edge, edge[1:])])
    want = np.array([v for _, v in SPEECH])
    g = np.clip(want - (have - have[1]), -4, most)
    g[0], g[1] = min(g[0], 0), 0
    at = np.array([0, 60, *[c for c, _ in SPEECH], 17000, SR / 2])
    k = firwin2(1025, at, 10 ** (np.array([g[0], g[0], *g, g[-1] - 6, -30]) / 20), fs=SR)
    return fftconvolve(x, k, "same")


def drum(r, f=52, long=1.9):
    """Trống cái: a big skin drum struck softly."""
    t = np.arange(int(long * SR)) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.55 * np.exp(-t * 28))) / SR
    x = np.sin(ph) * np.exp(-t * 2.6) + 0.35 * np.sin(1.59 * ph) * np.exp(-t * 5) + 0.18 * np.sin(2.14 * ph) * np.exp(-t * 8)
    x += _bp(r.normal(0, 1, len(t)), 120, 900) * np.exp(-t * 60) * 0.5
    return np.tanh(x * 1.2)


def turn(r, before=1.1):
    """What leads into a cut: a breath of strings and skin that grows, then one
    soft stroke of the drum. The ear is already there when the picture changes."""
    n = int(before * SR)
    t = np.arange(n) / SR
    up = _bp(r.normal(0, 1, n), 70, 420) * (t / before) ** 3 * 0.35
    hit = _lp(drum(r, 48), 700) * 0.8
    x = np.zeros(n + len(hit))
    x[:n] += up * np.minimum(1, (before - t) / 0.03)
    soft = np.minimum(1, np.arange(len(hit)) / (0.018 * SR))
    x[n:] += hit * soft
    return x, before


def bowed(r, f, long, swell=0.45):
    """Bowed string: saw through a wooden body, late uneven vibrato."""
    n = int(long * SR)
    t = np.arange(n) / SR
    wob = _lp(r.normal(0, 1, n), 5.5) * 60
    vib = np.clip((t - 0.5) / 0.9, 0, 1) * (0.004 * np.sin(2 * np.pi * np.cumsum(5.0 + 0.5 * wob) / SR)) + 0.0012 * wob
    ph = np.cumsum(f * (1 + vib)) / SR
    x = sum(np.sin(2 * np.pi * k * ph + k) / k ** 1.25 for k in range(1, 15) if k * f < 9000)
    x = x + 0.9 * _bp(x, 240, 420) + 0.5 * _bp(x, 900, 1500)
    x += 0.02 * _bp(r.normal(0, 1, n), 1500, 5000)
    env = np.minimum(1, t / (long * swell)) ** 1.6 * np.minimum(1, (long - t) / (long * 0.35)) ** 1.2
    return x * env * 0.16


def ambience(r, seconds):
    """The room itself, from the first frame to the last: air under a high roof,
    a breeze through the open side, lamp wicks, a bird far away."""
    n = int(seconds * SR)
    out = np.zeros((n, 2))
    gust = _lp(r.normal(0, 1, n), 0.35, 1)
    gust = 0.75 + 0.5 * np.clip(gust / (np.abs(gust).max() + 1e-9), -1, 1)
    for k in range(2):
        w = r.normal(0, 1, n)
        out[:, k] = _lp(w, 260) * 0.030 + _bp(w, 260, 1400, 1) * 0.0040 * gust + _bp(r.normal(0, 1, n), 1400, 9000, 1) * 0.0034 * gust
    t = 0.0
    while t < seconds:  # lamp wicks
        put(out, _hp(r.normal(0, 1, 900), 1800) * np.exp(-np.arange(900) / 90) * r.uniform(0.003, 0.010), t, r.uniform(0.2, 0.8))
        t += r.exponential(0.35)
    for _ in range(int(seconds / 5)):
        t0, f = r.uniform(0, max(0.1, seconds - 1)), r.uniform(2300, 3100)
        for j in range(r.integers(2, 4)):
            q = np.arange(int(0.09 * SR)) / SR
            put(out, np.sin(2 * np.pi * (f + 500 * np.sin(q * 34)) * q) * np.hanning(len(q)) * 0.0030, t0 + j * 0.16, 0.85)
    return out


def mix(seconds, voices=(), steps=(), cloth=None, accents=(), music=True, seed=5):
    """voices: (wav, sr, start, pan, distance). steps: (second, side, weight).
    cloth: (fps, speed track, start). accents: seconds of drum hits.
    The words come first: the score stays well under them and leaves the low end free."""
    from scipy.signal import resample_poly

    r = np.random.default_rng(seed)
    n = int(round(seconds * SR))
    ir = hall()
    dry, wet = np.zeros((n, 2)), np.zeros((n, 2))
    duck = np.zeros(n)
    for wav, sr, at, pan, far in voices:
        x = resample_poly(wav, SR, sr) if sr != SR else np.asarray(wav, float)
        x = presence(_hp(x, 80))
        x = x / (np.sqrt((x[np.abs(x) > 0.02 * np.abs(x).max()] ** 2).mean()) + 1e-9) * 0.115
        x = np.tanh(x * 1.7) / 1.7
        put(dry, x, at, pan, 1.0)
        put(wet, x, at, pan, 0.20 + 0.25 * far)
        i = int(at * SR)
        duck[max(0, i - 6000):i + len(x) + 9000] = 1
    duck = 1 - 0.76 * _lp(duck, 2)  # twelve decibels down while somebody speaks
    fx = np.zeros((n, 2))
    for at, side, w in steps:
        put(fx, step(r, w), at, 0.44 if side == "l" else 0.56, 0.20)
    if cloth is not None:
        fps, sp, at = cloth
        low, high = np.percentile(sp, [30, 95])
        sp = 0.12 + 0.88 * np.clip((sp - low) / max(1e-6, high - low), 0, 1) ** 1.5  # a swish with each step, not a hiss
        env = np.interp(np.arange(int(len(sp) / fps * SR)) / SR, np.arange(len(sp)) / fps, sp)
        env *= np.clip(np.arange(len(env)) / (0.7 * SR), 0, 1)
        put(fx, rustle(r, env), at, 0.5, 0.020)
    score = np.zeros((n, 2))
    if music:
        d3 = 146.83
        put(score, bowed(r, d3 / 2, seconds + 1.5, 0.25), -0.5, 0.35, 0.10)
        put(score, bowed(r, d3, seconds + 1.5, 0.35), -0.5, 0.60, 0.07)
        put(score, bowed(r, d3 * 0.75, seconds * 0.62, 0.5), seconds * 0.36, 0.62, 0.08)
        line = [(0.0, d3 * 1.5, 0.18), (0.17, d3 * 1.335, 0.17), (0.32, d3 * 1.2, 0.20), (0.50, d3 * 1.335, 0.14), (0.63, d3 * 1.5, 0.16), (0.76, d3 * 1.782, 0.26)]
        for u, f, l in line:  # nam ai: re, fa-, sol, la, do
            put(score, bowed(r, f, seconds * l + 0.6, 0.4), u * seconds, 0.58, 0.15 if u < 0.7 else 0.18)
        for at in accents:
            x, lead = turn(r)
            put(score, x, at - lead, 0.5, 0.10)
        score = np.stack([_hp(score[:, k], 45) for k in range(2)], 1)
    rev = lambda x: np.stack([fftconvolve(x[:, k], ir[:, k])[:n] for k in range(2)], 1)
    out = dry + rev(wet) * 0.9 + fx + rev(fx) * 0.6 + (score + rev(score) * 0.45) * duck[:, None] * 0.55 + ambience(r, seconds)[:n]
    fade = np.minimum(1, np.minimum(np.arange(n) / (0.12 * SR), (n - np.arange(n)) / (0.45 * SR)))
    return out * fade[:, None]


def save(path, x):
    import soundfile as sf

    sf.write(str(path), np.clip(x, -1, 1), SR, subtype="PCM_24")
