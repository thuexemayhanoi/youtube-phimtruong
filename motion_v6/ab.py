#!/usr/bin/env python3
"""So sánh mù: python3 motion_v6/ab.py cu.mp4 moi.mp4 thu-muc [--seed 7]
Một phim:   python3 motion_v6/ab.py --one phim.mp4 thu-muc   (đọc danh sách cảnh từ phim.qa.json)

Hai phim được nén lại y hệt nhau, chung một đường tiếng, đặt tên A và B theo xúc xắc.
Người chấm chỉ nhận thư mục; tệp dap-an.json nằm ngoài thư mục đó. Mỗi cảnh có thêm bản
chậm 0,25 lần và bảng khung hình cách đều, để xem bằng ba tốc độ như đề bài yêu cầu."""

import argparse
import json
import os
import random
import subprocess
from pathlib import Path

SHOTS = (("S01", 0, 3), ("S02", 3, 6), ("S03", 6, 11), ("S04", 11, 15))


def run(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], check=True)


def pack(film, sound, box, name, shots, crops):
    out = box / f"{name}.mp4"
    run("-i", film, "-i", sound, "-map", "0:v", "-map", "1:a", "-map_metadata", "-1", "-c:v", "libx264", "-crf", 14, "-preset", "medium", "-pix_fmt", "yuv420p", "-r", 24, "-c:a", "aac", "-b:a", "192k", "-shortest", out)
    for s, a, b in shots:
        d = box / s
        d.mkdir(exist_ok=True)
        run("-ss", a, "-t", b - a, "-i", out, "-c:v", "libx264", "-crf", 14, "-an", d / f"{name}.mp4")
        run("-i", d / f"{name}.mp4", "-vf", "setpts=4*PTS", "-r", 24, "-c:v", "libx264", "-crf", 14, "-an", d / f"{name}-cham.mp4")
        n = round((b - a) * 24)
        step = max(1, n // 12)
        run("-i", d / f"{name}.mp4", "-vf", f"select='not(mod(n,{step}))',scale=640:-1,tile=4x3", "-frames:v", 1, "-q:v", 2, d / f"{name}-toan-canh.jpg")
        for key, (w, h, x, y) in crops.get(s, {}).items():
            run("-i", d / f"{name}.mp4", "-vf", f"select='not(mod(n,{step}))',crop={w}:{h}:{x}:{y},scale=640:-1,tile=4x3", "-frames:v", 1, "-q:v", 2, d / f"{name}-{key}.jpg")


CROPS = dict(S01=dict(ao=(700, 330, 580, 390), mat=(420, 420, 560, 90)), S02=dict(ao=(620, 400, 60, 320), mat=(260, 300, 330, 20)),
             S03=dict(ao=(760, 330, 0, 390), mat=(440, 440, 250, 110)), S04=dict(chan=(420, 240, 430, 480), lung=(420, 420, 430, 80)))


CROPS |= dict(T01=dict(tay=(520, 520, 660, 130), vai=(560, 420, 330, 160)), T02=dict(chan=(300, 220, 360, 490), nguoi=(360, 620, 340, 90)),
              T03=dict(ao=(700, 420, 500, 300), mat=(320, 320, 600, 60)))


def lines(film, box, work):
    """Who judges cannot hear. For every spoken line: which sound falls on which picture,
    so that lips that should be shut (m, b, p) or round (o, u, w) can be looked up."""
    meta = Path(film).with_suffix(".qa.json")
    for s in json.loads(meta.read_text())["shots"] if meta.exists() else []:
        f = Path(work) / "shots" / f"{s['key']}.spec.json"
        spec = json.loads(f.read_text()) if f.exists() else {}
        if spec.get("say") and (box / s["id"]).exists():
            at = spec["voice_at"]
            rows = [f"{(at + t) * 24:6.1f}  {p}" for t, p in spec["voice"]["phones"] if p != "_|"]
            (box / s["id"] / "cau-noi.txt").write_text(f"Câu: {spec['say']}\nKhung bắt đầu của từng âm (24 khung mỗi giây, tính từ đầu cảnh; _ là im lặng):\n" + "\n".join(rows) + "\n")


WORK = Path(os.environ.get("V6_HOME", Path.home() / ".cache" / "motion_v6")) / "work"


def cuts(film):
    """Where the shots of a film begin and end, from the notes beside it."""
    at, shots = 0.0, []
    for s in json.loads(Path(film).with_suffix(".qa.json").read_text())["shots"]:
        shots.append((s["id"], at, at + s["seconds"]))
        at += s["seconds"]
    return shots


def long(film):
    return float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "csv=p=0", str(film)], capture_output=True, text=True, check=True).stdout.strip())


def alone(film, box):
    shots = cuts(film)
    pack(film, film, box, "phim", shots, CROPS)
    lines(film, box, WORK)
    print("Xong:", box, [q[0] for q in shots])


def main():
    import sys

    if sys.argv[1:2] == ["--one"]:
        box = Path(sys.argv[3])
        box.mkdir(parents=True, exist_ok=True)
        return alone(sys.argv[2], box)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old"), p.add_argument("new"), p.add_argument("box")
    p.add_argument("--seed", type=int, default=None)
    a = p.parse_args()
    box = Path(a.box)
    box.mkdir(parents=True, exist_ok=True)
    shots = cuts(a.new) if Path(a.new).with_suffix(".qa.json").exists() else SHOTS
    for film in (a.old, a.new):
        if abs(long(film) - shots[-1][2]) > 0.05:
            raise SystemExit(f"{film} dài {long(film):.2f} giây, danh sách cảnh dài {shots[-1][2]:.2f} giây: hai bản phải cùng nhịp cắt.")
    flip = random.Random(a.seed).random() < 0.5
    pair = (a.old, a.new) if not flip else (a.new, a.old)
    for name, film in zip("AB", pair):
        pack(film, a.old, box, name, shots, CROPS)
    lines(a.new, box, WORK)
    run("-i", box / "A.mp4", "-i", box / "B.mp4", "-filter_complex", "[0:v]scale=960:-2[a];[1:v]scale=960:-2[b];[a][b]hstack[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", 15, "-c:a", "copy", box / "A-B.mp4")
    key = box.with_name(box.name + "-dap-an.json")
    key.write_text(json.dumps(dict(A=str(pair[0]), B=str(pair[1])), ensure_ascii=False))
    print("Xong:", box, "| đáp án:", key)


if __name__ == "__main__":
    main()
