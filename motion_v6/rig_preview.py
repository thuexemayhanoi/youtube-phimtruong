"""V6 performance preview on CPUs without the 21 GB FastWan weights.

Use the same shots, recordings, face networks, mesh and audio as the full
engine. No generative cloth repaint. Separate cache keys and output names.
"""
import importlib.util
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENV = Path(os.environ.get("V5_HOME", Path.home() / ".cache" / "motion_v5")) / "venv"
if __name__ == "__main__" and Path(sys.prefix) != VENV and (VENV / "bin" / "python").exists():
    os.execv(VENV / "bin" / "python", [str(VENV / "bin" / "python"), *sys.argv])

# Both generations have a studio.py. Resolve by path even when V5 was imported first.
_studio = importlib.util.spec_from_file_location("preview_studio_v6", HERE / "studio.py")
v6 = importlib.util.module_from_spec(_studio)
_studio.loader.exec_module(v6)


class Preview(v6.Studio):
    def __init__(self, args):
        if not args.out:
            args.out = str(HERE / "out" / (Path(args.script).stem + "-rig.mp4"))
        super().__init__(args)
        self.log["mode"] = "V6 rig preview without FastWan"

    def prompts(self, specs):
        # No text encoder is needed when the visual guide is the output.
        pass

    def spec(self, shot):
        spec = super().spec(shot)
        spec["rig_preview"] = True
        extras = [HERE / "rig_walk.py"] if spec["kind"] == "walk" else []
        spec["key"] = v6.base.sha("rig-preview", spec["key"], spec["start"], Path(__file__), *extras)
        spec["out"] = str(self.work / "shots" / (spec["key"] + ".mkv"))
        return spec


def close(spec, out):
    import numpy as np
    from engine import face, qa, shot, worker
    from living import close as layers
    from living.worker import alive, guide

    start = time.monotonic()
    import cv2
    import onnxruntime as ort

    # Each take runs in its own worker. Avoid spinning up another thread pool
    # for landmarks while OpenVINO and the composer share the same CPU.
    cv2.setNumThreads(2)
    Options = ort.SessionOptions

    def limited():
        opts = Options()
        opts.intra_op_num_threads = 2
        opts.inter_op_num_threads = 1
        opts.add_session_config_entry("session.intra_op.allow_spinning", "0")
        return opts

    ort.SessionOptions = limited
    try:
        nets = face.Networks(spec["models"], bf16=False)
    finally:
        ort.SessionOptions = Options
    print("Face model ready", nets.device, flush=True)
    decode = nets.decode
    frame_no = 0

    def progress(*args):
        nonlocal frame_no
        pic = decode(*args)
        frame_no += 1
        if frame_no % 12 == 0:
            print("Face", frame_no, "/", spec["frames"], round(time.monotonic() - start, 1), flush=True)
        return pic

    nets.decode = progress
    g, k = guide(spec, nets)
    elapsed = time.monotonic() - start
    print("Guide", round(elapsed, 2), flush=True)
    writer = worker.Out(out)
    for i, frame in enumerate(g["im"]):
        im = frame.astype(np.float32) / 255
        bg = g["bg"][i].astype(np.float32) / 255
        im = layers.over(im, i, bg, tuple(g["mv"][i]), k["air"], k["look"])
        writer.add(shot.grade(im, spec["start"] + i))
    film = writer.done()
    actor, fr = k["actor"], k["fr"]
    ex, ey = actor.eyes * fr.s + fr.o
    fh = actor.face_h * fr.s
    scores = qa.face(nets, film, (ex, ey + 0.15 * fh, 0.85 * fh),
                     actor.p, spec["models"], k["loud"], 1 if k["speaks"] else 2)[0]
    return dict(picture=qa.picture(film), face=scores, acting=k["act"]["log"],
                joints_near_limit=k["track"][2], **alive(film, g, out),
                device=nets.device, guide_s=round(elapsed, 1), paint_s=0,
                s_per_frame=round((time.monotonic() - start) / len(film), 2))


def walk(spec, out):
    from rig_walk import render
    return render(spec, out)


if __name__ == "__main__":
    v6.base.Studio = Preview
    sys.exit(v6.base.main())
