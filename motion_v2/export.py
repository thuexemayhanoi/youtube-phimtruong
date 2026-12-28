"""Bake a library asset as editable Blender armature and shape-key actions."""

import subprocess, sys, tempfile
from rig import *


def bake(source, destination):
    data = dict(np.load(source, allow_pickle=False))
    if destination.exists():
        raise FileExistsError(destination)
    matrices = []
    face = []
    for i in range(len(data["l-wrist"])):
        c = {k: v[i] for k, v in data.items()}
        t = solve(c)
        matrices.append([np.column_stack(t[k]) for k in BONES])
        face.append(expression(c))
    with tempfile.TemporaryDirectory() as tmp:
        cache = Path(tmp) / "motion.npz"
        np.savez(cache, transforms=matrices, face=face)
        subprocess.run(
            [
                "blender",
                "--background",
                "--factory-startup",
                "--python-exit-code",
                "1",
                "--python",
                str(Path(__file__).with_name("import_blender.py")),
                "--",
                str(cache),
                source.stem,
                str(destination.resolve()),
            ],
            check=True,
        )


if __name__ == "__main__":
    bake(Path(sys.argv[1]), Path(sys.argv[2]))
