"""What each man does with his body, on top of V5's plan. Lines, cuts, cameras and
lengths are V5's and are not touched here, or a comparison would mean nothing.

Joint keys are seconds and degrees. Order inside one action: eyes, breath, chest
or hand, words; coming back starts from below."""

import numpy as np


GESTURE = dict(leave=0.85, top=1.55, drop=2.95, home=4.05)  # seconds: hand leaves the belt, stands, sinks, is back
WAIST = {"hung-dao-medium": 533, "lao-than-medium": 500}  # row of the sash on the still
NEEDS = GESTURE["home"] + 0.55  # a shot must be this long, or it ends with the hand in the air


def pause(phones, start, least=0.09):
    """Second of the shot at which the longest rest inside the line begins, or None.
    phones: [(second, sound)], rests begin with "_"."""
    rests, at = [], None
    for t, ph in phones:
        if str(ph).startswith("_"):
            at = t if at is None else at
        elif at is not None:
            rests, at = rests + [(t - at, at)], None
    if phones and str(phones[0][1]).startswith("_"):
        rests = rests[1:]  # the silence before the line
    long, at = max(rests, default=(0, 0))
    return start + at if long >= least else None


def face_beats(sh, beats):
    """V5's plan for the face, with what a judge missed in it. A man who draws breath to
    speak does not throw his head back for it: shoulders and chest do that, the head
    follows a little. And a worried man looks away once, where the line stops for breath.
    What somebody wrote by hand in the script is left as it was written."""
    b = {k: [list(q) for q in v] for k, v in beats.items()}
    a = sh.get("voice_at", 0.0) if sh.get("say") else None
    if sh.get("own_beats"):
        return b
    # Before he turns and walks off V5 sends his head 17 degrees round in the last second: it slid
    # over a body that stood still. The next shot shows him going; here a look is enough.
    b |= {"yaw": [[t, max(-9.0, v)] for t, v in b["yaw"]]} if "yaw" in b else {}
    if a is None or sh.get("gesture"):
        return b
    s = sh["seconds"]
    if a <= 0 or a + sh.get("voice_len", 0.0) > s:  # one line over several shots: no key is squeezed in at the cut
        for k, v in b.items():
            if a <= 0:  # V5 put "before he speaks" at 0 and right behind it, but that was in the shot before
                v = [q for q in v if q[0] != 0] or v
                v = sorted([a - 0.15 if 0 < q[0] <= 0.1 else q[0], q[1]] for q in v)
            if a + sh.get("voice_len", 0.0) > s and any(q[0] > s for q in v):
                v = [q for q in v if q[0] != s]
            b[k] = v
    if a <= 0:
        return b
    p = b.get("pitch")
    if p and len(p) > 2 and p[0][1] > p[1][1]:
        p[0][1] = p[1][1] + 0.45 * (p[0][1] - p[1][1])
        p[1][0] = min(p[1][0] + 0.15, 0.5 * (p[1][0] + p[2][0]))
    z = a + sh.get("voice_len", 0.0)
    if 0 < s - z < 0.6:  # hardly time to finish: no new movement of the head for the cut to run into
        for k in ("yaw", "pitch"):
            v = b.get(k, [])
            if len(v) > 1 and v[-1][0] >= s and v[-2][0] >= z - 0.05:
                v[-1][1] = v[-2][1] + 0.35 * (v[-1][1] - v[-2][1])
    stop = sh.get("pause")  # second at which the words stop for a moment
    if stop and sh.get("mood") in ("lo lắng", "buồn"):
        # Aside more than down, and the lids stay up: with them half shut he looked sleepy.
        for k, d in (("gaze_y", -2.0), ("gaze_x", -8.0), ("lid", -0.12)):
            v = b.get(k, [[0, 0], [s, 0]])
            on, off = (float(np.interp(t, [q[0] for q in v], [q[1] for q in v])) for t in (stop - 0.10, stop + 0.40))
            v = [q for q in v if not stop - 0.10 <= q[0] <= stop + 0.40]  # or his eyes go there and back twice
            b[k] = sorted(v + [[stop - 0.10, on], [stop + 0.06, on + d], [stop + 0.24, on + d], [stop + 0.40, off]])
    return b


def bows(do):
    """-> does he bow his head, does he raise it again. The same words as in V5's plan."""
    f = str(do or "").lower()
    down = any(w in f for w in ("suy nghĩ", "suy tư", "cúi đầu", "trầm ngâm"))
    return down, down and ("ngẩng" in f or "suy nghĩ" in f)


def apart(keys, least=0.16):
    """A short line, or one that ends with the shot, leaves no time for all he does in a long
    one: of keys that would fall into one another the first counts. Two of them a picture
    apart threw his shoulder up and down like a hiccup."""
    out = keys[:1]
    for q in keys[1:]:
        if q[0] >= out[-1][0] + least:
            out.append(q)
    return out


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
        # Then he needs air again: the robe lay still for the last second and a half.
        lift, e = 2.0, 1.15
        mid = (a + z) / 2
        up = float(np.clip((last - z) / 0.9, 0, 1))  # with no time left he stays as the words left him
        k = {"l_clav.up": [(first, 1.5), (soon(0.12, a - 0.05), 6.5), (a + 0.35, 4.5), (mid - 0.10, 0.5), (mid + 0.15, 3.0), (z, -2.0), (late(z + 0.42), 3.2), (last, 1.5)],
             "r_clav.up": [(first, 1.0), (soon(0.18, a + 0.02), 5.0), (a + 0.45, 3.0), (mid, -0.5), (mid + 0.22, 1.8), (z + 0.05, -2.6), (late(z + 0.48), 2.0), (last, 0.8)],
             "chest.bow": [(first, 0.6), (soon(0.12, a + 0.10), -0.9), (mid, 0.9), (mid + 0.2, -0.1), (z, 1.7), (late(z + 0.45), 1.7 - 0.9 * up), (last, 1.7 - 0.6 * up)],
             "ribs.bow": [(first, 0.3), (soon(0.2, a + 0.12), -0.5), (mid + 0.1, 0.5), (z, 1.2), (late(z + 0.45), 1.2 - 0.7 * up), (last, 1.2 - 0.4 * up)],
             "waist.bow": [(first, 0.0), (a + 0.2, 0.0), (a + 1.2, 0.9), (z, 0.8), (last, 0.8 - 0.3 * up)],
             "chest.turn": [(first, 0), (a + 0.3, 2.0 * sh["facing"]), (z, -1.5 * sh["facing"]), (last, 0)],
             "weight_side": [(first, 0.006), (a + 0.4, -0.010), (z, 0.004), (last, 0.010)]}
    elif a is not None:
        # Resolve: a breath fills the chest, the weight goes onto the front foot, the
        # shoulders widen and stay down; the last words settle into the floor. Four or five
        # centimetres are enough for it: with seven he swam to and fro in a close shot.
        e = 0.95
        mid = (a + z) / 2
        k = {"chest.bow": [(first, 0.8), (soon(0.2, a - 0.10), -1.6), (mid, 0.4), (z, 1.3), (late(z + 0.6), 0.1)],
             "ribs.bow": [(first, 0.4), (soon(0.2, a - 0.05), -0.9), (mid, 0.6), (z, 1.0), (late(z + 0.7), 0.4)],
             "waist.bow": [(first, -0.3), (a, -0.5), (a + 0.8, 0.9), (z, 1.2), (late(z + 0.8), 0.4)],
             "l_clav.up": [(first, 0), (soon(0.2, a - 0.08), 4.5), (a + 0.5, 0.5), (mid, 1.5), (z, -2.0), (last, -1.5)],
             "r_clav.up": [(first, 0), (soon(0.25, a - 0.02), 3.5), (a + 0.6, -0.5), (mid + 0.1, 2.5), (z, -2.5), (last, -1.5)],
             "l_clav.back": [(first, 0), (a, 3.5), (mid, 0.5), (z, 1.5), (last, 1.0)],
             "r_clav.back": [(first, 0), (a, 3.0), (mid, -1.5), (z, 1.0), (last, 1.0)],
             "chest.turn": [(first, 0), (a, 1.5 * sh["facing"]), (mid, -3.5 * sh["facing"]), (z, -1.0 * sh["facing"]), (last, 0)],
             "weight_front": [(first, 0), (a, -0.006), (a + 0.8, 0.018), (z, 0.022), (last, 0.010)],
             "weight_side": [(first, 0), (a + 0.5, 0.008), (z, -0.008), (last, -0.004)]}
    elif bows(sh.get("do"))[0]:
        # He takes it in: the air goes out, the chest sinks after the head. Then he
        # makes up his mind from below: ribs fill, shoulders open, the head last. No further
        # than he stood before, or cloth from outside the still is drawn into the picture. The
        # head does the bowing: with more than this in the back he stood there without a neck.
        k = {"chest.bow": [(0, -0.6), (0.12 * s, -0.6), (0.52 * s, 1.7), (0.62 * s, 1.7), (0.88 * s, -0.9), (s, -0.7)],
             "ribs.bow": [(0, -0.3), (0.16 * s, -0.3), (0.56 * s, 1.2), (0.62 * s, 1.1), (0.86 * s, -0.5), (s, -0.4)],
             "waist.bow": [(0, 0), (0.22 * s, 0), (0.58 * s, 0.7), (0.84 * s, -0.1), (s, 0)],
             "l_clav.up": [(0, 1.0), (0.45 * s, -2.4), (0.62 * s, -2.0), (0.86 * s, 1.8), (s, 1.0)],
             "r_clav.up": [(0, 0.5), (0.50 * s, -3.0), (0.64 * s, -2.6), (0.90 * s, 1.4), (s, 0.7)],
             "l_clav.back": [(0, 0), (0.52 * s, -3.0), (0.64 * s, -2.7), (0.90 * s, 0.8), (s, 0.5)],
             "r_clav.back": [(0, 0), (0.55 * s, -2.4), (0.66 * s, -2.1), (0.92 * s, 0.8), (s, 0.5)],
             "chest.turn": [(0, 0), (0.5 * s, 2.0 * sh["facing"]), (0.88 * s, -1.0 * sh["facing"]), (s, 0)],
             "weight_side": [(0, -0.006), (0.45 * s, 0.012), (0.70 * s, 0.010), (s, -0.008)],
             "weight_front": [(0, 0), (0.5 * s, 0.006), (0.9 * s, -0.008), (s, -0.004)]}
        if not bows(sh.get("do"))[1]:  # his head stays down, and so does he
            k = {j: [q for q in v if q[0] < 0.75 * s] for j, v in k.items()}
    else:
        e = 1.1
    k = {j: apart(v) for j, v in k.items()}
    k.update(sh.get("joints", {}))
    return k, lift, e, sh.get("stands_like", clip)
