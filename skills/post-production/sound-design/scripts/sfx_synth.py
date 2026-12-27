"""Tổng hợp Foley/SFX nguyên bản (không mẫu ghi âm) và đo lại phổ. Dùng: sfx_synth.py drum|thunder|step|river|wind|bronze|quake --out s.wav [--dur 4]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, SR * .49)], "band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def room(x, t, wet, r):
    n = int(t * SR); ir = lp(r.normal(size=n) * np.exp(-6.9 * np.arange(n) / n), 3500); ir /= np.sqrt((ir ** 2).sum()); return x + wet * fftconvolve(x, ir)[:len(x)]
def make(kind, dur, seed):
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR; z = r.normal(size=n)
    def slow(f): q = lp(r.normal(size=n), f, 1); return np.clip(.5 + q / (q.std() * 4 + 1e-9), .05, 1.2)
    modes = lambda f0, M: sum(A * np.sin(2 * np.pi * f0 * k * t * (1 + .015 * np.exp(-30 * t)) + p) * np.exp(-t * d) for k, A, d, p in M)
    if kind == "drum": return room(modes(88, ((1, 1, 1.7, 0), (1.52, .6, 2.4, 1), (2.31, .45, 3.1, 2), (3.17, .3, 4, .5), (4.66, .22, 5.5, 1.5), (6.9, .12, 8, 0))) + .5 * bp(z, 300, 2500) * np.exp(-t * 60), 2.2, .35, r), (60, 420)   # trống đồng: phách không điều hoà
    if kind == "bronze": return room(modes(640, ((1, .6, 3, 0), (1.77, 1, 3.5, 1), (2.98, .8, 5, 2), (4.48, .6, 7, .3), (6.73, .4, 11, .9), (9.6, .25, 16, 0))) + .6 * bp(z, 2500, 9000) * np.exp(-t * 90), 1.2, .2, r), (600, 5000)
    if kind == "thunder":
        e = np.zeros(n)
        for s, A, d in [(.05, 1, 5)] + [(r.uniform(.2, dur * .6), r.uniform(.25, .8), r.uniform(.8, 2.5)) for _ in range(7)]: k = int(s * SR); e[k:] += A * np.exp(-t[:n - k] * d)
        return room(lp(z, 140, 3) * e * 7 + bp(z, 200, 2200) * np.exp(-((t - .06) / .09) ** 2) * .9, 3, .5, r), (20, 300)
    if kind == "quake": return lp(z, 55, 3) * 6 * slow(2) + bp(z, 80, 400) * slow(6) ** 3 * .8, (8, 120)
    if kind == "step":
        x = np.zeros(n); g = .56; k = int(.18 * SR)
        for i in range(int(dur / g)):
            s = max(0, int((i * g + .05 + r.normal(0, .012)) * SR)); m = min(k, n - s); u = t[:m]
            if m > 0: x[s:s + m] += r.uniform(.8, 1) * (np.sin(2 * np.pi * (75 - 90 * u) * u) * np.exp(-u * 38) + .35 * bp(r.normal(size=m), 500, 4200) * (np.exp(-u * 55) + .5 * np.exp(-((u - .07) / .02) ** 2)))
        return room(x, .35, .12, r), (30, 4500)
    if kind == "river": return bp(z, 250, 5200) * .5 * slow(3) + sum(bp(r.normal(size=n), f, f * 1.5) * slow(9) ** 2 * .5 for f in (420, 700, 1150)), (250, 5000)
    return sum(bp(r.normal(size=n), f, f * 1.35) * slow(.6) ** 2 * A for f, A in ((180, 1), (330, .8), (620, .45))), (120, 900)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("kind", choices="drum thunder step river wind bronze quake".split()); a.add_argument("--out", required=True); a.add_argument("--dur", type=float, default=4); a.add_argument("--seed", type=int, default=1); a.add_argument("--peak-db", type=float, default=-3); a = a.parse_args(); R = Report("sfx_synth"); x, (lo, hi) = make(a.kind, a.dur, a.seed); f = int(.08 * SR); x -= x.mean(); x[-f:] *= np.linspace(1, 0, f); x[:96] *= np.linspace(0, 1, 96); x *= 10 ** (a.peak_db / 20) / abs(x).max(); wavfile.write(a.out, SR, (x * 32767).astype(np.int16))
    S = abs(np.fft.rfft(x)) ** 2; F = np.fft.rfftfreq(len(x), 1 / SR); band = float(S[(F >= lo) & (F <= hi)].sum() / S.sum()); R.need(band > .6, f"chỉ {band:.0%} năng lượng nằm trong dải {lo}-{hi} Hz của {a.kind}"); R.need(np.isfinite(x).all(), "tín hiệu hỏng"); R.data = {"kind": a.kind, "dur_s": a.dur, "rms_db": round(float(20 * np.log10(np.sqrt((x ** 2).mean()))), 1), "band_energy": round(band, 2), "note": "đo phổ; vẫn phải nghe bằng tai trước khi dùng"}; R.done()
