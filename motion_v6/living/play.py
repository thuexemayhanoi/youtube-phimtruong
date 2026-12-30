"""What each man does with his body, on top of V5's plan. Lines, cuts, cameras and
lengths are V5's and are not touched here, or a comparison would mean nothing.

Joint keys are seconds and degrees. Order inside one action: eyes, breath, chest
or hand, words; coming back starts from below."""


# V5 walks by 100STYLE's "Proud": there hips and chest turn as one block (+0.86) and
# the hands come a third of a second late. CMU 82-08 is a man who stands, sets off
# and walks straight: hands against feet -0.79, hips and chest apart (+0.12).
WALK = ("cmu-82-08", 9.22)


GESTURE = dict(leave=0.85, top=1.55, drop=2.95, home=4.05)  # seconds: hand leaves the belt, stands, sinks, is back
WAIST = {"hung-dao-medium": 533, "lao-than-medium": 500}  # row of the sash on the still
NEEDS = GESTURE["home"] + 0.55  # a shot must be this long, or it ends with the hand in the air


def body_keys(sh):
    """-> (joint keys for body.chain, shoulders drawn up, energy, recording)"""
    s, mood = sh["seconds"], sh.get("mood", "bình thản")
    a = sh.get("voice_at", 0.0) if sh.get("say") else None
    z = a + sh["voice_len"] if a is not None else None
    k, lift, e, clip = {}, 0.0, 1.0, "100s-dung-tho"
    # A long line is cut into several shots. Then the line starts before this shot or ends
    # after it, and so do its keys: squeezed into the shot they would make him jerk.
    cut_in, cut_out = a is not None and a <= 0, a is not None and z > s
    first, last = a - 1.0 if cut_in else 0, z + 1.0 if cut_out else s
    soon = lambda least, t: t if cut_in else max(least, t)
    late = lambda t: t if cut_out else min(s, t)
    if sh.get("gesture") == "stop":
        # One hand says stop. It begins in the feet: weight goes to the other leg and the
        # chest turns a little away (0.25 s before the hand leaves), the shoulder brings
        # the elbow, the elbow the hand; at the top everything stops at once, holds on
        # one breath, and sinks back slower than it came.
        f = sh["facing"]
        up, top, down, home = GESTURE["leave"], GESTURE["top"], GESTURE["drop"], GESTURE["home"]
        far = "l" if f > 0 else "r"
        near = "r" if f > 0 else "l"
        k = {"weight_side": [(0, 0), (up - 0.25, -0.010 * f), (top, -0.022 * f), (down, -0.018 * f), (home + 0.4, 0.004 * f), (s, 0)],
             "chest.turn": [(0, 0), (up - 0.10, -1.8 * f), (top, 4.5 * -f), (top + 0.25, 3.6 * -f), (down, 3.4 * -f), (home, 1.0 * f), (s, 0)],
             "ribs.turn": [(0, 0), (up, 0), (top, 2.0 * -f), (down, 1.6 * -f), (home + 0.2, 0.4 * f), (s, 0)],
             "chest.bow": [(0, 0), (up, -1.8), (top, 1.5), (top + 0.3, 0.6), (down, 0.4), (home, 1.6), (s, 0.4)],
             far + "_clav.up": [(0, 0), (up, 1.5), (top, 9.0), (top + 0.3, 7.5), (down, 7.0), (home, -1.5), (s, 0)],
             far + "_clav.back": [(0, 0), (up, 2.5), (top, -5.0), (down, -4.0), (home, 1.0), (s, 0)],
             near + "_clav.up": [(0, 0), (up, 0.5), (top + 0.1, -2.5), (down, -2.0), (home, 0.5), (s, 0)]}
        e = 0.8
    elif a is not None and mood in ("lo lắng", "buồn"):
        # Worry: the shoulders come up with the breath before he dares to speak,
        # sink as the words leave him, and he shrinks a little when it is said.
        lift, e = 2.0, 1.15
        k = {"l_clav.up": [(first, 1.5), (soon(0.12, a - 0.05), 6.5), (a + 0.35, 4.5), (z, -1.0), (late(z + 0.5), -2.5)],
             "r_clav.up": [(first, 1.0), (soon(0.18, a + 0.02), 5.0), (a + 0.45, 3.0), (z + 0.05, -2.0), (late(z + 0.6), -3.0)],
             "chest.bow": [(first, 2.0), (soon(0.12, a), -2.5), (a + 0.6, 1.5), (z, 3.5), (late(z + 0.5), 5.0)],
             "ribs.bow": [(first, 1.0), (soon(0.2, a + 0.05), -1.5), (a + 0.8, 2.0), (late(z + 0.4), 3.5)],
             "waist.bow": [(first, 0.0), (a + 0.2, 0.0), (a + 1.0, 2.5), (z, 1.5), (last, 0.5)],
             "chest.turn": [(first, 0), (a + 0.3, 2.0 * sh["facing"]), (z, -1.5 * sh["facing"]), (last, 0)],
             "weight_side": [(first, 0.006), (a + 0.4, -0.010), (z, 0.004), (last, 0.010)]}
    elif a is not None:
        # Resolve: a breath fills the chest, the weight goes onto the front foot, the
        # shoulders widen and stay down; the last words settle into the floor.
        e = 0.95
        mid = (a + z) / 2
        k = {"chest.bow": [(first, 2.5), (soon(0.2, a - 0.10), -4.0), (mid, 0.5), (z, 2.5), (late(z + 0.6), 0.0)],
             "ribs.bow": [(first, 1.5), (soon(0.2, a - 0.05), -2.5), (mid, 1.0), (z, 2.0), (late(z + 0.7), 0.5)],
             "waist.bow": [(first, -0.5), (a, -1.0), (a + 0.7, 2.0), (z, 2.5), (late(z + 0.8), 0.5)],
             "l_clav.up": [(first, 0), (soon(0.2, a - 0.08), 4.5), (a + 0.5, 0.5), (mid, 1.5), (z, -2.0), (last, -1.5)],
             "r_clav.up": [(first, 0), (soon(0.25, a - 0.02), 3.5), (a + 0.6, -0.5), (mid + 0.1, 2.5), (z, -2.5), (last, -1.5)],
             "l_clav.back": [(first, 0), (a, 3.5), (mid, 0.5), (z, 1.5), (last, 1.0)],
             "r_clav.back": [(first, 0), (a, 3.0), (mid, -1.5), (z, 1.0), (last, 1.0)],
             "chest.turn": [(first, 0), (a, 1.5 * sh["facing"]), (mid, -3.5 * sh["facing"]), (z, -1.0 * sh["facing"]), (last, 0)],
             "weight_front": [(first, 0), (a, -0.006), (a + 0.8, 0.018), (z, 0.022), (last, 0.010)],
             "weight_side": [(first, 0), (a + 0.5, 0.008), (z, -0.008), (last, -0.004)]}
    elif "cúi" in (sh.get("do") or "") or "suy nghĩ" in (sh.get("do") or ""):
        # He takes it in: the air goes out, the chest sinks after the head. Then he
        # makes up his mind from below: ribs fill, shoulders open, the head last.
        k = {"chest.bow": [(0, -0.6), (0.12 * s, -0.6), (0.52 * s, 2.4), (0.62 * s, 2.4), (0.86 * s, -2.2), (s, -1.2)],
             "ribs.bow": [(0, -0.3), (0.16 * s, -0.3), (0.56 * s, 1.8), (0.62 * s, 1.6), (0.84 * s, -1.6), (s, -0.8)],
             "waist.bow": [(0, 0), (0.22 * s, 0), (0.58 * s, 1.0), (0.82 * s, -0.6), (s, 0)],
             "l_clav.up": [(0, 1.0), (0.45 * s, -3.5), (0.62 * s, -3.0), (0.84 * s, 4.5), (s, 1.5)],
             "r_clav.up": [(0, 0.5), (0.50 * s, -4.5), (0.64 * s, -4.0), (0.88 * s, 3.5), (s, 1.0)],
             "l_clav.back": [(0, 0), (0.52 * s, -5.0), (0.64 * s, -4.5), (0.88 * s, 4.0), (s, 2.5)],
             "r_clav.back": [(0, 0), (0.55 * s, -4.0), (0.66 * s, -3.5), (0.90 * s, 4.5), (s, 3.0)],
             "chest.turn": [(0, 0), (0.5 * s, 2.0 * sh["facing"]), (0.88 * s, -1.0 * sh["facing"]), (s, 0)],
             "weight_side": [(0, -0.006), (0.45 * s, 0.012), (0.70 * s, 0.010), (s, -0.008)],
             "weight_front": [(0, 0), (0.5 * s, 0.006), (0.9 * s, -0.008), (s, -0.004)]}
    else:
        e = 1.1
    k.update(sh.get("joints", {}))
    return k, lift, e, sh.get("stands_like", clip)
