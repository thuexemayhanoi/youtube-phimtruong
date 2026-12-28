"""Bake self-contained clip controls. Compare normalized FK+IK+facial channels."""

from library import CLIPS
from rig import *
import json, hashlib, time, sys
from scipy.spatial.distance import pdist
from movement import alive


def signature(c):
    a = []
    for u in np.linspace(0, 1, 17):
        p = c.sample(u)
        t = solve(p)
        a.append(
            np.r_[
                np.concatenate([point(t[k], J[k]) for k in BONES]),
                t["head"][0].ravel() * 0.12,
                expression(p) * 0.15,
                p.get("gaze", 0) * 0.005,
                p.get("gazeY", 0) * 0.005,
                np.array(p.get("blade", [0, 0])) * 0.003,
            ]
        )
    a = np.array(a)
    return (a - a[0]).ravel()


def check(clips):
    x = np.array([signature(c) for c in clips])
    norms = np.linalg.norm(x, axis=1)
    dist = pdist(x, "cosine")
    print("min", norms.min(), dist.min(), flush=True)
    for i, j in zip(*[k[dist < 0.01] for k in np.triu_indices(len(x), 1)]):
        print(clips[i].id, clips[j].id, flush=True)
    assert norms.min() > 0.001 and np.isfinite(dist).all() and dist.min() >= 0.002


def bake(batch):
    folder = Path("batches") / f"{batch:02}"
    folder.mkdir(parents=True, exist_ok=True)
    manifest = folder / "manifest.json"
    old = json.loads(manifest.read_text()) if manifest.exists() else []
    rows = []
    for clip in CLIPS[(batch - 1) * 25 : batch * 25]:
        n = round(24 * clip.seconds)
        frames = [clip.sample(i / n) for i in range(n + 1)]
        keys = sorted(set().union(*frames))
        arrays = {
            k: np.array(
                [f.get(k, [0, 0] if k == "blade" else 0) for f in frames], dtype="f"
            )
            for k in keys
        }
        assert all(np.isfinite(a).all() for a in arrays.values())
        file = folder / (clip.id + ".npz")
        np.savez_compressed(file, **arrays)
        rows.append(
            dict(
                id=clip.id,
                group=clip.group,
                name=clip.name,
                kind=clip.kind,
                path=file.as_posix(),
                frames=n + 1,
                fps=24,
                sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                version=2,
                studio="shared",
                rights="original choreography",
                cost=0,
                status="HOLD",
                score=None,
                qa="numeric only; pending individual film review",
            )
        )
    # Preserve batch evidence only if the entire cut list is unchanged.
    keys = ("id", "name", "kind", "group", "frames", "sha256", "path", "fps")
    if len(old) == len(rows) and all(
        a[k] == b[k] for a, b in zip(old, rows) for k in keys
    ):
        return
    manifest.write_text(
        json.dumps(rows, ensure_ascii=False, indent=1) + "\n"
    )


if __name__ == "__main__":
    check(CLIPS)
    for batch in range(1, 21):
        bake(batch)
