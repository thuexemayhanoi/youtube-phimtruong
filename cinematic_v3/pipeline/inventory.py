"""Verify both locked sources before staging the pilot. Run from the repository root."""

import csv, subprocess as sp, json, hashlib, re, wave
from pathlib import Path
from collections import Counter

import numpy as np
from PIL import Image

DOC = Path("docs/v3")
V2 = Path("motion_v2")
LOCK = "e0dad5644d25e4bd88cc0e4b343ace60be3155eb"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(name, columns, items):
    with (DOC / name).open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(columns.split())
        writer.writerows(items)


def inventory():
    entries = sp.check_output(
        ["git", "ls-tree", "-r", LOCK, "assets", "motion_v2"], text=True
    )
    media = {r["path"]: r for r in csv.DictReader(open("assets/MEDIA.csv"))}
    pilot = json.load(open("docs/pilots/manifest-vn-sttt.json"))
    ids = {r["id"]: r for r in pilot["assets"]}
    files = []
    for entry in entries.splitlines():
        meta, path = entry.split("\t")
        p = Path(path)
        if p.suffix not in {
            ".jpg",
            ".png",
            ".wav",
            ".mp4",
            ".zip",
            ".blend",
            ".npz",
            ".frag",
        }:
            continue
        git_oid = meta.split()[-1]
        note, check, kind = "", "git-tree", p.suffix[1:]
        if path in media:
            assert git_oid == media[path]["git_blob_sha"]
            check = "git-tree+media"
        if path.startswith(("assets/vn-sttt/", "motion_v2/")):
            raw = p.read_bytes()
            assert hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == git_oid
            check = "content"
            if kind in ("jpg", "png"):
                with Image.open(p) as pic:
                    note = f"{pic.width}x{pic.height} {pic.mode}"
                    pic.load()
            elif kind == "wav":
                with wave.open(path) as f:
                    note = f"{f.getnframes()} samples {f.getframerate()}Hz"
            elif kind == "npz":
                with np.load(path) as f:
                    note = f"{len(f.files)} channels"
                    if p.stem.startswith("MV2"):
                        assert all(np.isfinite(f[k]).all() for k in f)
        key = p.stem[:14] if p.stem.startswith("VN-STTT-") else ""
        record = ids.get(key, {})
        files.append(
            [
                path,
                git_oid,
                kind,
                check,
                note,
                record.get("name", ""),
                record.get("type", ""),
                record.get("status", ""),
            ]
        )
    assert all(any(r[0] == name for r in files) for name in media)
    rows(
        "ASSET_INVENTORY.csv",
        "path git_blob format verified metadata label pilot_group source_status",
        files,
    )
    print(len(files), Counter(r[3] for r in files), len(media))


def motions():
    tracks = []
    for i in range(1, 21):
        root = V2 / "batches" / f"{i:02}"
        report = (root / "QA.md").read_text()
        assert sha(root / "motion.mp4") in report
        data = json.loads((root / "screening.json").read_text())
        cuts = json.loads((root / "cuts.json").read_text())
        frame = 0
        for row in json.loads((root / "manifest.json").read_text()):
            k = row["id"]
            m = data[k]
            assert k == f"MV2-{len(tracks)+1:03}"
            assert sha(V2 / row["path"]) == row["sha256"]
            assert (
                cuts[k]
                == [frame, frame + row["frames"] - 1]
                == [m["start"], m["end_exclusive"]]
                == [row["first_frame"], row["end_exclusive"]]
            )
            frame = m["end_exclusive"]
            assert row["technical_score"] == m["technical_score"]
            tracks.append(
                [
                    k,
                    row["group"],
                    row["name"],
                    row["technical_score"],
                    row["score"],
                    row["status"],
                    m["rotation_deg"],
                    m["hand_step_mm"],
                    m["ankle_mm"],
                    row["video"],
                    *cuts[k],
                    row["qa"],
                ]
            )
    assert len(tracks) == 500
    rows(
        "MOTION_AUDIT.csv",
        "id group label technical acting production rotation_deg wrist_mm anchor_mm v2_video first end_exclusive v2_qa",
        tracks,
    )
    print(
        Counter(r[5] for r in tracks),
        Counter(r[3] for r in tracks),
        sum(r[-2] - r[-3] for r in tracks),
    )


if __name__ == "__main__":
    inventory()
    motions()
