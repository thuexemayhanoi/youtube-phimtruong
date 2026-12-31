"""Build dressed actor data from local CC0 inputs. No network at runtime."""

import json, sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
verts = []
groups = {}
for line in (root / "base.obj").read_text().splitlines():
    if line.startswith("v "):
        verts.append(line.split()[1:])
    if line.startswith("g "):
        g = groups.setdefault(line.split()[1], [])
    if line.startswith("f "):
        g.append([int(k.split("/")[0]) - 1 for k in line.split()[1:]])
v = np.array(verts, float) / 10


def morph(file):
    x = np.loadtxt(file)
    out = np.zeros_like(v)
    out[x[:, 0].astype(int)] = x[:, 1:] / 10
    return out


v += morph(root / "asian-male-young.target") + 0.53 * morph(
    root / "universal-male-young-maxmuscle-averageweight.target"
)
body = np.array(groups["body"])
n = body.max() + 1
v[:, 1] -= v[:n, 1].min()
j = {
    k[6:]: v[np.unique(f)].mean(0) for k, f in groups.items() if k.startswith("joint-")
}
v[:, [0, 2]] -= j["pelvis"][[0, 2]]
j = {
    k[6:]: v[np.unique(f)].mean(0) for k, f in groups.items() if k.startswith("joint-")
}
for k in j:
    if k.startswith("r-") or "toe" in k or "tongue" in k:
        continue
    print(k, j[k].round(4))
print(n, v[:n].min(0), v[:n].max(0))


# Pack scalp, face and garment bind weights.
def family(k):
    b = k.split(".")[0]
    side = k[-1].lower() if "." in k else ""
    for label, name in [
        ("upperarm", "shoulder"),
        ("lowerarm", "elbow"),
        ("upperleg", "upper-leg"),
        ("lowerleg", "knee"),
        ("foot", "ankle"),
        ("toe", "ankle"),
        ("wrist", "hand"),
        ("metacarpal", "hand"),
    ]:
        if b.startswith(label):
            return side + "-" + name
    if b.startswith("finger"):
        return side + "-finger-" + b[6:]
    if b.startswith("neck"):
        return "neck"
    if b in ("root", "pelvis", "spine05"):
        return "pelvis"
    if b.startswith(("spine", "breast", "clavicle", "shoulder")):
        return "spine-3"
    return "head"


W = {}
for k, arr in json.loads((root / "default_weights.mhw").read_text())["weights"].items():
    w = W.setdefault(family(k), np.zeros(n))
    for i, a in arr:
        if i < n:
            w[i] += a
weights = np.stack(list(W.values()), axis=1)
assert weights.sum(1).min() > 0
weights /= weights.sum(1, keepdims=True)
M = {
    p.stem: morph(p)[:n]
    for p in sorted(root.glob("*.target"))
    if p.stem.startswith(("mouth", "eye"))
}
tri = body[:, [0, 1, 2, 2, 3, 0]].reshape(-1, 3)
np.savez_compressed(
    Path(__file__).with_name("actor.npz"),
    vertices=v[:n].astype("f"),
    tri=tri.astype("i"),
    joints=list(j),
    points=list(j.values()),
    bones=list(W),
    weights=weights.astype("f"),
    shapes=list(M),
    delta=np.stack(list(M.values())).astype("f"),
)
