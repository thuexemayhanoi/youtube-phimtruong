"""V6 walk playback without a video diffusion pass. Uses the rig's exact masks."""
import json
import time
from pathlib import Path

import cv2
import numpy as np

from living import walkshot as ws
from engine import qa, walk, worker as k
from engine.act import FPS


def render(sp, out):
    t = time.monotonic()
    n, lead = sp["frames"], ws.LEAD
    total = n + lead + (-(n + lead - 1)) % 4
    actor, stage, cams = ws.staged(sp, total, lead)
    print("Staged", n, "frames", flush=True)
    marks = []
    # Keep the same nine planes as V5, with V6's own foot contact and head.
    plan = np.empty((n, walk.H, walk.W, 9), np.uint8)
    for j in range(n):
        i = j + lead
        im = stage.frame(actor, i, cams[i])
        plan[j, ..., :3] = np.rint(255 * im.clip(0, 1)).astype(np.uint8)
        marks.append(stage.marks(actor, i, cams[i]))
        plan[j, ..., 3:] = np.dstack([stage.matte, (stage.shade * 255).astype(np.uint8),
                                     (stage.coc * 255).astype(np.uint8), stage.top,
                                     stage.threads, stage.wrap])
        stage.shoes.pop(i, None)
    skirt = np.stack([f["skirt"] for f in actor.frames[lead:lead + n]])
    move = np.linalg.norm(np.diff(skirt - skirt.mean(1, keepdims=True), axis=0), axis=2).mean(1)
    move = np.r_[move[:1], move] / max(1e-8, float(move.max()))
    del actor, stage, skirt
    elapsed = time.monotonic() - t
    print("Guide", round(elapsed, 2), flush=True)
    feet = Path(out).with_suffix(".feet.json")
    note = json.loads(feet.read_text())
    who = np.stack([cv2.resize(m, (walk.W // 2, walk.H // 2), interpolation=cv2.INTER_AREA)
                    for m in plan[..., 3]]).astype(np.float32) / 255
    raw = np.ascontiguousarray(plan[..., :3])
    fixed, who, note, adjustment = ws.ground.hold(raw, who, plan, marks, note, cams[lead:lead + n])
    feet.write_text(json.dumps(note))
    top = int(min(m[3] for m in marks) * who.shape[1])
    np.savez_compressed(Path(out).with_suffix(".who.npz"), top=top,
                        who=np.rint(who[:, top:] * 255).astype(np.uint8))
    # Keep V6's hair, lighting, dye and grade. Restore shared V5 functions on error.
    keep = k.match, k.room, k.crown, k.robe
    k.match, k.room, k.crown = ws.ours(k.match, k.room)
    k.robe = ws.dyed(k.robe)
    try:
        writer = k.Out(out)
        for pic in k.finish(fixed, plan, who, marks, sp):
            writer.add(pic)
        film = writer.done()
    finally:
        k.match, k.room, k.crown, k.robe = keep
    return dict(picture=qa.picture(film), clip=sp["clip"], device="CPU/rig",
                guide_s=round(elapsed, 1), paint_s=0, ground=adjustment,
                s_per_frame=round((time.monotonic() - t) / n, 2),
                steps=sorted([t0, side, 1.0] for side in "lr" for t0 in note[side]["lands"]),
                cloth=[round(float(v), 4) for v in move],
                slip_mm=max((a[2] for side in "lr" for a in note[side]["slip_mm"]), default=0),
                follows=qa.follows(raw, film, plan[..., 3]))
