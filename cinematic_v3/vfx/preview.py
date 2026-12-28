"""Isolated setup to inspect the VFX and verify the meshes fit ActorStage."""

from pathlib import Path
from PIL import Image
from characters.actor import ActorStage
from vfx.tempest import surface
from motion.acting import pose
from camera.direction import camera
from characters.regalia import weapon
from plates import backdrop
from time import monotonic


def check():
    s = ActorStage(640, 360, samples=2)
    peak = 0
    sheet = Image.new("RGB", (960, 4 * 270))
    for i, t in enumerate([0.25, 2.76, 4.25, 5.9, 7.10, 8.7, 10.55, 13.07]):
        s.time = t
        s.storm = 0.98
        start = monotonic()
        surface(s, t)
        v = s.count
        ms = (monotonic() - start) * 1000
        actors = [True] if 1.5 <= t < 5 else [False] if 5 <= t < 10 else [False, True]
        for b in actors:
            c = pose(5, t, b)
            tr = s.actor(c, b)
            weapon(s, tr, c, "river" if b else "mountain")
        assert s.count * 48 <= s.vbo.size
        assert sum(a.size for a in s.f) * 4 <= s.ibo.size
        peak = max(peak, s.count)
        print(t, round(ms, 2), v, s.count, flush=True)
        cam = camera(5, t, c, tr)
        im = s.draw(
            cam.eye,
            cam.target,
            cam.lens,
            backdrop("FX-002", 0, 1).resize((640, 360)),
            cam.aperture,
        )
        sheet.paste(im.resize((480, 270)), ((i % 2) * 480, (i // 2) * 270))
    print(peak)
    sheet.save(Path(__file__).with_name("staging.jpg"), quality=94)


if __name__ == "__main__":
    check()
