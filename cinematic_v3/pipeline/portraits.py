"""Sample two locked rigs with identical gestures and lenses, without moving reference plates."""

import json
from pathlib import Path
from math import pi, cos, sin

import numpy as np
from PIL import Image, ImageDraw
from cast import CastStage
from characters.actor import ActorStage
from characters.lock import check
from motion.acting import pose
from rig import point


def sheet():
    check()
    result = Image.new("RGB", (4 * 360, 4 * 236), "#142127")
    ink = ImageDraw.Draw(result)
    for ai, renderer in enumerate((CastStage, ActorStage)):
        stage = renderer(640, 360, 4)
        for blue in (False, True):
            row = 2 * int(blue) + ai
            for col, yaw in enumerate((-90, 0, 38, 90)):
                c = pose(1, 0)
                c.update(look=0, nod=0, gaze=0, brow=-0.4, jaw=0.054)
                tr = stage.actor(c, blue)
                target = point(tr["head"], [0, 1.496, 0.062])
                a = pi * yaw / 180
                eye = target + np.array([sin(a), 0.01, cos(a)]) * 1.84
                frame = stage.draw(
                    eye, target, 85, Image.new("RGB", stage.size, "#687576")
                )
                result.paste(frame.resize((360, 203)), (360 * col, 236 * row))
                ink.text(
                    (360 * col + 10, 236 * row + 208),
                    f"CH-00{int(blue)+1}   /   {renderer.__name__}   /   {yaw:+} deg   /   3D",
                    fill="white",
                )
    result.save("evidence/geometry.jpg", quality=95)


if __name__ == "__main__":
    sheet()
