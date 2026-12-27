"""Soi lời thoại tiếng Việt: thời lượng nói, câu dài, từ hiện đại, lời kể lể. Dùng: dialogue_check.py phim.fountain [--syl-s 4.2]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import re
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script-format/scripts"))
from fountain_parse import parse
MODERN = "ok|okay|công nghệ|hệ thống|quy trình|dữ liệu|kế hoạch|stress|phút|giây|kilomet|ki lô mét|chính phủ|cảnh sát|điện thoại".split("|")
ONNOSE = ["tôi rất buồn", "tôi rất giận", "ta rất buồn", "ta rất giận", "ta đang giận", "như ngươi đã biết", "như ngài đã biết", "như chúng ta đều biết"]
a = argparse.ArgumentParser(); a.add_argument("file"); a.add_argument("--syl-s", type=float, default=4.2, help="âm tiết mỗi giây; phim cổ trang 3.8-4.5"); a.add_argument("--max-syl", type=int, default=32); a.add_argument("--out"); a = a.parse_args()
R = Report("dialogue_check"); sc = parse(Path(a.file).read_text(encoding="utf-8")) if Path(a.file).exists() else die("không thấy kịch bản"); per = {}; tot = 0
for s in sc:
    for d in s["dialogue"]:
        t = d["text"]; n = len(re.findall(r"[0-9A-Za-zÀ-ỹ]+", t)); tot += n; per.setdefault(d["who"], []).append(n); lo = " " + t.lower() + " "
        if n > a.max_syl: R.err(f"{s['id']} {d['who']}: {n} âm tiết một hơi (~{n/a.syl_s:.1f}s), tách câu")
        for m in MODERN:
            if re.search(rf"(?<!\w){re.escape(m)}(?!\w)", lo): R.err(f"{s['id']} {d['who']}: từ hiện đại “{m}”")
        for m in ONNOSE:
            if m in lo: R.err(f"{s['id']} {d['who']}: nói thẳng cảm xúc/thông tin “{m}”")
R.need(tot, "không có lời thoại")
R.data = {"lines": sum(map(len, per.values())), "syllables": tot, "speech_s": round(tot / a.syl_s, 1), "avg_syl": {k: round(sum(v) / len(v), 1) for k, v in per.items()}}; R.done(a.out)
