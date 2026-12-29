"""Rebuild every clip in data/ from the public recordings.

    python build.py /folder/for/downloads

100STYLE is read from Zenodo with range requests (only the needed files, not the
1.5 GB archive). The CMU takes come from a cleaned BVH mirror. See SOURCES.md."""

import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.spatial.transform import Rotation as Rot

import clips
import live
import measure
import splice
from bvh import read
from retarget import CMU, XSENS, neutral, place, retarget, unit
from skeleton import J, PIVOT, skin

HERE = Path(__file__).resolve().parent
ZENODO = "https://zenodo.org/api/records/8127870/files/100STYLE.zip/content"
MIRROR = "https://huggingface.co/datasets/EntVista/metrixel-cmu-mocap-clean/resolve/main/data/"
STYLE = [  # id, file, seconds from, to
    ("di-binh-thuong", "Neutral_FW", 8.3, 12), ("di-binh-thuong-2", "Neutral_FW", 49.3, 52.6),
    ("di-duong-hoang", "Proud_FW", 10.3, 14.1), ("di-duong-hoang-2", "Proud_FW", 88, 92),
    ("di-vong", "Neutral_FW", 55, 62), ("chay", "Neutral_FR", 7.7, 9.8), ("chay-2", "Proud_FR", 9.7, 11.9),
    ("chay-3", "Proud_FR", 62.2, 65), ("di-nhanh-roi-dung", "Proud_TR1", 13, 16), ("di-nhanh", "Proud_TR1", 62.2, 65),
    ("buoc-di-roi-dung", "Neutral_ID", 29.2, 32.2), ("dung-tho", "Neutral_ID", 9, 27),
    ("dung-oai-ve", "Proud_ID", 9.4, 20.3), ("di-lui", "Neutral_BW", 8, 16), ("di-lui-oai-ve", "Proud_BW", 10, 18),
    ("di-ngang", "Neutral_SW", 8, 16), ("di-ngang-2", "Proud_SW", 8, 16), ("chay-ngang", "Neutral_SR", 8, 14),
    ("chay-lui", "Neutral_BR", 8, 14), ("doi-huong-lien-tuc", "Proud_TR1", 24, 42),
    ("doi-huong-lien-tuc-2", "Neutral_TR1", 16, 34),
]
SET_PIECE = ("stool", "ledge", "ladder", "stairs", "steps", "playground", "seat", "sits", "uneven")


class Remote(io.RawIOBase):
    def __init__(self, url):
        self.url, self.at = url, 0
        with self.get("0-0") as f:
            self.size = int(f.headers["Content-Range"].split("/")[1])

    def get(self, span):
        return urllib.request.urlopen(urllib.request.Request(self.url, headers={"Range": "bytes=" + span}), timeout=120)

    def seekable(self):
        return True

    readable = seekable

    def tell(self):
        return self.at

    def seek(self, offset, whence=0):
        self.at = [0, self.at, self.size][whence] + offset
        return self.at

    def readinto(self, buf):
        if self.at >= self.size:
            return 0
        with self.get(f"{self.at}-{min(self.size, self.at + len(buf)) - 1}") as f:
            d = f.read()
        buf[: len(d)] = d
        self.at += len(d)
        return len(d)


def fetch(folder):
    (folder / "style").mkdir(parents=True, exist_ok=True)
    (folder / "cmu").mkdir(exist_ok=True)
    need = sorted({f for _, f, *_ in STYLE})
    missing = [f for f in need if not (folder / "style" / f"{f}.bvh").is_file()]
    if missing:
        z = zipfile.ZipFile(io.BufferedReader(Remote(ZENODO), 1 << 20))
        for f in missing:
            (folder / "style" / f"{f}.bvh").write_bytes(z.read(f"100STYLE/{f.split('_')[0]}/{f}.bvh"))
    names = json.loads((HERE / "cmu.json").read_text())
    for f in names:
        p = folder / "cmu" / f
        if not p.is_file():
            with urllib.request.urlopen(MIRROR + f, timeout=120) as r:
                p.write_bytes(r.read())
    return names


def quiet_frame(t):
    """Most upright and still moment of a CMU take, and how good it is."""
    thorax = t.pos[:, t.index("thorax")]
    v = np.linalg.norm(uniform_filter1d(np.gradient(thorax, 1 / t.fps, axis=0), 31, axis=0), axis=1)
    up = t.pos[:, t.index("head"), 1] - np.minimum(t.pos[:, t.index("lfoot"), 1], t.pos[:, t.index("rfoot"), 1])
    lean = np.degrees(np.arccos(np.clip(unit(thorax - t.root)[:, 1], -1, 1)))
    cost = v / 0.3 + (up.max() - up) / 0.05 + lean / 6
    m = int(0.3 * t.fps)
    i = m + int(np.argmin(cost[m : len(t) - m]))
    return i / t.fps, cost[i]


def check(m):
    low = min(float(skin(live.fingers(m.at(q), q), {})[:, 1].min()) for q in np.linspace(0, m.seconds, 24))
    r = measure.sample([m.at(i / 30) for i in range(int(m.seconds * 30) + 1)], 30)
    slip = []
    for s in "lr":
        heel = np.array([J[s + "-ankle"][0], 0, -0.045]) - PIVOT[s + "-ankle"]
        ball = PIVOT[s + "-toe"] * [1, 0, 1] - PIVOT[s + "-toe"]
        h = m.pos[s + "-ankle"] + np.einsum("nij,j->ni", m.rot[s + "-ankle"], heel)
        b = m.pos[s + "-toe"] + np.einsum("nij,j->ni", m.rot[s + "-toe"], ball)
        q = np.minimum(*(np.linalg.norm(np.diff(z[:, [0, 2]], axis=0), axis=1) * m.fps for z in (h, b)))
        slip.append(q[m.planted[s][1:] & m.planted[s][:-1]])
    slip = np.concatenate(slip)
    turn = max(float(np.degrees(Rot.from_matrix(np.swapaxes(m.rot[k][:-1], 1, 2) @ m.rot[k][1:]).magnitude()).max()) * m.fps
               for k in clips.JOINTS)
    return dict(seconds=round(m.seconds, 2), slip_p95_mm_s=round(float(np.percentile(slip, 95)) * 1000, 1),
                lowest_mm=round(low * 1000, 1), freezes_per_s=round(measure.stops(r["speed"], 30), 2), fastest_joint_deg_s=round(turn))


def verdict(r):
    why = []
    if r["lowest_mm"] < -5:
        why.append("xuyên sàn")
    if r["fastest_joint_deg_s"] > 2200:
        why.append("khớp giật")
    if r["slip_p95_mm_s"] > 80:
        why.append("trượt chân")
    return ("HOLD", why) if why else ("KY-THUAT-DAT", [])


def main(folder):
    names = fetch(folder)
    style = lambda f: read(folder / "style" / f"{f}.bvh", 0.01)
    ease = neutral(style("Neutral_ID"), XSENS, 20)
    out = []

    def keep(name, m, source, origin):
        r = check(m)
        status, why = verdict(r)
        clips.save(m, HERE / "data" / f"{name}.npz", source=source)
        out.append(dict(id=name, source=source, origin=origin, **r, status=status, reasons=why,
                        needs_set=any(k in source for k in SET_PIECE)))
        print(name, status, *why, flush=True)

    # Directed takes used by demo.py
    walk = style("Proud_FW").cut(10.3, 14.1)
    i, j, _ = splice.best(walk, walk, (2.5, 3.5), (0.35, 1.6))
    long = splice.join(walk, i, walk, j)
    end = style("Neutral_ID").cut(29.6, 33.45)
    d = (i - j) / 60
    k, l, _ = splice.best(long, end, (d + 2.3, d + 3.4), (0.55, 1.5))
    m = place(retarget(splice.join(long, k, end, l, 0.5), XSENS, ease), 0, window=(0, k))
    live.look(m, [(0, 0, 2), (5.3, 0, 1), (6.3, 22, -3), (m.seconds, 34, -6)])
    keep("st-di-rung", m, "Proud_FW + Neutral_ID", "100STYLE")
    m = place(retarget(style("Neutral_ID").cut(10, 18), XSENS, ease), 0)
    live.look(m, [(0, -14, 2), (0.9, -12, 2), (2.4, 24, -7), (8, 27, -8)])
    keep("st-dung-nhin", m, "Neutral_ID", "100STYLE")
    t = read(folder / "cmu" / "02_07__swordplay__120fps.bvh", 0.05644)
    m = live.two_hand_staff(retarget(t.cut(9.7, 18.7), CMU, neutral(t, CMU, 18.5)))
    keep("st-mua-truong", place(m, 0, frame=len(m) - 1), "02_07 swordplay", "CMU")

    for name, f, a, b in STYLE:
        keep("100s-" + name, place(retarget(style(f).cut(a, b), XSENS, ease), 0), f, "100STYLE")

    takes = [(f, read(folder / "cmu" / f, 0.05644)) for f in names]
    marks = [quiet_frame(t) for _, t in takes]
    good = [neutral(t, CMU, a, 0.2) for (_, t), (a, c) in zip(takes, marks) if c < 1.6]
    typical = {k: Rot.from_matrix(np.array([g[k] for g in good])).mean().as_matrix() for k in good[0]}
    for (f, t), (a, c) in zip(takes, marks):
        code, text = f.split("__")[:2]
        e = neutral(t, CMU, a, 0.2) if c < 1.6 else typical
        keep("cmu-" + code.replace("_", "-"), place(retarget(t, CMU, e), 0), text, "CMU")
    (HERE / "manifest.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    ok = sum(r["status"] != "HOLD" for r in out)
    print(len(out), "clips,", ok, "technical pass,", len(out) - ok, "HOLD")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
