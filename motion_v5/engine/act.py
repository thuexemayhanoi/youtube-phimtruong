"""Acting: turns a line of dialogue and a mood into face, eye and head tracks.

Sources of movement, in order of weight:
  * JoyVASA (MIT), a network trained on real speakers, hears the voice and gives
    the whole face and head a performance for it;
  * the V3 Vietnamese visemes, timed to the voice, put the lips where the
    consonants need them (b, m, p shut; o, u rounded);
  * V4 recordings of a person standing still give the head and the body their
    restlessness. Nothing here is a sine wave;
  * directed beats: look down, think, look up. Eyes move first, the head follows.
"""

import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot

ROOT = Path(__file__).resolve().parents[2]
FPS = 24
LIPS = [6, 12, 14, 17, 19, 20]  # implicit points that belong to the mouth


# ---------------------------------------------------------------- voice timing
def _mfcc(x, sr, hop=0.01, bands=26, keep=13):
    n, h = int(0.025 * sr), int(hop * sr)
    x = np.append(x[0], x[1:] - 0.97 * x[:-1])
    x = np.pad(x, (n // 2, n))
    k = (len(x) - n) // h
    f = np.lib.stride_tricks.sliding_window_view(x, n)[::h][:k] * np.hanning(n)
    p = np.abs(np.fft.rfft(f, 1024)) ** 2
    mel = lambda q: 2595 * np.log10(1 + q / 700)
    e = 700 * (10 ** (np.linspace(mel(80), mel(min(7600, sr / 2)), bands + 2) / 2595) - 1)
    b = np.arange(513) * sr / 1024
    fb = np.maximum(0, np.minimum((b - e[:-2, None]) / (e[1:-1] - e[:-2])[:, None], (e[2:, None] - b) / (e[2:] - e[1:-1])[:, None]))
    m = np.log(p @ fb.T + 1e-8)
    d = np.cos(np.pi * np.arange(keep)[:, None] * (np.arange(bands) + 0.5) / bands)
    c = m @ d.T
    c = c[:, 1:]
    return (c - c.mean(0)) / (c.std(0) + 1e-6)


def phones(wav, sr, text):
    """When each Vietnamese sound happens in `wav`. eSpeak NG says the same text
    with known timing; dynamic time warping carries that timing over."""
    import tempfile

    import soundfile as sf

    sys.path.append(str(ROOT / "motion_v2"))
    from speech import synth

    tmp = Path(tempfile.mkdtemp()) / "ref"
    events = synth(text, tmp)
    ref, rs = sf.read(str(tmp) + ".wav")
    a, b = _mfcc(ref.astype(float), rs), _mfcc(wav.astype(float), sr)
    d = np.linalg.norm(a[:, None] - b[None], axis=2)
    n, m = d.shape
    cost = np.full((n + 1, m + 1), np.inf)
    cost[0, 0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost[i, j] = d[i - 1, j - 1] + min(cost[i - 1, j - 1], cost[i - 1, j] + 0.3, cost[i, j - 1] + 0.3)
    i, j, path = n, m, []
    while i > 0 and j > 0:
        path.append((i - 1, j - 1))
        k = int(np.argmin([cost[i - 1, j - 1], cost[i - 1, j], cost[i, j - 1]]))
        i, j = (i - 1, j - 1) if k == 0 else (i - 1, j) if k == 1 else (i, j - 1)
    path = np.array(path[::-1], float)
    u, idx = np.unique(path[:, 0], return_inverse=True)
    v = np.bincount(idx, path[:, 1]) / np.bincount(idx)
    out = [[float(np.interp(t / 0.01, u, v) * 0.01), p] for t, p in events]
    return snap(out, wav.astype(float), sr), float(d[path[:, 0].astype(int), path[:, 1].astype(int)].mean())


def vowel(p):
    p = p.strip("',:%")
    return bool(p) and p[0] in "aAeEiIoOuUy@3V"


def snap(events, wav, sr, reach=0.09):
    """Warping is right to a tenth of a second; lips need better. A vowel begins
    where the mouth opens, and there the band from 500 to 4000 Hz jumps up; it
    ends where that band falls. Move each such boundary to the nearest jump."""
    from scipy.signal import butter, sosfiltfilt

    x = sosfiltfilt(butter(4, [500, min(4000, sr * 0.45)], "band", fs=sr, output="sos"), wav)
    h = sr // 200  # 5 ms
    e = np.convolve(x ** 2, np.ones(3 * h) / (3 * h), "same")[::h]
    e = np.log10(e + 1e-7 * e.max() + 1e-12)
    jump = np.gradient(gaussian_filter1d(e, 2.2)) * 200  # tenfolds per second
    out = [list(q) for q in events]
    for i in range(1, len(out)):
        a, b = vowel(out[i - 1][1]), vowel(out[i][1])
        if a == b:
            continue
        t = out[i][0]
        lo = max(out[i - 1][0] + 0.02, t - reach)
        hi = min(events[i + 1][0] - 0.03 if i + 1 < len(events) else t, t + reach)
        k = np.arange(int(lo * 200), max(int(lo * 200) + 1, int(hi * 200)))
        k = k[(k >= 0) & (k < len(jump))]
        if len(k) == 0:
            continue
        score = (jump[k] if b else -jump[k]) - 60 * np.abs(k / 200 - t)
        if score.max() > 1.5:
            out[i][0] = float(k[score.argmax()] / 200)
    for i in range(1, len(out)):
        out[i][0] = max(out[i][0], out[i - 1][0] + 0.005)
    return out


def lips_for(p, before=""):
    """One Vietnamese sound -> jaw, rounding, lips pressed, corners wide."""
    q, r = p.strip("',:%"), before.strip("',:%")
    if not q or q.startswith("_"):
        return 0, 0, 0, 0
    if q in ("m", "b", "p"):
        return 0, 0, 0.76, 0
    if q in ("f", "v"):
        return 0.06, 0, 0.21, 0.18
    if q in ("N", "k", "c") and r[:1] in ("o", "O", "u"):
        return 0.02, 0.55, 0.60, 0  # "ong", "ốc": Vietnamese shuts the lips on these endings
    if q.startswith("e-"):
        return 0.42, 0, 0, 0.35  # the a of "mạnh"
    if q[0] == "O":
        return 0.40, 0.62, 0, 0
    if q[0] == "o":
        return 0.38, 0.72, 0, 0
    if q[0] in "uUw":
        return 0.26, 0.80, 0, 0
    if q[0] in "aA":
        return 0.56, 0, 0, 0.12
    if q[0] in "eE":
        return 0.27, 0, 0, 0.48
    if q[0] in "iIj":
        return 0.15, 0, 0, 0.60
    if q[0] == "@":
        return 0.43, 0, 0, 0.10
    if q[0] == "y":
        return 0.17, 0, 0, 0.18
    return 0.115, 0, 0, 0.23


def mouth(events, n, start, end):
    """Sounds -> lip tracks on the film clock, with co-articulation. The lips
    get ready a moment before the sound, as real ones do."""
    fine, early = 8, 0.022
    t = np.arange(n * fine) / (FPS * fine) - start + early
    tr = np.zeros((len(t), 4))
    ts = [e[0] for e in events] + [end - start]
    names = [e[1] for e in events]
    for i, ((a, p), b) in enumerate(zip(events, ts[1:])):
        shape = lips_for(p, names[i - 1] if i else "")
        if shape[1] and shape[2]:  # "công": the lips stay round and open for most of the ending and meet only at its close
            tr[(t >= a) & (t < b)] = 0.22, 0.72, 0, 0
            a = max(a + 0.4 * (b - a), b - 0.10)
        tr[(t >= a) & (t < b)] = shape
    jaw, rnd, press, wide = tr.T
    g = lambda x, ms: gaussian_filter1d(x, ms / 1000 * FPS * fine)
    closed = np.clip(g((press > 0.5).astype(float), 33) * 1.40, 0, 1)  # lips take three pictures to meet and part
    teeth = np.clip(g(((press > 0.1) & (press < 0.5)).astype(float), 24), 0, 1)
    s = slice(fine // 2, None, fine)
    return dict(open=g(jaw, 46)[s], round=g(rnd, 42)[s], wide=g(wide, 42)[s], closed=closed[s], teeth=teeth[s])


def loudness(wav, sr, n, start):
    h = sr // 200
    e = np.sqrt(np.convolve(wav ** 2, np.ones(h * 6) / (h * 6), "same"))[::h]
    t = np.arange(n) / FPS - start
    x = np.interp(t, np.arange(len(e)) / 200, e, left=0, right=0)
    return gaussian_filter1d(x / (np.percentile(e, 95) + 1e-6), 0.8).clip(0, 1.2)


# ------------------------------------------------------- learned performance
class Joy:
    """JoyVASA through ONNX Runtime: 16 kHz voice -> expression and head pose."""

    def __init__(self, models):
        import onnxruntime as ort

        root = Path(models) / "joy"
        o = ort.SessionOptions()
        o.log_severity_level = 3
        self.a = ort.InferenceSession(str(root / "joyvasa_audio_feat.onnx"), o, providers=["CPUExecutionProvider"])
        self.d = ort.InferenceSession(str(root / "joyvasa_denoise_step.onnx"), o, providers=["CPUExecutionProvider"])
        self.k = {k: v.astype(np.float32) for k, v in np.load(root / "joyvasa_runtime.npz").items()}

    def __call__(self, wav16, seed=0, guide=1.2):
        k = self.k
        x = (wav16 - wav16.mean()) / (wav16.std() + 1e-5)
        blocks = int(np.ceil(len(x) / 64000))
        x = np.pad(x, (0, blocks * 64000 - len(x))).astype(np.float32)
        pm, pa = k["start_motion_feat"], k["start_audio_feat"]
        rng = np.random.default_rng(seed)
        out = []
        for b in range(blocks):
            af = self.a.run(None, {"audio": x[None, b * 64000:(b + 1) * 64000]})[0]
            null = np.broadcast_to(k["null_audio_feat"], af.shape).astype(np.float32)
            z = rng.standard_normal((1, 100, 73)).astype(np.float32)
            for t in range(50, 0, -1):
                f = lambda a: self.d.run(None, dict(motion_feat=z, audio_feat=a, prev_motion_feat=pm, prev_audio_feat=pa, step=np.array([t])))[0][:, -100:]
                u, c = f(null), f(af)
                y = u + guide * (c - u)
                ab, abp, al = k["alpha_bars"][t], k["alpha_bars"][t - 1], k["alphas"][t]
                c0 = (1 - abp) * np.sqrt(al) / (1 - ab)
                c1 = (1 - al) * np.sqrt(abp) / (1 - ab)
                z = (c0 * z + c1 * y + (k["sigmas_inflex"][t] * rng.standard_normal(z.shape) if t > 1 else 0)).astype(np.float32)
            out.append(z[0])
            pm, pa = z[:, -10:], af[:, -10:]
        m = np.concatenate(out)
        exp = m[:, :63] * k["tpl_std_exp"] + k["tpl_mean_exp"]
        lin = lambda s, q: m[:, s] * (k[f"tpl_max_{q}"] - k[f"tpl_min_{q}"]) + k[f"tpl_min_{q}"]
        return dict(exp=exp.reshape(-1, 21, 3), pitch=lin(slice(67, 68), "pitch")[:, 0], yaw=lin(slice(68, 69), "yaw")[:, 0],
                    roll=lin(slice(69, 70), "roll")[:, 0])


# ---------------------------------------------------------- recorded stillness
def stillness(n, seed=0, clip="100s-dung-tho"):
    """Head angles (degrees) and body sway (metres) of a real person standing."""
    for p in ("motion_v2", "motion_v4"):
        if str(ROOT / p) not in sys.path:
            sys.path.append(str(ROOT / p))
    from clips import load

    m = load(clip)
    rng = np.random.default_rng(seed)
    span = n / FPS
    a = rng.uniform(0.5, max(0.6, m.seconds - span - 0.5))
    t = np.clip(a + np.arange(n) / FPS, 0, m.seconds - 1e-3)
    src = np.arange(len(m)) / m.fps
    rel = np.einsum("nji,njk->nik", m.rot["spine-3"], m.rot["head"])
    e = Rot.from_matrix(rel).as_euler("YXZ", degrees=True)
    head = np.stack([np.interp(t, src, gaussian_filter1d(e[:, i], 2)) for i in range(3)], 1)
    chest = np.stack([np.interp(t, src, gaussian_filter1d(m.pos["spine-3"][:, i], 2)) for i in range(3)], 1)
    head -= head.mean(0)
    chest -= chest.mean(0)
    return dict(yaw=head[:, 0], pitch=head[:, 1], roll=head[:, 2], sway=chest)


def breath(n, speech=(), seed=0):
    """Chest rise 0..1. Uneven cycles; a quick draw of air just before speaking."""
    rng = np.random.default_rng(seed)
    t = np.arange(n) / FPS
    y = np.zeros(n)
    clock = -rng.uniform(0.3, 2.0)
    while clock < n / FPS:
        rise, fall, rest, amp = rng.uniform(1.0, 1.5), rng.uniform(1.5, 2.3), rng.uniform(0.15, 0.6), rng.uniform(0.7, 1.0)
        for a, b in speech:
            if clock < a - 0.1 and clock + rise + fall > a - 0.45:
                clock, rise, fall, amp = a - 0.5, 0.42, max(1.2, b - a), 1.25
        u, v = (t - clock) / rise, (t - clock - rise) / fall
        ease = lambda x: x * x * (3 - 2 * x)
        y += amp * np.where((u >= 0) & (u < 1), ease(u.clip(0, 1)), 0) + amp * np.where((v >= 0) & (v < 1), 1 - ease(v.clip(0, 1)), 0)
        clock += rise + fall + rest
    return gaussian_filter1d(y, 1.5)


# --------------------------------------------------------------------- direction
BODY = {"lo lắng": 1.1, "tức giận": 1.0, "buồn": 0.7, "suy tư": 1.0, "bình thản": 0.6, "cương quyết": 0.45, "uy nghiêm": 0.35}  # how much the body joins in: authority stands still
MOODS = {  # resting face, head energy, blinks per minute; what the brow does through a line (start, stress, end):
    # `arc` raises it or draws it together, `stern` presses it down over the eyes or, below zero, lets its inner ends rise in worry
    "lo lắng": dict(brow=-5, lid=-0.27, smile=-0.60, pitch=1.0, energy=1.15, blink=13, arc=(-7, -22, -13), stern=(-24, -47, -34)),
    "suy tư": dict(brow=-2, lid=0.08, smile=-0.10, pitch=1.0, energy=0.55, blink=9, arc=(3, -7, -2), stern=(2, 6, 3)),
    "buồn": dict(brow=-1, lid=0.18, smile=-0.26, pitch=3.0, energy=0.55, blink=10, arc=(-2, -12, -6), stern=(-12, -26, -18)),
    "tức giận": dict(brow=-10, lid=0.03, smile=-0.25, pitch=1.5, energy=1.25, blink=6, arc=(-3, -8, -5), stern=(10, 20, 14)),
    "cương quyết": dict(brow=-3, lid=0.02, smile=-0.16, pitch=0.0, energy=1.15, blink=7, arc=(5, -10, -2), stern=(1, 22, 9)),
    "uy nghiêm": dict(brow=0, lid=0.03, smile=-0.08, pitch=-1.0, energy=0.6, blink=7, arc=(2, -6, 0), stern=(3, 10, 5)),
    "bình thản": dict(brow=3, lid=0.0, smile=0.03, pitch=0.0, energy=0.6, blink=11, arc=(3, 6, 2), stern=(0, 0, 0)),
}


def ease(keys, n):
    """Minimum-jerk path through (second, value) keys."""
    t, y = np.arange(n) / FPS, np.zeros(n)
    k = sorted(keys)
    y[:] = k[0][1]
    for (a, u), (b, v) in zip(k, k[1:]):
        s = ((t - a) / max(b - a, 1e-6)).clip(0, 1)
        y = np.where(t >= a, u + (v - u) * s ** 3 * (10 - 15 * s + 6 * s * s), y)
    return y


def spring(x, hz=1.6, damp=0.35):
    """Something loose that hangs from x: overshoots, then settles."""
    y, v, out, w, h = float(x[0]), 0.0, [], 2 * np.pi * hz, 1 / FPS / 6
    for a in x:
        for _ in range(6):
            v += (w * w * (a - y) - 2 * damp * w * v) * h
            y += v * h
        out.append(y)
    return np.array(out)


def blinks(n, per_minute, shifts=(), quiet=(), seed=0):
    rng = np.random.default_rng(seed)
    at, t = [], rng.uniform(0.6, 2.2)
    while t < n / FPS - 0.2:
        at.append(t)
        t += rng.uniform(0.55, 1.6) * 60 / per_minute
    for s in shifts:  # people blink as the eyes jump
        at = [a for a in at if abs(a - s) > 1.3] + [s + 0.02]
    at = sorted(a for a in at if not any(p <= a <= q for p, q in quiet))
    f, y = np.arange(n) / FPS, np.zeros(n)
    for a in at:
        d = f - a
        y = np.maximum(y, np.where(d < 0, 1 + d / 0.075, np.where(d < 0.045, 1.0, 1 - (d - 0.045) / 0.19)).clip(0, 1))
    return y, at


def perform(shot, n, voice=None, joy=None, seed=0):
    """shot: dict(mood, beats, energy, facing). voice: dict(wav, sr, start, phones).
    Yaw and gaze_x count towards the camera, so they work on either side of the set.
    Returns the control tracks `face.Portrait.render` plays, and a log."""
    from .face import shape

    facing = shot.get("facing", 1)

    mood = MOODS[shot.get("mood", "bình thản")]
    still = stillness(n, seed)
    t = np.arange(n) / FPS
    beats = shot.get("beats", {})
    key = lambda k, z=0.0: ease(beats[k], n) if k in beats else np.full(n, z)
    pitch, yaw, roll = key("pitch"), key("yaw"), key("roll")
    gx, gy = key("gaze_x"), key("gaze_y")
    # The eyes lead: they are where the head will be 160 ms from now, then settle.
    lead = 0.16
    ahead = lambda x: np.interp(t + lead, t, x) - x
    gx = gx + 1.1 * ahead(yaw) / max(lead, 1e-3) * 0.16 * 1.2
    gy = gy - 1.0 * ahead(pitch) / max(lead, 1e-3) * 0.16 * 1.2
    rng = np.random.default_rng(seed + 11)  # small jumps of a living eye
    sac, c = np.zeros((n, 2)), 0.0
    while c < n / FPS:
        i = int(c * FPS)
        sac[i:] = rng.normal(0, [1.5, 0.9])
        c += rng.uniform(0.3, 1.5)
    gx, gy = gx + gaussian_filter1d(sac[:, 0], 0.45), gy + gaussian_filter1d(sac[:, 1], 0.45)
    ctl = dict(brow=mood["brow"] + key("brow"), stern=mood["stern"][0] + key("stern"), smile=mood["smile"] * 0.5 + key("smile"), gaze_x=gx, gaze_y=gy)
    speech, log = (), {}
    exp = np.zeros((n, 21, 3), np.float32)
    e = shot.get("energy", mood["energy"])
    if voice is not None:
        a, dur = voice["start"], len(voice["wav"]) / voice["sr"]
        speech = ((a, a + dur),)
        m = mouth(voice["phones"], n, a, a + dur)
        loud = loudness(voice["wav"], voice["sr"], n, a)
        gate = gaussian_filter1d(((t > a - 0.08) & (t < a + dur + 0.06)).astype(float), 1.0)
        shut = 1 - m["closed"]
        drive = (0.55 + 0.45 * loud) * gate
        jaw = 150 * m["open"] * shut * drive * shot.get("mouth", 1.0)  # a heavy beard needs a wider mouth
        ctl["open"] = 74 * np.tanh(jaw / 74)  # 45 is clear speech, 80 would be shouting
        ctl["wide"] = 15 * m["wide"] * shut * gate
        ctl["round"] = 13 * m["round"] * shut * gate
        ctl["pout"] = 26 * m["round"] * shut * gate
        # Brows and head answer the stressed syllables; the brow also has a line of its own.
        beat = gaussian_filter1d(loud, 2.2) * gate
        top = a + dur * float(np.clip((loud * (t - a)).sum() / max(1e-6, loud.sum() * dur), 0.35, 0.75))
        line = lambda first, hard, last: ease([(max(0, a - 0.5), first * 0.4), (a + 0.12, first), (top, hard), (a + dur - 0.05, hard * 0.7), (a + dur + 0.7, last)], n)
        ctl["brow"] = ctl["brow"] + line(*mood["arc"]) - 8 * e * (beat - beat.mean()) * gate
        ctl["stern"] = ctl["stern"] - mood["stern"][0] + line(*mood["stern"])
        if joy is not None:
            import scipy.signal as ss

            pad = np.zeros(int(16000 * 0.6))
            w16 = ss.resample_poly(voice["wav"], 16000, voice["sr"])
            j = joy(np.concatenate([pad, w16, pad]).astype(np.float32), seed)
            tj = np.arange(len(j["pitch"])) / 25 - 0.6
            at = lambda q: np.interp(t - a, tj, q)
            rest = j["exp"][:8].mean(0)
            je = np.stack([np.stack([at(j["exp"][:, p, x] - rest[p, x]) for x in range(3)], 1) for p in range(21)], 1)
            wgt = np.zeros(21)
            wgt[LIPS] = 0.35
            for p in (3, 7, 13, 16, 18):
                wgt[p] = 0.5  # cheeks and jaw line
            exp += (je * wgt[None, :, None] * (gate * (0.25 + 0.75 * shut))[:, None, None]).astype(np.float32)
            for q, tgt, amp in (("pitch", "p", 0.80), ("yaw", "y", 0.60), ("roll", "r", 0.65)):
                x = gaussian_filter1d(at(j[q]), 1.2)
                x = (x - np.median(x)) * amp * e * gaussian_filter1d(gate, 5)
                pitch, yaw, roll = (pitch + x, yaw, roll) if tgt == "p" else (pitch, yaw + x, roll) if tgt == "y" else (pitch, yaw, roll + x)
        # Swallow a moment after the last word.
        s = a + dur + 0.55
        if s < n / FPS - 0.2:
            g = np.exp(-0.5 * ((t - s) / 0.11) ** 2)
            ctl["open"] = ctl["open"] - 14 * g
            pitch = pitch - 0.9 * np.exp(-0.5 * ((t - s - 0.05) / 0.16) ** 2)
        log["speech"] = [round(a, 3), round(a + dur, 3)]
    elif shot.get("listen"):  # a listener reacts to the stresses of the other voice
        lw = shot["listen"]
        loud = loudness(lw["wav"], lw["sr"], n, lw["start"])
        r = gaussian_filter1d(np.roll(loud, 5), 3.0)
        ctl["brow"] = ctl["brow"] - 5 * r
        pitch = pitch + 1.2 * r
    pitch = pitch + mood["pitch"] + 1.3 * e * still["pitch"]
    yaw, roll = yaw + 1.3 * e * still["yaw"], roll + 1.2 * e * still["roll"]
    dy, dp = np.gradient(yaw) * FPS, np.gradient(pitch) * FPS
    sp = np.hypot(dy, dp)
    shifts = [float(t[i]) for i in range(2, n - 2) if sp[i] > 26 and sp[i] == sp[max(0, i - 8):i + 9].max()]
    if speech:  # people blink as a phrase ends
        shifts.append(min(speech[0][1] + 0.22, n / FPS - 0.35))
    if speech and speech[0][0] > 0.35:  # and never on the first strong word
        shot = dict(shot, no_blink=[*shot.get("no_blink", ()), (speech[0][0] - 0.1, speech[0][0] + 0.6)])
    cut = [(-1, 0.45), (n / FPS - 0.2, n / FPS + 1)]  # a shot never opens or ends on closed eyes
    b, at_b = blinks(n, mood["blink"], shifts, [*shot.get("no_blink", ()), *cut], seed + 5)
    lid = mood["lid"] + key("lid")
    exp += shape(dict(ctl, gaze_x=-ctl["gaze_x"] * facing))  # the network counts to the right of the picture
    br = breath(n, speech, seed + 3)
    if "sigh" in beats:  # one deep breath that everybody can see
        br = 0.45 * br + key("sigh")
    # The whole body speaks. It follows the head late and less, leans into a line, and
    # nods with the stressed words the way a heavy thing does: late, and past the mark.
    # Measured against a filmed actor: his shoulders travel some 50 pixels a second.
    lean = 0.33 * gaussian_filter1d(np.interp(t - 0.14, t, pitch), 4.0) + key("lean")
    if speech:
        by = e * BODY.get(shot.get("mood"), 0.6)
        lean = lean + 2.4 * by * gaussian_filter1d(((t > a - 0.25) & (t < a + dur)).astype(float), 6.0)
        lean = lean + spring(3.0 * by * (beat - beat.mean()) * gate, 1.4, 0.45)
    log.update(blinks=[round(x, 2) for x in at_b], shifts=[round(x, 2) for x in shifts])
    perf = dict(exp=exp, pitch=pitch.astype(np.float32), yaw=(yaw * facing).astype(np.float32), roll=(roll * facing).astype(np.float32),
                lid=np.maximum(lid, b).clip(-0.4, 1).astype(np.float32))
    return dict(perf=perf, breath=br, lean=lean, facing=facing, sway=still["sway"] * (1.3 + 0.7 * e), ctl={k: np.asarray(v) for k, v in ctl.items()}, log=log)
