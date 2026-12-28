"""Inspect both carved mesh surfaces and their silhouettes at three angles."""

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

from characters.actor import ActorStage
from characters.regalia import crest, shaft
from characters.lock import check
from rig import angles


def verify_mesh(part):
    v, f, col = part
    assert len(v) == len(col)
    assert np.isfinite(v).all() and np.isfinite(col).all()
    assert f.min() == 0 and f.max() == len(v) - 1
    edges = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    unique, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    assert (counts == 2).all()
    signed = np.sum(edges[:, 0] < edges[:, 1]) - len(unique)
    assert signed == 0
    print(f"{len(v)} vertices, {len(f)} triangles, {len(unique)} paired edges")


def main():
    check()
    sheet = Image.new("RGB", (1080, 560), "#161b24")
    stage = ActorStage(360, 252)
    draw = ImageDraw.Draw(sheet)
    for n, blue in enumerate((False, True)):
        verify_mesh(crest(blue))
        for i, yaw in enumerate((0, 42, 83)):
            rot = angles(0, yaw)
            for piece in (crest, shaft):
                v, f, col = piece(blue)
                stage.mesh(v @ rot.T, f, col)
            im = stage.draw(
                [0, 0.985, 0.94],
                [0, 0.96, 0],
                60,
                Image.new("RGB", stage.size, "#393d43"),
            )
            sheet.paste(im, (360 * i, 280 * n))
            draw.text(
                (360 * i + 14, 280 * n + 258),
                f"PR-00{1+n}    {yaw} deg",
                fill="#f3dcc2",
            )
    folder = Path(__file__).with_name("evidence")
    folder.mkdir(exist_ok=True)
    sheet.save(folder / "regalia.jpg", quality=94)


if __name__ == "__main__":
    main()
