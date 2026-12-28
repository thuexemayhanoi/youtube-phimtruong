"""Detail geometry for the dialogue lens. All roots follow bind-space head or chest."""

import numpy as np
from math import pi
from pipeline.scene import World
from characters.actor import apply
from rig import point, angles


class Dialogue(World):
    fragment_shader = (
        World.fragment_shader.replace(
            "c+=vec3(.82,.898,.988)*gauss((q-vec2(-.126,.111))/vec2(.047,.055));",
            """c+=vec3(.063,.051,.043)*(1.-.74*iris);
           c+=vec3(.96,1.04,1.14)*gauss((q-vec2(-.098,.048))/vec2(.062,.036));
           c+=vec3(.58,.60,.69)*gauss((q-vec2(.151,-.077))/vec2(.035,.024));""",
        )
        .replace("float hairline=1.588", "float hairline=1.580")
        .replace(
            "vec3 lit=c*",
            """if(C.r>3.5 && C.r<4.5){
      float filament=valueNoise(vec2(Q.x*721.+1.7*sin(Q.y*8.),Q.y*5.));
      c*=.68+.74*filament;
      gloss*=.38+.54*filament;
    }
    vec3 lit=c*""",
        )
        .replace(
            "frag=vec4(lit,alpha);",
            """
    // Soft bounce from below, restrained contrast around eye sockets.
    lit+=skin*vec3(.047,.033,.018)*max(0.,.37-n.y);
    if(C.r>4.5&&C.r<5.5)lit+=.16*c;
    frag=vec4(lit,alpha);""",
        )
    )

    def hair(self, t, c, blue):
        super().hair(t, c, blue)
        if blue:
            return
        h = t["head"]
        # Bronze binding. Radial profile follows the hair tie instead of
        # floating on the camera plane. A raised lozenge repeats across the rim.
        u = np.linspace(0, 1, 145)[None, :]
        r = np.linspace(0, 1, 16)[:, None]
        a = 2 * pi * u
        rad = 0.049 + 0.002 * np.sin(pi * r) + 0.0013 * np.cos(6 * pi * r)
        band = np.stack(
            [rad * np.sin(a), 1.626 + 0.021 * r + 0 * a, 0.02 + rad * np.cos(a)], -1
        )
        self.panel(apply(h, band), [3, 0, 0])
        center = np.array([-0.091, 1.63, 0.008])
        rot = angles(0, 0, 8)
        for layer in (1.0, 0.64, 0.28):
            for angle in (0, 90, 180, 270):
                orientation = rot @ angles(0, 0, angle)
                p = center + orientation @ [0.0124 * layer, 0, 0.0063]
                self.box(
                    point(h, p),
                    [0.0011, 0.0124 * layer, 0.0014],
                    [0.72, 0.51, 0.23],
                    h[0] @ orientation,
                )
        # Curves on the topknot, whiskers breaking the silhouette near the ears,
        # and wisps swept from the forehead into the radial crown.
        rng = np.random.default_rng(611)
        s = np.linspace(-1, 1, 3)[None, None, :]
        r = np.linspace(0, 1, 21)[:, None, None]
        n = 162
        phi = rng.uniform(-pi, pi, (1, n, 1))
        a = phi + 0.32 * r
        b = pi * (0.025 + 0.96 * r)
        rad = (0.0482 + 0.002 * np.cos(9 * phi) + 0.00058 * s) * np.sin(b)
        knot = np.stack(
            [
                rad * np.sin(a),
                1.66 + 0.0416 * np.cos(b) + 0 * s + 0 * a,
                0.012 + rad * np.cos(a),
            ],
            -1,
        )
        self.ribbons(apply(h, knot), [4, 0.1, 0])
        a = rng.uniform(-1.23, 1.23, (1, 284, 1))
        b = (1.012 + 0.55 * (1 - np.cos(a)) + rng.uniform(-0.062, 0.052, a.shape)) * (
            1 - 0.66 * r
        )
        a = a + 0.072 * np.sin(3 * r + a) + s * 0.0026
        lift = 0.0038 * np.sin(pi * r) + 0.0025 * np.sin(a * 28 + 3 * r)
        crown = np.stack(
            [
                (0.088 + lift) * np.sin(b) * np.sin(a),
                1.525 + (0.118 + lift) * np.cos(b),
                0.032 + (0.133 + lift) * np.sin(b) * np.cos(a),
            ],
            -1,
        )
        self.ribbons(apply(h, crown), [4, 0.1, 0])
        j = np.arange(118)[None, :, None]
        side = 1 - 2 * (j % 2)
        width = 0.00031 * s * (1 - r)
        wind = 0.017 * np.sin(4 * self.time + j * 0.16 - 4 * r)
        strands = np.stack(
            [
                side * (0.053 + 0.032 * r + 0.012 * np.sin(4 * r + j * 0.81))
                + width
                + r * r * wind,
                1.58 - r * (0.056 + 0.173 * np.sin(5 * j) ** 2) + 0.00024 * s,
                0.113 - 0.064 * r - 0.009 * np.sin(7 * r + 3 * j) + width,
            ],
            -1,
        )
        self.ribbons(apply(h, strands), [4, 0.1, 0])
