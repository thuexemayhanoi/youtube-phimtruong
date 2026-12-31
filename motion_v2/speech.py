"""Offline Vietnamese speech and sample-aligned viseme track. No audio service."""

import ctypes as C, json, wave
from pathlib import Path
import numpy as np


class Event(C.Structure):
    _fields_ = [(k, C.c_int) for k in "kind uid pos length ms sample".split()] + [
        ("user", C.c_void_p),
        ("phoneme", C.c_char * 8),
    ]


def synth(text, out):
    import espeakng_loader as es

    lib = es.load_library()
    rate = lib.espeak_Initialize(2, 30, es.get_data_path().encode(), 1)
    if rate < 1 or lib.espeak_SetVoiceByName(b"vi") != 0:
        raise RuntimeError("vi unavailable")
    lib.espeak_SetParameter(1, 146, 0)
    audio = []
    events = []

    @C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_int, C.POINTER(Event))
    def callback(w, n, ev):
        if w:
            audio.append(C.string_at(w, n * 2))
        i = 0
        while ev[i].kind:
            x = ev[i]
            if x.kind == 7:
                events.append([x.ms / 1000, x.phoneme.decode()])
            i += 1
        return 0

    lib.espeak_SetSynthCallback(callback)
    data = text.encode() + b"\0"
    if lib.espeak_Synth(data, len(data), 0, 1, 0, 1, None, None):
        raise RuntimeError("synthesis")
    lib.espeak_Synchronize()
    pcm = b"".join(audio)
    with wave.open(str(out) + ".wav", "wb") as f:
        f.setparams((1, 2, rate, 0, "NONE", ""))
        f.writeframes(pcm)
    Path(str(out) + ".json").write_text(
        json.dumps(
            dict(text=text, seconds=len(pcm) / 2 / rate, phones=events),
            ensure_ascii=False,
        )
    )
    return events


if __name__ == "__main__":
    print(
        synth(
            "Bà con mau lên núi! Nước đang dâng cao. Mọi người bám vào dây, đừng bỏ ai lại phía sau!",
            "/tmp/vi",
        )
    )


def viseme(phone):
    p = phone.strip("',:%")
    if not p or p.startswith("_"):
        return [0, 0, 0, 0]
    if p in ("m", "b", "p"):
        return [0, 0, 0.76, 0]
    if p in ("f", "v"):
        return [0.06, 0, 0.21, 0.18]
    if p[0] in "ouOw":
        return [0.37 if p[0] == "O" else 0.205, 0.76, 0, 0]
    if p[0] in "aA":
        return [0.56, 0, 0, 0.12]
    if p[0] in "ieEjI":
        return [0.19, 0, 0, 0.57]
    if p[0] in "y@":
        return [0.32, 0.12, 0, 0.09]
    return [0.115, 0, 0, 0.23]


def lips(events, t):
    """Smooth coarticulation with explicit stops on bilabials."""
    phones = np.array([a for a, b in events])
    idx = np.searchsorted(phones, t, side="right") - 1
    if idx < 0 or idx >= len(events) - 1:
        return {}
    a, p = events[idx]
    b, q = events[idx + 1]
    v = np.array(viseme(p))
    if p not in ("m", "p", "b"):
        weight = max(0, 1 - (b - t) / min(0.055, b - a))
        v = v * (1 - weight) + np.array(viseme(q)) * weight
    return dict(zip(("jaw", "round", "press", "wide"), v))
