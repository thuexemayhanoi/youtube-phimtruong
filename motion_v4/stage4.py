"""Draw V3 characters from ready world transforms."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in ("motion_v2", "cinematic_v3", "motion_v4"):
    sys.path.insert(0, str(ROOT / p))
os.chdir(ROOT / "cinematic_v3")

import numpy as np  # noqa: E402

import characters.actor as actor  # noqa: E402
import live  # noqa: E402
import skeleton  # noqa: E402
from pipeline.scene import World  # noqa: E402
from rig import frame  # noqa: E402
from characters.regalia import crest, shaft  # noqa: E402


class LiveStage(World):
    swing_hair = swing_cloth = None

    def perform(self, motion, t, blue=False, face=None, grip=None):
        if not hasattr(motion, "live"):
            motion.live = dict(
                eyes=live.eyes(motion),
                hair=live.swing(motion, [0, 1.40, -0.06], "head", 1.5, 0.30, 0.5),
                cloth=live.swing(motion, [0.14, 1.33, -0.1], "spine-3", 1.15, 0.28, 0.62),
            )
        pose = live.fingers(motion.at(t), t, grip)
        i = min(len(motion) - 1, int(round(t * motion.fps)))
        gaze, blinks = motion.live["eyes"]
        c = dict(gaze=float(gaze[i]), blink=live.blink(blinks, t), brow=-0.12, press=0.05)
        c.update(face or {})
        self.swing_hair, self.swing_cloth = motion.live["hair"][i], motion.live["cloth"][i]
        solve, skin = actor.solve, actor.skin
        actor.solve, actor.skin = (lambda _: pose), skeleton.skin
        try:
            self.actor(c, blue)
        finally:
            actor.solve, actor.skin = solve, skin
            self.swing_hair = self.swing_cloth = None
        return pose, c

    # Free ends lag behind the body instead of being welded to the chest.
    def ribbons(self, xyz, mat):
        if self.swing_hair is not None and xyz.shape[0] == 18 and xyz.shape[1] > 60:
            r = np.linspace(0, 1, 18)[:, None, None, None] ** 1.6
            xyz = xyz + r * self.swing_hair * 0.8
        super().ribbons(xyz, mat)

    def panel(self, pts, material, wrap=False):
        if self.swing_cloth is not None and pts.shape[:2] == (48, 20):
            low = pts[-1].mean(0) - pts[0].mean(0)
            if abs(low[1]) > 0.6:  # the long rear tail
                r = np.linspace(0, 1, 48)[:, None, None] ** 1.5
                pts = pts + r * self.swing_cloth
        super().panel(pts, material, wrap)

    def staff(self, motion, t, blue=False):
        f = np.clip(t * motion.fps, 0, len(motion) - 1.001)
        i, u = int(f), f - int(f)
        axis = motion.report["staff"][i] * (1 - u) + motion.report["staff"][i + 1] * u
        centre = motion.report["grip"][i] * (1 - u) + motion.report["grip"][i + 1] * u
        orient = frame(axis, np.array([0.0, 0.0, 1.0]))
        for part in (crest, shaft):
            p, f_, col = part(blue)
            self.mesh(p @ orient.T + centre, f_, col)
