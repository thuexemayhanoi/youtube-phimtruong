"""What each man does with his body, on top of V5's plan. Lines, cuts, cameras and
lengths are V5's and are not touched here, or a comparison would mean nothing.

Joint keys are seconds and degrees. Order inside one action: eyes, breath, chest
or hand, words; coming back starts from below."""


def body_keys(sh):
    """-> (joint keys for body.chain, shoulders drawn up, energy, recording)"""
    s, mood = sh["seconds"], sh.get("mood", "bình thản")
    a = sh.get("voice_at", 0.0) if sh.get("say") else None
    z = a + sh["voice_len"] if a is not None else None
    k, lift, e, clip = {}, 0.0, 1.0, "100s-dung-tho"
    if a is not None and mood in ("lo lắng", "buồn"):
        # Worry: the shoulders come up with the breath before he dares to speak,
        # sink as the words leave him, and he shrinks a little when it is said.
        lift, e = 2.0, 1.15
        k = {"l_clav.up": [(0, 1.5), (max(0.12, a - 0.05), 6.5), (a + 0.35, 4.5), (z, -1.0), (min(s, z + 0.5), -2.5)],
             "r_clav.up": [(0, 1.0), (max(0.18, a + 0.02), 5.0), (a + 0.45, 3.0), (z + 0.05, -2.0), (min(s, z + 0.6), -3.0)],
             "chest.bow": [(0, 2.0), (max(0.12, a), -2.5), (a + 0.6, 1.5), (z, 3.5), (min(s, z + 0.5), 5.0)],
             "ribs.bow": [(0, 1.0), (max(0.2, a + 0.05), -1.5), (a + 0.8, 2.0), (min(s, z + 0.4), 3.5)],
             "waist.bow": [(0, 0.0), (a + 0.2, 0.0), (a + 1.0, 2.5), (z, 1.5), (s, 0.5)],
             "chest.turn": [(0, 0), (a + 0.3, 2.0 * sh["facing"]), (z, -1.5 * sh["facing"]), (s, 0)],
             "weight_side": [(0, 0.006), (a + 0.4, -0.010), (z, 0.004), (s, 0.010)]}
    elif a is not None:
        # Resolve: a breath fills the chest, the weight goes onto the front foot, the
        # shoulders widen and stay down; the last words settle into the floor.
        e = 0.95
        mid = (a + z) / 2
        k = {"chest.bow": [(0, 2.5), (max(0.2, a - 0.10), -4.0), (mid, 0.5), (z, 2.5), (min(s, z + 0.6), 0.0)],
             "ribs.bow": [(0, 1.5), (max(0.2, a - 0.05), -2.5), (mid, 1.0), (z, 2.0), (min(s, z + 0.7), 0.5)],
             "waist.bow": [(0, -0.5), (a, -1.0), (a + 0.7, 2.0), (z, 2.5), (min(s, z + 0.8), 0.5)],
             "l_clav.up": [(0, 0), (max(0.2, a - 0.08), 4.5), (a + 0.5, 0.5), (mid, 1.5), (z, -2.0), (s, -1.5)],
             "r_clav.up": [(0, 0), (max(0.25, a - 0.02), 3.5), (a + 0.6, -0.5), (mid + 0.1, 2.5), (z, -2.5), (s, -1.5)],
             "l_clav.back": [(0, 0), (a, 3.5), (mid, 0.5), (z, 1.5), (s, 1.0)],
             "r_clav.back": [(0, 0), (a, 3.0), (mid, -1.5), (z, 1.0), (s, 1.0)],
             "chest.turn": [(0, 0), (a, 1.5 * sh["facing"]), (mid, -3.5 * sh["facing"]), (z, -1.0 * sh["facing"]), (s, 0)],
             "weight_front": [(0, 0), (a, -0.006), (a + 0.8, 0.018), (z, 0.022), (s, 0.010)],
             "weight_side": [(0, 0), (a + 0.5, 0.008), (z, -0.008), (s, -0.004)]}
    elif "cúi" in (sh.get("do") or "") or "suy nghĩ" in (sh.get("do") or ""):
        # He takes it in: the air goes out, the chest sinks after the head. Then he
        # makes up his mind from below: ribs fill, shoulders open, the head last.
        k = {"chest.bow": [(0, -1.0), (0.12 * s, -1.0), (0.52 * s, 5.0), (0.62 * s, 5.0), (0.86 * s, -3.0), (s, -1.5)],
             "ribs.bow": [(0, -0.5), (0.16 * s, -0.5), (0.56 * s, 4.0), (0.62 * s, 3.5), (0.84 * s, -2.5), (s, -1.0)],
             "waist.bow": [(0, 0), (0.22 * s, 0), (0.58 * s, 2.5), (0.82 * s, -1.0), (s, 0)],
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
