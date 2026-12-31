"""Kiểm tra V6, không cần tải mô hình: python3 motion_v6/tests.py

Mỗi bộ phát hiện lỗi được thử hai chiều: để yên thì im, cố ý đưa lỗi vào thì phải kêu."""

import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace as NS

VENV = Path(os.environ.get("V5_HOME", Path.home() / ".cache" / "motion_v5")) / "venv"
if __name__ == "__main__" and Path(sys.prefix) != VENV and (VENV / "bin" / "python").exists():
    os.execv(VENV / "bin" / "python", [str(VENV / "bin" / "python"), "-W", "ignore", *sys.argv])

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from living import body, measure, play  # noqa: E402
from engine import act, plan  # noqa: E402  (V5)

CAST = json.loads((HERE.parent / "motion_v5" / "cast" / "cast.json").read_text())
SETS = json.loads((HERE.parent / "motion_v5" / "sets" / "sets.json").read_text())
N = 72


def bow(n=N):
    s = n / 24
    return act.ease([(0, 1.5), (0.09 * s, 1.5), (0.42 * s, 20), (0.60 * s, 20.5), (0.88 * s, -1.0), (s, -1.5)], n)


def play_bow(pitch=None, seed=3, **k):
    p = bow() if pitch is None else pitch
    n = len(p)
    return body.chain(n, dict(pitch=p, yaw=0 * p, roll=0 * p), act.breath(n, (), 1), None, k.pop("facing", 1), seed, **k)


def man(w=640, h=720, fh=80):
    """An outline to hang the rig on: head, neck, shoulders, sleeves."""
    a = np.zeros((h, w), np.float32)
    cv2.ellipse(a, (330, 130), (52, 70), 0, 0, 360, 1, -1)
    cv2.rectangle(a, (295, 180), (355, 230), 1, -1)
    cv2.fillPoly(a, [np.int32([[300, 220], [350, 220], [430, 260], [500, 640], [520, 719], [130, 719], [150, 640], [215, 260]])], 1)
    return NS(h=h, w=w, a=a, face_h=float(fh), chin_y=190.0, p=NS(pts=np.array([[340.0, 110.0], [345.0, 190.0]])))


# ------------------------------------------------------------------- the joints
def test_joint_axes_turn_the_way_their_names_say():
    z = {k: np.zeros((4, 3)) for k in body.BONES}
    P = body.pivots()
    j = {k: v.copy() for k, v in z.items()}
    j["waist"][:, 0] = 10  # bow
    assert body.forward(j, np.zeros((4, 3)))["skull"][1][0, 2] > P["skull"][2] + 0.05  # head goes forward
    j = {k: v.copy() for k, v in z.items()}
    j["l_clav"][:, 2], j["r_clav"][:, 2] = 10, -10  # both shoulders up
    f = body.forward(j, np.zeros((4, 3)))
    assert all(f[s + "_arm"][1][0, 1] > P[s + "_arm"][1] + 0.01 for s in "lr")
    j = {k: v.copy() for k, v in z.items()}
    j["chest"][:, 1] = 10  # turn to his left
    f = body.forward(j, np.zeros((4, 3)))
    assert f["l_arm"][1][0, 2] < P["l_arm"][2] and f["r_arm"][1][0, 2] > P["r_arm"][2]


def test_bones_keep_their_length_and_joints_their_limits():
    for seed in range(4):
        j, sway, _ = play_bow(seed=seed, energy=1.4, keys={"chest.bow": [(0, 0), (1, 60), (3, 0)], "l_clav.up": [(0, 0), (1, 70), (3, 0)]})
        assert measure.lengths(body.forward(j, sway)) < 0.001
        for k in body.BONES:
            assert (np.abs(j[k]) <= np.array(body.LIMIT[k]) + 1e-6).all(), k


def test_a_bow_travels_down_the_back_and_settles():
    a, sa, _ = play_bow(clip="100s-dung-tho")
    b, sb, _ = play_bow(0 * bow())
    d = {k: (a[k] - b[k])[:, 0] for k in ("neck", "chest", "ribs", "waist")}
    when = [np.argmax(np.abs(d[k][:44]) > 0.5 * np.abs(d[k][:44]).max()) for k in ("neck", "chest", "ribs", "waist")]
    assert when == sorted(when) and when[-1] - when[0] >= 3, when
    assert all(np.abs(v[-3:]).max() < 0.45 * np.abs(v).max() for v in d.values())
    sp = np.abs(np.diff(d["chest"])) * 24
    assert sp[-4:].max() < 0.55 * sp.max()  # he slows down, he does not stop dead


def test_the_shoulders_are_not_mirrors():
    apart = []
    for seed in range(8):
        j, _, _ = play_bow(0 * bow(), seed=seed)
        l, r = j["l_clav"][:, 2], -j["r_clav"][:, 2]
        apart.append(np.ptp(l - r) / max(np.ptp(l), np.ptp(r)))
    assert np.median(apart) > 0.42 and min(apart) > 0.15, np.round(apart, 2)  # 0.42 is the least that recorded people show


def test_he_never_repeats_himself():
    j, sway, _ = play_bow(np.zeros(24 * 12))
    x = j["chest"][:, 0] - j["chest"][:, 0].mean()
    c = np.correlate(x, x, "full")[len(x) - 1:] / (x @ x)
    assert c[24:].max() < 0.72  # a loop or a sine would come back near 1
    assert np.abs(np.diff(x, 2)).max() < 0.35  # nor does he tremble


def test_the_still_stays_whole_where_nothing_moves():
    r = body.Rig(man(), 1)
    z = {k: np.zeros((3, 3)) for k in body.BONES}
    d = r.moves(body.forward(z, np.zeros((3, 3))), np.zeros(3))
    assert np.abs(d).max() < 1e-3
    assert all(np.isfinite(v).all() for v in r.w.values()) and abs(sum(r.w.values()) - 1).max() < 1e-5


def test_the_way_back_undoes_the_way_there():
    r = body.Rig(man(), 1)
    j, sway, _ = play_bow()
    d = r.moves(body.forward(j, sway), act.breath(N, (), 1))[30]
    x, y = np.meshgrid(np.arange(150, 500, 25, np.float32), np.arange(80, 700, 25, np.float32))
    at = lambda u, v: cv2.remap(d, u / r.GRID, v / r.GRID, cv2.INTER_LINEAR)
    s = at(x, y)
    u, v = r.back(d, x + s[..., 0], y + s[..., 1])
    assert np.percentile(np.hypot(u - x, v - y), 95) < 1.0
    assert np.abs(d).max() > 8  # and it was a real movement


def test_the_two_sides_of_the_set_are_alike():
    a, sa, _ = play_bow(0 * bow() + 5, facing=1)
    b, sb, _ = play_bow(0 * bow() + 5, facing=-1)
    for k in ("chest", "neck"):
        assert np.allclose(a[k][:, 0], b[k][:, 0], atol=0.6)


# -------------------------------------------------------------------- secondary
def test_sleeves_lag_and_the_collar_does_not():
    r = body.Rig(man(), 1)
    j, sway, _ = play_bow()
    f = body.forward(j, sway)
    d = np.zeros((N, r.gh, r.gw, 2), np.float32)
    d[:, :, :, 0] = act.ease([(0, 0), (0.5, 0), (1.0, 30), (3, 30)], N)[:, None, None]
    c = r._cloth(d, 1.5, 0.42)
    free = np.unravel_index(np.argmax(r.loose), r.loose.shape)
    held = int((190 + 0.24 * 80) / r.GRID), int(325 / r.GRID)
    late = lambda q: np.argmax(q > 15)
    assert late(c[(slice(None), *free, 0)]) >= late(d[(slice(None), *free, 0)]) + 2
    assert abs(late(c[(slice(None), *held, 0)]) - late(d[(slice(None), *held, 0)])) <= 1
    assert c[(slice(None), *free, 0)].max() > 30.5  # swings past, then settles
    assert abs(c[(slice(-3, None), *free, 0)].mean() - 30) < 2


# ----------------------------------------------------------------- plan and time
def test_v5_plan_is_untouched_and_every_shot_has_a_body():
    LEN = lambda text, who, mood: 0.28 * len(text.split())
    a = plan.direct(plan.read(HERE.parent / "motion_v5" / "scripts" / "hung-dao-15s.json"), CAST, SETS, LEN)
    before = json.dumps(a, sort_keys=True)
    done = [play.body_keys(s) for s in a if s["kind"] == "close"]
    assert json.dumps(a, sort_keys=True) == before
    assert len({json.dumps(k, sort_keys=True) for k, *_ in done}) == len(done)  # no one performance for every scene
    for (k, *_), s in zip(done, a):
        for v in k.values():
            assert [q[0] for q in v] == sorted(q[0] for q in v) and v[-1][0] <= s["seconds"] + 1e-6, (s["id"], v)


def shots(path):
    """The shots as the engine plays them, with what a V6 script adds."""
    script = plan.read(path)
    out = plan.direct(script, CAST, SETS, lambda text, who, mood: 0.28 * len(text.split()))
    for sh, q in zip(out, [q for sc in script["scenes"] for q in sc["shots"]]):
        sh.update(q.get("v6", {}))
    return out


FILM = HERE.parent / "motion_v5" / "scripts" / "hung-dao-15s.json"


def test_the_face_keeps_its_limits():
    for path in [FILM, *sorted((HERE / "scripts").glob("*.json"))]:
        for s in shots(path):
            if s["kind"] == "close":
                p = act.perform(dict(mood=s["mood"], beats=s["beats"], facing=s["facing"]), s["frames"], None, None, s["seed"])["perf"]
                yaw = p["yaw"] * s["facing"]
                assert yaw.max() <= 6.8 and yaw.min() >= -18.8, (path.name, s["id"], yaw.min(), yaw.max())


# ---------------------------------------------------------------- hand and arm
class Still:
    """A plate without a photograph: enough for the joints to be laid over it."""

    def __init__(self):
        self.h, self.w, self.face_h, self.chin_y = 720, 640, 104.7, 214.6
        self.a = np.zeros((720, 640), np.float32)
        self.a[20:, 90:470] = 1
        self.p = NS(pts=np.array([[340.0, 110.0], [340.0, 214.6]]))


def reach(facing=1, n=120):
    from living import hand
    rig = body.Rig(Still(), facing, waist_at=533)
    j = {k: np.zeros((n, 3)) for k in ("pelvis", "waist", "ribs", "chest", "l_clav", "r_clav", "l_arm", "r_arm", "neck", "skull")}
    g = hand.Gesture(rig, play.GESTURE, (340 + 85 * facing, 542), n)
    return g, g.solve(body.forward(j, np.zeros((n, 3))))


def test_the_arm_says_stop_and_no_bone_grows():
    for facing in (1, -1):
        g, L = reach(facing)
        T = play.GESTURE
        k = lambda t: round(t * 24)
        for a, b, want in ((L["sh"], L["elbow"], L["l"][0]), (L["elbow"], L["wrist"], L["l"][1])):
            d = np.linalg.norm(b - a, axis=1)
            assert abs(d - want).max() < 1e-6, (facing, d.min(), d.max())
        up = L["wrist"][:, 1]
        assert up[k(T["top"])] - up[0] > 0.20 and abs(up[-1] - up[0]) < 0.01
        palm, tips = L["turn"][k(2.2)][:, 1], L["turn"][k(2.2)][:, 0]
        assert palm[2] > 0.95 and tips[1] > 0.95  # palm out, fingers up
        assert up[k(T["leave"] - 0.2)] - up[0] < 1e-6  # nothing lifts before its time
        flex = np.degrees(np.arccos(np.clip(np.einsum("nk,nk->n", *(v / np.linalg.norm(v, axis=1, keepdims=True) for v in (L["elbow"] - L["sh"], L["wrist"] - L["elbow"]))), -1, 1)))
        assert flex.min() > 3 and flex.max() < 145, (flex.min(), flex.max())  # an elbow neither locks nor folds through


def test_the_fingers_stay_five_and_the_hand_stays_whole():
    g, L = reach()
    from living import hand
    v0, at0 = g.hand.skin(L["elbow"][0], L["wrist"][0], L["turn"][0], L["open"][0], g.long)
    size = lambda at: np.linalg.norm(at["finger-3-1"] - at["hand"])
    for i in range(0, 120, 7):
        v, at = g.hand.skin(L["elbow"][i], L["wrist"][i], L["turn"][i], L["open"][i], g.long)
        assert np.isfinite(v).all() and abs(size(at) - size(at0)) < 1e-9
        tips = np.array([at[f"finger-{k}-3"] for k in (2, 3, 4, 5)])
        gaps = np.linalg.norm(np.diff(tips, axis=0), axis=1)
        assert gaps.min() > 0.008 and gaps.max() < 0.045, (i, gaps)  # beside each other, not through each other
    assert len({k.rsplit("-", 1)[0] for k in g.hand.fingers}) == 5


def test_fingers_close_towards_the_palm_on_either_hand():
    from living import hand

    for facing in (1, -1):
        g, L = reach(facing)
        turn = np.eye(3)
        v, at = g.hand.skin(np.array([0, -0.25, 0.0]), np.zeros(3), turn, np.full(3, 0.1), g.long)
        for k in (2, 3, 4, 5):
            u = hand.unit(at[f"finger-{k}-3"] - at[f"finger-{k}-1"])
            a = np.degrees(np.arctan2(u @ turn[:, 1], u @ turn[:, 0]))  # out of the hand's plane, palm side positive
            # At rest it is the fist of the photograph. Knuckle 90 and middle joint 100 degrees is as far
            # as a hand closes, which puts the line from knuckle to last joint at about 130.
            assert 20 < a < 130, (facing, k, a)


def test_the_thumb_opens_to_the_side_and_not_over_the_palm():
    for facing in (1, -1):
        g, L = reach(facing)
        i = round(2.2 * 24)
        v, at = g.hand.skin(L["elbow"][i], L["wrist"][i], L["turn"][i], L["open"][i], g.long)
        tip, first, last = at["finger-1-3"], at["finger-2-1"], at["finger-5-1"]
        across = (first - last) / np.linalg.norm(first - last)
        assert (tip - first) @ across > 0.02, facing  # beyond the index finger, away from the little one
        assert abs((tip - first) @ L["turn"][i][:, 1]) < 0.05, facing


def test_one_arm_turns_into_the_other_without_a_ghost():
    from living import hand

    a, b = np.zeros((200, 300), np.float32), np.zeros((200, 300), np.float32)
    a[50:180, 60:180], b[50:180, 60:140] = 1, 1
    wide = [hand.morph(a, b, u) for u in (0.0, 0.25, 0.5, 0.75, 1.0)]
    for m in wide:
        assert ((m > 0.05) & (m < 0.95)).mean() < 0.02  # an edge, no half-transparent sleeve
    assert all(np.diff([m.sum() for m in wide]) <= 0) and np.allclose(wide[0], a, atol=0.35) and np.allclose(wide[-1], b, atol=0.35)


def test_a_fast_hand_is_blurred_and_a_still_one_is_sharp():
    from living import hand

    n, act_ = 5, object.__new__(hand.Act)
    act_.g = NS(n=n, hand=NS(tri=np.array([[0, 1, 2]]), V=np.zeros((3, 3))), shade=1.0, flat=np.zeros((3, 3)))
    act_.tri, act_.skin, act_.linen, act_.size = np.array([[0, 1, 2]]), np.ones((3, 3)), np.ones(3), (64, 64)
    act_.rig, seen = NS(B=np.eye(3)), []
    act_.easel = NS(draw=lambda parts, B, mask=False: seen.append(parts[0][0][:, 0].copy()) or np.ones((4, 4, 4)))
    for speed, least, most in ((0.0, 1, 1), (12.0, 3, 9)):
        act_._parts = lambda i, to, v=speed: [(np.zeros((3, 3)) + [v * i, 0, 0], np.zeros((3, 3)))] * 2
        seen.clear()
        pic, a, palm, down = act_.draw(2, None)
        assert least <= len(seen) / 2 <= most and np.isclose(a, 1).all(), (speed, len(seen))
        assert np.ptp(seen) <= hand.SHUTTER * speed + 1e-6 and np.isclose(np.mean(seen), 2 * speed)


def test_the_sleeve_grows_out_of_the_robe_and_is_no_patch_on_it():
    from living import hand

    h, w = 100, 200
    a, robe, palm = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    a[30:70, 40:180], robe[:, :120], palm[40:60, 150:180] = 1, 1, 1
    down = a * np.clip((np.arange(w) - 40) / 60, 0, 1)[None] * (1 - palm)
    pic, on = hand.joined(np.repeat(a[..., None], 3, 2) * 0.5, a, palm, down, robe)
    assert on[50, 41] < 0.05 and abs(np.diff(on[50, 38:120])).max() < 0.05, "mép tay áo hiện thành miếng vải trên ngực"
    assert on[50, 125:178].min() > 0.99, "tay áo ngoài thân bị mỏng đi"
    robe[:] = 1  # his hand stays whole wherever it is
    assert hand.joined(pic, a, palm, down, robe)[1][50, 152:178].min() > 0.99


def test_the_staged_hand_stays_whatever_the_painter_does():
    from living import close as C

    n = np.zeros((1, C.H, C.W), np.uint8)
    im = np.full((1, C.H, C.W, 3), 40, np.uint8)
    al, pm = n.copy(), n.copy()
    al[0, 200:600, 400:800], pm[0, 300:360, 700:780] = 255, 255
    im[0, 200:600, 400:800], im[0, 300:360, 700:780] = (20, 30, 52), (150, 95, 62)
    g = dict(im=im, al=al, hd=n, bg=np.full_like(im, 40), pm=pm, ow=pm, ar=al, mv=np.zeros((1, 2)))
    film = np.stack([cv2.resize(im[0], (C.W, C.PH))])
    film[0, 280:370, 690:790] = (20, 30, 52)  # he painted linen over it
    k = dict(air=NS(haze=lambda q, *a: q, motes=lambda q, i: q), look=dict(smoke=0))
    y = next(C.unite(film, g, k, al.astype(np.float32) / 255))
    assert np.abs(y[310:350, 710:770] - np.float32([150, 95, 62]) / 255).max() < 0.02
    cuff = y[310:350, 660:690]
    assert (cuff[..., 2] > cuff[..., 0]).all(), "màu da loang sang tay áo"
    cap = C.freedom(al, n, 0.8, 0.12, hands=pm)
    assert np.isclose(cap[0, 10, 23], 0.35) and np.isclose(cap[0, 15, 15], 0.8)


def test_his_folds_on_the_threads_and_colour_of_the_photograph():
    from living import close as C

    rng = np.random.default_rng(1)
    thread = cv2.GaussianBlur(rng.normal(0, 1, (300, 400)), (0, 0), 0.7)[..., None]
    linen = np.float32([0.09, 0.10, 0.14]) * (1 + 0.35 * thread)
    fold = 1 + 0.5 * np.sin(np.arange(400) / 14.0)[None, :, None]
    brush = (np.float32([0.05, 0.09, 0.22]) * fold * np.ones((300, 1, 1))).astype(np.float32)  # smooth, and bluer than the robe is
    y = C.weave(brush, linen.astype(np.float32), np.ones((300, 400), np.float32))
    lum = np.float32([0.3, 0.59, 0.11])
    high = lambda q: (lambda l: l - cv2.GaussianBlur(l, (0, 0), 2.4))(np.log((q @ lum).astype(np.float32) + 0.012))
    assert np.corrcoef(high(y).ravel(), high(linen).ravel())[0, 1] > 0.95 and high(y).std() > 0.8 * high(linen).std(), "mất sợi vải"
    assert np.corrcoef((y @ lum).mean(0), fold[0, :, 0])[0, 1] > 0.95, "mất nếp"
    assert abs(np.log((y[..., 2] / y[..., 0]).mean() / (linen[..., 2] / linen[..., 0]).mean())) < 0.05, "ngả xanh"


def test_he_ends_where_he_was_staged():
    """Crumbs of light along a painted shoulder, haze beside it, hall where cloth should be."""
    from living import close as C

    n = np.zeros((1, C.H, C.W), np.uint8)
    im, al = np.full((1, C.H, C.W, 3), (60, 34, 20), np.uint8), n.copy()
    al[0, 200:, 400:800] = 255
    im[0, 200:, 400:800] = (24, 28, 40)
    g = dict(im=im, al=al, hd=n, bg=np.full_like(im, (60, 34, 20)), pm=n, ow=n, ar=n, mv=np.zeros((1, 2)))
    film = np.stack([cv2.resize(im[0], (C.W, C.PH))])
    film[0, 190:200, 400:800:7], film[0, 300:600, 800:830] = (230, 220, 200), (40, 46, 70)
    film[0, 640:, 500:560] = (60, 34, 20)  # he let the robe end above the lower edge
    k = dict(air=NS(haze=lambda q, *a: q, motes=lambda q, i: q), look=dict(smoke=0))
    who = cv2.resize(al[0], (C.W, C.H)).astype(np.float32)[None] / 255
    who[0, 650:, 490:570] = 0
    y = next(C.unite(film, g, k, who)) * 255
    assert np.abs(y[:, 803:] - im[0][:, 803:]).max() < 2, "quầng ngoài mép áo"
    assert np.abs(y[196:206, 420:780] - im[0][196:206, 420:780]).max() < 6, "vụn sáng ở mép vai"
    assert (y[660:, 490:570, 2] > y[660:, 490:570, 0]).all(), "hở nền dưới vạt áo"


def test_the_robe_goes_on_below_the_still():
    from living import close as C

    q = np.random.default_rng(0).random((100, 40, 3)).astype(np.float32)
    r = C.longer(q)
    assert len(r) == 116 and (r[:100] == q).all() and (r[100] == q[98]).all() and (r[110] == q[88]).all()


def test_no_moss_in_his_nape():
    from living import close as C

    moss, skin, white, gold = (np.float32([[q]]) for q in ((0.50, 0.48, 0.12), (0.60, 0.38, 0.25), (0.62, 0.60, 0.55), (0.70, 0.50, 0.20)))
    assert C.ungreen(moss)[0, 0, 1] < 0.39
    for q in (skin, white, gold):
        assert np.abs(C.ungreen(q) - q).max() < 0.02
    brow = C.ungreen(np.float32([[[0.45, 0.47, 0.48]]]), True)[0, 0]
    assert brow[2] < 0.85 * brow[0] and np.abs(C.ungreen(skin, True) - skin).max() < 0.02


def test_the_first_picture_is_painted_like_the_others():
    from living import close as C

    v = np.arange(20)
    assert C.lead(v)[:4].tolist() == [4, 3, 2, 1] and (C.lead(v)[C.lead_in(len(v)):] == v).all()
    for n in range(24, 121):  # up to five seconds are painted in one go: 31 steps of four pictures and the first
        q = C.lead(np.arange(n))
        assert -(-(len(q) - 1) // 4) + 1 <= 31 and 1 <= C.lead_in(n) and (q[C.lead_in(n):] == np.arange(n)).all(), n


def test_he_looks_away_where_the_line_rests_and_does_not_throw_his_head():
    from living import play

    said = [[0.0, "_"], [0.04, "b"], [0.2, "m"], [0.85, "_:"], [0.98, "_"], [1.02, "t"], [1.4, "_|"], [1.41, "a"], [2.1, "_"]]
    at = play.pause(said, 0.42)
    assert abs(at - 1.27) < 1e-6 and play.pause([[0, "_"], [0.1, "a"], [0.5, "_"]], 0.4) is None
    b = dict(pitch=[[0, 5], [0.42, -1.5], [1.5, 3], [3, 4]], gaze_y=[[0, -5], [0.2, 1], [3, -4]])
    sh = dict(say="x", voice_at=0.42, mood="lo lắng", seconds=3.0, pause=at)
    new = play.face_beats(sh, b)
    assert b["pitch"][0] == [0, 5], "sửa nhầm vào kế hoạch của V5"
    assert 0 < new["pitch"][0][1] - new["pitch"][1][1] < 0.5 * 6.5 and new["pitch"][1][0] > 0.42
    t = [q[0] for q in new["gaze_x"]]
    assert t == sorted(t) and np.interp(at + 0.15, t, [q[1] for q in new["gaze_x"]]) < -6
    assert np.interp(at + 0.15, *zip(*new["lid"])) < -0.1, "mí sụp trông như buồn ngủ"
    late = play.face_beats(dict(sh, voice_at=-1.0), b)  # a line that began in the shot before: no breath, no glance
    assert late["gaze_y"] == [[0.2, 1], [3, -4]] and "gaze_x" not in late, late


def test_wool_does_not_shine_like_wet_silk():
    from living import walkshot as W

    h, w = 352, 640
    plan, film = np.zeros((1, h, w, 9), np.uint8), np.full((1, h, w, 3), (60, 40, 30), np.uint8)
    plan[0, 60:300, 200:400, 3], plan[0, 60:300, 200:400, :3] = 255, (20, 30, 55)
    film[0, 60:300, 200:400] = (24, 34, 60)
    film[0, 180:290, 220:260] = (150, 165, 190)  # a fold like a mirror
    film[0, 180:290, 235:240] = (180, 195, 220)  # with a finer one in it
    film[0, 150:170, 200:400] = plan[0, 150:170, 200:400, :3] = (200, 40, 36)  # the sash
    y = W.tidy(film, plan, [(0.1, 150 / h, 170 / h, 0.86)])[0].astype(float)
    lum = np.float32([0.3, 0.59, 0.11])
    was, now, cloth = film[0, 230, 225].astype(float) @ lum, y[230, 225] @ lum, y[230, 330] @ lum
    assert now < 0.55 * was and now > 1.3 * cloth, (was, now, cloth)  # duller, still a fold
    assert y[230, 237] @ lum > 1.02 * now  # the finer one can still be seen
    assert np.abs(y[230, 225] / now - film[0, 230, 225] / was).max() < 0.05, "vải đổi màu"
    assert np.abs(y[155:165, 220:380] - film[0, 155:165, 220:380]).max() < 8  # the sash is not his robe
    plain, staged = film[0, 230, 330].astype(float) @ lum, plan[0, 230, 330, :3].astype(float) @ lum
    assert 0.8 * staged < cloth < 1.1 * plain, (cloth, staged, plain)  # and plain cloth is as light as it was staged


def test_the_light_on_the_sash_does_not_jump():
    from living import walkshot as W

    n, h, w = 24, 352, 640
    plan, film, marks = np.zeros((n, h, w, 9), np.uint8), np.full((n, h, w, 3), (20, 26, 40), np.uint8), []
    fold = 1 + 0.25 * np.sin(np.arange(h) * 1.6)[:, None, None]
    for i in range(n):
        x = 200 + 3 * i  # he walks across the picture
        plan[i, 80:320, x:x + 160, 3], plan[i, 80:320, x:x + 160, :3] = 255, (20, 30, 55)
        plan[i, 170:200, x + 20:x + 140, :3] = (90, 12, 10)
        film[i, 170:200, x + 20:x + 140] = ((90, 12, 10) * fold[170:200]).clip(0, 255)
        if 8 <= i < 14:  # the shadow of an arm, there and gone at once
            film[i, 170:200, x + 20:x + 80] //= 4
        marks.append((0.2, 170 / h, 200 / h, 0.9))
    new = W.steady(film, plan, marks)
    left = lambda v: np.float32([v[i, 172:198, 225 + 3 * i:275 + 3 * i, 0].mean() for i in range(n)])
    step = lambda q: np.abs(np.diff(np.log(q))).max()
    assert step(left(film)) > 1.2 and step(left(new)) < 0.35, (step(left(film)), step(left(new)))
    right = lambda v: np.float32([v[i, 172:198, 300 + 3 * i:330 + 3 * i, 0].mean() for i in range(n)])
    assert np.abs(right(new) / right(film) - 1).max() < 0.12
    assert (new[:, :160] == film[:, :160]).all() and (new[:, 210:] == film[:, 210:]).all()  # the robe is not touched
    a, b = (v[3, 172:198, 260, 0].astype(float) for v in (film, new))
    assert np.corrcoef(a, b)[0, 1] > 0.98  # the folds of the sash stay


def test_no_hall_is_seen_through_his_neck():
    from living import close as C

    hd, ra = np.zeros((300, 400), np.float32), np.zeros((300, 400), np.float32)
    hd[40:160, 140:260], ra[170:300, 60:340] = 1, 1
    ra[120:180, 150:180] = ra[120:180, 215:250] = 1  # neck left and right of a gap below the ear
    ra[200:290, 280:320] = 0  # and the hall between arm and body, a large gap
    out = C.sewn(hd, ra, 60)
    al = hd + out * (1 - hd)
    assert al[165, 200] > 0.98, "lỗ hở giữa đầu và cổ"
    assert al[245, 300] < 0.02, "khoảng trống thật dưới cánh tay bị lấp"
    assert al[100, 300] < 0.02 and al[165, 270] < 0.02, "lấp ra ngoài đường viền"  # an open notch at the nape stays open


def test_the_wide_sleeve_hangs_and_comes_late():
    g, L = reach()
    cloth, _ = g.sleeve()
    k = round(2.4 * 24)
    cuff = cloth[:, -g.around:]
    drop = lambda i: L["wrist"][i][1] - cuff[i][:, 1].min()
    assert 0.12 < drop(k) < 0.35, drop(k)
    low = cuff[np.arange(120), cuff[..., 1].argmin(1)][:, 1]
    lift = np.gradient(low), np.gradient(L["wrist"][:, 1])
    a, b = round(0.8 * 24), round(1.9 * 24)
    assert lift[0][a:b].argmax() >= lift[1][a:b].argmax()  # linen follows, it does not lead


def test_the_sleeve_falls_in_pleats():
    """A smooth bag beside a robe full of folds: one saw that it was not of the same cloth."""
    g, L = reach()
    cloth, tri = g.sleeve()
    k, m = round(2.4 * 24), g.around
    q = cloth[k].reshape(-1, m, 3)
    along = q[-1].mean(0) - q[0].mean(0)
    across = np.cross(along / np.linalg.norm(along), [0, 1.0, 0])
    line = q[len(q) // 4: -4, round(m * 0.66)] @ (across / np.linalg.norm(across))  # one thread of the front sheet, half way down
    rough = line - np.polyval(np.polyfit(np.arange(len(line)), line, 3), np.arange(len(line)))
    assert rough.std() > 0.004, f"ống tay phẳng lì: {rough.std() * 1000:.1f} mm"
    turns = (np.diff(np.sign(np.diff(rough))) != 0).sum()
    assert 4 <= turns <= 16, turns
    # And nowhere on top of the arm does the cloth run through itself: that was a black dot at his elbow.
    for i in range(33, 79, 3):
        q = cloth[i].reshape(-1, m, 3)
        top = q[2:-1, m // 8: 3 * m // 8]
        n = np.cross(np.diff(top, axis=1)[:-1], np.diff(top, axis=0)[:, :-1])
        out = top[:-1, :-1] - q[2:-1].mean(1)[:-1, None]
        s = np.sign((n * out).sum(-1))
        assert abs(s.sum()) == s.size, (i, "mặt vải lật ngược", int(s.size - abs(s.sum())))


def test_a_line_cut_into_shots_does_not_jerk_him():
    def fastest(mood, at, s, long):
        keys = play.body_keys(dict(seconds=s, mood=mood, say="...", voice_at=at, voice_len=long, facing=1))[0]
        assert all(b[0] > a[0] for k in keys.values() for a, b in zip(k, k[1:])), (mood, at)
        return max(np.abs(np.diff(act.ease(k, round(s * 24)))).max() for name, k in keys.items() if not name.startswith("weight"))

    for mood in ("cương quyết", "lo lắng"):
        usual = fastest(mood, 0.35, 4.0, 2.5)
        for at, s in ((-6.6, 2.4), (0.35, 5.6), (-3.0, 3.0), (0.35, 11.0)):
            assert fastest(mood, at, s, 9.0) <= 1.02 * usual, (mood, at)

    def head(mood, at, s, long):
        sh = dict(seconds=s, mood=mood, say="...", voice_at=at, voice_len=long, facing=1)
        b = play.face_beats(sh, plan.talk_beats(mood, at, at + long, s))
        return max(np.abs(np.diff(act.ease(b[k], round(s * 24)))).max() for k in ("pitch", "yaw"))

    for mood in ("cương quyết", "tức giận", "lo lắng", "bình thản"):
        usual = head(mood, 0.45, 4.0, 2.5)
        for at, s, long in ((-5.57, 2.4, 7.0), (0.45, 4.6, 7.0), (-3.0, 3.0, 9.0)):
            assert head(mood, at, s, long) <= max(1.1 * usual, 0.5), (mood, at, head(mood, at, s, long), usual)


def test_what_is_written_by_hand_is_played_as_written():
    sh = next(q for q in shots(HERE / "scripts" / "v6-bai-thu.json") if q.get("say"))
    mine = json.loads((HERE / "scripts" / "v6-bai-thu.json").read_text())["scenes"][0]["shots"][2]["v6"]["beats"]
    b = play.face_beats(dict(sh, mood="lo lắng", pause=3.0, own_beats=True), mine)
    assert all([list(q) for q in b[k]] == [list(q) for q in mine[k]] for k in mine) and set(b) == set(mine)


def test_the_body_reads_the_same_words_as_the_face():
    for do in ("Cúi đầu", "trầm ngâm", "suy tư", "cúi đầu", "Cúi đầu suy nghĩ rồi ngẩng mặt", "gật", "lắc đầu", "nghe"):
        s = 3.0
        sh = dict(seconds=s, mood="bình thản", do=do, facing=1)
        pitch = act.ease(plan.beats_for(do, "bình thản", s)["pitch"], 72)
        chest = act.ease(play.body_keys(sh)[0].get("chest.bow", [(0, 0)]), 72)
        assert (pitch.max() > 15) == (chest.max() > 1.5) == play.bows(do)[0], do
        assert (pitch[-1] > 10) == (chest[-1] > 1.5) == (play.bows(do) == (True, False)), do


def test_a_white_brow_goes_where_the_face_goes():
    from living import close as C

    lm = np.random.default_rng(1).uniform(0, 1, (203, 2)) * [160, 200] + [180, 160]
    lm[145:165] = np.c_[np.linspace(200, 250, 20), 220 + 6 * np.sin(np.linspace(0, 6, 20))]
    still = np.zeros((512, 512), np.uint8)
    up = np.float64([[0.97, 0.08, 6.0], [-0.06, 0.92, -9.0]])  # lifted, turned, a little shorter
    put = lambda q: q @ up[:, :2].T + up[:, 2]
    nets = NS(landmarks=lambda im, box, rounds: put(lm) if im.any() else lm)
    f = C.Points(nets, lm, still)
    b, flow, sure = C.Brow(f, slice(145, 165), still), np.zeros((512, 512, 2), np.float32), np.zeros((512, 512, 1), np.float32)
    b.follow(still + 9, flow, sure)
    for was, now in zip(lm[145:165], put(lm[145:165])):
        x, y = now.round().astype(int)
        assert sure[y, x] > 0.8 and np.abs(flow[y, x] - (was - now)).max() < 1.5, (flow[y, x], was - now)
    assert np.abs(flow[300:]).max() == 0  # the rest of the face is left to V5


def test_a_pale_neck_is_not_a_beard():
    """The same cloth and chin; once with a white beard below it, once with bare fair skin."""
    from living import close as C

    fh, h, w = 200, 900, 700
    skin, white = np.float32([0.55, 0.40, 0.31]), np.float32([0.50, 0.46, 0.40])
    for tone, below, is_beard in ((skin, skin, False), (np.float32([0.62, 0.50, 0.42]), skin, False), (np.float32([0.62, 0.36, 0.17]), white, True)):
        im = np.full((h, w, 3), 0.05, np.float32)
        im[80:300, 270:430] = tone
        im[295:440, 310:390] = below
        a = NS(face_h=float(fh), chin_y=300.0, h=h, w=w, rgb=im, a=np.ones((h, w), np.float32), eyes=np.float32([350, 180]), p=NS(pts=np.float32([[350, 300], [350, 120]])))
        assert (C._pale(a)[1] > 0) == is_beard, tone


def test_a_man_without_a_picture_from_behind_is_told_before_the_work_begins():
    st, a = studio()
    sh = dict(next(q for q in shots(FILM) if q["kind"] == "walk"), who="lao-than")
    try:
        st.Studio(a).spec(sh)
    except SystemExit as e:
        assert "sau lưng" in str(e)
    else:
        raise AssertionError("không báo gì")


def test_what_the_painter_is_told_is_what_he_sees():
    st, a = studio()
    v6, sh = st.Studio(a), next(q for q in shots(FILM) if q["kind"] == "close" and not q.get("say"))
    said = lambda **k: v6.spec(dict(sh, **k))["prompt"]
    assert "lifts his head" in said() and "listens" in said(do="nghe") and "bows" not in said(do="nghe")
    assert "stays bowed" in said(do="Cúi đầu") and "open palm" in said(do="nghe", gesture="stop")


def studio(script=None):
    import importlib.util
    spec = importlib.util.spec_from_file_location("studio_v6", HERE / "studio.py")
    st = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(st)
    return st, NS(script=str(script or FILM), quality="final", models="/khong/co", tts="", jobs=1, retries=0, shots=None, no_music=True, plan=True, out=None, auto=True)


def test_a_gesture_gets_the_picture_and_the_time_it_needs():
    st, a = studio()
    v6 = st.Studio(a)
    sh = next(q for q in shots(FILM) if q["kind"] == "close" and not q.get("say") and q["who"] == "hung-dao")
    for size, sec in (("close", 5.0), ("medium", 2.6)):
        q = dict(sh, size=size, seconds=sec, frames=round(sec * 24), gesture="stop")
        v6.room_for_a_hand(q, dict(gesture="stop"))
        assert q["size"] == "medium" and q["seconds"] >= play.NEEDS - 0.03 and q["frames"] == round(q["seconds"] * 24), q["seconds"]
    try:
        v6.room_for_a_hand(dict(sh, size="close", gesture="stop"), dict(gesture="stop", size="close"))
        raise AssertionError("ảnh cận không có đai lưng mà vẫn nhận")
    except SystemExit as e:
        assert sh["id"] in str(e)


def test_v6_never_writes_over_a_film_of_v5():
    st, a = studio()
    st.Studio(a)
    assert Path(a.out).parent == HERE / "out"


def test_every_file_a_shot_is_made_of_is_in_its_name():
    st, a = studio()
    v6, seen = st.Studio(a), []
    real = st.base.sha
    st.base.sha = lambda *q: seen.extend(x.name for x in q if isinstance(x, Path)) or real(*q)
    try:
        body_ = {"rig.py", "actor.npz", "retarget.py", "clips.py", "100s-dung-tho.npz"}
        close_ = body_ | {"cutout.py", "video.py", "close.py", "body.py", "hand.py"}
        walk_ = body_ | {"cloth.py", "cutout.py", "gait.py", "boots.py", "live.py", "cmu-82-08.npz", "hung-dao-back.webp"}
        v6.voice = lambda *q: dict(text=q[0], wav=str(HERE / "voices" / "7e06a6ab1b5ca856.wav"))
        n = 0
        for path, more in ((FILM, {"walk": {"dai-dien-trai.webp", "dai-dien-trai.png", "dai-dien-trai.json"}}), (HERE / "scripts" / "v6-bai-thu.json", {"walk": {"VN-WC-EN-0001.webp"}})):
            for sh in shots(path):
                seen.clear()
                v6.spec({k: v for k, v in sh.items() if k != "voice"})
                want = (close_ | {f"{sh['who']}-{sh['size']}-ao.webp"} if sh["kind"] == "close" else walk_) | more.get(sh["kind"], set()) | ({"7e06a6ab1b5ca856.wav"} if sh.get("say") else set())
                assert want <= set(seen), (sh["id"], want - set(seen))
                n += 1
        assert n == 7
        seen.clear()
        v6.spec(dict(next(q for q in shots(FILM) if q["kind"] == "walk"), tripod={}))
        assert SETS["dai-dien"]["plate"] in seen
    finally:
        st.base.sha = real


def test_a_painting_is_named_after_its_painter():
    from living import close as C, walkshot

    one = C.key("/khong/co", dict(cloth=1.0, hall=0.4))
    assert one == C.key("/khong/co", dict(cloth=1.0, hall=0.4)) != C.key("/khong/co", dict(cloth=0.9, hall=0.4))
    keep, C.window = C.window, lambda cap, hall, pad=9, least=(1, 1): None
    try:
        assert C.key("/khong/co", dict(cloth=1.0, hall=0.4)) != one
    finally:
        C.window = keep

def test_boots_stand_where_the_feet_are_locked():
    from living import boots, walkshot

    w = walkshot.Walker("cmu-82-08", 1.5, 24, start=9.0)
    w.dress(sub=4)
    note = w.feet()
    for s in "lr":
        V, tri, at = boots.shape(w.PIVOT, s)
        assert tri.max() < len(V) and np.ptp(V[:, 2]) < 0.30 and np.ptp(V[:, 0]) < 0.16  # a boot, not a boat
        x = np.stack([boots.stand(w, f, s, V) for f in w.frames])
        assert x[..., 1].min() > -0.0045, "đế ủng lún dưới sàn"
        heel, ball = note[s]
        h = np.argmin(np.linalg.norm(V - [w.PIVOT[s + "-ankle"][0], 0, -0.045], axis=1))
        gap = np.linalg.norm(x[:, h] - heel, axis=1)
        assert gap.max() < 0.035 and np.ptp(gap) < 0.012, gap.round(3)  # the same spot of the sole all along
        slide = [np.ptp(x[a:b, h][:, [0, 2]], 0).max() for a, b in measure.runs(measure.phases(heel, ball, 24)["flat"]) if b - a > 2]
        assert slide and max(slide) < 0.006, slide


def _walk(slide=0.0, k=0.78, n=28, step=0.058, shake=0.0, sink=0.0, crease=0.0, lines=22, wide=60):
    """A painted man whose boots stand 70 pixels lower than the staged ones, over a carpet that
    runs by at the staged speed. lines: contrast of the leather, wide: its
    width; S04's are half as wide. slide: pixels his right boot creeps sideways while it stands.
    crease: rows by which the creases above his right sole are lower when it has just come down."""
    h, w, f, eye = 704, 1280, 1230.0, (640.0, 222.0)
    turn = [float(np.cos(np.radians(-13))), float(np.sin(np.radians(-13)))]
    r = np.random.default_rng(5)
    leather = cv2.GaussianBlur(r.normal(0, 1, (120, 60)).astype(np.float32), (0, 0), 2.5)
    leather = (leather / leather.std() * lines + 50).clip(6, 130)[:, :wide]
    carpet = cv2.GaussianBlur(r.normal(0, 1, (1200, 1200, 3)).astype(np.float32), (0, 0), 3)
    carpet = (carpet / carpet.std() * 20 + (110, 50, 40)).clip(0, 255)
    staged = np.stack([np.full(n, 0.8), np.full(n, 1.3), step * np.arange(n)], 1)
    true = staged * [1, 1, k]
    true[:, 1] = staged[:, 1] = 1.3 + shake * np.sin(np.arange(n) / 2.2)
    note = dict(lens=dict(f=f, u0=eye[0], v0=eye[1], turn=turn, size=[w, h]), camera=staged.tolist())
    film, who = np.zeros((n, h, w, 3), np.uint8), np.zeros((n, h // 2, w // 2), np.float32)
    hem = 560
    rows, cols = np.arange(h)[:, None], np.arange(w)[None]
    for i in range(n):
        far = f * true[i][1] / np.maximum(rows - eye[1], 40)  # a carpet that lies there: seen from where the camera is
        side = (cols - eye[0]) * far / f
        across, along = side * turn[0] + far * turn[1] + true[i][0], far * turn[0] - side * turn[1] + true[i][2]
        film[i] = cv2.remap(carpet, (across * 300 % 1200).astype(np.float32), (along * 110 % 1200).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        film[i, 200:hem, 560:740] = (30, 40, 62)
        who[i, 100:hem // 2, 280:370] = 1
    c, s_ = turn
    for side, at, a, b in (("l", -1.0, 2, 13), ("r", -0.8, 14, 26)):
        on = np.zeros(n, int)
        on[a:b] = 1
        at = at, true[a][2] + (3.85 - at * s_) / c  # comes down 3.85 metres in front of the camera
        px = np.zeros((n, 2))
        for i in range(n):
            j = min(max(i, a), b - 1)  # in the air it hangs where it last was: nobody looks
            x, z = at[0] + 0.8 - true[j][0], at[1] - true[j][2]
            far = x * s_ + z * c
            u, v = eye[0] + f * (x * c - z * s_) / far, eye[1] + f * true[j][1] / far
            u += slide * (j - a) / (b - a) if side == "r" else 0
            low = sink * np.clip((j - (b - 5)) / 4, 0, 1) if side == "r" else 0  # in the last pictures it goes down fast
            px[i] = u, v - 70
            q = 3.3 / far
            if a <= i < b:
                M = np.float32([[q, 0, u - wide / 2 * q], [0, q, v + low - 119 * q]])
                skin = leather
                if side == "r" and crease:
                    up = crease * max(0.0, 1 - (i - a) / 6)  # nothing in the foot, all of it at the ankle
                    v = np.arange(120, dtype=np.float32)[:, None] - up * np.clip((103 - np.arange(120, dtype=np.float32)[:, None]) / 8, 0, 1)
                    skin = cv2.remap(leather, np.tile(np.arange(wide, dtype=np.float32), (120, 1)), np.tile(v, (1, wide)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                boot, m = cv2.warpAffine(skin, M, (w, h)), cv2.warpAffine(np.ones_like(leather), M, (w, h))
                m[:hem - 20] = 0
                film[i] = (film[i] * (1 - m[..., None]) + boot[..., None] * m[..., None]).astype(np.uint8)
                who[i] = np.maximum(who[i], cv2.resize(m, (w // 2, h // 2), interpolation=cv2.INTER_AREA))
        note[side] = dict(heel_on=on.tolist(), ball_on=on.tolist(), heel_px=px.tolist(), ball_px=px.tolist())
    plan = np.zeros((n, h, w, 9), np.uint8)
    plan[:, 200:hem, 560:740, 3], plan[:, 200:hem, 560:740, :3] = 255, (30, 40, 62)
    return film, who, plan, note, [(0.29, 0.5, 0.55, hem / h)] * n, true


def test_the_floor_goes_with_his_boots():
    from living import ground as G
    import check

    film, who, plan, note, marks, true = _walk(slide=6.0)
    assert abs(G.longer(who, note, [560] * len(film), (1280, 704)) - 70) < 2
    go, _ = G.path(film, who, note, [560] * len(film))
    staged = np.array(note["camera"])
    assert abs(np.median(np.diff(go[:, 2]) / np.diff(staged[:, 2])) - 0.78) < 0.02
    out, him, new, done = G.hold(film, who, plan, marks, note, go)
    assert np.allclose(new["camera"], go, atol=1e-4)
    assert np.abs(go - true).max() < 0.05, np.abs(go - true).max(0)  # five centimetres after a second and more
    seen = lambda v, note, way=None: [q for s in "lr" for q in measure.tracked_slip(v, np.array(note[s]["ball_px"]), lambda i, j, p: G.plane(note["lens"], np.array(note["camera"] if way is None else way))(i, j, p)[0], check.flat(note[s]))]
    left = seen(out, new, true)  # on the carpet as it is painted, five centimetres off the way that was made out
    assert len(left) == 2 and all(q["px"] is not None and q["px"] < 1.5 and q["sure"] > 0.7 for q in left), left
    low = {s: dict(note[s], ball_px=(np.array(note[s]["ball_px"]) + [0, 70]).tolist()) for s in "lr"}
    was = seen(film, dict(note, **low))  # on the staged floor both slid
    assert all(q["px"] is not None for q in was) and max(q["px"] for q in was) > 4, was
    assert np.abs(out[:, :550].astype(int) - film[:, :550]).max() <= 1, "trên gấu áo không được động vào tranh"
    aside = np.min([np.abs(np.arange(1280)[None] - np.array(new[q]["ball_px"])[:, :1]) for q in "lr"], 0) > 75
    assert all(np.abs(o[:, m].astype(int) - f[:, m]).max() <= 1 for o, f, m in zip(out, film, aside)), "sàn xa chân không được động vào"
    # A boot that goes from under him all at once: followed however far, and taken up.
    film, who, plan, note, marks, true = _walk(sink=16.0)
    way, spots, found, lifted = G.at_rest(film, who, note, [560] * len(film), true)
    assert not lifted["l"] and not lifted["r"]
    assert [q for q in found if q[0] == "r"][0][3] > 10 and [q for q in found if q[0] == "r"][0][4] > 0.8, found
    # The camera is held in a hand and goes up and down: known, and no step of his.
    film, who, plan, note, marks, true = _walk(shake=0.018)
    go, _ = G.path(film, who, note, [560] * len(film))
    assert np.abs(go - true).max() < 0.03, np.abs(go - true).max(0)
    # On a tripod there is no camera to turn: all of the creeping is his legs' to take up.
    film, who, plan, note, marks, true = _walk(slide=6.0, step=0.0)
    note["camera"] = true.tolist()
    out, him, new, done = G.hold(film, who, plan, marks, note, np.array(note["camera"]))
    assert np.allclose(new["camera"], note["camera"], atol=1e-4)
    assert max(q[3] for q in done["taken_up"] if q[0] == "r") > 2, done  # the creeping boot was seen
    assert all(q["px"] < 1.5 for q in seen(out, new)), seen(out, new)


def test_a_boot_is_held_by_its_sole():
    """While a foot comes down flat the creases at the ankle sink towards the sole. He was followed by
    those, and set down six pixels too high for it; and the check, which looked there too, agreed."""
    from living import ground as G
    import check

    film, who, plan, note, marks, true = _walk(crease=10.0)
    way = G.at_rest(film, who, note, [560] * len(film), true)[0]
    assert np.abs(way["r"][14:26]).max() < 1.0, way["r"][14:26].round(1).tolist()
    spot = np.array(note["r"]["ball_px"]) + [0, 70]
    q = measure.tracked_slip(film, spot, lambda i, j, p: G.plane(note["lens"], true)(i, j, p)[0], check.flat(note["r"]), who=lambda i: cv2.resize(who[i], (1280, 704)), **check.SOLE)
    assert len(q) == 1 and q[0]["px"] < 1.5, q


def test_a_boot_that_slides_inside_its_outline_is_held():
    """His outline is the clearest thing about a narrow black boot with few lines in it, and it is
    steadier than the leather: with the line in the patch S04's boots kept on creeping 3 pixels."""
    from living import ground as G

    film = _walk(slide=6.0, lines=9, wide=26)[0]
    _, who, plan, note, marks, true = _walk(wide=26)  # the same man, with an outline that stands still
    way = G.at_rest(film, who, note, [560] * len(film), true)[0]
    r = way["r"][14:26, 0]
    assert 4.0 < r[0] - r[-1] < 6.0, r.round(2).tolist()  # of 5.5; what is left hold() finds when it looks again
    assert np.abs(way["l"][2:13]).max() < 0.6, way["l"][2:13].round(2).tolist()


def test_a_boot_that_slides_inside_its_outline_is_measured():
    film = _walk(slide=6.0, lines=9, wide=26)[0]
    _, who, plan, note, marks, true = _walk(wide=26)
    from living import ground as G
    import check

    floor = G.plane(note["lens"], true)
    him = lambda i: cv2.resize(who[i], (1280, 704), interpolation=cv2.INTER_LINEAR)
    q = measure.tracked_slip(film, np.array(note["r"]["ball_px"]) + [0, 70], lambda i, j, p: floor(i, j, p)[0], check.flat(note["r"]), who=him, **check.SOLE)[0]
    assert q["px"] is not None and abs(q["px"] - 6 * 11 / 12 * 512 / 704) < 0.8, q


def test_a_slide_seen_in_the_film_only_is_named_and_not_judged():
    """The same contact of S04 read 3.06 in the film and 1.38 in the shot before it was compressed,
    another 0.47 and 3.25: one of the two alone is no fault, and no clean bill either."""
    import check

    keep, note = measure.tracked_slip, dict(l=dict(heel_on=[1] * 8, ball_on=[1] * 8, heel_px=[[60, 160]] * 8, ball_px=[[60, 160]] * 8), r=dict(heel_on=[0] * 8, ball_on=[0] * 8, heel_px=[[60, 160]] * 8, ball_px=[[60, 160]] * 8),
                      lens=dict(f=300.0, u0=160.0, v0=60.0, turn=[1.0, 0.0], size=[320, 176]), camera=[[0, 1.3, -4]] * 8)
    film, drawn = np.zeros((8, 176, 320, 3), np.uint8), np.ones((8, 176, 320, 3), np.uint8)

    def told(px, own, lost=()):
        bad, blind = [], []
        measure.tracked_slip = lambda pics, spots, floor, on, **k: [dict(a=0, b=8, px=own if pics is drawn else px, sure=1.0, lost=list(lost), floor=0.1)] if on.any() else []
        check.slides(dict(id="S04"), film, note, lambda i: None, bad.append, blind.append, drawn)
        return bad, [q for q in blind if "trái" in q]

    try:
        assert told(3.06, 1.38)[0] == [] and "3.06" in told(3.06, 1.38)[1][0] and "1.38" in told(3.06, 1.38)[1][0]
        assert told(0.47, 3.25)[0] == [] and len(told(0.47, 3.25)[1]) == 1
        assert len(told(3.4, 3.3)[0]) == 1 and told(1.2, 0.9) == ([], [])
        assert "2–3" in told(1.2, 0.9, [(2, 4)])[1][0], "có số đo thì phần không thấy vẫn phải nói"
    finally:
        measure.tracked_slip = keep


def test_a_boot_in_front_is_moved_all_the_way():
    """Where one boot passes before the other the far one had half a say in what the near one did."""
    from living import ground as G

    pic = np.dstack([np.tile(np.arange(1280, dtype=np.float32) / 1280, (704, 1))] * 3)
    for far, their in (((604.0, 625.0), 0.0), ((604.0, 625.0), 6.0), ((604.0, 625.0), -3.0), ((720.0, 625.0), -3.0)):
        spots = dict(l=np.array([[600.0, 690.0]]), r=np.array([far]))
        way = dict(l=np.array([[6.0, 0.0]]), r=np.array([[their, 0.0]]))
        out, _ = G.legs(pic, np.ones((704, 1280), np.float32), 0, way, spots, 560)
        went = lambda x, y: (pic[y, x, 0] - out[y, x, 0]) * 1280
        assert abs(went(600, 688) - 6) < 0.3, (far, their, float(went(600, 688)))
        assert abs(went(600, 555)) < 0.05 and abs(went(600, 740 - 40)) <= 6.1 and abs(went(500, 688)) < 0.05
    assert abs(went(720, 623) + 3) < 0.3  # beside him the other goes its own way


def test_his_outline_reaches_his_painted_soles():
    """The painter gives him longer legs than the staged ones. A constant of that name was used twice,
    and he was cut off sixteen pixels below the staged soles: every test passed."""
    from living import ground as G

    h, w = 704, 1280
    staged = np.zeros((2, h, w), np.uint8)
    staged[:, 200:600, 560:700] = 255
    true = np.zeros((h, w), np.float32)
    true[200:668, 560:700] = 1  # 68 rows longer

    def plain(film, mattes, cutter):  # a network that sees him whole, but only where it is let look
        return np.stack([cv2.resize(true * (m > 0), (w // 2, h // 2), interpolation=cv2.INTER_AREA) for m in mattes])

    K = NS(_firm=None)
    got = G.outline(np.zeros((2, h, w, 3), np.uint8), staged, None, K, plain)
    q = G.sole(G.large(got[0], (w, h)), 630, 560)
    assert q is not None and abs(q[2][1] - 667) < 3, q and q[2]


def test_the_hall_is_seen_from_the_way_of_the_boots():
    from living import ground as G

    class Hall:
        far = "xa"

        def view(self, at, yaw):
            return np.array(at), yaw

    cams = np.stack([np.full(9, 0.8), np.full(9, 1.3), 0.05 * np.arange(9)], 1)
    go = cams[2:7] * [1, 1, 0.7]
    road = G.onward(go, 2, 9)
    assert len(road) == 9 and np.allclose(road[2:7], go) and np.allclose(np.diff(road[:, 2]), 0.035)
    r = G.Road(Hall(), cams, road, [0.1, 0, 0])
    for i in (0, 4, 8):  # asked for as the stage does: camera less its own origin
        at, yaw = r.view(cams[i] - [0.1, 0, 0], 3)
        assert np.allclose(at, road[i] - [0.1, 0, 0]) and yaw == 3
    assert r.far == "xa"


def test_he_does_not_begin_to_move_where_the_shot_ends():
    from living import play

    sh = dict(say="x", mood="lo lắng", seconds=3.0, voice_at=0.42, voice_len=2.2, facing=-1)
    beats = dict(yaw=[[0, -2], [2.62, 4], [3.0, 1]], pitch=[[0, 5], [0.42, -1.5], [2.62, 0.5], [3.0, 4]])
    b = play.face_beats(sh, beats)
    assert abs(b["yaw"][-1][1] - 4) < 1.2 and abs(b["pitch"][-1][1] - 0.5) < 1.4
    long = play.face_beats(dict(sh, seconds=5.0), dict(beats, yaw=[[0, -2], [2.62, 4], [5.0, 1]]))
    assert long["yaw"][-1][1] == 1  # with time to do it he does all of it
    k = play.body_keys(sh)[0]
    assert abs(k["chest.bow"][-1][1] - dict(k["chest.bow"])[2.62]) < 0.5, k["chest.bow"]


def test_boots_out_of_the_picture_are_not_looked_for_on_the_other_side():
    from living import ground as G

    a = np.zeros((704, 1280), np.float32)
    a[560:680, 900:960] = 1
    assert all(G.sole(a, x, 560) is None for x in (30, -10, -37, -60, -200, 1320)) and G.sole(a, 930, 560) is not None


def test_dull_boots_from_hem_to_sole():
    from living import walkshot as Wk

    film = np.full((1, 704, 1280, 3), 40, np.uint8)
    film[0, 560:690, 600:660] = 150  # he painted boots like mirrors, longer than the staged ones
    plan, who = np.zeros((1, 704, 1280, 9), np.uint8), np.zeros((1, 352, 640), np.float32)
    plan[0, 300:620, 600:660, 3], who[0, 150:345, 300:330] = 255, 1
    y = Wk.tidy(film, plan, [(0.2, 0.3, 0.4, 560 / 704)], who)[0].astype(int)
    assert abs(y[600, 630].mean() - y[675, 630].mean()) < 4 and y[675, 630].max() < 70, (y[600, 630], y[675, 630])
    assert np.abs(y[575:690, 670:700] - 40).max() <= 1, "thảm cạnh ủng bị xỉn theo"


def test_nothing_of_the_old_hall_comes_along():
    from living import ground as G

    m = np.zeros((704, 1280), np.uint8)
    m[100:560, 500:800] = 255
    y = np.full((704, 1280, 3), (30, 38, 60), np.uint8)
    y[300:380, 640:660] = (190, 185, 150)  # marble, seen between arm and belt
    y[430:470, 560:760] = (6, 6, 8)  # and a fold black as night
    a = cv2.resize(m, (640, 352), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    a[150:190, 320:330] = 0.05  # the network sees the gap
    a[216:234, 300:360] = 0.1  # and takes the fold for one, too
    q = G.firm(a, y, m)
    assert q[155:185, 322:328].max() < 0.1 and q[218:232, 310:350].min() > 0.6 and q[120:140, 270:380].min() > 0.95


def test_behind_his_ear_is_neck_and_not_the_red_hall():
    from living import close as C

    hd, ra = np.zeros((300, 400), np.float32), np.zeros((300, 400), np.float32)
    hd[40:150, 150:260] = 1  # head
    hd[100:190, 120:140] = 1  # hair that hangs down behind it
    ra[170:300, 160:340] = 1  # collar and shoulder; between hair and collar is a gap, open below
    for turn in (1.0, -1.0):
        h, r, x = (hd, ra, 220) if turn > 0 else (hd[:, ::-1], ra[:, ::-1], 399 - 220)
        out = C.nape(h, r, turn, 60, x, 90)
        out = out if turn > 0 else out[:, ::-1]
        assert out[172:188, 142:158].min() > 0.95, "còn thấy nền giữa tóc gáy và cổ áo"
        assert out[172:188, 60:115].max() < 0.02 and out[160:166, 270:330].max() < 0.02, "lấp ra ngoài"


def test_the_soft_rim_of_his_hair_is_no_gap_and_no_slit_stays_below_it():
    from living import close as C

    hd, ra = np.zeros((300, 400), np.float32), np.zeros((300, 400), np.float32)
    cv2.ellipse(hd, (205, 110), (55, 70), 0, 0, 360, 1.0, -1)
    hd = cv2.GaussianBlur(hd, (0, 0), 1.5)
    assert C.nape(hd, ra, 1.0, 60, 220, 90).max() == 0, "tóc gáy bị viền cứng"
    hd, ra = np.zeros((300, 400), np.float32), np.zeros((300, 400), np.float32)
    hd[40:150, 150:260], hd[100:190, 120:140] = 1, 1
    ra[170:300, 160:340], ra[194:300, 100:170] = 1, 1  # the shoulder begins four rows below the end of his hair
    assert C.nape(hd, ra, 1.0, 60, 220, 90)[186:196, 142:158].min() > 0.9, "còn khe ngang dưới đuôi tóc"


def test_a_short_line_does_not_make_him_hiccup():
    from living import body

    def worst(mood, long, at):
        sh = dict(seconds=4.0, mood=mood, say="...", voice_at=at, voice_len=long, facing=1)
        k = play.body_keys(sh)[0]
        return max(np.abs(np.diff(act.ease(k[j], 96))).max() for j in ("l_clav.up", "r_clav.up"))

    for mood, at in (("lo lắng", 0.42), ("buồn", 0.95)):
        usual = worst(mood, 2.2, at)
        for long in (0.5, 0.95, 1.0, 1.1, 1.2, 1.5):
            assert worst(mood, long, at) < 1.5 * usual, (mood, long, worst(mood, long, at), usual)


def test_the_wrist_comes_out_of_the_cuff_and_does_not_shine_through_it():
    from living import hand as H

    old, new = np.zeros((200, 300), np.float32), np.zeros((200, 300), np.float32)
    old[120:170, 100:150], new[60:170, 100:150] = 1, 1  # the drawn hand has 60 rows of wrist more
    seen = [H.bared(new, old, o, 60) for o in np.linspace(0, 1, 7)]
    assert all((b >= a - 1e-6).all() for a, b in zip(seen, seen[1:])) and seen[0].max() == 0 and seen[-1].min() == 1
    for q in seen[1:-1]:
        wrist = q[62:119, 125]
        assert ((wrist > 0.15) & (wrist < 0.85)).sum() <= 12, "cổ tay trong suốt đè lên ống tay"
        assert np.ptp(q[125:165, 105:145]) < 1e-6


def test_the_photographed_arm_goes_with_the_drawn_one():
    from living import hand as H

    yy, xx = np.mgrid[0:300, 0:400].astype(np.float32)
    dot = lambda x, y: np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 60)
    (q,), off = H.carried((dot(200, 220) + dot(215, 220) + dot(150, 60),), np.ones((300, 400), np.float32), (200, 220), (240, 200), np.pi / 2, np.array([150.0, 60.0]))
    assert q[200, 240] > 0.95 and q[215, 240] > 0.9 and q[60, 150] > 0.95, "tay ảnh không đi cùng tay vẽ"
    assert q[220, 200] < 0.3 and off.min() > 0.99


def test_no_stick_of_light_between_body_and_sleeve():
    from living import hand as H

    body, sleeve = np.zeros((200, 300), np.float32), np.zeros((200, 300), np.float32)
    body[:, 50:150], sleeve[80:, 170:230] = 1, 1
    y = H.shaded(sleeve, body, 100, 1.0)
    assert y[110:190, 153:167].min() > 0.95 and y[:95].max() < 0.05 and y[:, 235:].max() == 0 and y[:, :45].max() == 0
    assert H.shaded(sleeve, body, 100, 0.0).max() == 0


def test_white_dots_round_his_shoulder_go_and_lamplight_stays():
    from living import close as C

    robe, a = np.full((300, 300, 3), (0.06, 0.09, 0.15), np.float32), np.zeros((300, 300), np.float32)
    a[100:, 60:240] = 1
    robe[100:103, 60:150] = np.where(np.arange(90)[None, :, None] % 4 < 2, 0.6, 0.2)  # beads
    robe[100:103, 150:240] = (0.70, 0.42, 0.20)  # a lamp behind him
    lamp = (robe[..., 0] - robe[..., 2]) / (robe @ np.float32([0.3, 0.59, 0.11]) + 0.02)
    y = C.unbeaded(robe, a, lamp, 280)
    lum = lambda q: q @ np.float32([0.3, 0.59, 0.11])
    assert lum(y)[100:103, 75:135].max() < 0.2 and np.ptp(lum(y)[100:103, 75:135], axis=1).max() < 0.06, "còn viền trắng lấm tấm"
    assert np.abs(y[100:103, 165:230] - robe[100:103, 165:230]).max() < 0.05, "mất viền nắng"
    assert np.allclose(y[160:], robe[160:])


def test_his_nape_does_not_blink():
    """A few half clear pixels in the soft hair of his nape are no gap. Taken for one they filled a
    dark block with a straight edge behind his ear, in single pictures only."""
    from living import close as C

    hd, ra = np.zeros((300, 400), np.float32), np.zeros((300, 400), np.float32)
    hd[60:200, 150:300], ra[200:, 120:300] = 1, 1
    hd[100:200, 130:150] = 0.75  # loose hair, seen through a little
    calm = C.nape(hd, ra, 1.0, 60, 220, 90)
    hd[150:153, 134:138] = 0.45
    assert abs(C.nape(hd, ra, 1.0, 60, 220, 90) - calm).max() < 0.05
    hd[:] = 0
    hd[60:200, 180:300], hd[60:200, 140:150], ra[200:, 120:300] = 1, 1, 1  # and a real gap is still filled
    assert C.nape(hd, ra, 1.0, 60, 220, 90)[110:190, 155:175].min() > 0.9


def test_a_narrow_gap_behind_his_ear_is_filled_to_the_full():
    """He raised his head, and for half a second a red sliver of the hall stood between hair and collar:
    ten pixels wide, soft on both sides, so that less than half of it counted as open."""
    from living import close as C

    for wide in (8, 11, 16):
        hd, ra = np.zeros((300, 400), np.float32), np.zeros((300, 400), np.float32)
        hd[60:200, 150 + wide:300], hd[100:200, 120:150], ra[200:, 120:300] = 1, 1, 1
        hd = cv2.GaussianBlur(hd, (0, 0), 2.2)
        got = C.nape(hd, ra, 1.0, 60, 220, 90)
        full = hd + got * (1 - hd)
        assert full[110:190, 150:150 + wide].min() > 0.93, (wide, float(full[110:190, 150:150 + wide].min()))


def test_a_long_beard_is_rooted_in_the_jaw():
    """At every open vowel it was pressed to a grey band under his chin and pulled out to streaks below."""
    from living import close as C

    pts = np.zeros((203, 2), np.float32)
    pts[:48] = np.stack([np.linspace(150, 350, 48), 300 + 100 * np.sin(np.linspace(0, np.pi, 48))], 1)  # his chin is at 400
    pts[48:108] = [250, 340]
    j = C.Jaw(pts)
    flow, sure = np.zeros((512, 512, 2), np.float32), np.zeros((512, 512, 1), np.float32)
    flow[340:430, 180:320] = [-2, -18]  # the network moves the skin of his chin, and nothing below it
    j.follow(None, flow, sure)
    assert np.abs(flow[425:500, 215:285] - [-2, -18]).max() < 0.5 and sure[430:500, 215:285].min() > 0.95
    assert np.abs(flow[:335]).max() < 0.1 and np.abs(flow[420:, 440:]).max() < 0.5, "cả nền đi theo hàm"

    h, w, fh = 500, 400, 200.0
    still = np.random.default_rng(3).random((h, w, 3)).astype(np.float32)
    a = NS(long=True, face_h=fh, chin_y=200.0, h=h, w=w, a=np.ones((h, w), np.float32), t=np.zeros((h, w), np.float32), mine=np.ones((h, w), np.float32), shy=np.ones((h, w, 1), np.float32),
           rgb=still, led=np.zeros(h), p=NS(pts=np.float32([[200, 200], [200, 100]])))
    seen = np.roll(still, 20, 0) * 0.5 + still * 0.5  # twice, as V5 gives it
    rgb, al = C.Actor.rooted(a, seen, np.ones((h, w), np.float32), np.float32([0, 20]))
    assert np.abs(rgb[260:480, 120:280] - np.roll(still, 20, 0)[260:480, 120:280]).max() < 0.02, "râu vẫn là hai lớp chồng nhau"
    assert np.abs(rgb[:210] - seen[:210]).max() < 0.01 and a.led[260:].min() == 1  # and it is not moved once more
    assert C.Actor.rooted(NS(long=False), seen, None, None)[0] is seen


def test_a_closed_lid_has_pores():
    from living import close as C

    h, w, fh = 700, 700, 400.0
    noise = np.random.default_rng(5).normal(0, 0.03, (h, w))
    still = (np.float32([0.62, 0.40, 0.28]) * (1 + cv2.GaussianBlur(noise, (0, 0), 0.8)[..., None])).astype(np.float32)
    pts = np.zeros((203, 2), np.float32)
    ring = lambda x, y, a, b, n: np.stack([x + a * np.cos(np.linspace(0, 6.28, n)), y + b * np.sin(np.linspace(0, 6.28, n))], 1)
    pts[:24], pts[24:48], pts[145:165], pts[165:185] = ring(270, 350, 35, 8, 24), ring(430, 350, 35, 8, 24), ring(270, 290, 45, 8, 20), ring(430, 290, 45, 8, 20)
    a = NS(face_h=fh, h=h, w=w, rgb=still, eyes=np.array([350.0, 350.0]), back=np.float32([[1, 0, 0], [0, 1, 0]]), p=NS(lm=pts))
    wax = still.copy()
    wax[300:342, 225:475] = (0.60, 0.38, 0.33)  # what the network makes of a lid: smooth and pink
    out = C.Actor.lids(a, wax, pts)
    lum = np.float32([0.3, 0.59, 0.11])
    rough = lambda q, x: float(((q @ lum)[312:328, x - 20:x + 20]).std())
    assert rough(wax, 270) < 1e-4 and rough(out, 270) > 0.4 * rough(still, 270), ("mí mắt vẫn trơn như sáp", rough(wax, 270), rough(out, 270), rough(still, 270))
    tint = lambda q: float((q[320, 270, 2] / q[320, 270, 0]))
    assert abs(tint(out) - tint(still)) < 0.6 * abs(tint(wax) - tint(still))
    assert np.abs(out[400:] - wax[400:]).max() < 1e-3 and np.abs(out[345:355, 255:285] - wax[345:355, 255:285]).max() < 0.03  # cheek and eyeball are left alone
    lit = C.Actor.lids(a, np.full_like(wax, 0.995), pts)  # skin in the full light of a lamp
    assert lit.max() <= 1 and lit.min() > 0.5, "sáng quá mức thì vòng về đen"
    there = C.Actor.lids(a, np.roll(wax, 6, 1), pts + [6, 0])  # and they go with him: they are his
    x, y = (out @ lum)[312:328, 250:290], (there @ lum)[312:328, 256:296]
    assert np.corrcoef(x.ravel(), y.ravel())[0, 1] > 0.95


def test_black_dots_in_bright_skin_are_found():
    """The fault was real: skin over 1 wrapped round to black beside an eye, and no other check saw it."""
    import check

    v = np.full((3, 200, 300, 3), (225, 180, 140), np.uint8)
    v[:, 120:160, 40:120] = 10  # a dark sleeve and an open mouth are no fault
    v[:, 60:70, 200:230] = (30, 12, 10)
    v[:, 80:115, 60:120:3] = v[:, 80:115, 61:120:3] = 15  # a robe seen between white hairs
    assert check.specks(v) == []
    v[1, np.arange(40, 54), 150 + (np.arange(14) % 2)] = 0
    assert [q[0] for q in check.specks(v)] == [1]
    cheek = np.full((2, 200, 300, 3), (126, 92, 70), np.uint8)  # the lit side of S03's face; brighter is hardly any of it
    cheek[1, 80:85, 150:155] = 0
    assert [q[0] for q in check.specks(cheek)] == [1], "chấm đen trên da sáng vừa bị bỏ qua"


def test_dots_of_one_colour_large_ones_and_showers_are_found():
    """Each colour runs over by itself; dots of 7x7 and more disqualified themselves; and single
    ones are washed away when the film is compressed, so the shot's own file is looked at."""
    import check
    import subprocess
    import tempfile

    r = np.random.default_rng(1)
    skin = np.clip(np.float32([235, 193, 160]) + cv2.GaussianBlur(r.normal(0, 1, (720, 1280, 3)).astype(np.float32), (0, 0), 2) * 30, 0, 255).astype(np.uint8)
    dots = lambda put: check.specks([put(skin.copy())])

    def square(n, c=slice(None), to=0):
        def put(f):
            f[300:300 + n, 600:600 + n, c] = to
            return f
        return put

    def shower(f):
        f[r.integers(280, 310, 40), r.integers(600, 630, 40)] = 0
        return f

    assert dots(lambda f: f) == []
    for put in (*[square(n) for n in (1, 3, 6, 7, 8, 10)], square(8, 0), square(8, 1), square(3, to=(43, 220, 149)), shower):
        assert dots(put), "không thấy chấm"
    assert dots(square(40)) == []  # an open mouth is no dot
    hairs = skin.copy()
    hairs[300:340, 600:640:4, 2] = 50  # blue between the hairs of a white beard
    assert check.specks([hairs]) == []
    with tempfile.TemporaryDirectory() as d:
        own, bad, blind = Path(d) / "a.mkv", [], []
        film = np.stack([np.roll(skin, 9 * i, 1) for i in range(3)])
        dotted = np.stack([film[0], square(3, to=(43, 220, 149))(film[1].copy()), film[2]])
        subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "24", "-i", "-", "-c:v", "libx264rgb", "-preset", "ultrafast", "-qp", "0", str(own)], input=dotted.tobytes(), check=True)
        got = check.whole_picture(dict(id="S01"), film, None, own, bad.append, blind.append)
        assert [q[0] for q in got["specks"]] == [1] and any("chấm" in q for q in bad) and not any("chấm" in q for q in blind), (got, bad, blind)
        got = check.whole_picture(dict(id="S01"), film, None, Path(d) / "khong.mkv", bad.append, blind.append)
        assert got["specks"] == [] and any("phim đã nén" in q for q in blind)


def test_a_man_who_stops_dead_before_a_living_hall_is_caught_in_a_close_shot():
    """Only walks had an outline to look at him by. In S02 he could stand frozen for 32 pictures
    while the lamps went on: no fault, and not a word that nobody had looked."""
    from living import worker
    import check
    import subprocess
    import tempfile

    him = np.zeros((720, 1280), np.float32)
    him[200:700, 500:760] = 1
    film = _stands(8, held=(4, 5), size=(720, 1280), him=him)
    al = np.repeat((cv2.resize(him, (1280, 704)) * 255).astype(np.uint8)[None], 8, 0)
    g = dict(al=al, ar=al * 0, hd=al * 0, pm=al * 0)
    with tempfile.TemporaryDirectory() as d:
        own, bad, blind = Path(d) / "a.mkv", [], []
        subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "24", "-i", "-", "-c:v", "libx264rgb", "-preset", "ultrafast", "-qp", "0", str(own)], input=film.tobytes(), check=True)
        assert check.whole_picture(dict(id="S02"), film, None, own, bad.append, blind.append)["frozen"] == [] and any("đứng hình" in q for q in blind)
        blind.clear()
        assert worker.alive(film, g, own)["stuck"] == [4, 5]  # the engine sees it itself, and leaves his outline for the check
        assert check.whole_picture(dict(id="S02"), film, None, own, bad.append, blind.append)["frozen"] == [4, 5] and not any("đứng hình" in q for q in blind)
        assert any("hình đứng" in q for q in bad)
        film[6:] = np.roll(film[6:], 40, 2)
        bad.clear()
        assert check.whole_picture(dict(id="S02"), film, None, own, bad.append, blind.append)["leaps"]["jump"] == [6] and any("nhảy" in q for q in bad)  # and a jerk is not only measured, it is said


def test_he_has_one_beard():
    """The beard of the still, moved with his chin, stood out behind the cheek he turned away: a second one.
    It is there for the bow, and under the chin."""
    from living import close as C

    h, w, fh = 400, 400, 200.0
    a = NS(long=False, beard=True, face_h=fh, chin_y=200.0, h=h, w=w, a=np.ones((h, w), np.float32), t=np.ones((h, w), np.float32), mine=np.ones((h, w), np.float32),
           rgb=np.full((h, w, 3), 0.1, np.float32), p=NS(pts=np.float32([[200, 200], [200, 100]])))
    a.t[120:230, 130:270] = 0  # a broad beard on the still
    face = np.zeros((h, w), np.float32)
    face[60:230, 140:235] = 1  # and his face, turned away, is narrower
    skin = np.full((h, w, 3), 0.5, np.float32)
    turned = C.Actor.bearing(a, skin, face, np.float32([12.0, 0.0]))[1]
    assert np.abs(turned - face).max() == 0, "quay mặt mà không cúi: không được thêm râu"
    bowed = C.Actor.bearing(a, skin, face, np.float32([12.0, 20.0]))[1]
    assert bowed[:185, 240:].max() < 0.02, "râu thứ hai bên má xa"
    assert bowed[233:241, 160:230].min() > 0.9, "cúi đầu mà râu bị cụt trên cổ áo"
    # Beside the robe there is the hall. A piece laid there stood out past his jaw like a step.
    b = NS(**{k: v for k, v in vars(a).items() if k not in ("tuft", "under")})
    b.a, b.t = a.a.copy(), a.t.copy()
    b.a[:, 270:], b.t[:235, 230:] = 0, 0
    b.a[205:235, 236:] = 0
    aside = C.Actor.bearing(b, skin, face, np.float32([12.0, 20.0]))[1]
    assert aside[:228, 240:].max() < 0.10, ("râu nhô ra khoảng trống cạnh hàm", float(aside[:228, 240:].max()))
    assert aside[236:241, 165:225].min() > 0.9


def test_a_mouth_is_no_hole():
    """All one brown it was a black hole at every open vowel. There is a tongue in it, in the shade."""
    from living import close as C

    rgb = np.full((300, 300, 3), (0.60, 0.40, 0.32), np.float32)
    ang = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    pts = np.zeros((203, 2), np.float32)
    pts[84:108] = np.stack([150 - 34 * np.cos(ang), 150 - 14 * np.sin(ang)], 1)  # over the upper lip first
    out = C.mouth(rgb, pts, 300.0) @ np.float32([0.3, 0.59, 0.11])
    lip = float((rgb @ np.float32([0.3, 0.59, 0.11]))[0, 0])
    assert out[140, 150] < 0.35 * lip and 0.35 * lip < out[159, 150] < 0.85 * lip, (out[140, 150] / lip, out[159, 150] / lip)
    assert out[150, 122] < out[155, 150] and abs(out[100, 150] - lip) < 0.01
    for skin in ((0.60, 0.40, 0.32), (0.70, 0.34, 0.20), (0.42, 0.42, 0.55)):  # by day, under a lamp, by moonlight: always his own red
        red = lambda q: float(q[0] / q[2])
        got = C.mouth(np.full((300, 300, 3), skin, np.float32), pts, 300.0)[159, 150]
        assert 0.9 < red(got) / red(skin) < 1.25, ("lưỡi khác màu môi", skin, got.tolist())


def test_no_hair_is_left_on_his_neck():
    from living import close as C

    robe = np.full((300, 300, 3), (0.42, 0.24, 0.15), np.float32)
    robe[180:] = (0.10, 0.12, 0.20)
    neck, a = np.zeros((300, 300), np.float32), np.ones((300, 300), np.float32)
    neck[60:180, 60:240] = 1
    was = robe.copy()
    cv2.line(robe, (150, 150), (160, 100), (0.8, 0.7, 0.55), 2)
    out = C.shaven(robe, neck, a, 200.0)
    assert np.abs(out[95:155, 140:170] - was[95:155, 140:170]).max() < 0.06, "còn sợi râu dính trên cổ"
    assert np.abs(out[200:] - was[200:]).max() < 0.01
    # Where they lie thick they are too pale to pass for skin; beside his neck proper that was left as a smudge.
    robe, neck[:] = was.copy(), 0
    neck[60:130, 60:240] = 1
    cv2.circle(robe, (150, 145), 5, (0.45, 0.42, 0.40), -1)
    out = C.shaven(robe, neck, a, 200.0)
    assert np.abs(out[138:152, 143:157] - was[138:152, 143:157]).max() < 0.08, "còn vệt xám trên cổ"
    line = np.zeros((300, 300), np.float32)
    line[138:153, 143:158] = 1  # but his white lining is no hair
    assert np.abs(C.shaven(robe, neck, a, 200.0, line)[145, 150] - robe[145, 150]).max() < 0.02


def test_loose_hair_is_no_beard():
    """She has a lock hanging over her chest: it does not go up and down with her jaw."""
    import inspect
    from living import close as C

    src = inspect.getsource(C.Actor.__init__)
    assert "self.long = self.tip - self.chin_y > 0.45 * fh and (self.white or bearded(self))" in src
    rgb = np.full((400, 400, 3), (0.62, 0.42, 0.32), np.float32)
    her = NS(face_h=150.0, chin_y=200.0, eyes=np.array([200.0, 120.0]), rgb=rgb, p=NS(pts=np.float32([[200, 200], [200, 100]])))
    assert not C.bearded(her)
    rgb[180:206, 170:230] = (0.10, 0.09, 0.09)
    assert C.bearded(her)


def test_no_dark_cord_round_his_throat():
    """Between jaw and lit neck lay a strip of flat dark brown with a sharp edge."""
    from living import close as C

    robe = np.full((400, 400, 3), (0.20, 0.11, 0.08), np.float32)  # what nobody had seen
    robe[200:260, 100:300] = (0.42, 0.25, 0.18)  # neck in the light
    robe[260:] = (0.10, 0.12, 0.20)  # collar, blue
    hidden, neck = np.zeros((400, 400), np.float32), np.zeros((400, 400), np.float32)
    hidden[:200], neck[150:260, 100:300] = 1, 1
    out = C.underjaw(robe, hidden, neck, np.ones((400, 400), np.float32), 200.0)
    line = out[120:230, 200] @ np.float32([0.3, 0.59, 0.11])
    assert np.abs(np.diff(line)).max() < 0.02, "vẫn còn mép cứng"
    assert line[0] < 0.75 * line[-1], "dưới cằm phải tối dần"
    assert np.allclose(out[275:], robe[275:], atol=0.01), "da lan xuống cổ áo"


def test_bowing_he_keeps_the_beard_along_his_jaw():
    """The piece from the still began at one row. A jaw slants: behind the chin a wedge of bare neck came
    between jaw and beard, and he bowed with a goatee. The old test only looked under the chin."""
    from living import close as C

    h, w, fh = 400, 400, 200.0
    rows, cols = np.arange(h)[:, None], np.arange(w)[None]
    jaw = 200 - 0.45 * np.abs(cols - 200)  # where his face ends on the still
    a = NS(long=False, beard=True, face_h=fh, chin_y=200.0, h=h, w=w, a=np.ones((h, w), np.float32), t=(rows > jaw + 30).astype(np.float32) * np.ones((h, w), np.float32), mine=np.ones((h, w), np.float32),
           rgb=np.full((h, w, 3), 0.05, np.float32), p=NS(pts=np.float32([[200, 200], [200, 100]])))
    down = 32
    face = ((rows < jaw + down) & (rows > 40) & (np.abs(cols - 200) < 90)).astype(np.float32)
    got = C.Actor.bearing(a, np.full((h, w, 3), 0.5, np.float32), face, np.float32([0.0, down]))[1]
    for x in (200, 170, 150, 140, 240, 260):
        end = int(200 - 0.45 * abs(x - 200) + down)
        # robe and beard of the still are one below the moved jaw: no gap where the neck looks through
        under = got[end:end + 8, x]
        assert under.min() > 0.9, ("cổ trần giữa hàm và râu", x, under.round(2).tolist())
    assert got[:, 300:].max() < 0.02 and got[:, :100].max() < 0.02


def test_a_short_beard_goes_with_the_chin():
    from living import close as C

    a = C.Actor.__new__(C.Actor)
    a.h, a.w, a.face_h, a.chin_y, a.long, a.beard = 400, 400, 100.0, 200.0, False, True
    a.p = NS(pts=np.float32([[200, 200], [180, 100]]))
    a.t, a.a, a.mine = np.ones((400, 400), np.float32), np.ones((400, 400), np.float32), np.ones((400, 400), np.float32)
    a.t[:220, 160:240] = 0  # head and beard, down to 220
    a.rgb = np.full((400, 400, 3), (0.1, 0.15, 0.3), np.float32)
    a.rgb[:220, 160:240] = (0.4, 0.35, 0.3)
    head = ((1 - a.t) * a.a).astype(np.float32)
    rgb, al = a.bearing(a.rgb.copy(), head.copy(), (0.0, 0.0))
    assert np.array_equal(al, head)
    rgb, al = a.bearing(a.rgb.copy(), head.copy(), (0.0, 30.0))
    assert al[232, 200] > 0.9 and rgb[232, 200, 0] > 0.35 and al[245, 200] < 0.05  # it lies on the collar, in its own colour
    a.beard = False  # a bare chin has nothing to hang there
    assert np.array_equal(a.bearing(a.rgb.copy(), head.copy(), (0.0, 30.0))[1], head)


def test_no_grey_lump_in_his_mouth():
    from living import close as C

    rgb = np.full((300, 300, 3), (0.62, 0.45, 0.36), np.float32)
    pts = np.zeros((203, 2), np.float32)
    u = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    pts[84:108] = np.c_[150 - 26 * np.cos(u), 150 - 9 * np.sin(u)]
    rgb[142:158, 128:172] = (0.70, 0.66, 0.58)  # what the network drew behind his lips
    y = C.mouth(rgb, pts, 150.0)
    inside = y[146:155, 135:165].mean((0, 1))
    assert inside @ np.float32([0.3, 0.59, 0.11]) < 0.30 and inside[0] > 1.2 * inside[2]
    assert np.array_equal(y[:120], rgb[:120]) and np.array_equal(y[190:], rgb[190:])
    pts[84:108, 1] = 150  # lips closed: nothing is touched
    assert np.array_equal(C.mouth(rgb, pts, 150.0), rgb)


def test_no_black_pit_between_neck_and_collar():
    from living import close as C

    ao = np.full((200, 200, 3), (0.28, 0.16, 0.10), np.float32)
    ao[60:130, 90:120] = 0.01  # the pit
    ao[60:130, 40:42] = 0.01  # a thin seam is a seam
    ao[150:190, 90:120] = 0.01  # black cloth that no hair ever hid
    hidden = np.zeros((200, 200), bool)
    hidden[40:145, 30:130] = True
    y = C.unpit(ao, hidden, 8)
    assert y[70:120, 95:115].min() > 0.05 and np.ptp(y[95, 95:115, 0]) < 0.08, "còn hố đen cạnh râu"
    assert np.allclose(y[70:120, 40:42], ao[70:120, 40:42]) and np.allclose(y[155:185, 95:115], ao[155:185, 95:115])


def test_a_white_beard_thins_out_over_the_lapel():
    from living import close as C

    h, w = 400, 400
    a = NS(face_h=200.0, chin_y=120.0, h=h, w=w, long=True, beard=True, eyes=np.array([150.0, 60.0]), a=np.ones((h, w), np.float32),
           p=NS(pts=np.float32([[150, 30], [160, 120], [120, 80]])), rgb=np.repeat(np.random.default_rng(2).uniform(0.3, 0.7, (h, w, 1)).astype(np.float32), 3, 2))
    a.a[:120, 260:] = 0
    t = np.zeros((h, w), np.float32)
    t[(np.arange(w)[None] + np.arange(h)[:, None] > 480) & (np.arange(h)[:, None] > 140)] = 1  # the lapel cuts the beard slantwise
    q = C.Actor.combed(a, t.copy())
    cut = [int((q[r] > 0.5).argmax()) + r for r in range(200, 330)]  # where hair ends, measured from the slant
    assert np.std(cut) > 1.0 and np.median(cut) < 478, (np.std(cut), np.median(cut))  # no straight edge, and he ends before it
    assert np.abs(q[:110, 100:200] - t[:110, 100:200]).max() < 1e-3  # his face is left alone


def test_the_headcloth_is_the_actors_and_the_lamp_behind_it_stays():
    """The painter gives him a tall thin bun with a lamp shining through it."""
    from living import walkshot

    hall = np.tile(np.linspace(0.10, 0.22, 1280, dtype=np.float32)[None, :, None], (704, 1, 3)) * np.float32([1.2, 1.0, 0.8])
    hall[60:110, 600:640] = (0.80, 0.66, 0.40)  # a lamp above his head
    seen = (hall * np.float32([1.5, 1.0, 0.6])).clip(0, 1)  # the painter's light is warmer
    plan = np.zeros((1, 704, 1280, 9), np.uint8)
    plan[0, ..., :3] = (hall * 255).round()
    cloth = np.zeros((704, 1280), np.uint8)
    cv2.ellipse(cloth, (620, 150), (30, 26), 0, 0, 360, 255, -1)
    man = cloth.copy()
    man[165:600, 560:680] = 255
    plan[0][man > 0] = (20, 20, 22, 255, 0, 0, 0, 0, 0)
    plan[0, ..., 8] = cloth
    y, a = seen.copy(), (man > 0).astype(np.float32)
    y[man > 0] = 0.05
    bun = np.zeros((704, 1280), np.uint8)
    cv2.ellipse(bun, (620, 112), (18, 26), 0, 0, 360, 1, -1)
    y[bun > 0] = 0.5 * y[bun > 0] + 0.5 * 0.05
    a = np.maximum(a, 0.5 * bun)
    z, b = next(walkshot.crown([y], [a], plan))
    free = (bun > 0) & (man == 0)
    lamp = free & (hall[..., 0] > 0.5)
    assert abs(y[lamp] - seen[lamp]).mean() > 0.25 and abs(z[lamp] - seen[lamp]).mean() < 0.08  # the lamp is whole again
    assert b[free].mean() < 0.15 and b[150, 620] > 0.99  # and the bun no longer his
    assert z[150, 620].max() < 0.15 and abs(z[300:, :] - y[300:, :]).max() < 1e-6  # hair, neck and robe stay as painted
    assert abs(z[:, :480] - y[:, :480]).max() < 1e-6


def test_the_painter_gets_eight_pictures_to_settle():
    from engine import worker as K
    from living import walkshot

    old, seen = K.walking, {}
    keep, K.staged = K.staged, lambda sp, total, lead: seen.update(total=total, lead=lead) or (_ for _ in ()).throw(KeyError("đủ rồi"))
    try:
        walkshot.led_in()(dict(frames=96, cast_spec=dict(plates={})), HERE / "x.mkv")
    except KeyError:
        pass
    finally:
        K.staged = keep
    assert seen["lead"] == 8 and (seen["total"] - 1) % 4 == 0 and seen["total"] >= 104
    assert K.walking is old  # V5 is as it was


def test_a_hand_looks_out_of_the_sleeve():
    from living import walkshot

    w = walkshot.Walker.__new__(walkshot.Walker)
    x = np.zeros((18, 28, 3))
    x[..., 1] = -np.arange(18)[:, None]
    y = w.hem(x.reshape(-1, 3)).reshape(18, 28, 3)
    assert np.allclose(y[0], x[0]) and np.allclose(y[-1, :, 1], -17 * w.CUFF) and (np.diff(y[:, 0, 1]) < 0).all()


def test_a_sleeve_over_the_sash_does_not_glow_red():
    from living import walkshot

    g = np.zeros((1, 704, 1280, 9), np.uint8)
    g[0, 100:600, 540:740, :3], g[0, 100:600, 540:740, 3] = (20, 28, 45), 255
    g[0, 280:340, 540:740, :3] = (150, 20, 18)  # staged: a sash all across
    film = np.full((1, 704, 1280, 3), 60, np.uint8)
    film[0, 100:600, 540:740] = (26, 34, 52)
    film[0, 280:340, 600:740] = (140, 22, 20)
    film[0, 100:600, 540:600] = (3, 3, 4)  # painted: his arm hangs before the end of it
    marks = [(0.2, 280 / 704, 340 / 704, 0.85)]
    out = walkshot.steady(walkshot.tidy(film, g, marks), g, marks)[0].astype(int)
    assert (out[290:330, 545:590, 0] <= out[290:330, 545:590, 2] + 1).all(), out[310, 545:600:10]
    assert out[310, 680, 0] > 90 and out[310, 680, 2] < 40  # the sash itself stays red


def test_boots_are_leather_and_folds_are_cloth():
    from living import walkshot

    plan = np.zeros((1, 704, 1280, 9), np.uint8)
    plan[0, 100:640, 500:760, 3] = 255
    plan[0, ..., :3] = (20, 24, 44)
    film = np.full((1, 704, 1280, 3), 40, np.uint8)
    film[0, 600:630, 560:580] = 230  # a mirror on his boot
    film[0, 300:500, 600:640] = 0  # a fold without any light
    y = walkshot.tidy(film, plan, [[0.2, 0.45, 0.5, 0.82]])[0].astype(float)
    assert y[610:620, 565:575].max() < 70 and 6 < y[380:420, 610:630].mean() < 40
    cloth = y[350:450, 680:720]
    assert (y[:80] == 40).all() and np.ptp(cloth, axis=(0, 1)).max() < 3 and 15 < cloth.mean() < 45  # the hall is left alone, plain cloth is plain
    assert y[380:420, 610:630].mean() < 0.8 * cloth.mean()  # and the fold is still one


def test_nothing_old_is_ever_reused():
    import importlib.util
    spec = importlib.util.spec_from_file_location("studio_v6", HERE / "studio.py")
    st = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(st)
    a = NS(script=str(FILM), quality="final", models="/khong/co", tts="", jobs=1, retries=0, shots=None, no_music=True, plan=True, out=None, auto=True)
    v6, v5 = st.Studio(a), st._v5_studio(a)
    for sh in shots(FILM):
        if sh.get("say"):
            continue
        sh.pop("voice", None)
        one = v6.spec(dict(sh))
        assert one["key"] == v6.spec(dict(sh))["key"]
        assert one["key"] != v5.spec(dict(sh))["key"] and "motion_v6" in one["out"]
        seen = {one["key"]}
        for change in (dict(seed=sh["seed"] + 1), dict(frames=sh["frames"] + 1), dict(clip="100s-di-nhanh") if sh["kind"] == "walk" else dict(mood="buồn"), dict(joints={"chest.bow": [[0, 1]]})):
            seen.add(v6.spec(dict(sh, **change))["key"])
        assert len(seen) == 5, sh["id"]
        keep, st.VERSION = st.VERSION, "v6.khac"
        try:
            assert v6.spec(dict(sh))["key"] not in seen
        finally:
            st.VERSION = keep


# --------------------------------------------------------------------- the feet
def test_a_boot_may_roll_but_not_slide():
    n, fps = 24, 24
    t = np.linspace(0, 1, n)
    pitch = np.radians(np.interp(t, [0, 0.25, 0.65, 1], [18, 0, 0, -24]))  # heel first, flat, then over the ball
    along = 0.19
    heel, ball = np.zeros((n, 3)), np.zeros((n, 3))
    for i, a in enumerate(pitch):
        if a >= 0:
            ball[i] = [0, along * np.sin(a), along * np.cos(a)]
        else:
            ball[i] = [0, 0, along]
            heel[i] = [0, along * np.sin(-a), along - along * np.cos(a)]
    rolling = max(d for *_, d in measure.skid(heel, ball, fps))
    push = np.outer(np.clip((t - 0.3) / 0.3, 0, 1) * 0.02, [0, 0, 1])
    assert rolling < 0.003, rolling
    assert max(d for *_, d in measure.skid(heel + push, ball + push, fps)) > 0.007


def steps(n=96, fps=24, wrong=0.0):
    """A made-up foot: stands, rolls over the toe, swings, lands on the heel."""
    t = np.arange(n) / fps
    x, y, h, ty, tx = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    p = (t / 1.1) % 1
    k = np.floor(t / 1.1)
    s = np.clip((p - 0.62) / 0.38, 0, 1)
    go = s * s * (3 - 2 * s)
    tx = 1.3 * (k + go) + wrong * np.clip(p / 0.55, 0, 1) * (p < 0.62)
    ty = 0.09 * np.sin(np.pi * s) ** 2
    up = np.clip((p - 0.42) / 0.20, 0, 1) * (p < 0.62) + (p >= 0.62) * np.clip(1 - (p - 0.62) / 0.30, 0, 1)
    h = 0.14 * np.sin(np.radians(50) * up) + ty
    heel = np.stack([0 * t, h, tx - 0.18 * np.cos(np.radians(50) * up)], 1)
    return heel, np.stack([0 * t, ty, tx], 1), p


def test_contact_goes_from_heel_to_toe():
    heel, toe, p = steps()
    c = measure.phases(heel, toe, 24)
    lift = [b for a, b in measure.runs(c["heel"])]
    off = [b for a, b in measure.runs(c["toe"])]
    assert all(any(0 < o - l < 9 for o in off) for l in lift[:-1])  # the heel leaves first
    assert 0.4 < c["any"].mean() < 0.8


def test_a_sliding_boot_is_caught():
    for wrong, bad in ((0.0, False), (0.06, True)):
        heel, toe, _ = steps(wrong=wrong)
        c = measure.phases(heel, toe, 24)
        w = max(q[2] for q in measure.slip(toe[:, [0, 2]], c["toe"]))
        assert (w > 0.012) == bad, (wrong, w)


def test_three_steps_then_he_stands_and_nothing_slides():
    from living import gait

    m = gait.step_and_stop()
    feet = gait.soles(m)
    steps_ = 0
    for s in "lr":
        c = m.report["touch"][s]
        for part, on in zip(feet[s], (c["heel"], c["toe"])):
            assert max(q[2] for q in measure.slip(part[:, [0, 2]], on)) < 0.003  # metres
            assert part[:, 1].min() > -0.004  # nor does he sink into the floor
        steps_ += len(measure.runs(c["any"])) - 1
    assert steps_ == 3
    hips = m.pos["pelvis"]
    v = np.linalg.norm(np.gradient(hips[:, [0, 2]], 1 / m.fps, axis=0), axis=1)
    assert v[:12].max() < 0.12 and v[-45:].max() < 0.05 and v.max() > 0.5
    leg = lambda s: (np.linalg.norm(m.pos[s + "-knee"] - m.pos[s + "-upper-leg"], axis=1), np.linalg.norm(m.pos[s + "-ankle"] - m.pos[s + "-knee"], axis=1))
    assert max(np.ptp(q) for s in "lr" for q in leg(s)) < 1e-4  # joined, but still his own legs


def walked(w):
    """Heel, ball and knee of the undressed walker on his own path."""
    PV, wide = w.PIVOT, np.array([w.stout, 1, 0.4 + 0.6 * w.stout])
    P = [w.pose(i / w.fps) for i in range(w.n)]
    path = w.path if w.path is not None else np.zeros((w.n, 3))
    feet, knees, bones = {}, {}, []
    for s in "lr":
        put = lambda q: np.array([(p[s + "-ankle"][0] @ q + p[s + "-ankle"][1]) * wide for p in P]) + path
        feet[s] = put(np.array([PV[s + "-ankle"][0], 0, -0.045])), put(PV[s + "-toe"] * [1, 0, 1])
        J = np.array([[p[s + k][0] @ PV[s + k] + p[s + k][1] for k in ("-upper-leg", "-knee", "-ankle")] for p in P])
        u, v = J[:, 1] - J[:, 0], J[:, 2] - J[:, 1]
        bones += [np.linalg.norm(u, axis=1), np.linalg.norm(v, axis=1)]
        knees[s] = np.degrees(np.arccos((u * v).sum(1) / bones[-1] / bones[-2]))
    return feet, knees, bones


def test_each_boot_is_locked_while_it_carries():
    from living import gait
    from living import walkshot as Wk

    clip, start = gait.WALK
    w = Wk.Walker(clip, 104 / 24, 24, start=start, stout=1.2, turn=[60, 45])
    w.n, w.path = 104, None
    before, k0, b0 = walked(w)
    w.anchor()
    w.anchor()
    after, k1, b1 = walked(w)
    for s in "lr":
        assert max(d for *_, d in measure.skid(*after[s], 24)) < 0.002  # under half a pixel at 512
        assert abs(w.lock[s]).max() < 0.04  # a small help, not another gait
        assert abs(np.diff(k1[s], 2)).max() < abs(np.diff(k0[s], 2)).max() + 3  # and no jerk in the knee
    for u, v in zip(b0, b1):  # no bone grows (the stance shift already moves the hip by a hair)
        assert abs(u - v).max() < 1e-6, abs(u - v).max()
    # The detector still sees a slide that is put in on purpose.
    heel, ball = after["l"]
    push = np.outer(np.linspace(0, 0.3, len(heel)), [1, 0, 0])
    assert max(d for *_, d in measure.skid(heel + push, ball + push, 24)) > 0.01


def test_a_fold_of_the_painter_is_no_smoke():
    from living import close as C

    x = np.full((200, 200, 3), (0.10, 0.12, 0.17), np.float32)
    y = x.copy()
    y[60:140, 60:140] *= 0.1  # a hole where he was unsure
    out = C.weave(y, x, np.ones((200, 200), np.float32)) @ np.float32([0.3, 0.59, 0.11])
    was = x[0, 0] @ np.float32([0.3, 0.59, 0.11])
    assert 0.65 * was < out[100, 100] < 0.80 * was, out[100, 100] / was


def test_weight_goes_over_the_leg_that_carries():
    from living import gait
    from clips import load

    m = gait.stand(gait.cut(load("st-di-rung"), 1.0, 5.0), 1.12, 1.12)
    go = m.pos["pelvis"][-1] - m.pos["pelvis"][0]
    side = np.cross([0, 1.0, 0], go / np.linalg.norm(go))
    c = {s: m.report["touch"][s]["any"] for s in "lr"}
    one = {s: c[s] & ~c["r" if s == "l" else "l"] for s in "lr"}
    x = m.pos["pelvis"] @ side
    from scipy.ndimage import gaussian_filter1d
    x = x - gaussian_filter1d(x, 0.5 * m.fps)
    left = np.sign((m.pos["l-ankle"] - m.pos["r-ankle"]).mean(0) @ side)
    assert left * (x[one["l"]].mean() - x[one["r"]].mean()) > 0.01  # metres towards the standing foot


def test_arms_go_against_the_legs():
    from living import gait
    from clips import load

    raw = gait.cut(load("st-di-rung"), 0.8, 5.2)
    assert gait.phase(raw)[0] > -0.2  # the fault of the recording V5 walks by: a third of a second late
    assert gait.phase(gait.in_step(raw)[0])[0] < -0.6
    sound = gait.cut(load("cmu-09-12"), 0.3, 5.0)
    assert gait.in_step(sound)[1] == 0.0  # a sound one is left alone


def test_hips_and_shoulders_do_not_turn_as_one_block():
    """Asked of the walks that are filmed, with the settings they are filmed with. This test once asked a
    recording no shot used, and passed while both men on the screen turned like chests of drawers."""
    from living import gait, walkshot
    from clips import load
    from engine import plan

    clip = plan.CALM["clip"]
    raw = gait.cut(load(clip), 0.8, 5.2)
    m = gait.stand(raw, 1.12, 1.12)
    assert gait.counter(raw) > 0.7 and gait.counter(m) < -0.5, (gait.counter(raw), gait.counter(m))
    yaw = lambda q, k: np.degrees(np.unwrap(np.arctan2(*(q.rot[k] @ np.array([0, 0, 1.0]))[:, [0, 2]].T)))
    assert np.abs(np.diff(yaw(m, "spine-3"), 2)).max() < 1.5 * np.abs(np.diff(yaw(raw, "spine-3"), 2)).max() + 0.2, "ngực giật"
    assert np.abs(yaw(m, "head") - yaw(raw, "head")).max() < 6  # his head goes on looking where he goes
    still = gait.against(np.zeros(60), np.sin(np.arange(60) / 9.0) * 0.2, lambda x, s: x)
    assert np.abs(still).max() == 0  # who only looks over his shoulder is not walking


def picture_walk(slide, n=20, pan=3.0):
    """A dark boot on a patterned floor under a moving camera."""
    r = np.random.default_rng(1)
    floor = cv2.GaussianBlur(r.integers(0, 255, (360, 900), np.uint8), (0, 0), 2.0)
    floor = cv2.normalize(floor, None, 70, 190, cv2.NORM_MINMAX)
    boot = cv2.GaussianBlur(r.integers(0, 255, (40, 50), np.uint8), (0, 0), 1.6)
    boot = cv2.normalize(boot, None, 5, 90, cv2.NORM_MINMAX)
    film, spots = [], []
    for i in range(n):
        f = floor.copy()
        x = 300 + slide * i
        X = np.float32([[1, 0, x], [0, 1, 220]])
        q = cv2.warpAffine(boot, X, (900, 360), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        m = cv2.warpAffine(np.full_like(boot, 255), X, (900, 360))
        f = np.where(m > 127, q, f)
        view = cv2.warpAffine(f, np.float32([[1, 0, -pan * i], [0, 1, 0]]), (640, 360), flags=cv2.INTER_LINEAR)
        film.append(np.repeat(view[..., None], 3, 2)), spots.append((325 - pan * i, 240))
    return np.stack(film), np.array(spots, float), lambda i, j, p: (p[0] - pan * (j - i), p[1])


def test_slip_is_seen_in_the_picture_with_the_camera_moving():
    on = np.r_[False, np.ones(18, bool), False]
    good = measure.tracked_slip(*picture_walk(0.0), on)[0]
    bad = measure.tracked_slip(*picture_walk(0.5), on)[0]
    assert good["px"] < 1.0 and good["sure"] > 0.8 and bad["px"] > 4.0
    dark = np.zeros((20, 360, 640, 3), np.uint8)
    assert measure.tracked_slip(dark, np.full((20, 2), 200.0), lambda i, j, p: p, on)[0]["px"] is None  # not visible is not "no slip"


def busy(way, wide=30, seed=4, plain=None, line=None, carpet=None):
    """A narrow boot (`wide` pixels, the patch is 45) on a floor with more detail than it has,
    before a camera that stands still. way: per picture how far the boot is off its place.
    plain: a boot of one grey. line: how far his drawn outline goes, if not with the boot.
    carpet: how far the painted floor goes."""
    r = np.random.default_rng(seed)
    floor = cv2.normalize(cv2.GaussianBlur(r.integers(0, 255, (720, 1280), np.uint8), (0, 0), 1.6), None, 60, 220, cv2.NORM_MINMAX)
    boot = cv2.normalize(cv2.GaussianBlur(r.integers(0, 255, (60, wide), np.uint8), (0, 0), 2.0), None, 12, 60, cv2.NORM_MINMAX)
    boot = boot if plain is None else np.full_like(boot, plain)
    film, him, n = [], [], len(way)
    at = lambda q, d: cv2.warpAffine(q, np.float32([[1, 0, 620 - wide / 2 + d], [0, 1, 400]]), (1280, 720))
    for d, e, c in zip(way, way if line is None else line, np.zeros(n) if carpet is None else carpet):
        film.append(np.repeat(np.where(at(np.full_like(boot, 255), d) > 127, at(boot, d), np.roll(floor, round(c), 1))[..., None], 3, 2)), him.append((at(np.full_like(boot, 255), e) / 255).astype(np.float32))
    return measure.tracked_slip(np.stack(film), np.full((n, 2), (620.0, 458.0)), lambda i, j, p: p, np.ones(n, bool), who=lambda i: him[i])[0]


def test_a_boot_that_slides_over_a_busy_floor_is_caught():
    """Half of the patch is floor. Whatever way he slides, it is a fault, or is named as not seen."""
    still = busy(np.zeros(20))
    assert still["px"] < 0.7 and still["sure"] > 0.9 and not still["lost"], still
    ways = dict(creeps=np.arange(20) * 0.35, first_third=np.r_[np.full(7, 9.0), np.zeros(13)], back=np.r_[np.zeros(7), np.full(5, -8.0), np.zeros(8)],
                fast=np.r_[np.arange(5) * 4.0, np.full(15, 20.0)], far=np.r_[np.full(6, 24.0), np.zeros(14)], first_two=np.r_[10.0, 10.0, np.zeros(10)], last_two=np.r_[np.zeros(10), 10.0, 10.0],
                short=np.r_[np.zeros(8), 10.0, 10.0])
    for name, way in ways.items():
        q = busy(way)
        bad, blind = q["px"] is not None and q["px"] > 2.0, len(q["lost"]) > 0
        assert bad or blind, (name, q)
        if name in ("creeps", "first_third", "back", "fast"):
            assert bad, (name, q)
        if not bad:  # and the pictures in question are the ones that are named
            off = np.flatnonzero(np.abs(way - np.median(way)) > 3)
            assert all(any(a <= i < b for a, b in q["lost"]) for i in off), (name, q)
    assert busy(ways["far"]).get("elsewhere", 0) > 10  # and where he was instead
    pop = np.zeros(20)
    pop[5] = 9.0  # one picture alone is a wrong match, not a slide
    assert busy(pop)["px"] < 0.7


def test_a_floor_that_jumped_is_not_made_up():
    """S04's carpet moved 12 pixels within three pictures: the step was lost and given the mean of
    the others, and the slide of the boot on it was gone from the figures (0.0, sure 1.0)."""
    put = lambda by, at=9: np.where(np.arange(18) < at, 0, by)
    for by in (0, 6, 12, 20):
        q = busy(np.zeros(18), carpet=put(by))
        assert abs(q["px"] - by * 512 / 720) < 0.7 and not q["lost"], (by, q)
    q = busy(np.zeros(18), carpet=put(60))  # too far to be followed at all: then it was not measured
    assert q["px"] < 0.7 and q["sure"] < 0.75 and len(q["off_floor"]) > 4 and q["lost"], q
    # The engine puts a boot back on the floor with the same figures: it goes on getting numbers.
    r = np.random.default_rng(4)
    floor = cv2.GaussianBlur(r.integers(0, 255, (720, 1280, 1), np.uint8), (0, 0), 1.6)
    floor = np.repeat(cv2.normalize(floor, None, 60, 220, cv2.NORM_MINMAX)[..., None], 3, 2)
    film = np.stack([np.roll(floor, c, 1) for c in put(60)])
    way = measure.floor_goes_off(film, lambda i, j, p: p, 5, (620.0, 458.0), list(range(18)), lambda i: np.zeros((720, 1280), np.float32))
    assert way.shape == (18, 2) and np.isfinite(way).all() and np.abs(way[:9]).max() < 0.5, way


def test_a_boot_is_not_held_by_its_drawn_outline():
    """Boots without one crease in them were "found standing still" by their outline, painted into
    the patch; and one that slid up under an outline that stood read 0.92 for 5 pixels."""
    for way in (np.zeros(12), np.arange(12) * 0.8):
        q = busy(way, plain=9, line=np.zeros(12))
        assert q["px"] is None and q["lost"] == [(0, 12)] and ("chi tiết" in q["why"] or way.any()), q
    for far in (5.0, 10.0):
        way = np.linspace(0, far, 12)
        for line in (way, np.zeros(12)):  # his outline goes with the boot, or it does not
            q = busy(way, line=line)
            assert 0.9 < q["px"] / (far * 512 / 720) < 1.1 and not q["lost"], (far, q)


def test_a_step_left_out_or_late_is_named():
    """One of six steps missing in the mix: the next noise was taken for it with 2.5, and between
    "clear" (over 3) and "drowned" (under 2) nobody said a word."""
    import check
    from engine import sound

    r, down = np.random.default_rng(0), [0.6, 1.25, 1.9, 2.5, 3.1]
    bed = np.convolve(r.normal(0, 0.02, 4 * sound.SR), np.ones(6) / 6, "same")

    def said(late):
        x = bed.copy()
        for t, d in zip(down, late):
            if d is not None:
                k = sound.step(np.random.default_rng(1))
                a = int((t + d) * sound.SR)
                x[a:a + len(k)] += 0.3 * k[: len(x) - a]
        bad, blind = [], []
        check.steps(dict(id="S04"), np.interp(np.arange(0, 4, 1 / 16000), np.arange(len(x)) / sound.SR, x), 16000, down, bad.append, blind.append)
        return bad, blind

    assert said([0] * 5) == ([], [])
    for i, t in enumerate(down):
        for d in (None, 0.10, 0.25):
            bad, blind = said([d if j == i else 0 for j in range(5)])
            assert any(f"giây {t}" in q for q in blind), (t, d, blind)
    # What the mix of the film ban7 gave with a step left out or late, and the ones between.
    keep = check.steps_heard, check.walk_heard
    try:
        check.walk_heard = lambda *a: dict(frames30=-0.15, sure=5.9)
        for off, clear, named in ((-4.14, 2.5, True), (0.1, 2.7, True), (-4.59, 2.7, True), (3.51, 4.9, True), (0.36, 5.0, False), (-0.09, 5.1, False)):
            check.steps_heard, blind = lambda *a: [dict(seen=12.208, frames30=off, clear=clear)] * 1, []
            check.steps(dict(id="S04"), None, 0, [1, 2, 3], None, blind.append)
            assert (len(blind) == 1) == named, (off, clear, blind)
    finally:
        check.steps_heard, check.walk_heard = keep


def test_footsteps_out_of_time_are_caught():
    down = [0.5, 1.05, 1.62]
    assert max(map(abs, measure.footfalls([0.52, 1.04, 1.63], down))) <= 1
    assert max(map(abs, measure.footfalls([0.62, 1.04, 1.63], down))) > 2


# -------------------------------------------------------------- lips, cloth, sash
def test_a_lip_that_pops_is_caught_and_a_consonant_is_not():
    ev = [[0.0, "_"], [0.1, "m"], [0.2, "a"], [0.42, "b"], [0.50, "a"], [0.8, "m"], [0.9, "_"]]
    m = act.mouth(ev, 48, 0.3, 1.4)
    lip = m["open"] * (1 - m["closed"])
    assert measure.jerks(lip) == []
    x = lip.copy()
    x[20] += 0.35
    assert 20 in measure.jerks(x)


def robe_film(fold, n=40):
    yy, xx = np.mgrid[0:360, 0:640].astype(np.float32)
    r = np.random.default_rng(2)
    weave = cv2.GaussianBlur(r.normal(0, 1, (360, 760)).astype(np.float32), (0, 0), 1.5)
    out = []
    for i in range(n):
        s = 1.2 * i
        a = 90 + 22 * np.sin((xx - s) / 13 + (fold * 0.10 * i) * np.sin((yy + 40) / 60)) + 14 * np.sin((xx - s) / 31 + fold * 0.05 * i)
        k = int(s)
        a = a + 14 * weave[:, 100 - k:740 - k]
        out.append(np.repeat(a.clip(0, 255).astype(np.uint8)[..., None], 3, 2))
    return np.stack(out)


def test_a_robe_that_only_slides_is_caught():
    m = np.zeros((40, 360, 640), np.float32)
    m[:, 40:320, 120:520] = 1
    dead, alive = (measure.cloth_life(robe_film(f), m)["folds"] for f in (0.0, 1.0))
    assert alive > 2 * dead, (dead, alive)


def test_an_arm_or_a_lamp_makes_no_folds():
    """A robe that was one dead picture had 33 percent of folds with an arm rising before it, 42
    under a lamp that swayed, and lived for 40 pictures in the mean of 120."""
    from living.worker import linen

    n = 26
    dead, life = robe_film(0.0, n), lambda film, mask: measure.cloth_life(film, mask, stride=4)
    g = dict(al=np.zeros((n, 360, 640), np.uint8), hd=np.zeros((n, 360, 640), np.uint8), ar=np.zeros((n, 360, 640), np.uint8), pm=np.zeros((n, 360, 640), np.uint8))
    g["al"][:, 40:320, 120:520] = 255
    robe = linen(g)
    plain, alive = life(dead, robe), life(robe_film(1.0, n), robe)
    assert plain["folds"] < 12 and alive["folds"] > 32 and alive["lowest"] > 32, (plain, alive)
    arm = dead.copy()
    for i in range(n):
        y = 320 - 9 * i
        arm[i, max(0, y):320, 300:360], g["ar"][i, max(0, y):320, 300:360], g["pm"][i, max(0, y):max(0, y) + 40, 300:360] = (200, 150, 120), 255, 255
    assert life(arm, robe)["folds"] > 20 and life(arm, linen(g))["folds"] < 14
    import tempfile
    from living import worker

    with tempfile.TemporaryDirectory() as d:  # and it is this mask that the engine measures with
        assert worker.alive(arm, g, Path(d) / "a.mkv")["cloth"]["folds"] < 14
    assert linen(dict(g, ar=g["ar"] * 0))[5, 285:300, 310:350].max() == 0  # his hand alone is no cloth either
    side = np.linspace(-1, 1, 640)[None, :, None]
    for sway in (lambda i: 1 + 0.25 * np.sin(i / 5), lambda i: 1 + 0.25 * side * np.sin(i / 5)):
        lit = np.stack([(q * sway(i)).clip(0, 255).astype(np.uint8) for i, q in enumerate(dead)])
        assert life(lit, robe)["folds"] < 12
    half = life(np.concatenate([robe_film(1.0, n), dead, dead[:12]]), np.concatenate([robe, robe, robe[:12]]))
    assert half["folds"] > 20 and half["lowest"] < 12, half
    import check

    told = lambda **c: (lambda bad, blind: (check.folds(dict(id="S01", kind="close", cloth=c), bad.append, blind.append), bad, blind)[1:])([], [])
    assert told(moves=20, folds=34.0, lowest=25.0) == ([], [])
    assert "lúc dựng cảnh" in told(moves=20, folds=34.0, lowest=9.0)[0][0] and told(moves=20, folds=12.0, lowest=11.0)[0]
    assert told(moves=20, folds=33.5)[1]  # measured the old way: nobody knows whether that was his arm


def test_slip_is_measured_on_the_floor_one_sees():
    """The way of the camera says that the floor lies still, but the painted carpet creeps."""
    r = np.random.default_rng(8)
    blur = lambda q, s_, a, m: (lambda z: (z / z.std() * a + m).clip(0, 255))(cv2.GaussianBlur(q.astype(np.float32), (0, 0), s_))
    carpet, boot = blur(r.normal(0, 1, (720, 1400)), 3, 25, 110), blur(r.normal(0, 1, (160, 60)), 2.2, 18, 45)
    n, x, y = 13, 640, 500
    film, him = [], np.zeros((720, 1280), np.float32)
    him[y - 160:y, x - 30:x + 30] = 1
    for i in range(n):
        f = cv2.warpAffine(carpet, np.float32([[1, 0, -40 + 0.8 * i], [0, 1, 0]]), (1280, 720), flags=cv2.INTER_CUBIC)
        f[y - 160:y, x - 30:x + 30] = boot
        film.append(np.repeat(f.clip(0, 255).astype(np.uint8)[..., None], 3, 2))
    film, spots, on = np.stack(film), np.full((n, 2), (x, y), float), np.ones(n, bool)
    q = measure.tracked_slip(film, spots, lambda i, j, p: p, on, who=lambda i: him)[0]
    assert abs(q["floor"] - 0.8 * 12 * 512 / 720) < 0.8 and abs(q["px"] - q["floor"]) < 0.8, q
    q = measure.tracked_slip(film, spots, lambda i, j, p: (p[0] + 0.8 * (j - i), p[1]), on, who=lambda i: him)[0]  # told so, it sees the same
    assert abs(q["px"] - 0.8 * 12 * 512 / 720) < 0.8 and q["floor"] < 0.6, q
    q = measure.tracked_slip(film, spots, lambda i, j, p: p, on)[0]
    assert q["floor"] is None if "floor" in q else True  # without his outline it says that it did not look


def test_a_flashing_sash_is_caught():
    f = np.full((40, 90, 160, 3), 12, np.uint8)
    f[:, 40:50, 40:120] = (60, 10, 8)
    m = np.zeros((40, 90, 160), np.float32)
    m[:, 40:50, 40:120] = 1
    assert measure.flashes(f, m) == []
    f[20:22, 40:50, 40:120] = (110, 18, 14)
    assert measure.flashes(f, m) == [20, 21]


def test_a_sash_that_goes_out_like_a_lamp_is_caught():
    import check

    calm = 60 + 8 * np.sin(np.arange(96) / 7.0)
    assert check.blinks(calm) == []
    v5 = np.array([78, 79, 94, 25, 20, 36, 45, 62, 68, 71.0, 71, 68, 64, 61, 59])  # as measured in V5 at 11.0 s
    assert 3 in check.blinks(v5)
    gone = calm.copy()
    gone[40:44] = np.nan  # an arm in front of it is not a fault
    assert check.blinks(gone) == []


def test_half_a_sash_in_shadow_for_two_pictures_is_caught():
    """The arm's shadow lay over half of S04's sash and was gone again two pictures later. One
    figure for all of the sash stayed at 41, 41, 39, 39, 41."""
    import check

    r, n = np.random.default_rng(0), 24
    red = np.float32([1.0, 0.13, 0.10]) * (30 + 60 * np.exp(-np.arange(60) / 9.0) + 0.3 * np.arange(60))[None, :, None]
    film = np.full((n, 176, 320, 3), (22, 28, 40), np.uint8)
    for i in range(n):
        film[i, 80:104, 130:190] = (red * (1 + 0.15 * np.sin(i / 4)) + r.normal(0, 2, (24, 60, 1))).clip(0, 255)
    note = dict(lens=dict(size=[320, 176]), belt=[[130, 80, 190, 104]] * n)
    seen = lambda f: check.blinks(check.sash(f, note))
    assert seen(film) == []

    def dark(a, b, k, when):
        f = film.copy()
        f[when, 80:104, 130 + a:130 + b] = (f[when, 80:104, 130 + a:130 + b] * k).astype(np.uint8)
        return seen(f)

    for a, b, k in ((0, 42, 0.1), (0, 36, 0.0), (0, 30, 0.0), (30, 60, 0.0), (0, 60, 0.6)):
        assert {10, 11} <= set(dark(a, b, k, slice(10, 12))), (a, b, k)
    assert set(range(5, 18)) <= set(dark(0, 42, 0.0, slice(4, 20, 2)))
    assert dark(0, 60, 0.5, slice(12, None)) and dark(30, 60, 0.0, slice(12, None))  # and it does not come back
    f = film.copy()
    f[10:14, 80:104, 120:165] = (60, 75, 95)  # his sleeve goes by: covered is not dark
    assert seen(f) == [] and np.isnan(check.sash(f, note)[10:14, :4]).all()
    v5 = np.array([[166, 88, 52, 20, 10, 8], [156, 88, 43, 18, 12, 8], [33, 137, 83, 28, 13, 10], [12, 25, 27, 22, 18, 14], [10, 15, 18, 18, 18, 14], [12, 18, 23, 33, 46, 22], [12, 20, 29, 40, 56, 30], [13, 22, 32, 50, 73, 72], [12, 20, 34, 54, 76, 85], [13, 22, 37, 55, 80, 90.0]])  # V5 from 11.0 s on
    assert 4 in check.blinks(v5)
    x = np.full((24, 6), 60.0)
    x[10:12, :3] = 38  # half of it by a third, for two pictures
    assert set(check.blinks(x)) >= {10, 11}
    x = np.full((24, 6), 60.0)
    x[12:] = 34  # all of it, by less than half of it would need, and it stays so
    assert check.blinks(x)
    old = 60 * np.exp(0.2 * np.sin(np.arange(24) * 1.9))[:, None]  # the one loose figure of an old note is never at rest
    assert check.blinks(old) and check.blinks(old, **check.LOOSE) == []


def test_the_floor_is_followed_under_a_moving_camera():
    import check

    f, c, s = 1230.0, np.cos(0.2), np.sin(0.2)
    cam = np.array([[0.1 * i, 1.3, -4 + 0.2 * i] for i in range(5)])
    note = dict(lens=dict(f=f, u0=640.0, v0=222.0, turn=[c, s], size=[1280, 704]), camera=cam.tolist())

    def see(p, i):
        x, y, z = np.array(p) - cam[i]
        q = x * s + z * c
        return 640 + f * (x * c - z * s) / q, 222 - f * y / q

    spot = [0.4, 0, 1.5]
    assert np.allclose(check.ground(note, 1280, 704)(1, 4, see(spot, 1)), see(spot, 4), atol=1e-6)
    # The film is the staged picture enlarged to 720 lines, with a strip cut off on either side.
    film = lambda p: check.in_film(p, note, 1280, 720)
    assert np.allclose(film([640, 352]), [640, 360], atol=1.0) and np.allclose(check.ground(note, 1280, 720)(1, 4, film(see(spot, 1))), film(see(spot, 4)), atol=1e-6)


def test_a_late_footstep_is_heard_late():
    import check
    from engine import sound

    r = np.random.default_rng(0)
    x = r.normal(0, 0.002, 3 * sound.SR)
    for at in (0.6, 1.4, 2.2):
        k = sound.step(np.random.default_rng(1))
        x[int(at * sound.SR):int(at * sound.SR) + len(k)] += 0.3 * k
    sr = 16000
    x = np.interp(np.arange(0, 3, 1 / sr), np.arange(len(x)) / sound.SR, x)
    on = check.steps_heard(x, sr, [0.6, 1.4, 2.2])
    late = check.steps_heard(x, sr, [0.5, 1.3, 2.1])
    assert all(abs(q["frames30"]) < 1 and q["clear"] > 3 for q in on), on
    assert all(q["frames30"] > 2 for q in late), late


def test_a_row_of_steps_late_or_missing_is_noticed():
    import check
    from engine import sound

    r, down = np.random.default_rng(0), [0.6, 1.25, 1.9, 2.5, 3.1]
    bed = np.convolve(r.normal(0, 0.02, 4 * sound.SR), np.ones(6) / 6, "same")
    sr = 16000
    small = lambda x: np.interp(np.arange(0, 4, 1 / sr), np.arange(len(x)) / sound.SR, x)
    for late in (0.0, 0.10, 0.25):
        x = bed.copy()
        for t in down:
            k = sound.step(np.random.default_rng(1))
            a = int((t + late) * sound.SR)
            x[a:a + len(k)] += 0.3 * k[: len(x) - a]
        q = check.walk_heard(small(x), sr, down)
        assert q["sure"] > 5.5 and abs(q["frames30"] - 30 * late) < 1, (late, q)
    assert check.walk_heard(small(bed), sr, down)["sure"] < 5.5


def test_the_toe_that_follows_is_not_taken_for_the_heel():
    import check

    sr, r = 16000, np.random.default_rng(0)
    x = r.normal(0, 0.002, 2 * sr)
    for t, much in ((0.8, 0.10), (0.92, 0.16)):  # heel, then the louder ball of the foot
        k = np.exp(-np.arange(800) / 90) * np.sin(np.arange(800) * 0.25)
        x[int(t * sr):int(t * sr) + 800] += much * k
    assert abs(check.steps_heard(x, sr, [0.8])[0]["frames30"]) < 1


def test_what_was_not_seen_is_not_called_good():
    import check
    import tempfile

    keep = check.read, check.hear
    r = np.random.default_rng(0)
    check.read = lambda p, a, n, size=None: r.integers(0, 60, (12 if size else n, 72, 128, 3), np.uint8)  # and 12 pictures after the last shot
    check.hear = lambda p, sr=16000: (r.normal(0, 0.01, sr * 4), sr)
    try:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.mp4"
            shots_ = [dict(id="S01", kind="close", seconds=1.0, key="a", cloth=dict(moves=40, folds=30)), dict(id="S02", kind="close", seconds=1.0, key="b", cloth=dict(moves=20, folds=9)),
                      dict(id="S03", kind="close", seconds=1.0, key="c"), dict(id="S04", kind="walk", seconds=1.0, key="d")]
            f.with_suffix(".qa.json").write_text(json.dumps(dict(shots=shots_)))
            m = check.check(f, Path(d))
    finally:
        check.read, check.hear = keep
    # Two of the figures for cloth are of the old kind, one is bad; no shot has a file of its own here.
    own, after = [q for q in m["blind"] if "tệp gốc" in q or "người đứng hình" in q], [q for q in m["blind"] if "không thuộc cảnh nào" in q]
    assert [q[:3] for q in m["faults"]] == ["S02"] and {q[:3] for q in m["blind"] if q not in own + after} == {"S01", "S03", "S04"} and len(own) == 8 and "12 khung" in after[0], m


def _walked(belt, l, r, sound=None):
    """check.check() on one second of a walk of which only the notes are true. -> its answer"""
    import check
    import tempfile

    n, keep, rnd = 24, (check.read, check.hear), np.random.default_rng(0)
    side = lambda heel, ball, lands: dict(heel_on=heel, ball_on=ball, lands=lands, heel_px=[[60, 160]] * n, ball_px=[[60, 160]] * n)
    note = dict(lens=dict(f=300.0, u0=160.0, v0=60.0, turn=[1.0, 0.0], size=[320, 176]), camera=[[0, 1.3, -4]] * n, belt=belt, l=side(*l), r=side(*r))
    still = cv2.GaussianBlur(rnd.integers(0, 90, (176, 320, 3), np.uint8), (0, 0), 1)
    film = np.stack([np.roll(still, i, 1) for i in range(n)])
    film[:, 80:104, 130:190] = (70, 9, 7)
    check.read = lambda p, a, k, size=None: film[:0] if size else film
    check.hear = lambda p, sr=16000: (rnd.normal(0, 0.01, 3 * sr) if sound is None else sound, sr)
    try:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.mp4"
            (Path(d) / "shots").mkdir()
            (Path(d) / "shots" / "d.feet.json").write_text(json.dumps(note))
            f.with_suffix(".qa.json").write_text(json.dumps(dict(shots=[dict(id="S04", kind="walk", seconds=1.0, key="d")])))
            return check.check(f, Path(d))
    finally:
        check.read, check.hear = keep


def test_what_was_not_looked_at_is_named():
    """A sash behind an arm for 11 of 24 pictures, a walk without one contact, two steps: none of it
    was said, or for a wrong reason ("no footsteps heard", with both loud and in time)."""
    from engine import sound

    sees, off, on = [[130, 80, 190, 104]] * 24, [False] * 24, [True] * 24
    says = lambda m, *words: any(all(w in q for w in words) for q in m["blind"])
    x = np.random.default_rng(1).normal(0, 0.002, 3 * sound.SR)
    for t in (0.25, 0.75):
        k = sound.step(np.random.default_rng(1))
        x[int(t * sound.SR):int(t * sound.SR) + len(k)] += 0.3 * k
    x = np.interp(np.arange(0, 3, 1 / 16000), np.arange(len(x)) / sound.SR, x)
    m = _walked(sees, (on, on, [0.25]), (off, off, [0.75]), x)
    assert not says(m, "đai lưng") and says(m, "2 bước", "quá ít") and not says(m, "không nghe r"), m["blind"]
    assert says(m, "chân phải", "không có lần chạm") and not says(m, "chân trái", "không có lần chạm")
    m = _walked(sees[:13] + [[400, 80, 460, 104]] * 11, (off, off, []), (off, off, []))
    assert says(m, "đai lưng", "11/24", "13–23") and says(m, "tiếng chân", "không có lần đặt") and says(m, "chân trái", "không có lần chạm") and says(m, "chân phải", "không có lần chạm"), m["blind"]
    two = [i in (5, 6, 14, 15) for i in range(24)]
    m = _walked(sees, (two, two, []), (two, off, []))
    assert says(m, "chân trái", "5–6, 14–15", "quá ngắn") and not says(m, "chân trái", "lăn") and says(m, "chân phải", "5–6, 14–15", "lăn"), m["blind"]


def test_the_check_ends_with_a_code_and_says_what_it_does_not_look_for():
    import check
    import contextlib
    import io
    import tempfile

    keep, out = check.check, io.StringIO()
    try:
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            f = Path(d) / "a.mp4"
            assert check.main([str(f)]) == 2
            f.write_bytes(b"")
            assert check.main([str(f)]) == 2  # nothing says which shot is where
            for says in ("{}", '{"shots": []}', '{"shots": [{"id": "S0'):
                f.with_suffix(".qa.json").write_text(says)
                assert check.main([str(f)]) == 2, says  # and that is no film without faults
            for faults, blind, code in (([], [], 0), ([], ["S01: nếp vải"], 0), (["S01: hình đứng"], [], 1)):
                check.check = lambda *a: dict(shots=[], faults=faults, blind=blind)
                assert check.main([str(f)]) == code
            try:
                check.main([])
                assert False
            except SystemExit as e:
                assert e.code == 2
    finally:
        check.check = keep
    last = out.getvalue().strip().split("\n")[-1]
    assert "KHÔNG TÌM" in last and "mặt và tay" in last and "nhấp nháy cục bộ" in last, last


def _lean(m):
    from living import gait
    T = gait._tools()
    n = len(m.pos["pelvis"])
    F = np.stack([(m.rot["pelvis"][i] @ T["FWD"]) * [1, 0, 1] for i in range(n)])
    S = np.cross([0, 1, 0], F / np.linalg.norm(F, axis=1, keepdims=True))
    v = m.pos["neck"] - m.pos["pelvis"]
    return np.degrees(np.arctan2((v * S).sum(1), v[:, 1]))


def test_he_stops_upright_and_his_feet_do_not_know():
    from living import gait
    T = gait._tools()
    raw = T["load"]("st-di-rung")
    fixed = gait.upright(raw)
    assert abs(_lean(raw)).max() > 6 and abs(_lean(fixed)).max() < 3.6
    for s in "lr":
        assert abs(raw.pos[s + "-ankle"] - fixed.pos[s + "-ankle"]).max() < 1e-9
    assert abs(_lean(gait.step_and_stop())).max() < 3.6


def test_the_painter_may_fold_the_cloth_but_not_dye_it():
    from living import close as C
    rng = np.random.default_rng(3)
    w = np.zeros((C.H, C.W), np.float32)
    w[200:700, 300:900] = 1
    own = 1 + 0.35 * np.sin(np.arange(C.H) / 7.0)[:, None, None]  # the photograph's folds run the other way
    navy = np.ones((C.H, C.W, 3), np.float32) * np.float32([0.10, 0.14, 0.24]) * own.astype(np.float32)
    fold = 1 + 0.4 * np.sin(np.arange(C.W) / 9.0)[None, :, None]
    gold = np.float32([0.40, 0.30, 0.16]) * fold * np.ones((C.H, 1, 1), np.float32)
    y = C.dye(gold.astype(np.float32), navy, w)[260:640, 360:840]
    hue = y.mean((0, 1)) / y.mean()
    assert abs(hue - np.float32([0.10, 0.14, 0.24]) / 0.16).max() < 0.12, hue
    his, old = y[..., 1].mean(0), navy[260:640, 360:840, 1].mean(1)
    depth = lambda q: q.std() / q.mean()
    assert depth(his) > 0.7 * depth(old)  # his folds are still there; duller than he paints them, judges called that satin
    assert depth(y[..., 1].mean(1)) < 0.12  # those of the photograph are not
    hole = gold.copy()
    hole[400:460, 500:560] = 0.0
    assert C.dye(hole.astype(np.float32), navy, w)[410:450, 510:550, 2].min() > 0.05  # a dark patch is shade on linen, not a hole in it
    deep = np.float32([0.40, 0.30, 0.16]) * (1 + 0.9 * np.sin(np.arange(C.W) / 9.0)[None, :, None]).clip(0.02) * np.ones((C.H, 1, 1), np.float32)
    assert depth(C.dye(deep.astype(np.float32), navy, w)[260:640, 360:840, 1].mean(0)) < 1.5 * depth(old)  # and linen does not turn into satin


def test_the_painter_works_in_a_window_and_leaves_the_rest():
    import torch

    from living import close as C

    cap = np.full((3, 22, 40), 0.1, np.float32)
    cap[:, 8:20, 4:12] = 0.8
    t, b, l, r = C.window(cap, 0.1)
    assert t <= 6 and b == 22 and l <= 2 and r >= 14 and (b - t) * (r - l) < 0.4 * 22 * 40
    z = torch.randn(1, 48, 3, 44, 80)

    class Painter:
        def sample(self, text, shape, seed, first, guide, strength, steps, cap, log):
            assert tuple(guide.shape[2:]) == tuple(shape) and cap.shape == (shape[0], shape[1] // 2, shape[2] // 2) and first.shape[2] == 1
            return guide + 5

    x = C.sample(Painter(), None, z, z[:, :, :1], cap, 0, (800, 522), lambda *_: None, 0.1)
    on = (x != z).any(1)[0]
    assert on[:, 2 * t:2 * b, 2 * l:2 * r].all() and int(on.sum()) == 3 * 4 * (b - t) * (r - l)


def test_a_frozen_picture_is_caught_and_stillness_is_not():
    film = _stands(20)
    assert measure.stuck(film) == []
    film[10] = film[9]
    assert measure.stuck(film) == [10]


def _stands(n, held=(), size=(180, 320), him=None):
    """A man who only stands, before lamps that flicker a little, under grain that is new in every
    picture. held: pictures in which all of it (or what is in the outline `him`) is as before."""
    r, (h, w) = np.random.default_rng(0), size
    still, out, on = cv2.GaussianBlur(r.integers(0, 255, (h, w), np.uint8), (0, 0), 3).astype(np.float32), [], None
    lamp = np.zeros((h, w), np.float32)
    for y, x in zip(r.integers(0, h // 2, 14), r.integers(0, w, 14)):
        cv2.circle(lamp, (int(x), int(y)), w // 40, 1.0, -1)
    for i in range(n):
        new = still + 25 * lamp * np.sin(i * 1.3) + (0 if him is None else np.roll(still, 2 * i, 1) - still)
        on = new if on is None or i not in held else on if him is None else np.where(him > 0.5, on, new)
        out.append(np.repeat((on + cv2.GaussianBlur(r.normal(0, 1, (h, w)), (0, 0), 0.7) * 4).clip(0, 255).astype(np.uint8)[..., None], 3, 2))
    return np.stack(out)


def test_a_frozen_picture_under_fresh_grain_is_caught():
    """Every picture gets its own grain at the end, so a frozen shot was never the same twice: 0.66
    of a level between two pictures, and the mark was 0.10."""
    assert measure.stuck(_stands(8, held=(4, 5), size=(720, 1280))) == [4, 5]
    him = np.zeros((720, 1280), np.float32)
    him[200:700, 500:760] = 1  # he stops, and the hall goes on
    film = _stands(8, held=(4, 5), size=(720, 1280), him=him)
    assert measure.stuck(film) == [] and measure.stuck(film, lambda i: him) == [4, 5]


def test_a_jerk_of_the_whole_picture_is_caught():
    """Of a picture thrown 40 pixels aside, one out of its place in the row, a jump of all that
    follows, a black and a white one nothing at all was reported."""
    r = np.random.default_rng(0)
    big = cv2.normalize(cv2.GaussianBlur(r.integers(0, 255, (260, 460), np.uint8), (0, 0), 5), None, 10, 160, cv2.NORM_MINMAX)
    at = lambda x: np.repeat(cv2.warpAffine(big, np.float32([[1, 0, -x], [0, 1, -20]]), (320, 180))[..., None], 3, 2)
    way = 20 + 8 * np.sin(np.arange(30) / 9.0) + 0.3 * np.arange(30)  # a hand-held camera pushes in
    film = np.stack([at(x) for x in way])
    calm = dict(odd=[], jump=[], light=[])
    assert measure.leaps(film) == calm
    turn = np.stack([at(x) for x in 20 + 60 * (0.5 - 0.5 * np.cos(np.pi * np.clip((np.arange(30) - 8) / 14.0, 0, 1)))])
    assert measure.leaps(turn) == calm  # quick, but it gathers way and comes to rest

    def with_(i, q):
        f = film.copy()
        f[i] = q
        return measure.leaps(f)

    assert with_(12, at(way[12] + 10)) == dict(calm, odd=[12]) and with_(12, film[0]) == dict(calm, odd=[12])
    assert with_(slice(12, None), np.stack([at(x + 15) for x in way[12:]])) == dict(calm, jump=[12])
    assert with_(slice(12, 14), np.stack([at(x + 10) for x in way[12:14]])) == dict(calm, jump=[12, 14])
    for i in (0, 12, 29):
        assert all(with_(i, q)["light"] == [i] for q in (0, 255)), i


def test_the_painted_hall_moves_as_the_floor_does():
    """A stone on the painted floor has to be where the camera's own geometry puts it, or
    boots that stand still would slide on it."""
    from engine import walk
    from living import hall

    r = np.random.default_rng(2)
    photo = cv2.resize(r.integers(0, 255, (45, 80, 3), np.uint8), (1280, 720), interpolation=cv2.INTER_CUBIC)
    box = walk.Set3D(photo, 400, 615)
    eye, at, yaw, f = (640, 222), np.array([0.5, 1.3, 0.97]), -13.0, 1230.0
    view = box.view(at, yaw, f, (1280, 704), eye).clip(0, 1)
    for k in (1.0, 1.5):  # also when the still is painted larger than the view
        im = cv2.resize(view, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        p = hall.Painted(box, im, at, yaw, f, eye)
        assert abs(p.view(at, yaw, f, (1280, 704), eye)[40:-40, 40:-40] - view[40:-40, 40:-40]).mean() < 0.01

    def seen(q, cam):  # a point of the world in the picture of that camera
        c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
        d = np.asarray(q) - cam
        z = d[0] * s + d[2] * c
        return np.array([eye[0] + f * (d[0] * c - d[2] * s) / z, eye[1] - f * d[1] / z])

    stone, im = np.array([-0.9, 0.0, 6.4]), np.zeros((704, 1280, 3), np.float32)
    u, v = seen(stone, at)
    cv2.circle(im, (int(round(u)), int(round(v))), 5, (1, 1, 1), -1, cv2.LINE_AA)
    p = hall.Painted(box, im, at, yaw, f, eye)
    p.place.im = p.place.im * 0
    for step in (0.4, 1.2):
        cam = at + [0.03, 0.01, step]
        y, x = np.nonzero(p.view(cam, yaw, f, (1280, 704), eye)[..., 0] > 0.3)
        assert np.linalg.norm([x.mean(), y.mean()] - seen(stone, cam)) < 1.5, step


def test_a_column_stands_and_is_not_laid_out_on_the_floor():
    """Hung flat on the box, a column's foot leaned over as the camera came near. With a
    depth of its own a mark on it stays where geometry puts it, also in the wet floor."""
    from engine import walk
    from living import hall

    box = walk.Set3D(np.zeros((720, 1280, 3), np.uint8), 400, 615)
    eye, at, yaw, f = (640, 222), np.array([0.5, 1.3, 0.97]), -13.0, 1230.0

    def seen(q, cam):
        c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
        d = np.asarray(q, float) - cam
        z = d[0] * s + d[2] * c
        return np.array([eye[0] + f * (d[0] * c - d[2] * s) / z, eye[1] - f * d[1] / z])

    foot, im = [-2.1, 0.5, 7.1], np.zeros((704, 1280, 3), np.float32)
    cv2.circle(im, tuple(int(round(v)) for v in seen(foot, at)), 6, (1, 1, 1), -1, cv2.LINE_AA)
    stands = dict(columns=[[-2.1, 7.1, 0.2, 0.36, 0.85, 9, 75]], runner=[[-0.8, 0], [1.0, 0]])
    cam = at + [0.03, 0.0, 2.0]
    want, back = seen(foot, cam), seen([foot[0], -foot[1], foot[2]], cam)
    miss = {}
    for name, s in (("đứng", stands), ("nằm", None)):
        v = hall.Painted(box, im, at, yaw, f, eye, s).view(cam, yaw, f, (1280, 704), eye)[..., 0]
        y, x = np.nonzero(v > 0.5)
        miss[name] = np.linalg.norm([x.mean(), y.mean()] - want) if len(x) else 1e3
        if s:  # and its reflection hangs straight below, as far down as it is up
            low = v.copy()
            low[: int(seen([foot[0], 0, foot[2]], cam)[1]) + 4] = 0
            low = low - np.median(low, axis=1, keepdims=True)
            y, x = np.unravel_index(cv2.GaussianBlur(low, (0, 0), 6).argmax(), low.shape)
            assert abs(x - back[0]) < 12 and abs(y - back[1]) < 25, (x, y, back)
    assert miss["đứng"] < 1.5 and miss["nằm"] > 6, miss


def test_an_open_mouth_has_teeth_and_is_no_hole():
    from living import close as C

    lum = np.float32([0.3, 0.59, 0.11])
    pts, u = np.zeros((203, 2), np.float32), np.linspace(0, 2 * np.pi, 24, endpoint=False)
    pts[84:108] = np.c_[150 - 50 * np.cos(u), 150 - 24 * np.sin(u)]
    for beard in (False, True):  # a black moustache around it says nothing about the light on his lips
        rgb = np.full((300, 300, 3), (0.62, 0.40, 0.33), np.float32)
        if beard:
            rgb[:156] = 0.03
        y = C.mouth(rgb, pts, 400.0) @ lum
        rows = y[128:174, 140:160].mean(1)
        top, dark = rows[2:13].max(), rows[12:26].min()
        assert top > 1.5 * dark and 0.10 < top < 0.36, (beard, top, dark)  # there, and in the shade of the lip
    pts[84:108, 1] = 150 + 0.3 * (pts[84:108, 1] - 150)  # hardly open: they stay small
    few = C.mouth(np.full((300, 300, 3), (0.62, 0.40, 0.33), np.float32), pts, 400.0) @ lum
    assert few[150, 150] < 0.5


def test_a_short_beard_goes_with_the_chin_in_one_piece():
    """Tufts tracked one by one slid over each other: bent streaks at the far side of his beard."""
    from living import close as C

    pts = np.zeros((203, 2), np.float32)
    pts[:] = (256, 250)
    pts[48:108, 1], pts[108] = 290, (256, 380)
    j = C.Chin(pts)
    yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
    true = np.dstack([-6 + 0.03 * (xx - 256), -10 + 0.02 * (yy - 380)]).astype(np.float32)  # the head turned a little and came nearer
    flow, sure = true.copy(), np.zeros((512, 512, 1), np.float32)
    flow[395:440, 290:345] += np.float32([14, -9])  # one tuft that went its own way
    j.follow(None, flow, sure)
    off = np.linalg.norm(flow - true, axis=2)
    assert off[390:450, 200:350].max() < 2.0, off[390:450, 200:350].max()
    assert off[:300].max() < 1e-6 and sure[420, 256] > 0.9 and sure[200, 256] == 0  # lips and cheeks are left to the network


def test_a_grey_beard_stays_grey_when_he_bows():
    from living import close as C

    a = C.Actor.__new__(C.Actor)
    a.h, a.w, a.face_h, a.chin_y, a.long, a.beard = 400, 400, 200, 200, False, True
    a.p = NS(pts=np.float32([[200, 100], [200, 200]]))
    a.a, a.t = np.ones((400, 400), np.float32), np.zeros((400, 400), np.float32)
    a.t[270:] = 1
    a.rgb = np.full((400, 400, 3), (0.50, 0.34, 0.24), np.float32)
    a.rgb[175:270, 130:270] = (0.30, 0.29, 0.28)
    seen = np.full((400, 400, 3), (0.50, 0.34, 0.24), np.float32)
    seen[215:310, 130:270] = (0.46, 0.36, 0.20)  # bowing: 40 pixels lower, and yellow
    y = a.grizzled(seen, (0.0, 40.0))
    was, now = seen[290, 200], y[290, 200]
    lum = np.float32([0.3, 0.59, 0.11])
    assert (now[0] - now[2]) < 0.25 * (was[0] - was[2]) and abs(now @ lum - was @ lum) < 0.01  # grey again, and as bright as it was
    assert abs(y[:180] - seen[:180]).max() < 1e-6  # his face keeps the colour of skin
    a.long = True
    assert a.grizzled(seen, (0.0, 40.0)) is seen


def test_hair_and_neck_are_his_own_and_no_lamp_shines_through():
    """The painter drew a neck narrower than the headcloth: beside it one saw the lantern behind him."""
    from living import walkshot

    hall = np.full((704, 1280, 3), (0.16, 0.12, 0.09), np.float32)
    hall[150:220, 560:600] = (0.80, 0.62, 0.36)
    plan = np.zeros((1, 704, 1280, 9), np.uint8)
    plan[0, ..., :3] = (hall * 255).round()
    head, cloth = np.zeros((704, 1280), np.uint8), np.zeros((704, 1280), np.uint8)
    cloth[100:160, 580:660], head[100:250, 580:660] = 255, 255
    man = head.copy()
    man[235:640, 500:740] = 255
    plan[0][man > 0] = (28, 34, 60, 255, 0, 0, 0, 0, 0)
    plan[0][head > 0] = (40, 36, 34, 255, 0, 0, 255, 0, 0)
    plan[0][180:215, 645:660] = (190, 140, 110, 255, 0, 0, 255, 0, 0)  # his ear
    plan[0, ..., 8] = cloth
    y, a = hall.copy(), np.zeros((704, 1280), np.float32)
    y[235:640, 500:740], a[235:640, 500:740] = (0.10, 0.13, 0.22), 1
    y[100:160, 580:660], a[100:160, 580:660] = 0.06, 1
    y[160:240, 610:650], a[160:240, 610:650] = 0.10, 1  # the neck as painted
    y[170:200, 664:676], a[170:200, 664:676] = (0.6, 0.4, 0.3), 1  # an ear beside it that he has already
    z, b = next(walkshot.crown([y], [a], plan))
    assert z[165:225, 584:606].max() < 0.25 and b[165:225, 584:606].min() > 0.95  # hair, not the lantern
    assert abs(z[180:195, 666:674] - hall[180:195, 666:674]).mean() < 0.06 and b[180:195, 666:674].max() < 0.15  # one ear is enough
    ear = z[190:205, 649:657].mean((0, 1))
    assert ear[0] > 1.8 * ear[2] and ear @ np.float32([0.3, 0.59, 0.11]) < 0.30  # skin, no brighter than his hands
    assert abs(z[260:] - y[260:]).max() < 1e-6 and (b[262:600, 520:720] > 0.99).all()  # the robe is as painted, shoulders too


def test_where_the_shoulder_begins():
    from living import walkshot

    t, man, me = np.zeros((3, 300, 300), np.float32)
    t[40:180, 120:180] = 1
    man[150:, 40:260], man[40:180, 120:180] = 1, 1
    me[138:, 40:260], me[40:180, 130:170] = 1, 1  # painted a little higher than staged
    line = walkshot.shoulders(me, man, t)
    assert 130 < line[80] < 138 and 121 < line[118] < line[90]  # just above it, and rising to the neck
    assert (line[40:260] < np.where(np.arange(300) < 120, 138, 400)[40:260]).all()  # never into the cloth
    assert abs(line[80] - line[220]) < 1.5


def test_no_brown_ring_under_his_hair():
    from living import walkshot

    got = {}
    robe = lambda take, who, marks, cloth, sash=None, threads=None, hair=None: got.update(sash=sash, threads=threads, hair=hair) or []
    list(walkshot.dyed(robe)(None, None, None, "xanh", "đỏ", "sợi", "tóc"))
    assert got == dict(sash="đỏ", threads="sợi", hair=None)
    src = (HERE / "living" / "walkshot.py").read_text()
    assert "K.robe = dyed(" in src and "K.room, K.robe, K._paint = keep" in src  # put in, and put back


def test_the_shade_in_a_fold_is_not_ink():
    """Lifted off black and held below white, only the steep middle of a soft shadow was left: a
    patch with a cut edge that crept over his skirt. Both judges of round 7 saw it."""
    from living import walkshot

    lum = np.float32([0.3, 0.59, 0.11])
    x = np.arange(400, dtype=np.float32)
    ramp = lambda at, wide: np.clip((x - at) / wide + 0.5, 0, 1)
    shade = 0.36 * (1 - ramp(150, 40) + ramp(260, 3)) + 0.004  # a black fold: one side soft, the other as if cut
    y = np.repeat((shade[None, :, None] * np.float32([0.95, 1.0, 1.1])), 400, 0)
    near = np.full_like(y, 0.10) * np.float32([0.8, 1.0, 1.6])
    robe = np.zeros((400, 400), np.float32)
    robe[50:350, 50:350] = 1
    l = walkshot.wool(y, near, robe) @ lum
    r = l[200]
    assert 0.15 < r[205] / r[80] < 0.60, r[205] / r[80]  # a fold still, and no hole
    assert r[205] > 0.012 and r[80] < 0.30
    wide = lambda q: np.ptp(np.flatnonzero((q - q.min() > 0.1 * np.ptp(q)) & (q - q.min() < 0.9 * np.ptp(q))))
    was = (y @ lum)[200]
    assert wide(r[100:205]) > 0.8 * wide(was[100:205]), (wide(r[100:205]), wide(was[100:205]))  # as soft as he painted it
    assert np.abs(np.diff(r[205:330])).max() < 0.25 * np.ptp(r[205:330]) and np.abs(np.diff(was[205:330])).max() > 0.3 * np.ptp(was[205:330])  # and the cut has a slope
    out = walkshot.wool(y, near, robe)
    assert np.array_equal(out[:40], y[:40]) and np.array_equal(out[:, 370:], y[:, 370:])
    creased = y.copy()
    creased[:, 80:84] *= 0.6
    assert (walkshot.wool(creased, near, robe) @ lum)[200, 82] < 0.93 * r[82]  # small creases stay
    red = np.zeros((400, 400), np.float32)
    assert np.array_equal(walkshot.wool(y, near, red), y)  # no cloth, nothing done


def test_what_is_black_in_his_robe_is_cloth_too():
    """Black has no colour: taken for not-blue it was left out, and stood as holes in the cloth around it."""
    from living import walkshot

    plan = np.zeros((1, 704, 1280, 9), np.uint8)
    plan[0, 100:640, 500:760, 3], plan[0, ..., :3] = 255, (20, 24, 44)
    film = np.full((1, 704, 1280, 3), 70, np.uint8)
    film[0, 380:560, 600:660] = (3, 1, 0)
    y = walkshot.tidy(film, plan, [[0.2, 0.45, 0.5, 0.82]])[0].astype(float)
    assert y[450:500, 620:640].mean() > 5, y[450:500, 620:640].mean()


def test_a_palm_in_the_shade_is_not_dyed_like_cloth():
    """He painted the hand well; dyed with the robe, the shaded palm was a black hole in it."""
    from living import walkshot

    y = np.full((300, 300, 3), (0.10, 0.13, 0.20), np.float32)
    y[100:140, 60:90] = (0.55, 0.36, 0.30)
    y[112:124, 70:79] = (0.055, 0.047, 0.05)  # the palm: hardly a colour left
    y[104:136, 84:85] = (0.30, 0.17, 0.14)  # a line between two fingers
    below = np.zeros((300, 300), np.float32)
    below[60:280] = 1
    z, k = walkshot.tanned(y, below)
    assert k[118, 75, 0] > 0.9 and k[200, 200, 0] == 0 and k[118, 100, 0] < 0.05
    blue = np.full_like(y, (0.02, 0.03, 0.06))
    robe = lambda take, *a: (blue + 0 * q for q in take())  # dyes everything
    skin = [np.zeros((300, 300), np.uint8), (k[..., 0] * 255).astype(np.uint8)]
    a, b = walkshot.dyed(robe, skin)(lambda: iter([z, z]), None, None, None)
    assert np.array_equal(a, blue)  # no hand in this picture
    palm, back = b[118, 75], b[106, 66]
    assert palm[0] > 1.8 * palm[2] and 0.25 < palm.sum() / back.sum() < 0.95, (palm, back)
    assert b[120, 84].sum() < 0.92 * b[120, 87].sum()  # the fingers are still parted
    assert np.allclose(b[200, 200], blue[200, 200])
    assert len(list(walkshot.dyed(robe)(lambda: iter([z]), None, None, None))) == 1


def test_both_hands_have_one_colour():
    from living import walkshot

    y = np.full((300, 300, 3), (0.10, 0.13, 0.20), np.float32)
    y[100:130, 60:84] = (0.40, 0.14, 0.13)  # the left one glowed red
    y[100:130, 200:224] = (0.34, 0.21, 0.15)
    below = np.zeros((300, 300), np.float32)
    below[60:280] = 1
    z, _ = walkshot.tanned(y, below)
    hue = lambda q: q / q.sum()
    assert abs(hue(z[115, 72]) - hue(z[115, 212])).max() < 0.03 and z[115, 72].max() < 0.40
    assert abs(z[200:] - y[200:]).max() < 1e-6
    assert np.array_equal(walkshot.tanned(y, 0 * below)[0], y)


def test_the_end_of_the_sash_does_not_light_up():
    """Coming out from under the sleeve its end was salmon-white for four pictures: too pale to be taken for red."""
    from living import walkshot

    n, h = 24, 704
    g = np.zeros((n, h, 1280, 9), np.uint8)
    g[:, 100:600, 540:740, :3], g[:, 100:600, 540:740, 3] = (20, 28, 45), 255
    g[:, 280:340, 560:720, :3] = (150, 20, 18)
    film = np.full((n, h, 1280, 3), 60, np.uint8)
    film[:, 100:600, 540:740] = (26, 34, 52)
    film[:, 280:340, 560:720] = (110, 22, 20)
    film[10:14, 285:335, 556:576] = (225, 160, 150)
    out = walkshot.steady(film, g, [(0.2, 280 / h, 340 / h, 0.85)] * n).astype(int)
    lit, calm = out[11, 295:325, 562:572].mean((0, 1)), out[11, 295:325, 620:700].mean((0, 1))
    assert lit[0] < 1.75 * calm[0] and lit[2] < 0.45 * lit[0], (lit, calm)
    assert abs(out[:, 400:] - film[:, 400:]).max() == 0
    film[:, 285:335, 556:576] = (110, 22, 20)
    film[:, 285:335, 640:644] = (240, 180, 170)  # a thread of light all through the shot, thinner than what steady() looks at
    out = walkshot.steady(film, g, [(0.2, 280 / h, 340 / h, 0.85)] * n).astype(int)
    thread = out[11, 295:325, 641:643].mean((0, 1))
    assert thread[0] < 2.0 * calm[0] and thread[2] < 0.5 * thread[0], thread


def test_the_hall_between_waist_and_sleeve_is_no_sash():
    """The steps of the throne, pale and warm in that gap, were dyed red: a patch stuck to the end of his sash."""
    from living import walkshot

    n, h = 24, 704
    g = np.zeros((n, h, 1280, 9), np.uint8)
    g[:, 100:600, 540:760, :3], g[:, 100:600, 540:760, 3] = (20, 28, 45), 255  # he was staged with his sleeve over it
    g[:, 280:340, 560:720, :3] = (150, 20, 18)
    film = np.full((n, h, 1280, 3), 60, np.uint8)
    film[:, 100:600, 540:760] = (26, 34, 52)
    film[:, 280:340, 560:700] = (110, 22, 20)
    film[:, 280:340, 702:724] = (170, 150, 110)
    film[:, 310:340, 702:724] = (165, 170, 172)  # and in part grey
    who = np.zeros((n, h, 1280), np.float32)
    who[:, 100:600, 540:760], who[:, 270:350, 701:726] = 1, 0
    marks = [(0.2, 280 / h, 340 / h, 0.85)] * n
    assert abs(walkshot.steady(film, g, marks, who).astype(int)[:, 285:335, 708:720] - film[:, 285:335, 708:720]).max() <= 2
    gap = walkshot.tidy(film, g, marks, who).astype(float)[:, 285:335, 708:720].mean((0, 1, 2))
    assert gap[0] < 1.5 * gap[2] and 12 < gap.mean() < 60, gap  # nor is it paler than the hall beside him, which is 60: it lies in his shade
    src = (HERE / "living" / "walkshot.py").read_text()
    assert "steady(tidy(film, plan, marks, who, skin), plan, marks, who)" in src and "dyed(keep[6], skin)" in src


def test_all_of_his_skirt_is_one_cloth():
    """Its corner, painted wider than it was staged, stayed as pale as paper."""
    from living import walkshot

    h, lum = 704, np.float32([0.3, 0.59, 0.11])
    g = np.zeros((1, h, 1280, 9), np.uint8)
    g[0, 100:600, 560:740, :3], g[0, 100:600, 560:740, 3] = (20, 28, 45), 255
    film = np.full((1, h, 1280, 3), 60, np.uint8)
    film[0, 100:600, 520:740] = (150, 170, 180)
    who = np.zeros((1, h, 1280), np.float32)
    who[0, 100:600, 520:740] = 1
    out = walkshot.tidy(film, g, [(0.2, 0.35, 0.42, 0.86)], who)[0].astype(np.float32)
    inside, corner = out[480:560, 600:700] @ lum, out[480:560, 526:544] @ lum
    assert corner.mean() < 1.35 * inside.mean() and corner.mean() < 0.6 * 165, (corner.mean(), inside.mean())


def test_no_white_sliver_between_two_boots():
    from living import walkshot

    h = 704
    g = np.zeros((1, h, 1280, 9), np.uint8)
    g[0, 100:600, 560:760, :3], g[0, 100:600, 560:760, 3] = (20, 28, 45), 255
    film = np.full((1, h, 1280, 3), 90, np.uint8)
    film[0, 100:600, 560:760] = (26, 34, 52)
    who = np.zeros((1, h, 1280), np.float32)
    who[0, 100:600, 560:760] = 1
    for x in (600, 652, 720):
        film[0, 600:690, x:x + 40], who[0, 600:690, x:x + 40] = 20, 1
    film[0, 604:690, 641:651] = (240, 215, 215)
    out = walkshot.tidy(film, g, [(0.2, 0.35, 0.42, 0.85)], who)[0].astype(int)
    assert out[620:680, 643:649].max() < 90
    assert abs(out[620:680, 700:712] - 90).max() <= 3  # a wider gap shows the carpet as it is


def test_a_hand_his_outline_has_lost_keeps_its_colour():
    from living import walkshot

    h = 704
    g = np.zeros((1, h, 1280, 9), np.uint8)
    g[0, 100:600, 560:760, :3], g[0, 100:600, 560:760, 3] = (20, 28, 45), 255
    film = np.full((1, h, 1280, 3), 60, np.uint8)
    film[0, 100:600, 580:760] = (26, 34, 52)
    film[0, 380:410, 562:578] = film[0, 560:590, 562:578] = (200, 60, 55)  # his hand; and a warm spot of carpet beside his hem
    who = np.zeros((1, h, 1280), np.float32)
    who[0, 100:600, 580:760] = 1
    out = walkshot.tidy(film, g, [(0.2, 0.35, 0.42, 0.85)], who)[0].astype(np.float32)
    hand, floor = out[388:402, 566:574].mean((0, 1)), out[568:582, 566:574].mean((0, 1))
    assert hand[1] / hand[0] > 0.5 and abs(floor - (200, 60, 55)).max() < 3, (hand, floor)


def test_loose_hair_has_strands_and_comes_after_the_head():
    from living import walkshot

    q, t, cloth = np.full((220, 200, 3), 0.12, np.float32), np.zeros((220, 200), np.float32), np.zeros((220, 200), np.float32)
    cloth[30:80, 70:130] = 1
    t[30:180, 70:130] = 1
    q0, t0, s0 = walkshot.combed(q, t, cloth, 0.0)
    assert s0[90:160, 75:125].std(1).mean() > 0.4  # across the hair
    assert np.abs(np.diff(s0[90:160, 75:125], axis=0)).mean() < 0.4 * np.abs(np.diff(s0[90:160, 75:125], axis=1)).mean()  # and it hangs
    assert np.array_equal(t0[:80], t[:80]) and len({int(np.flatnonzero(c > 0.5).max()) for c in t0[:, 75:125].T}) > 4  # no cut edge
    # the same strands wherever his head is, or they glitter
    go = lambda z: np.roll(z, 9, 1)
    _, _, s1 = walkshot.combed(go(q), go(t), go(cloth), 0.0)
    assert abs(s1[90:160, 84:134] - s0[90:160, 75:125]).max() < 0.05
    _, t2, _ = walkshot.combed(q, t, cloth, 5.0)
    middle = lambda z, y: np.flatnonzero(z[y] > 0.5).mean()
    assert middle(t2, 150) - middle(t0, 150) > 2 and abs(middle(t2, 84) - middle(t0, 84)) < 0.5
    n = 48
    plan = np.zeros((n, 120, 400, 9), np.uint8)
    for i in range(n):
        x = 180 + round(16 * np.sin(2 * np.pi * i / 24))
        plan[i, 20:60, x:x + 60, 8] = 255
    lag = walkshot.sway(plan)
    assert 1 < abs(lag[12:]).max() <= 6 and abs(np.diff(lag)).max() < 3
    plan[:] = plan[:1]
    assert abs(walkshot.sway(plan)).max() < 1e-6


def test_the_beard_ends_where_the_chin_has_gone():
    """A grey strip of the still's backdrop went along at the edge of his beard."""
    import types

    from living import close

    a = np.zeros((400, 400), np.float32)
    a[50:330, 100:260] = 1
    al = a.copy()
    al[:, 260:270] = al[:, 250:251]
    him = types.SimpleNamespace(long=False, beard=True, ahead=1.0, face_h=200.0, h=400, w=400, a=a, chin_y=320.0, p=types.SimpleNamespace(pts=np.float32([[200, 100], [220, 320]])))
    back = close.Actor.shorn(him, al, (-10.0, 0.0))
    assert np.flatnonzero(back[310] > 0.5).max() in (249, 250) and np.flatnonzero(back[150] > 0.5).max() == 269  # at the chin; not at the cheek
    assert abs(np.diff(back[60:325].sum(1))).max() < 1.5  # no step in his cheek
    assert np.array_equal(back[:, :200], al[:, :200])
    assert np.array_equal(close.Actor.shorn(him, al, (10.0, 0.0)), al)
    him.long = True
    assert np.array_equal(close.Actor.shorn(him, al, (-10.0, 0.0)), al)


def test_the_wisps_under_his_bun_lie_in_its_shade():
    from living import close

    c = np.full((10, 10, 3), (0.60, 0.50, 0.20), np.float32)
    one = lambda b, l: close.shaded(c, np.full((10, 10), b, np.float32), np.full((10, 10), l, np.float32))[5, 5]
    wisp = one(0.8, 0.6)
    assert wisp.max() < 0.33 and wisp[2] / wisp[0] > 0.5
    assert np.allclose(one(0.8, 0.3), c[0, 0]) and np.allclose(one(0.4, 0.6), c[0, 0])  # his bun and his neck are as they were


def test_he_looks_where_he_walks():
    from living import gait

    m = gait.step_and_stop()
    T = gait._tools()
    way = lambda k: np.degrees(np.unwrap(np.arctan2(*np.stack([r @ T["FWD"] for r in m.rot[k]])[:, [0, 2]].T)))
    off = (way("head") - way("spine-3") + 180) % 360 - 180
    neck = (way("neck") - way("spine-3") + 180) % 360 - 180
    assert abs(off).max() < 22 and abs(off).max() > 1, abs(off).max()  # the recorded man looked 65 degrees aside
    assert abs(neck).max() < 14 and abs(np.diff(way("head"))).max() * m.fps < 160
    raw = T["load"]("st-di-rung")
    fixed = gait.ahead(raw)
    for k in ("pelvis", "spine-3", "l-ankle", "r-hand", "neck"):
        assert abs(raw.pos[k] - fixed.pos[k]).max() < 1e-9, k


class _Brush:
    """Stands for the painter: notes what it was given, and gives it back a little changed."""

    asked, stop = [], None

    def __init__(self, models):
        pass

    def sample(self, text, shape, seed, first=None, guide=None, strength=1.0, steps=None, cap=None, log=print):
        if len(_Brush.asked) == _Brush.stop:
            raise KeyboardInterrupt
        _Brush.asked.append(dict(shape=tuple(shape), first=first, guide=guide.clone(), cap=cap))
        x = guide + 0.25
        if first is not None:
            x[:, :, :1] = first
        return x


def test_the_second_painting_goes_on_from_the_first():
    import tempfile

    import torch

    from living import walkshot

    z = torch.zeros(1, 48, 39, 4, 6)
    z[:, 0] = torch.arange(39.0)[None, :, None, None]  # something moves through the staging
    z[:, 1] = 7.0  # and something stands still
    man = np.zeros((39, 2, 3), bool)
    man[:, 0] = True
    with tempfile.TemporaryDirectory() as d:
        kept = Path(d) / "a.pt"
        np.save(Path(d) / "t.npy", np.zeros(3))
        sp = dict(models=None, text=Path(d) / "t.npy", seed=1, strength=0.8, paint_steps=(1,))
        video = type("V", (), dict(Painter=_Brush))
        _Brush.asked, _Brush.stop = [], 1
        try:
            walkshot.painted(sp, video, z, kept, man=man)
            raise AssertionError("it did not stop")
        except KeyboardInterrupt:
            pass
        _Brush.stop = None
        walkshot.painted(sp, video, z, kept, man=man)
        one, two = _Brush.asked  # the first go, done before the machine stopped, was not done again
        x = torch.load(kept)
        assert sorted(q.name for q in Path(d).iterdir()) == ["a.pt", "t.npy"]
    assert one["shape"] == (31, 4, 6) and two["shape"] == (9, 4, 6) and x.shape == z.shape
    assert one["first"] is None and one["cap"] is None and torch.equal(one["guide"], z[:, :, :31])
    last = z[:, :, 30:31] + 0.25
    assert torch.equal(two["first"], last) and torch.equal(two["guide"][:, :, :1], last)
    assert torch.allclose(two["guide"][:, 1], torch.tensor(7.25))  # the hall as he painted it, not as it was staged
    assert torch.allclose(two["guide"][:, 0, :, 0, 0], torch.arange(30.0, 39.0) + 0.25)  # and the man goes on walking
    assert two["cap"].shape == (9, 2, 3) and (two["cap"][:, 1] < 0.2).all()
    assert two["cap"][0, 0, 0] < 0.2 and (np.diff(two["cap"][:, 0, 0]) >= 0).all() and (two["cap"][-1, 0] > 0.25).all()  # he goes away faster and faster
    walks, stands = torch.zeros(1, 48, 39, 4, 6), torch.zeros(1, 48, 39, 4, 6)
    walks[:, :, 31:], stands[:, :, 31:] = 0.33, 0.08
    assert (walkshot.freedom(walks, 30, man)[1:] == 1).all() and not walkshot.freedom(stands, 30, man).any()
    with tempfile.TemporaryDirectory() as d:  # who stands is not painted a second time: his legs would grow
        kept = Path(d) / "b.pt"
        np.save(Path(d) / "t.npy", np.zeros(3))
        _Brush.asked = []
        walkshot.painted(dict(sp, text=Path(d) / "t.npy"), video, stands, kept, man=man)
        x = torch.load(kept)
    assert len(_Brush.asked) == 1 and x.shape == stands.shape
    assert torch.allclose(x[:, :, 31:], torch.tensor(0.33)) and torch.allclose(x[:, :, 30], torch.tensor(0.25))


def test_where_the_man_is_is_told_to_the_painter_in_his_own_fields():
    from living import walkshot

    m = np.zeros((9, 176, 320), np.uint8)
    m[0, 80:88, 40:48] = 255  # field 10, 5
    m[3, 80:88, 200:208] = 255  # in the pictures 1 to 4: the second of his memory
    f = walkshot.tokens(m)
    assert f.shape == (3, 22, 40)
    assert f[0, 10, 5] and f[0].sum() == 9 and f[1, 10, 25] and f[1].sum() == 9 and not f[2].any()


def _two_heads(shift, high=0):
    """A man of 704 x 1280 with a staged head, and the outline of the one the painter made."""
    plan = np.zeros((1, 704, 1280, 9), np.uint8)
    head, body = np.zeros((704, 1280), np.uint8), np.zeros((704, 1280), np.uint8)
    cv2.ellipse(head, (640, 160), (34, 48), 0, 0, 360, 255, -1)
    cv2.ellipse(body, (640, 420), (95, 220), 0, 0, 360, 255, -1)
    plan[0, ..., 3], plan[0, ..., 6] = np.maximum(head, body), head
    his = body.copy()
    cv2.ellipse(his, (640 + shift, 160 - high), (36, 50), 0, 0, 360, 255, -1)
    return (cv2.resize(his, (640, 352), interpolation=cv2.INTER_AREA) / 255).astype(np.float32)[None], plan


def test_a_second_head_is_seen():
    import check
    from living import walkshot

    one = lambda *a: float(walkshot.second_head(*_two_heads(*a))[0])
    assert one(0) < 0.03 and one(4, 4) < 0.05
    assert one(45) > 0.20 and one(-45) > 0.20 and one(30, 45) > 0.20
    said = lambda q: (lambda bad, blind: (check.heads(dict(id="T"), q, bad.append, blind.append), bad, blind))([], [])
    assert said(dict(second_head=[0.05, 0.09, 0.0]))[1:] == ([], [])
    assert said(dict(second_head=[0.05, 0.24, 0.0]))[1] == []  # one picture is noise of the outline
    assert len(said(dict(second_head=[0.21, 0.24, 0.0]))[1]) == 1
    assert len(said({})[2]) == 1  # not measured is said


def _before_a_tripod(n=24):
    """A man of whom the painter put the head 24 right and 32 up of the staged one, before a hall with
    stripes; he walks 90 pixels to the right, so that what is behind him is to be seen."""
    hall = np.zeros((704, 1280, 3), np.uint8) + np.uint8([90, 30, 20])
    hall[:, ::32] = hall[:, 1::32] = [200, 160, 60]
    film, who, plan = np.repeat(hall[None], n, 0), np.zeros((n, 352, 640), np.float32), np.zeros((n, 704, 1280, 9), np.uint8)
    plan[..., :3] = 60  # the staged hall looks otherwise
    for i in range(n):
        x = 560 + round(90 * i / (n - 1))
        head, body, his = (np.zeros((704, 1280), np.uint8) for _ in range(3))
        cv2.ellipse(head, (x, 190), (30, 46), 0, 0, 360, 255, -1)
        cv2.ellipse(body, (x, 440), (90, 220), 0, 0, 360, 255, -1)
        cv2.ellipse(his, (x + 24, 190 - 32), (30, 46), 0, 0, 360, 255, -1)
        cv2.ellipse(his, (x + 24, 440 - 32), (90, 220), 0, 0, 360, 255, -1)
        plan[i, ..., 3], plan[i, ..., 6], plan[i, ..., 8] = np.maximum(head, body), head, head
        plan[i][head > 0, :3] = [20, 40, 220]  # his own head is blue, to be found again
        film[i][his > 0] = [25, 25, 30]
        who[i] = cv2.resize(his, (640, 352), interpolation=cv2.INTER_AREA) / 255
    return hall, film, who, plan, [[0.31, 0.5, 0.55, 0.85]] * n


def test_his_head_goes_where_the_painter_put_it():
    from living import walkshot

    hall, film, who, plan, marks = _before_a_tripod()
    was = plan.copy()
    s = walkshot.Seated(film, who, plan, marks)
    assert len(s) == len(plan) and np.abs(s.at - [24, 32 * -1]).max() <= 4, s.at
    assert walkshot.second_head(who, plan).max() > 0.2 and walkshot.second_head(who, s).max() < 0.05
    g = s[5]
    x = 560 + round(90 * 5 / 23) + 24
    assert g[158, x, 2] > 200 and g[158, x, 8] > 250  # his own head, there
    assert np.abs(g[158, x - 60:x - 40, :3].astype(int) - hall[158, x - 60:x - 40]).max() < 12  # and beside it the hall as painted
    assert g[215:225, x, 2].max() < 100  # and no longer where it was staged
    assert np.array_equal(plan, was)  # the staging itself stays as it is, the other steps read it


def test_the_hall_is_found_behind_him():
    from living import walkshot

    hall, film, who, plan, marks = _before_a_tripod()
    out = walkshot.bare(film, who, 330)
    seen = np.ones((330, 1280), bool)
    seen[:, 540:700] = False
    assert out.shape == (330, 1280, 3) and np.array_equal(out[seen], hall[:330][seen])
    assert np.abs(out[100:200, 540:560].astype(int) - hall[100:200, 540:560]).max() == 0  # he was there at first and went away
    assert out[..., 0].min() > 60  # nowhere is he left in it


def test_boots_do_not_fidget_while_he_waits():
    from living import ground as G

    n, floor = 24, np.random.default_rng(2).integers(60, 120, (704, 1280, 3)).astype(np.uint8)
    film, who = np.repeat(floor[None], n, 0), np.zeros((n, 352, 640), np.float32)
    for i in range(n):
        a = np.zeros((704, 1280), np.uint8)
        a[300:572, 560:720] = 255  # his robe
        turn = max(0, 12 - i)  # the right boot turns for half a second
        a[572:650, 590:620] = a[572:650, 660 + turn:690 + turn] = 255
        film[i][a > 0] = 30
        who[i] = cv2.resize(a, (640, 352), interpolation=cv2.INTER_AREA) / 255
    was = film.copy()
    foot = lambda b: dict(heel_on=[1] * b + [0] * (n - b), ball_on=[1] * n)
    assert G.stands(film, who, dict(l=foot(20), r=foot(18)), [560] * n) == 14
    assert all(np.array_equal(film[i][600:], was[14][600:]) for i in range(15))
    assert np.array_equal(film[3][:565], was[3][:565]) and np.array_equal(film[15:], was[15:])  # robe and all that follows stay
    assert np.abs(who[2][300:] - who[14][300:]).max() < 1e-6
    film = was.copy()
    assert G.stands(film, who, dict(l=foot(5), r=foot(18)), [560] * n) == 0 and np.array_equal(film, was)  # he sets off at once


def test_a_boot_that_leaves_the_floor_does_not_slide():
    from living import ground as G

    q = np.zeros((20, 2))
    assert G.off_the_floor(q, 5, 25) == []
    q[17:, 1] = 6, 11, 16  # painted higher and higher at the end: he lifts the heel
    assert G.off_the_floor(q, 5, 25) == [22, 23, 24]
    q[:2, 1] = 9, 6
    assert G.off_the_floor(q, 5, 25) == [5, 6, 22, 23, 24]
    q = np.zeros((20, 2))
    q[15:, 0] = 12  # to the side: that is a slide, and it is held
    q[8:10, 1] = 9  # and what comes back in the middle of a stand is one too
    assert G.off_the_floor(q, 5, 25) == []
    assert G.off_the_floor(np.full((6, 2), 9.0), 0, 6) == []


def test_boots_outside_the_picture_are_missed():
    import tempfile

    import check

    who = np.zeros((6, 85, 640), np.uint8)
    who[:, 20:60, 300:330] = 255
    walks, stands = [[0.1 * i, 1.3, 0.2 * i] for i in range(6)], [[0.1, 1.3, 0.2]] * 6

    def said(low, camera):
        with tempfile.TemporaryDirectory() as d:
            np.savez(Path(d) / "a.npz", who=low, top=267)
            bad, blind = [], []
            cut = check.soles_in(dict(id="T"), dict(camera=camera), Path(d) / "a.npz", bad.append, blind.append)
        return cut, len(bad), len(blind)

    assert said(who, stands) == ([], 0, 0)
    who[1:4, 60:, 300:330] = 255
    assert said(who, stands) == ([1, 2, 3], 1, 0)
    assert said(who, walks) == ([1, 2, 3], 0, 1)
    assert check.soles_in(dict(id="T"), {}, Path("khong-co.npz"), None, None) is None


def main():
    bad = 0
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            try:
                f()
                print("đạt ", k)
            except Exception as e:  # noqa: BLE001
                bad += 1
                print("LỖI ", k, type(e).__name__, e)
    return bad > 0


if __name__ == "__main__":
    sys.exit(main())
