"""Headless 3D preview stage, EGL on Mesa llvmpipe. RGB output."""

import moderngl as gl
from PIL import Image, ImageFilter
from rig import *
from math import pi
from functools import lru_cache


def normals(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    face = np.cross(b - a, c - a)
    return (adj @ face).astype("f")


adj = csr_matrix(
    (np.ones(TRI.size, "f"), (TRI.ravel(), np.arange(TRI.size) // 3)),
    shape=(len(V), len(TRI)),
)


def surface(grid, wrap=True):
    n, m = grid.shape[:2]
    i, j = np.indices((n - 1, m if wrap else m - 1))
    a = i * m + j
    b = i * m + (j + 1) % m
    return np.stack([a, b, a + m, b, b + m, a + m], -1).reshape(-1, 3).astype("i")


@lru_cache(None)
def sphere(n):
    a, b = np.mgrid[-pi / 2 : pi / 2 : complex(n + 1), 0 : 2 * pi : complex(n * 2 + 1)]
    v = np.stack([np.cos(a) * np.sin(b), np.sin(a), np.cos(a) * np.cos(b)], 2)[:, :-1]
    return v.reshape(-1, 3), surface(v)


def boxmesh():
    v = []
    f = []
    for axis in range(3):
        for s in (1, -1):
            a, b, c = np.roll(I, axis, axis=0)
            l = len(v)
            v.extend(
                [
                    a * s + b * x + c * y * s
                    for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                ]
            )
            f.extend([[l, l + 1, l + 2], [l, l + 2, l + 3]])
    return np.array(v), np.array(f)


BOX = boxmesh()
VERT = """#version 330
uniform mat4 vp;
in vec3 pos,normal,color,rest;
out vec3 N,P,C,Q;
void main(){N=normalize(normal);P=pos;C=color;Q=rest;gl_Position=vp*vec4(pos,1);}
"""
FRAG = """#version 330
in vec3 N,P,C,Q;
out vec4 frag;
uniform vec3 cam,root,footL,footR;

float noise(vec2 q){return fract(52.982*fract(dot(q,vec2(.06711,.00584))))-.5;}
float gauss(vec2 p){return exp(-dot(p,p));}
void main(){
 vec3 n=normalize(N),v=normalize(cam-P),l=normalize(vec3(-.62,.75,.55));
 vec3 c=C;float gloss=.08;
 float grain=noise(gl_FragCoord.xy);
 if(C.r<-.5){
  float water=C.g;
  vec3 tunic=mix(vec3(.185,.345,.235),vec3(.065,.34,.41),water);
  vec3 q=vec3(abs(Q.x),Q.y,Q.z);
  float x=q.x,y=q.y,z=q.z;
  vec3 gold=vec3(.85,.53,.2),leather=vec3(.23,.109,.069);
  float skin=0.;
  if(y>1.37 || (x>.42 && z>.163)){
    c=mix(vec3(.78,.49,.345),vec3(.86,.60,.47),water);
    skin=1.;
    float hairline=1.568-.038*smoothstep(.036,.081,x)-.28*max(.10-z,0.);
    if(y>hairline || (z<.042 && y>1.38)){
     c=vec3(.062,.047,.05)+.016*sin(x*2650.+z*430.);skin=0.;
    }
    if(y>1.38 && z>.09){
     c*=1.-.32*gauss((q.xy-vec2(.031,1.518))/vec2(.024,.012));
     float brow=1.536+.004*sin((x-.013)*81.)-.008*smoothstep(.045,.063,x);
     c=mix(c,vec3(.064,.04,.026),1.-smoothstep(.002,.004,abs(y-brow)+max(.011-x,0.)+max(x-.052,0.)));
     float lip=gauss((q.xy-vec2(.0,1.447))/vec2(.023,.008));
     c=mix(c,vec3(.59,.195,.15),min(1.,lip*1.6));
     if(water<.5 && y<1.411+x*.48 && z>.097)c*=.32+.17*grain;
     if(water<.5 && abs(y-(1.462-.36*x))<.003 && x<.025)c*=.42;
    }
  }else{
    float band=abs(y-1.295+x*.91);
    c=tunic*(.87+.06*cos(420.*x+25.*y)+.065*sin(440.*y));
    if(y<.98 && x<.36)c=vec3(.084,.105,.127);
    if(y<.36)c=leather*.7;
    if(x<.19 && z>.012 && y>1.06 && band<.031)c=band>.023?gold:leather;
    if(y>1.29 && x<.135)c=leather;
    if(abs(y-1.01)<.046 && x<.21)c=abs(y-1.01)>.038?gold:leather;
    if(x>.35 && z>.043)c=mod(z,.039)<.006?gold:leather;
    if(y<.38 && y>.30 && mod(y,.035)<.007)c=gold;
    if(x>.19 && x<.255 && y>1.16)c=mod(x,.027)<.004?gold:tunic*.62;
    gloss=.05;
  }
  c+=grain*.026;
 }else if(C.b<-.5){
  // River surface. Flow the short waves on the long-wave displacement mesh.
  vec2 uv=P.xz;
  float t=Q.y;
  vec2 shift=vec2(uv.x+.12*sin(9.*uv.y+t*3.),uv.y-.37*t);
  float a=sin(dot(shift,vec2(26.,37.))+sin(26.*uv.y-t*8.));
  float b=cos(dot(shift,vec2(-57.,63.))+a*2.5);
  n=normalize(n+vec3(.105*a+.06*b,0.,.11*b+.05*a));
  float fres=pow(1.-clamp(dot(v,n),0.,1.),3.);
  c=mix(vec3(.053,.202,.21),vec3(.57,.68,.735),.06+.84*fres);
  float crest=smoothstep(.037,.095,C.r+.013*a+.009*b);
  c=mix(c,vec3(.82,.865,.866),crest*(.5+.45*a));
  gloss=.52;
 }else if(C.g<-.5){
  vec2 u=P.xz;
  float grid=sin(u.x*3.14159)*sin(u.y*3.14159);
  c=vec3(.255,.254,.235)+.019*sign(grid)+.035*noise(floor(u*170.));
  c*=1.-.54*gauss((u-root.xz-vec2(.26,-.17))/vec2(.62,.35));
  c*=1.-.8*exp(-max(0.,footL.y-.07)*14.)*gauss((u-footL.xz-vec2(0,.05))/vec2(.095,.16));
  c*=1.-.8*exp(-max(0.,footR.y-.07)*14.)*gauss((u-footR.xz-vec2(0,.05))/vec2(.095,.16));
  gloss=.0;
 }
 float dif=dot(n,l),rim=pow(1.-abs(dot(n,v)),3.)*max(0.,dot(n,normalize(vec3(.6,.4,-.8))));
 vec3 light=vec3(.44,.53,.65)+vec3(.72,.64,.53)*max(0.,dif)+n.y*.09;
 float spec=gloss*pow(max(dot(n,normalize(v+l)),0.),24.);
 vec3 rgb=c*light+vec3(1.,.78,.45)*(rim*.67+spec);
 rgb=mix(rgb,vec3(.30,.375,.415),smoothstep(4.,17.,length(cam-P)));
 frag=vec4(rgb,1.);
}
"""


class Stage:
    triangles = TRI
    fragment_shader = FRAG

    def __init__(self, w=854, h=480, samples=4):
        ctx = self.ctx = gl.create_standalone_context(backend="egl")
        self.size = w, h
        self.fb = ctx.simple_framebuffer((w, h), samples=samples)
        self.out = ctx.simple_framebuffer((w, h))
        self.p = ctx.program(vertex_shader=VERT, fragment_shader=self.fragment_shader)
        self.vbo = ctx.buffer(reserve=120000 * 48)
        self.ibo = ctx.buffer(reserve=4000000)
        self.vao = ctx.vertex_array(
            self.p,
            [(self.vbo, "3f 3f 3f 3f", "pos", "normal", "color", "rest")],
            self.ibo,
        )
        ctx.enable(gl.DEPTH_TEST)
        self.clear()

    def clear(self):
        self.v = []
        self.f = []
        self.count = 0

    def mesh(self, v, f, color, n=None, rest=None):
        if n is None:
            a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
            nf = np.cross(b - a, c - a)
            n = np.zeros_like(v)
            for k in range(3):
                np.add.at(n, f[:, k], nf)
        buf = np.empty((len(v), 12), "f")
        buf[:, :3] = v
        buf[:, 3:6] = n
        buf[:, 6:9] = color
        buf[:, 9:] = v if rest is None else rest
        self.v.append(buf)
        self.f.append(f + self.count)
        self.count += len(v)

    def ell(self, p, r, color, rot=I, n=8):
        v, f = sphere(n)
        self.mesh((v * r) @ rot.T + p, f, color, (v / r) @ rot.T)

    def box(self, p, r, color, rot=I):
        v, f = BOX
        self.mesh((v * r) @ rot.T + p, f, color)

    def rod(self, a, b, r, color):
        a = np.array(a)
        d = np.asarray(b) - a
        axis = frame(d, I[2])
        self.ell(a + d * 0.5, [r, np.linalg.norm(d) * 0.515, r], color, axis, 6)

    def actor(self, c, blue=False):
        t = solve(c)
        self.pose = t
        v = skin(t, c, self.bind_vertices(blue))
        self.mesh(v, self.triangles, [-1, float(blue), 0], normals(v, TRI), V)
        h = t["head"]
        rot = h[0]

        def head(p, r, col, n=10, orient=I):
            self.ell(point(h, p), r, col, rot @ orient, n)

        dark = [0.058, 0.045, 0.042]
        gold = [0.87, 0.55, 0.20]
        for s in [-1, 1]:
            closure = min(
                1,
                c.get("blink", 0)
                + c.get("l-blink" if s == 1 else "r-blink", 0)
                + c.get("squint", 0),
            )
            pos = np.array([s * 0.031, 1.519, 0.1234 - 0.005 * closure**2])
            head(pos, 0.016, [0.82, 0.77, 0.70], 16)
            gaze = angles(-c.get("gazeY", 0), c.get("gaze", 0))
            head(
                pos + gaze[:, 2] * 0.015,
                [0.006, 0.006, 0.0016],
                [0.105, 0.062, 0.037],
                12,
                gaze,
            )
            head(
                pos + gaze[:, 2] * 0.016,
                [0.0036, 0.0036, 0.001],
                [0.015, 0.012, 0.017],
                10,
                gaze,
            )
            head(pos + gaze @ [-0.0019, 0.0023, 0.0169], 0.00086, [1, 1, 1], 5)
            head([s * 0.076, 1.477, 0.046], [0.004, 0.009, 0.005], gold)
        head([0, 1.443, 0.112], [0.025, 0.016, 0.013], [0.115, 0.036, 0.029])
        head([0, 1.448, 0.125], [0.019, 0.005, 0.008], [0.75, 0.68, 0.57])
        self.wardrobe(t, head, dark, gold, blue, c)
        p = self.p
        for label, key in [
            ("root", "pelvis"),
            ("footL", "l-ankle"),
            ("footR", "r-ankle"),
        ]:
            p[label].value = tuple(point(t[key], J[key]))
        return t

    def bind_vertices(self, blue):
        return V

    def wardrobe(self, t, head, dark, gold, blue, c):
        head([0, 1.568, 0.031], [0.088, 0.073, 0.106], dark, 18)
        head([0, 1.589, 0.026], [0.092, 0.011, 0.111], gold)
        head([0, 1.652, 0.008], [0.045, 0.047, 0.048], dark)
        head([0, 1.622, 0.008], [0.043, 0.01, 0.046], gold)
        head(
            [0, 1.58, 0.132],
            [0.013, 0.018, 0.007],
            [0.18, 0.69, 0.72] if blue else [0.81, 0.25, 0.09],
        )
        spine = t["spine-3"]
        for y, r in [(1.013, 0.034), (1.22, 0.026)]:
            self.ell(
                point(spine, [0, y, 0.152 if y > 1.1 else 0.137]),
                [r, r, 0.017],
                gold,
                spine[0],
            )

    def shadow_pass(self, count, target):
        pass

    def draw(self, eye, target, lens=55, bg=None, aperture=0):
        w, h = self.size
        eye = np.array(eye)
        z = unit(eye - target)
        x = unit(cross(I[1], z))
        y = cross(z, x)
        view = np.eye(4)
        view[:3, :3] = [x, y, z]
        view[:3, 3] = -view[:3, :3] @ eye
        f = lens / 18
        proj = np.array(
            [
                [f, 0, 0, 0],
                [0, f * w / h, 0, 0],
                [0, 0, -1.002, -0.06006],
                [0, 0, -1, 0],
            ]
        )
        self.p["vp"].write((proj @ view).T.astype("f").tobytes())
        self.p["cam"].value = tuple(eye)
        self.fb.use()
        self.fb.clear(0.21, 0.27, 0.32, 0)
        self.vbo.write(np.concatenate(self.v).tobytes())
        idx = np.concatenate(self.f).astype("i")
        self.ibo.write(idx.tobytes())
        self.shadow_pass(idx.size, np.asarray(target))
        self.vao.render(vertices=idx.size)
        self.ctx.copy_framebuffer(self.out, self.fb)
        im = Image.frombytes("RGBA", self.size, self.out.read(components=4)).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )
        if aperture:
            # Reconstruct view distance from the resolved depth attachment.
            depth = np.frombuffer(
                self.out.read(attachment=-1, components=1, dtype="f4"), dtype="f"
            ).reshape(h, w)[::-1]
            diopter = (1.002 - (depth * 2 - 1)) / 0.06006
            focus = 1 / np.linalg.norm(eye - target)
            amount = np.clip(abs(diopter - focus) * aperture, 0, 1)
            mask = Image.fromarray((amount * 255).astype("uint8")).filter(
                ImageFilter.GaussianBlur(1)
            )
            im = Image.composite(im.filter(ImageFilter.GaussianBlur(2.4)), im, mask)
        self.clear()
        if bg is not None:
            im = Image.composite(im, bg, im)
        return im.convert("RGB")
