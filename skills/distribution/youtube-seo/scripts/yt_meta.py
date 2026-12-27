"""Kiểm gói đăng YouTube: giới hạn ký tự, cụm từ chính, chương, nhãn AI, bản quyền. Dùng: yt_meta.py upload.json [--dur 2700] [--txt mo_ta.txt]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import re
# upload.json: {"phrase":"","title":"","titles_alt":[],"top":"2 dòng đầu","body":"","chapters":[["0:00","..."]],"links":[],"hashtags":[],"tags":[],"made_for_kids":false,"ai_disclosure":true,"credits":[],"privacy":"private"}
def sec(t): p = [int(x) for x in t.split(":")]; return sum(v * 60 ** i for i, v in enumerate(reversed(p)))
a = argparse.ArgumentParser(); a.add_argument("pack"); a.add_argument("--dur", type=float); a.add_argument("--txt"); a.add_argument("--out"); a = a.parse_args(); R = Report("yt_meta"); m = load_json(a.pack); T = m.get("title", ""); ph = m.get("phrase", "").lower()
R.need(ph, "chưa chọn cụm từ chính"); R.need(0 < len(T) <= 100, f"tiêu đề {len(T)} ký tự (tối đa 100)")
if len(T) > 70: R.warn(f"tiêu đề {len(T)} ký tự, bị cắt sau ~70")
if ph and ph not in T.lower(): R.err("tiêu đề thiếu cụm từ chính")
elif ph and T.lower().index(ph) > 40: R.warn("cụm từ chính nằm sau ký tự 40, điện thoại sẽ cắt")
if sum(c.isupper() for c in T) > .5 * max(1, sum(c.isalpha() for c in T)): R.err("tiêu đề viết hoa quá nửa")
R.need(len(set(m.get("titles_alt", []))) >= 2, "cần ít nhất 2 tiêu đề dự phòng để thử A/B")
top = m.get("top", ""); R.need(ph in top[:150].lower(), "150 ký tự đầu mô tả thiếu cụm từ chính"); R.need(not re.match(r"(?i)trong video này|in this video", top), "mở đầu mô tả sáo rỗng")
ch = m.get("chapters", []); S = [sec(c[0]) for c in ch]
if ch:
    R.need(S[0] == 0, "chương đầu phải ở 0:00"); R.need(len(S) >= 3, "cần ít nhất 3 chương"); R.need(all(y - x >= 10 for x, y in zip(S, S[1:])), "chương ngắn hơn 10 giây hoặc sai thứ tự")
    if a.dur: R.need(S[-1] <= a.dur - 10, "chương cuối vượt thời lượng")
    for c in ch: R.need(not re.fullmatch(r"(?i)(phần|chương|part) ?\d+", c[1].strip()), f"tên chương “{c[1]}” vô nghĩa")
elif (a.dur or 0) > 180: R.err("phim dài hơn 3 phút mà không có chương")
D = "\n\n".join(x for x in [top, m.get("body", ""), "\n".join(f"{t} {n}" for t, n in ch), "\n".join(m.get("links", [])), "\n".join(m.get("credits", [])), " ".join(m.get("hashtags", []))] if x); b = len(D.encode()); R.need(b <= 5000, f"mô tả {b} byte (tối đa 5000)"); R.need("<" not in D + T and ">" not in D + T, "có ký tự < hoặc >, YouTube từ chối")
tg = m.get("tags", []); n = sum(len(t) + (2 if " " in t else 0) for t in tg) + max(0, len(tg) - 1); R.need(n <= 500, f"thẻ {n} ký tự (tối đa 500)"); R.need(len(m.get("hashtags", [])) <= 5, "quá nhiều hashtag (nên 3)")
R.need(m.get("ai_disclosure") is True, "phim dùng hình/tiếng AI chân thực: phải bật nhãn nội dung AI"); R.need(isinstance(m.get("made_for_kids"), bool), "chưa khai made_for_kids"); R.need(m.get("privacy") in ("private", "unlisted"), "gói nháp phải để private/unlisted, chủ kênh tự công khai")
if re.search(r"(?i)top 1|số 1 việt nam|full hd vietsub|link tải", T + D): R.err("cụm từ câu view/spam")
if a.txt: Path(a.txt).write_text(D, encoding="utf-8")
R.data = {"title_len": len(T), "desc_bytes": b, "tags_chars": n, "chapters": len(ch)}; R.done(a.out)
