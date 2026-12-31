"""Kiểm tra nhanh, không cần tải mô hình: python3 motion_v5/tests.py"""

import json
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from engine import act, plan, sound  # noqa: E402

CAST = json.loads((HERE / "cast" / "cast.json").read_text())
SETS = json.loads((HERE / "sets" / "sets.json").read_text())
LEN = lambda text, who, mood: 0.28 * len(text.split())  # stands in for the real voice


def shots(path):
    return plan.direct(plan.read(path), CAST, SETS, LEN)


def test_one_film_from_three_formats():
    import openpyxl

    a, b = shots(HERE / "scripts" / "hung-dao-15s.json"), shots(HERE / "scripts" / "hung-dao-15s.txt")
    wb = openpyxl.Workbook()
    for r in (["Cảnh", "Nhân vật", "Thoại", "Hành động", "Cảm xúc", "Giây"], ["Đại điện", "Lão thần", "Bẩm Quốc công, thế giặc mạnh lắm.", None, "lo lắng", 3],
              ["Đại điện", "Hưng Đạo", None, "cúi đầu suy nghĩ rồi ngẩng mặt", "suy tư", 3], ["Đại điện", "Hưng Đạo", "Giặc mạnh, nhưng lòng dân ta mạnh hơn.", None, "cương quyết", 5],
              ["Đại điện", "Hưng Đạo", None, "quay lưng bước đi trong đại điện", None, 4]):
        wb.active.append(r)
    with tempfile.TemporaryDirectory() as d:
        wb.save(Path(d) / "x.xlsx")
        c = shots(Path(d) / "x.xlsx")
    assert a == b == c  # so a film begun from one format is finished from the cache of another
    assert sum(s["frames"] for s in a) == 360 and [s["kind"] for s in a] == ["close", "close", "close", "walk"]


def test_changing_a_line_leaves_other_shots_alone():
    s = plan.read(HERE / "scripts" / "hung-dao-15s.json")
    a = plan.direct(s, CAST, SETS, LEN)
    s["scenes"][0]["shots"][2]["say"] = "Giặc mạnh, nhưng quân dân ta một lòng."
    b = plan.direct(s, CAST, SETS, LEN)
    assert [x == y for x, y in zip(a, b)] == [True, True, False, True]


def test_unknown_character_is_reported():
    s = plan.read(HERE / "scripts" / "hung-dao-15s.json")
    s["scenes"][0]["shots"][0]["who"] = "Thủy Tinh"
    try:
        plan.direct(s, CAST, SETS, LEN)
    except SystemExit as e:
        assert "Thủy Tinh" in str(e) and "Hưng Đạo" in str(e)
    else:
        raise AssertionError("nhân vật lạ phải bị báo")


def test_only_the_faulty_shot_is_made_again():
    from types import SimpleNamespace

    import studio

    made = []

    class Worker:  # stands in for the real one: the second shot fails on its first take
        returncode = 0

        def __init__(self, cmd, **_):
            s = json.loads(Path(cmd[-1]).read_text())
            Path(s["out"]).touch()
            Path(s["out"]).with_suffix(".json").write_text(json.dumps(dict(faults=["nhấp nháy"] if s["id"] == "S02" and s["seed"] < 1000 else [])))
            made.append(s["id"])

        def poll(self):
            return 0

    real, loud = studio.subprocess.Popen, studio.say
    with tempfile.TemporaryDirectory() as d:
        job = SimpleNamespace(hw=dict(cpu=2, ram_free_gb=7.0), a=SimpleNamespace(jobs=None, retries=1), log=dict(made=[], reused=[]), py="", clock=lambda *_: None)
        shots_ = [dict(id=f"S0{k}", kind="close", frames=1, seed=k, out=f"{d}/{k}.mkv") for k in (1, 2, 3)]
        studio.subprocess.Popen, studio.say = Worker, lambda *_: None
        try:
            studio.Studio.render(job, shots_)
            assert made == ["S01", "S02", "S03", "S02"]
            studio.Studio.render(job, shots_)  # and a second run finds everything done
            assert len(made) == 4 and len(job.log["reused"]) == 3
        finally:
            studio.subprocess.Popen, studio.say = real, loud


def test_long_speech_cuts_to_the_listener():
    long = " ".join(["Quân ta giữ vững lòng, chờ con nước rút."] * 5)
    s = dict(title="t", scenes=[dict(set="Đại điện", shots=[dict(who="Lão thần", say="Bẩm."), dict(who="Hưng Đạo", say=long, mood="uy nghiêm")])])
    q = plan.direct(s, CAST, SETS, LEN)
    assert [x["who"] for x in q] == ["lao-than", "hung-dao", "lao-than", "hung-dao"] and q[2]["hears"] == long


def test_two_people_look_at_each_other_and_sizes_change():
    q = [s for s in shots(HERE / "scripts" / "hung-dao-15s.json") if s["kind"] == "close"]
    face = {s["who"]: s["facing"] for s in q}
    assert face["hung-dao"] == -face["lao-than"]
    for a, b in zip(q, q[1:]):
        assert a["who"] != b["who"] or a["size"] != b["size"]


def test_vowels_are_snapped_to_where_the_mouth_opens():
    sr, r = 16000, np.random.default_rng(0)
    t = np.arange(sr) / sr
    x = 0.004 * r.normal(0, 1, sr) + np.sin(2 * np.pi * 180 * t) * 0.05
    on = (t > 0.30) & (t < 0.55)
    x[on] += sum(np.sin(2 * np.pi * f * t[on]) for f in (700, 1200, 2500)) * 0.2
    out = act.snap([[0.0, "_"], [0.12, "m"], [0.36, "a"], [0.50, "N"], [0.9, "_"]], x, sr)
    assert abs(out[2][0] - 0.30) < 0.02 and abs(out[3][0] - 0.55) < 0.02


def test_eyes_move_before_the_head_and_blinks_are_uneven():
    n = 24 * 12
    play = lambda to: act.perform(dict(mood="bình thản", beats=dict(yaw=[(0, 0), (4, 0), (4.6, to), (12, to)]), energy=0.0), n, None, None, 3)
    a, b = play(20), play(0)  # same small eye jumps in both, so the difference is the turn alone
    eye, head = np.abs(a["ctl"]["gaze_x"] - b["ctl"]["gaze_x"]), np.abs(a["perf"]["yaw"] - b["perf"]["yaw"])
    assert np.argmax(eye > 0.5 * eye.max()) + 1 < np.argmax(head > 0.5 * head.max())
    gaps = np.diff(act.blinks(24 * 60, 15, seed=1)[1])
    assert gaps.std() / gaps.mean() > 0.2  # a sine or a clock would give 0


def test_walk_is_a_recording_with_planted_feet():
    from engine.walk import Walker

    w = Walker("st-di-rung", 2.0, 24, start=1.0)
    for side in "lr":
        p = w.m.planted[side].astype(bool)
        assert 0.3 < p.mean() < 0.8
    step = np.diff(np.flatnonzero(np.diff(w.m.planted["l"].astype(int)) == 1))
    assert len(step) > 1


def test_a_boot_on_the_floor_stays_where_it_stands():
    from engine.walk import Walker

    w = Walker("st-di-rung", 2.0, 24, start=1.0, stout=1.2)  # a heavier man than the recorded one
    w.frames = [dict(pose=p, body=w.skin(p, {}).astype("f4")) for p in (w.pose(i / 24) for i in range(w.n))]
    w.broaden()
    w.plant()
    for side in "lr":
        ball = np.array([w.boot(f, side, w.PIVOT[side + "-toe"]) for f in w.frames])
        on = w.carrying(side) & (ball[:, 1] < 0.05)
        slip = np.linalg.norm(np.diff(ball[:, [0, 2]], axis=0), axis=1)[on[1:] & on[:-1]]
        assert np.median(slip) < 0.001, slip  # metres from one picture to the next


def test_he_turns_away_before_he_walks():
    from engine.walk import Walker

    a, b = (Walker("st-di-rung", 2.0, 24, start=1.0, turn=t) for t in ((30, 40), None))
    way = lambda w, t, k: np.degrees(np.arctan2(*(w.pose(t)[k][0] @ [0, 0, 1.0])[[0, 2]]))
    assert abs(way(a, 0, "pelvis") - way(b, 0, "pelvis") - 30) < 1 and way(a, 0, "head") - way(b, 0, "head") > 60
    assert abs(way(a, 1.2, "head") - way(b, 1.2, "head")) < 0.1  # and from then on it is the recording alone


def test_the_camera_keeps_its_distance_and_starts_on_a_standing_pose():
    from engine import walk

    at = walk.passing("st-di-rung", 0.83)
    w = walk.Walker("st-di-rung", 4.0, 24, start=at)
    foot = lambda s: (lambda r, o: r @ w.PIVOT[s + "-ankle"] + o)(*w.pose(0)[s + "-ankle"])
    assert abs(foot("l")[2] - foot("r")[2]) < 0.06  # feet side by side, like the still
    cam = walk.camera(w, 4.05, 4.2)
    hips = np.array([(lambda r, o: r @ w.PIVOT["pelvis"] + o)(*w.pose(i / 24)["pelvis"]) for i in range(w.n)])
    gap = hips[:, 2] - cam[:, 2]
    assert 3.9 < gap.min() and gap.max() < 4.4


def test_a_shot_never_outlasts_its_recording():
    from clips import load

    q = plan.direct(dict(title="t", scenes=[dict(set="Đại điện", shots=[dict(who="Hưng Đạo", do="chạy", seconds=9), dict(who="Hưng Đạo", do="bước đi", seconds=4)])]), CAST, SETS, LEN)
    assert q[0]["seconds"] < 3 and "note" in q[0] and q[1]["seconds"] == 4 and "note" not in q[1]
    for s in q:
        assert s["clip_start"] + s["seconds"] < load(s["clip"]).seconds


def test_painted_light_and_robe_are_led_back():
    from engine import worker

    r = np.random.default_rng(1)
    guide = (r.random((8, 64, 96, 3)) * 90 + 10).astype(np.uint8)
    film = np.clip(guide * 1.9 + 25, 0, 255).astype(np.uint8)
    out = np.stack(list(worker.match(film, guide))) * 255
    assert abs(out.mean() - guide.mean()) < 0.8 * abs(film.mean() - guide.mean())
    want, film = np.float32([0.085, 0.115, 0.170]), []
    for i in range(16):  # a robe that the painter makes lighter and lighter, with a red sash across
        y = np.tile(want * (1.2 + 0.1 * i), (64, 96, 1)).astype(np.float32)
        y[28:36] = (0.45, 0.06, 0.05)
        film.append(y)
    got = list(worker.robe(lambda: iter(film), np.ones((16, 32, 48), np.float32), [[-0.1, 0.44, 0.56, 1.2]] * 16, want))
    drift = [abs(q[10, 40].mean() - want.mean()) for q in got[4:12]]
    assert max(drift) < 0.012 and all(np.allclose(q[32, 40], (0.45, 0.06, 0.05), atol=0.01) for q in got)


def test_the_sash_is_red_and_the_hands_are_not():
    from engine import worker

    y = np.tile(np.float32([0.05, 0.07, 0.10]), (100, 100, 1))
    y[40:50] = (0.6, 0.05, 0.10)  # sash, painted too bright
    y[70:78, 10:18] = (0.5, 0.10, 0.10)  # a hand, painted red
    y[92:] = (0.05, 0.07, 0.09)  # boots
    got = list(worker.robe(lambda: iter([y] * 12), np.ones((12, 50, 50), np.float32), [[0.1, 0.40, 0.50, 0.90]] * 12, (0.048, 0.070, 0.106), (0.155, 0.037, 0.024)))[6]
    ratio = lambda c: c[0] / c[1]
    assert ratio(got[45, 50]) > 3.5 and got[45, 50, 0] < 0.3  # cloth: dark and red
    assert ratio(got[74, 14]) < 2.0  # skin: tan
    assert np.ptp(got[97, 50]) < 0.01 < np.ptp(got[65, 50])  # boots black, robe navy


def test_only_the_head_is_held_back():
    from engine import video

    m = np.zeros((5, 704, 1280), np.uint8)
    m[:, 100:200, 600:680] = 255
    t = video.tokens(m)
    assert t.shape == (2, 22, 40) and t[:, 3:6, 19:21].all() and t.sum() < 2 * 20


def test_back_view_is_measured_from_its_outline():
    from PIL import Image

    from engine.cutout import back_marks

    b = CAST["hung-dao"]["plates"]["back"]
    m = back_marks(np.asarray(Image.open(HERE / "cast" / f"{b['file']}.webp"))[..., 3] / 255)
    assert plan.whole(b)  # down to his boots, so the camera can follow at a distance
    assert abs(m["ppm"] / b["ppm"] - 1) < 0.1 and np.hypot(*np.subtract(m["collar"], b["collar"])) < 0.08 * b["ppm"]


def test_sound_is_in_sync_and_not_clipped():
    sr = 48000
    v = np.zeros(sr)
    v[: sr // 2] = np.sin(np.arange(sr // 2) * 0.05) * 0.3
    x = sound.mix(4.0, [(v, sr, 1.0, 0.5, 0.3)], [(2.5, "l", 1.0)], None, [], music=False)
    assert abs(len(x) / sr - 4.0) < 0.05 and np.abs(x).max() < 1.0
    m = np.abs(x if x.ndim == 1 else x.mean(1))
    assert m[int(1.05 * sr):int(1.4 * sr)].mean() > 3 * m[int(0.3 * sr):int(0.9 * sr)].mean()


if __name__ == "__main__":
    bad = 0
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            try:
                f()
                print("đạt ", k)
            except Exception as e:  # noqa: BLE001
                bad += 1
                print("LỖI ", k, type(e).__name__, e)
    sys.exit(bad > 0)
