"""Script in, shot list out. Reads JSON, TXT or XLSX, casts the characters,
finds the set, and directs: who is on screen, how close, which way they look,
when the eyes drop, when to cut to the listener."""

import json
import re
import unicodedata
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
MOOD_WORDS = {
    "lo lắng": ("lo", "sợ", "hoảng", "run"), "suy tư": ("suy", "nghĩ", "trầm ngâm", "đăm chiêu"), "buồn": ("buồn", "đau", "khóc", "tiếc", "thương"),
    "tức giận": ("giận", "quát", "thét", "căm", "phẫn"), "cương quyết": ("quyết", "dứt khoát", "kiên", "thề", "đanh"),
    "uy nghiêm": ("uy", "nghiêm", "trang trọng", "lệnh"), "bình thản": ("bình", "thản", "nhẹ", "cười"),
}
# action words -> how it is staged; walking actions name a V4 recording and how much of it can be used, in seconds
CALM = dict(clip="st-di-rung", clip_start=1.0, longest=5.9, pace="walks from the camera with calm, heavy steps")
WALKS = (("chạy", dict(clip="100s-chay-3", clip_start=0.2, longest=2.4, pace="runs from the camera")), ("đi nhanh", dict(clip="100s-di-nhanh", clip_start=0.2, longest=2.4, pace="strides quickly from the camera")),
         ("bước", CALM), ("đi", CALM))


def whole(back):
    """Does an actor's back view reach down to his boots?"""
    from PIL import Image

    return (Image.open(HERE / "cast" / f"{back['file']}.webp").height - back["collar"][1]) / back["ppm"] > 1.3


def fold(s):
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9 ]", " ", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip()


def _find(table, name, what):
    f = fold(name)
    best = None
    for k, v in table.items():
        for n in (k.replace("-", " "), v["name"], *v.get("aliases", ())):
            q = fold(n)
            if q == f:
                return k
            if q and (q in f or f in q) and (best is None or len(q) > best[0]):
                best = (len(q), k)
    if best:
        return best[1]
    raise SystemExit(f"Kịch bản nhắc tới {what} chưa có trong kho: “{name}”. Đang có: {', '.join(v['name'] for v in table.values())}.")


def mood_of(text, default="bình thản"):
    f = " " + str(text or "").lower() + " "
    if text in MOOD_WORDS:
        return text
    for m, words in MOOD_WORDS.items():
        if any(re.search(rf"(?<!\w){re.escape(w)}", f) for w in words):
            return m
    return default


def _txt(text):
    title, scenes = "", []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        sec = re.search(r"\{\s*([\d.,]+)\s*s?\s*\}", line)
        line = re.sub(r"\{.*?\}", "", line).strip()
        extra = {"seconds": float(sec[1].replace(",", "."))} if sec else {}
        if line.startswith("#"):
            title = title or line.lstrip("# ").strip()
        elif re.match(r"(?i)cảnh\s*[\d]*\s*[:.]", line):
            scenes.append(dict(set=re.split(r"[:.]", line, maxsplit=1)[1].strip(), shots=[]))
        elif line.startswith("["):
            scenes[-1]["shots"].append(dict(do=line.strip("[] "), **extra))
        else:
            m = re.match(r"([^:(]+?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)", line)
            if not m:
                raise SystemExit(f"Không hiểu dòng: “{line}”. Viết “Tên (cảm xúc): lời thoại” hoặc “[hành động]”.")
            scenes[-1]["shots"].append(dict(who=m[1], mood=m[2], say=m[3], **extra))
    return dict(title=title, scenes=scenes)


def _xlsx(path):
    import openpyxl

    rows = [r for r in openpyxl.load_workbook(path, data_only=True).active.iter_rows(values_only=True) if any(c not in (None, "") for c in r)]
    names = {"canh": "set", "boi canh": "set", "nhan vat": "who", "thoai": "say", "loi thoai": "say", "hanh dong": "do", "cam xuc": "mood", "giay": "seconds", "thoi luong": "seconds"}
    head = [names.get(fold(c or ""), None) for c in rows[0]]
    if "set" not in head:
        raise SystemExit("Bảng Excel cần hàng đầu gồm: Cảnh, Nhân vật, Thoại, Hành động, Cảm xúc, Giây.")
    scenes = []
    for r in rows[1:]:
        s = {k: v for k, v in zip(head, r) if k and v not in (None, "")}
        place = s.pop("set", None)
        if place and (not scenes or scenes[-1]["set"] != place):
            scenes.append(dict(set=place, shots=[]))
        scenes[-1]["shots"].append(s)
    return dict(title=Path(path).stem, scenes=scenes)


def read(path):
    p = Path(path)
    if p.suffix.lower() == ".json":
        return json.loads(p.read_text(encoding="utf-8"))
    return _xlsx(p) if p.suffix.lower() in (".xlsx", ".xlsm") else _txt(p.read_text(encoding="utf-8"))


def beats_for(do, mood, n_sec):
    """Written action -> eye, head and brow keys. Yaw and gaze count towards the camera."""
    f, s = str(do or "").lower(), n_sec
    b = dict(yaw=[(0, 0), (s, 1.0)], pitch=[(0, 0), (s, 0)])
    if any(w in f for w in ("suy nghĩ", "suy tư", "cúi đầu", "trầm ngâm")):
        up = "ngẩng" in f or "suy nghĩ" in f
        b["pitch"] = [(0, 1.5), (0.09 * s, 1.5), (0.42 * s, 20), (0.60 * s, 20.5)] + ([(0.88 * s, -1.0), (s, -1.5)] if up else [(s, 19)])
        b["yaw"] = [(0, 0), (0.42 * s, 2.5), (0.60 * s, 2.5)] + ([(0.88 * s, -1), (s, -1)] if up else [(s, 2)])
        b["gaze_y"] = [(0, 0), (0.05 * s, 0), (0.22 * s, -12), (0.56 * s, -12)] + ([(0.72 * s, 2), (s, 1)] if up else [(s, -9)])
        b["lid"] = [(0, 0.0), (0.30 * s, 0.26), (0.56 * s, 0.30)] + ([(0.74 * s, -0.05), (s, 0)] if up else [(s, 0.25)])
        b["brow"] = [(0, 7), (0.12 * s, 7), (0.45 * s, -10), (0.60 * s, -12)] + ([(0.84 * s, 5), (s, 0)] if up else [(s, -8)])
        b["stern"] = [(0, 0), (0.45 * s, 6), (0.62 * s, 7)] + ([(0.88 * s, 5), (s, 4)] if up else [(s, 5)])
        b["smile"] = [(0, 0), (0.45 * s, -0.18), (0.62 * s, -0.20), (0.9 * s, -0.02)]
        # He makes up his mind: a deep breath lifts the chest, then the head comes up.
        b["sigh"] = [(0, 0.8), (0.25 * s, 0.1), (0.50 * s, 0.0), (0.84 * s, 2.2), (s, 1.8)]
    elif "lắc đầu" in f:
        b["yaw"] = [(0, 0), (0.25 * s, -8), (0.45 * s, 5), (0.65 * s, -6), (0.85 * s, 0)]
    elif "gật" in f:
        b["pitch"] = [(0, 0), (0.30 * s, 9), (0.48 * s, 0), (0.62 * s, 5), (0.8 * s, 0)]
    elif "nhìn xuống" in f:
        b["gaze_y"] = [(0, 0), (0.3 * s, -11), (s, -10)]
        b["pitch"] = [(0, 0), (0.4 * s, 8), (s, 8)]
    return b


def talk_beats(mood, a, b, s):
    """Listening before the line, weight on it, stillness after."""
    m = (a + b) / 2
    if mood in ("cương quyết", "uy nghiêm", "tức giận"):
        return dict(yaw=[(0, -2), (a, 0), (m, 3), (b, 1), (s, 0)], pitch=[(0, 3), (max(0.1, a - 0.15), -2), (m, 2.5), (b, -1), (s, 0.5)],
                    gaze_y=[(0, -2), (max(0.1, a - 0.3), 1), (s, 0)], lid=[(0, 0.06), (a, -0.06), (b, -0.03), (s, 0.05)])
    if mood in ("lo lắng", "buồn"):
        return dict(yaw=[(0, -2), (a, 1), (b, 4), (s, 1)], pitch=[(0, 5), (a, -1.5), (m, 3), (b, 0.5), (s, 4)],
                    gaze_x=[(0, 0), (m, 0), (m + 0.35, 6), (b, 5), (min(s, b + 0.4), 0)], gaze_y=[(0, -5), (max(0.08, a - 0.25), 1), (b, 0), (s, -4)],
                    lid=[(0, 0.10), (a, -0.10), (b, 0), (s, 0.08)])
    return dict(yaw=[(0, 0), (s, 2)], pitch=[(0, 1), (a, 0), (b, 1), (s, 1)])


def direct(script, cast, sets, voice_seconds):
    """voice_seconds(text, who, mood) -> length of the spoken line."""
    out, clock = [], 0
    from .act import FPS

    for si, sc in enumerate(script["scenes"]):
        place = _find(sets, sc["set"], "bối cảnh")
        who_of = lambda s: _find(cast, s.get("who") or s.get("do") or "", "nhân vật")
        known = [who_of(s) for s in sc["shots"]]
        # Two people talk across the hall: one on the left looking right, one on
        # the right looking left. The camera never crosses the line between them.
        stage = {w: 1 if k % 2 == 0 else -1 for k, w in enumerate(sorted(set(known), key=list(cast).index))}
        for i, s in enumerate(sc["shots"]):
            who = known[i]
            c = cast[who]
            do = s.get("do")
            for name in (c["name"], *c.get("aliases", ())):  # "Hưng Đạo quay lưng" and who + "quay lưng" are the same shot
                if do and do.lower().startswith(name.lower() + " "):
                    do = do[len(name) + 1:].strip()
            base = dict(set=place, who=who, scene=si, do=do, facing=stage[who])
            if s.get("say"):
                mood = mood_of(s.get("mood"), "bình thản")
                lead = 0.42 if mood in ("lo lắng", "bình thản", "tức giận") else 0.95
                speak = voice_seconds(s["say"], who, mood)
                need = lead + speak + (0.35 if s.get("seconds") else 0.75)
                sec = float(s.get("seconds") or need)
                if sec < speak + 0.45:
                    sec = speak + 0.45
                a = min(lead, max(0.1, sec - speak - 0.30))
                sh = dict(base, kind="close", mood=mood, say=s["say"], voice_at=round(a, 3), voice_len=round(speak, 3))
                others = [k for k in known if k != who]
                if sec > 7.5 and others:  # long speech: look at the person hearing it
                    o = others[-1]
                    cuts = [0, sec * 0.52, sec * 0.52 + 2.0, sec]
                    for j, (u, v) in enumerate(zip(cuts, cuts[1:])):
                        q = dict(sh, voice_at=round(a - u, 3), part=j) if j != 1 else dict(
                            base, who=o, facing=stage[o], kind="close", mood="suy tư" if mood != "tức giận" else "lo lắng",
                            hears=s["say"], hears_who=who, hears_mood=mood, voice_at=round(a - u, 3), voice_len=round(speak, 3), do="nghe")
                        q["seconds"] = v - u
                        out.append(q)
                    continue
                sh["seconds"] = sec
                out.append(sh)
                continue
            f = (do or "").lower()
            walk = next((w for k, w in WALKS if re.search(rf"(?<!\w){k}(?!\w)", f)), None)
            sec = float(s.get("seconds") or (4.0 if walk else 2.6))
            if walk:  # turn: degrees still to go, hips and head, when the back view comes in
                walk = dict(walk)
                most = walk.pop("longest")  # the recording ends there, and nobody freezes in mid-step
                k = min(sec, most)
                look = [(0, 0), (0.45 * k, 0), (0.60 * k, 11), (0.72 * k, 12), (0.88 * k, 1), (k, 0)]  # once he glances aside, as people do
                out.append(dict(base, kind="walk", seconds=k, turn=[14, 24], glance=[(round(a, 2), b) for a, b in look], **walk))
                if sec > most:
                    out[-1]["note"] = f"đoạn ghi hình động tác này chỉ dài {most:g} giây, cảnh rút từ {sec:g} giây"
            else:
                out.append(dict(base, kind="close", mood=mood_of(s.get("mood") or do, "suy tư"), seconds=sec))
    for k, sh in enumerate(out):
        n = round(sh["seconds"] * FPS)
        sh.update(id=f"S{k + 1:02d}", frames=n, seconds=n / FPS, start=clock, seed=zlib.crc32(repr((sh["who"], sh.get("say"), sh.get("hears"), sh.get("do"), sh.get("part"))).encode()) % 90000)
        clock += n
        if sh["kind"] != "close":
            continue
        sec = sh["seconds"]
        sh["beats"] = talk_beats(sh["mood"], sh["voice_at"], sh["voice_at"] + sh["voice_len"], sec) if sh.get("say") else beats_for(sh["do"], sh["mood"], sec)
        # Lines are heard in close-up, silent acting is seen with the body. Two
        # shots of one person in a row always change size, as an editor would.
        sizes = [z for z in ("close", "medium") if z in cast[sh["who"]]["plates"]]
        size = "close" if sh.get("say") or sh.get("hears") else "medium"
        prev = out[k - 1] if k else None
        if prev and prev["who"] == sh["who"] and prev.get("size") == size:
            size = "medium" if size == "close" else "close"
        sh["size"] = size if size in sizes else sizes[0]
        if sh.get("say") and sh["size"] == "close":  # over the shoulder of the one who is spoken to
            near = [q["who"] for q in (*out[max(0, k - 2):k][::-1], *out[k + 1:k + 3]) if q["who"] != sh["who"] and q["scene"] == sh["scene"]]
            if near:
                sh["over"] = near[0]
        left = sh["facing"] > 0
        strong = sh["mood"] in ("cương quyết", "tức giận", "suy tư", "buồn")
        if sh["size"] == "medium":
            sh["framing"], sh["camera"] = dict(face=0.200, x=0.41 if left else 0.59, y=0.300), dict(push=0.045, slide=10 * sh["facing"], rise=-6)  # to the waist: a still hand in the picture would give the still away
        else:
            sh["framing"], sh["camera"] = dict(face=0.41, x=0.405 if left else 0.595, y=0.405), dict(push=0.05 if strong else 0.03, slide=6 * sh["facing"], rise=0)
        after = out[k + 1] if k + 1 < len(out) else None
        if after and after["who"] == sh["who"] and after["kind"] == "walk" and sec - 1.1 > sh.get("voice_at", 0) + sh.get("voice_len", 0):
            # Cut on the movement: eyes, then head, already leaving when the back view comes in.
            b = sh["beats"]
            end = lambda key: b.get(key, [(0, 0)])[-1][1]
            upto = lambda key: [q for q in b.get(key, [(0, 0)]) if q[0] < sec - 1.2]
            b["gaze_x"] = upto("gaze_x") + [(sec - 1.2, end("gaze_x")), (sec - 0.95, -9), (sec - 0.45, -5), (sec, 0)]
            for key, by in (("yaw", -17), ("pitch", 2.5), ("lean", -1.6)):
                b[key] = upto(key) + [(sec - 1.1, end(key)), (sec + 0.05, end(key) + by)]
    return out
