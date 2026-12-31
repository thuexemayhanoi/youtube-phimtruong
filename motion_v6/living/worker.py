"""One shot in its own process: python -m living.worker spec.json"""

import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

from . import body, close as C, measure, play, walkshot
from engine import act, qa, shot as S, worker as K
from engine.act import FPS

W, H = 1280, 720


def guide(sp, nets):
    """Steps 1 and 2: the acted, moving man in his hall, before anybody paints."""
    from engine.air import Air

    c, n = sp["cast_spec"], sp["frames"]
    v = K._voice(sp)
    speaks = v is not None and not sp.get("hears")
    joy = act.Joy(sp["models"]) if speaks else None
    beats = play.face_beats(dict(sp, pause=play.pause(v["phones"], v["start"]) if speaks else None), sp["beats"])
    a = act.perform(dict(mood=sp["mood"], beats=beats, facing=sp["facing"], mouth=c.get("mouth", 1.0), listen=None if speaks else v), n, v if speaks else None, joy, sp["seed"])
    actor = C.Actor(nets, C.plate(c, sp["size"], sp["facing"]))
    fr = S.Framing(actor, **sp["framing"])
    p = c["plates"][sp["size"]]
    rig = body.Rig(actor, sp["facing"], waist_at=p.get("waist", play.WAIST.get(p["file"])))
    keys, lift, energy, clip = play.body_keys(sp)
    loud = act.loudness(v["wav"], v["sr"], n, v["start"]) if speaks else None
    said = (v["start"], v["start"] + len(v["wav"]) / v["sr"]) if speaks else None
    track = body.chain(n, a["perf"], a["breath"], sp["mood"], sp["facing"], sp["seed"], said, gaussian_filter1d(loud, 2.2) if speaks else None, keys, clip, energy, lift)
    hall, ang = K._set(sp), sp["set_spec"]["angles"][str(sp["facing"])]
    x, y, z = ang["cam"]
    near = sp["size"] == "close"
    lens, blur = ang["focal"] * (1.32 if near else 1.0), 12 if near else 6
    go = 0 if sp["camera"].get("tripod") else 1
    back = lambda i: hall.view((x - go * 0.12 * i / n * sp["facing"], y, z + go * (0.18 if near else 0.10) * i / n), ang["yaw"], lens * (1 + go * 0.012 * i / n), (W, H)).clip(0, 1)
    arm = None
    if sp.get("gesture") == "stop":
        from . import hand

        arm = hand.Act(actor, rig, play.GESTURE, p.get("waist", play.WAIST.get(p["file"])), n, (W, H))
    air = Air(n, sp["seed"] + 7)
    look = dict(blur=blur, seed=sp["seed"], smoke=0.16, front=K._shoulder(sp, n))
    out = dict(im=[], al=[], hd=[], bg=[], ar=[], ow=[], pm=[], mv=[])
    for im, al, hd, bg, mv, ar, ow, pm in C.compose(actor, rig, a, track, back, fr, sp["camera"], air, look, arm):
        for k, q in (("im", im), ("al", al), ("hd", hd), ("bg", bg), ("ar", ar), ("ow", ow), ("pm", pm)):
            out[k].append((q.clip(0, 1) * 255 + 0.5).astype(np.uint8))
        out["mv"].append(mv)
    return {k: np.stack(q) for k, q in out.items()}, dict(actor=actor, fr=fr, act=a, track=track, air=air, look=look, loud=loud, rig=rig, speaks=speaks, arm=arm)


def linen(g):
    """Where his robe is and nothing before it: not his head, and not the arm and hand he lifts.
    An arm going up before a robe that was one dead picture counted as folds that live."""
    part = lambda k: g[k].astype(np.float32) / 255
    return part("al") * (1 - part("hd")) * (1 - part("ar")) * (1 - part("pm"))


def alive(film, g, out):
    """What is known only here: which part of the picture is his robe, and which is he. His outline is
    kept beside the shot, very small: with it the finished film can be searched for a man who
    stopped dead while the lamps behind him went on."""
    him = np.stack([cv2.resize(np.maximum(a, b), (80, 45), interpolation=cv2.INTER_AREA) for a, b in zip(g["al"], g["ar"])])
    np.savez_compressed(Path(out).with_suffix(".him.npz"), him=him)
    return dict(cloth=measure.cloth_life(film, linen(g)), stuck=measure.stuck(film, lambda i: (him[i] / 255).astype(np.float32), close=True))


def close(sp, out):
    from engine import face

    t0 = time.time()
    nets = face.Networks(sp["models"])
    g, k = guide(sp, nets)
    n, q = sp["frames"], sp["painter"]
    t_guide = time.time() - t0
    t0 = time.time()
    cap = C.freedom(C.lead(g["al"]), C.lead(g["hd"]), q["cloth"], q["hall"], q["skin"], (C.lead(g["ar"]), q.get("arm", 0.88)) if k["arm"] else None, C.lead(g["pm"]), q.get("hand", 0.35))
    kept = Path(out).parents[1] / "paint" / f"{C.key(sp['models'], C.lead(g['im']), cap, sp['prompt'], sp['seed'], q)}.pt"
    K._free()
    film = C.paint(sp["models"], C.lead(g["im"]), None, cap, np.load(sp["text"]), sp["seed"], q["steps"], kept, log=lambda x: print(x, flush=True), hall=q["hall"])[C.lead_in(n):]
    t_paint = time.time() - t0
    t0 = time.time()
    who = C.outlines(film, g, sp["models"])
    t_cut = time.time() - t0
    w = K.Out(out)
    for i, im in enumerate(C.unite(film, g, k, who)):
        w.add(S.grade(im, sp["start"] + i))
    film = w.done()
    actor, fr = k["actor"], k["fr"]
    ex, ey = actor.eyes * fr.s + fr.o
    fh = actor.face_h * fr.s
    m = dict(picture=qa.picture(film), face=qa.face(nets, film, (ex, ey + 0.15 * fh, 0.85 * fh), actor.p, sp["models"], k["loud"], 1 if k["speaks"] else 2)[0],
             acting=k["act"]["log"], joints_near_limit=k["track"][2], **alive(film, g, out),
             device=nets.device, guide_s=round(t_guide, 1), paint_s=round(t_paint, 1), outline_s=round(t_cut, 1), finish_s=round(time.time() - t0 - t_cut, 1), s_per_frame=round((t_guide + t_paint + time.time() - t0) / n, 2))
    return m


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = Path(spec["out"])
    if spec.get("rig_preview"):
        import rig_preview
        m = getattr(rig_preview, spec["kind"])(spec, out)
        m["mode"] = "rig_preview"
    else:
        m = dict(close=close, walk=walkshot.walking)[spec["kind"]](spec, out)
    m["faults"] = qa.verdict(spec["kind"], m)
    import resource

    m["peak_ram_gb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2)
    out.with_suffix(".json").write_text(json.dumps(m, ensure_ascii=False, indent=1))
    print(json.dumps(m["faults"], ensure_ascii=False))
