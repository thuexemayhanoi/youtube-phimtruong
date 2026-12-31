"""Boots of his own for the walking man: black cloth and leather, a round toe, a thick sole.

V5 blew up the bare feet of the recorded actor and left the rest to the painter, who drew
other boots a hand's breadth from where the feet stand. These are finished enough to be
kept as they are, so what is seen on the floor is what was locked to it."""

import numpy as np

VERT = """#version 330
in vec3 p; in vec3 n; in vec3 c; uniform vec4 lens; uniform vec3 cam; uniform vec2 turn; out vec3 N; out vec3 C; out vec3 P;
void main(){ vec3 w=p-cam; N=n; C=c; P=w; vec3 q=vec3(w.x*turn.x-w.z*turn.y, w.y, w.x*turn.y+w.z*turn.x); float z=q.z;
 gl_Position=vec4(lens.x*q.x+lens.z*z, lens.y*q.y+lens.w*z, (z*1.002-0.1), z);}"""
FRAG = """#version 330
in vec3 N; in vec3 C; in vec3 P; out vec4 o;
float h2(vec2 q){ return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 q){ vec2 i=floor(q),f=fract(q); f=f*f*(3-2*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
void main(){ vec3 v=normalize(-P), n=normalize(N); if(dot(n,v)<0) n=-n;
 // C: round the boot, up the boot, sole (1) or upper (0). Creases where the ankle bends.
 float w=noise(vec2(C.x*9.0,C.y*46.0))-0.5, g=noise(vec2(C.x*60.0,C.y*220.0))-0.5;
 float at=exp(-pow((C.y-0.115)/0.050,2.0));
 n=normalize(n+vec3(0,1,0)*w*0.95*at+0.10*g);
 vec3 l1=normalize(vec3(-.9,.45,.15)), l2=normalize(vec3(.9,.5,.1)), l3=normalize(vec3(.2,.9,-.6)), lamp=vec3(1.0,.62,.32);
 vec3 L=vec3(.16,.14,.14)+lamp*(.85*max(0,dot(n,l1))+.60*max(0,dot(n,l2)))+vec3(.55,.62,.72)*.30*max(0,dot(n,l3));
 L*=0.35+0.65*clamp(C.y/0.16,0,1); // light hardly gets down to the floor under a robe
 vec3 c=mix(vec3(.0085,.0080,.0085),vec3(.022,.017,.013),C.z)*(1.0+0.5*g);
 float rough=mix(1.0,0.25,C.z);
 float s=pow(max(0,dot(n,normalize(l1+v))),14.0)*.020+pow(max(0,dot(n,normalize(l2+v))),14.0)*.014;
 float rim=pow(1-max(0,dot(n,v)),4)*.008;
 o=vec4(pow(c*L*0.90+lamp*(s+rim)*rough*(0.8+w)*(0.35+0.65*clamp(C.y/0.16,0,1)),vec3(1/2.2)),1);}"""

ROUND, TOP = 44, 0.44


def shape(pivot, side):
    """-> points of one boot in the space of the resting body, triangles, and for each point
    where it is on the boot: round, up, sole."""
    ax, ay, az = pivot[side + "-ankle"]
    knee = pivot[side + "-knee"]
    tx = pivot[side + "-toe"][0]
    up = [0, 0.004, 0.018, 0.0185, 0.026, 0.040, 0.055, 0.070, 0.085, 0.100, 0.120, 0.145, 0.18, 0.24, 0.32, TOP]
    back = np.interp(up, [0, 0.018, 0.0185, 0.06, 0.10, 0.16, 0.44], [-0.060, -0.062, -0.056, -0.054, -0.046, -0.050, -0.062])
    front = np.interp(up, [0, 0.018, 0.0185, 0.040, 0.055, 0.070, 0.085, 0.100, 0.120, 0.16, 0.44], [0.196, 0.204, 0.198, 0.192, 0.168, 0.128, 0.098, 0.082, 0.072, 0.070, 0.082])
    half = np.interp(up, [0, 0.018, 0.0185, 0.040, 0.055, 0.085, 0.120, 0.16, 0.44], [0.047, 0.050, 0.046, 0.046, 0.045, 0.043, 0.043, 0.046, 0.060])
    th = np.linspace(0, 2 * np.pi, ROUND, endpoint=False)
    V, at = [], []
    for y, b, f, w in zip(up, back, front, half):
        z = (b + f) / 2 + (f - b) / 2 * np.cos(th)
        long = np.clip((f - b - 0.13) / 0.08, 0, 1)  # a foot; further up a shaft
        u = (z - b) / (f - b)
        wide = w * (1 - long * (0.17 * np.clip((0.45 - u) / 0.45, 0, 1) + 0.10 * np.clip((u - 0.75) / 0.25, 0, 1)))
        round_ = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** (1 - 0.30 * long)
        k = np.clip((y - 0.07) / (knee[1] - 0.07), 0, 1)
        mid = (ax + (tx - ax) * np.clip((z - az) / 0.115, -0.4, 1.4)) * (1 - k) + (ax + (knee[0] - ax) * k) * k
        V.append(np.stack([mid + wide * round_, np.full(ROUND, y), z + (knee[2] - az) * k], 1))
        at.append(np.stack([th / (2 * np.pi), np.full(ROUND, y), np.full(ROUND, float(y <= 0.018))], 1))
    n = len(up)
    a = np.arange((n - 1) * ROUND).reshape(n - 1, ROUND)
    b = np.roll(a, -1, 1)
    t = np.stack([a, a + ROUND, b, b, a + ROUND, b + ROUND], -1).reshape(-1, 3)
    lid = np.stack([np.zeros(ROUND - 2, int), np.arange(1, ROUND - 1), np.arange(2, ROUND)], 1)
    return np.concatenate(V), np.concatenate([t, lid]), np.concatenate(at)


def stand(walker, fr, side, V):
    """Where every point of the boot is in this picture: the shaft goes with the shin,
    the toe bends at the ball, the rest is stiff."""
    ramp = lambda q, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((q - a) / (b - a), 0, 1))
    shin, toe = ramp(V[:, 1], 0.085, 0.190), ramp(V[:, 2], 0.095, 0.150) * (1 - ramp(V[:, 1], 0.06, 0.10))
    h = walker.hips(fr)
    out = 0
    for bone, w in (("-knee", shin), ("-toe", toe), ("-ankle", 1 - shin - toe)):
        r, o = fr["pose"][side + bone]
        out = out + w[:, None] * (V @ r.T + o)
    out = h + (out - h) * [walker.stout, 1, 0.4 + 0.6 * walker.stout]
    low = np.maximum(-out[:, 1] - 0.004, 0)  # a sole gives way, a floor does not
    return out + np.stack([0 * low, low, 0 * low], 1)


class Pair:
    """Draws both boots into V5's open picture, behind whatever hangs before them."""

    def __init__(self, ctx, gl):
        self.ctx, self.gl = ctx, gl
        self.prog = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.form = {}

    def draw(self, stage, walker, fr, cam):
        p = self.prog
        p["lens"].value = (2 * stage.f / stage.size[0], 2 * stage.f / stage.size[1], 2 * stage.u0 / stage.size[0] - 1, 1 - 2 * stage.v0 / stage.size[1])
        p["turn"].value, p["cam"].value = stage.cs, tuple(map(float, cam))
        for s in "lr":
            if s not in self.form:
                self.form[s] = shape(walker.PIVOT, s)
            V, tri, at = self.form[s]
            x = stand(walker, fr, s, V)
            fn = np.cross(x[tri[:, 1]] - x[tri[:, 0]], x[tri[:, 2]] - x[tri[:, 0]])
            n = np.zeros_like(x)
            for k in range(3):
                np.add.at(n, tri[:, k], fn)
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            away = x - np.asarray(cam)  # as V5 does it: the shaft never shows through the skirt
            x = x + away / np.linalg.norm(away, axis=1, keepdims=True) * (0.09 * np.clip((V[:, 1] - 0.10) / 0.10, 0, 1))[:, None]
            b, i = self.ctx.buffer(np.hstack([x, n, at]).astype("f4").tobytes()), self.ctx.buffer(tri.astype("i4").tobytes())
            va = self.ctx.vertex_array(p, [(b, "3f 3f 3f", "p", "n", "c")], i)
            va.render(self.gl.TRIANGLES)
            for q in (va, b, i):
                q.release()
