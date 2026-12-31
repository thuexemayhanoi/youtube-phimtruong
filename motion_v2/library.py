"""Compact choreography scores, decoded into frame-addressable motion clips."""

from pathlib import Path
from movement import *
from functools import lru_cache
from dataclasses import dataclass

# anatomical left then right, centimetres from shoulder, lateral is out
HAND = dict(
    d=(7, -44, 11),
    h=(6, -31, 8),
    c=(-13, -9, 21),
    b=(-9, -25, 24),
    m=(-12, 11, 24),
    e=(-6, 19, 19),
    f=(-8, 22, 24),
    u=(5, 41, 14),
    v=(26, 32, 16),
    w=(18, 20, 24),
    s=(41, 1, 14),
    l=(32, -24, 18),
    a=(8, -30, 36),
    p=(2, 3, 46),
    t=(-12, 1, 38),
    o=(21, 2, 32),
    r=(14, -21, -15),
    x=(-28, 1, 25),
    j=(-4, -5, 23),
    g=(5, 7, 25),
    k=(9, -15, 40),
    z=(-8, 30, 31),
    i=(-6, -35, 24),
    n=(23, -5, 7),
    q=(10, 12, 10),
    y=(-14, 20, 30),
)
BODY = dict(
    N={},
    A=dict(bend=26, nod=12),
    B=dict(bend=49, y=-0.135, nod=-12),
    C=dict(y=-0.248, bend=35, z=-0.13, nod=-20),
    D=dict(nod=19),
    E=dict(nod=-22),
    L=dict(twist=28, look=21),
    R=dict(twist=-28, look=-21),
    H=dict(bend=-11, nod=-12),
    S=dict(lean=-22, look=13, y=-0.06),
    T=dict(lean=22, look=-13, y=-0.06),
    X=dict(y=-0.125, twist=26, bend=15),
    Y=dict(y=-0.125, twist=-26, bend=15),
    F=dict(y=-0.06, bend=18),
    G=dict(bend=-15, y=-0.113, z=-0.12),
    I=dict(tilt=16, brow=0.63),
    J=dict(tilt=-14, squint=0.36),
    M=dict(look=-35, gaze=-10),
    O=dict(look=35, gaze=10),
)
# Wrist pitch from vertical toward camera and azimuth. Negative values wind back.
BLADE = dict(
    d=(146, -25),
    h=(111, -51),
    c=(25, 55),
    b=(71, 41),
    m=(12, -27),
    e=(-29, -25),
    f=(-46, 0),
    u=(-66, 12),
    v=(-49, -68),
    w=(22, -68),
    s=(83, -76),
    l=(125, -72),
    a=(138, -6),
    p=(88, 0),
    t=(82, 31),
    o=(75, -32),
    r=(170, -74),
    x=(92, 75),
    j=(52, -4),
    g=(20, -12),
    k=(117, -22),
    z=(25, 4),
    i=(137, 23),
    n=(96, -98),
    q=(-16, -84),
    y=(46, 50),
)
FACE_KEYS = "brow sad smile frown jaw round press wide snarl alert squint l-brow r-brow l-blink r-blink blink gaze gazeY look nod tilt".split()


def face(spec):
    return {
        FACE_KEYS[int(item[0], 22)]: float(item[1:])
        / (10 if int(item[0], 22) < 16 else 1)
        for item in spec.split(",")
    }


def pose(code, weapon=""):
    p = dict(REST, **BODY[code[2]])
    for side, h in zip("lr", code[:2]):
        k = side + "-"
        p[k + "wrist"] = np.array(HAND[h.lower()]) * 0.01
        p[k + "grip"] = 0.86 if h.isupper() or weapon else 0.13
        if not weapon and h in "psvk":
            p[k + "index"] = 0
            p[k + "grip"] = 0.71
    if weapon in ("sword", "spear", "staff"):
        p["blade"] = BLADE[code[1].lower()]
        if weapon == "spear":
            p["blade"] = [0.53 * p["blade"][0] + 41, 0.69 * p["blade"][1]]
    if weapon:
        p.update(brow=-0.69, squint=0.15)
        p["l-foot"] = [0.168, 0.067, 0.154]
        p["r-foot"] = [-0.168, 0.067, -0.154]
        p["y"] = p.get("y", 0) - 0.032
    return p


@dataclass(frozen=True)
class Clip:
    id: str
    group: str
    name: str
    kind: str
    score: str
    seconds: float

    @lru_cache(None)
    def keys(self):
        if self.kind == "face":
            a, b = map(face, self.score.split("/"))
            return [
                (0, REST),
                (0.195, {**REST, **a}),
                (0.47, {**REST, **b}),
                (0.88, {**REST, **b}),
                (1, REST),
            ]
        weapon = self.kind if self.group == "combat" else ""
        seq = [pose(word, weapon) for word in self.score.split()]
        home = pose("jgN", weapon) if weapon else REST
        if weapon:
            times = np.linspace(0.18, 0.81, len(seq))
        else:
            times = np.linspace(0.16, 0.83, len(seq))
        return [(0, home), *zip(times, seq), (1, home)]

    def sample(self, u):
        u = max(0, min(u, 1))
        if self.kind == "travel":
            if self.score == "stand":
                return alive(REST, u * self.seconds)
            if self.score == "sit":
                return sit(u)
            if self.score == "rise":
                return sit(1 - u)
            if self.score.startswith("turn"):
                return turn(u, int(self.score[4:]))
            length, rise, side, run = map(float, self.score.split())
            return stride(u * 8, 8, 1, length, rise, bool(run), side)
        c = curve(self.keys(), u)
        if self.kind == "air":
            j = leap(u * 3 - 1)
            for k in ["l-foot", "r-foot", "z", "y"]:
                c[k] = j[k]
            c["bend"] = c.get("bend", 0) + j["bend"]
        return c


def load():
    clips = []
    for f in sorted((Path(__file__).parent / "scores").glob("*.txt")):
        group = f.stem.split("_")[1]
        kind = "body"
        for line in f.read_text().splitlines():
            if not line or line.startswith("#"):
                continue
            if line.startswith("@"):
                kind, seconds = line[1:].split()
                continue
            name, score = line.split("|")
            clips.append(
                Clip(f"MV2-{len(clips)+1:03}", group, name, kind, score, float(seconds))
            )
    return clips


CLIPS = load()
