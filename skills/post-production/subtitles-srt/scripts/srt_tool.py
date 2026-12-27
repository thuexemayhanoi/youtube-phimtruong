"""Tạo phụ đề từ lời + mốc giờ và kiểm tốc độ đọc tiếng Việt. Dùng: srt_tool.py make lines.json --out p.srt | srt_tool.py check p.srt [--dur 2700]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import re
MAXC, MAXL, CPS = 42, 2, 20
def ts(t): ms = round(t * 1000); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
def st(s): h, m, r = s.split(":"); x, y = r.split(","); return int(h) * 3600 + int(m) * 60 + int(x) + int(y) / 1000
def wrap(t):
    if len(t) <= MAXC: return [t]
    w = t.split(); best = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))) - (8 if w[i - 1][-1] in ",.;:!?" else 0)); return [" ".join(w[:best]), " ".join(w[best:])]
def split(t, a, b):
    if len(t) <= MAXC * MAXL * .95: return [(a, b, t)]
    w = t.split(); c = [i for i in range(2, len(w) - 1) if w[i - 1][-1] in ",.;:!?"] or range(2, len(w) - 1); i = min(c, key=lambda i: abs(len(" ".join(w[:i])) - len(t) / 2)); x, y = " ".join(w[:i]), " ".join(w[i:]); m = a + (b - a) * len(x) / len(t); return split(x, a, m) + split(y, m + .04, b)
a = argparse.ArgumentParser(); a.add_argument("cmd", choices=["make", "check"]); a.add_argument("file"); a.add_argument("--out"); a.add_argument("--dur", type=float); a = a.parse_args(); R = Report("srt_tool")
if a.cmd == "make":   # lines.json: [{"start":0.5,"end":3.2,"text":"..."}]
    C = [c for l in load_json(a.file) for c in split(re.sub(r"\s+", " ", l["text"]).strip(), l["start"], l["end"])]; C = [(s, max(e, s + 1), t) for s, e, t in C]; C = [(s, min(e, C[i + 1][0] - .04) if i + 1 < len(C) else e, t) for i, (s, e, t) in enumerate(C)]; a.out or die("cần --out"); Path(a.out).write_text("\n".join(f"{i}\n{ts(s)} --> {ts(e)}\n" + "\n".join(wrap(t)) + "\n" for i, (s, e, t) in enumerate(C, 1)), encoding="utf-8"); src = a.out
else: src = a.file
if not Path(src).exists(): die(f"không thấy {src}")
txt = Path(src).read_text(encoding="utf-8-sig"); Q = []
for n, b in enumerate([b for b in re.split(r"\n\s*\n", txt.strip()) if b.strip()], 1):
    L = b.strip().splitlines(); m = re.match(r"(\S+) --> (\S+)", L[1]) if len(L) > 1 else None
    if not m: R.err(f"mục {n}: hỏng định dạng"); continue
    s, e = st(m[1]), st(m[2]); t = L[2:]; Q.append((s, e, " ".join(t))); R.need(e > s, f"mục {n}: hết trước khi bắt đầu"); R.need(len(t) <= MAXL, f"mục {n}: {len(t)} dòng"); [R.err(f"mục {n}: dòng {len(x)} ký tự > {MAXC}") for x in t if len(x) > MAXC]; c = len(" ".join(t)) / max(.01, e - s); R.need(c <= CPS, f"mục {n}: {c:.0f} ký tự/giây > {CPS}")
    if L[0].strip() != str(n): R.err(f"mục {n}: đánh số sai")
    if e - s < .8: R.warn(f"mục {n}: hiện {e-s:.1f}s, quá ngắn")
for i, (x, y) in enumerate(zip(Q, Q[1:]), 1): R.need(y[0] >= x[1], f"mục {i}-{i+1} chồng giờ")
if a.dur and Q: R.need(Q[-1][1] <= a.dur + .05, "phụ đề dài hơn phim")
R.need(Q, "phụ đề rỗng"); R.data = {"cues": len(Q), "max_cps": round(max((len(t) / max(.01, e - s) for s, e, t in Q), default=0), 1)}; R.done()
