"""Đọc kịch bản Fountain tiếng Việt thành JSON có mã cảnh. Dùng: fountain_parse.py phim.fountain [--out s.json]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import re
def parse(text):
    body = text.split("\n\n", 1)[1] if re.match(r"^(Title|Tên):", text) else text
    sc = []; L = body.splitlines(); i = 0
    while i < len(L):
        s = L[i].strip()
        if re.match(r"^(NỘI|NGOẠI|NỘI/NGOẠI|INT|EXT)[. ]", s):
            m = re.match(r"^(NỘI/NGOẠI|NỘI|NGOẠI|INT|EXT)[. ]+(.*?)(?:\s+-\s+(.*))?$", s)
            sc.append({"id": f"SC{len(sc)+1:02d}", "io": m[1], "place": m[2], "time": m[3] or "", "line": i + 1, "action": [], "dialogue": []})
        elif s and sc:
            prev = not L[i - 1].strip() if i else True; nxt = i + 1 < len(L) and L[i + 1].strip()
            if prev and nxt and s == s.upper() and re.search(r"[A-ZÀ-Ỹ]", s) and len(s) < 40:
                who = re.sub(r"\s*\(.*?\)", "", s); i += 1; t = []
                while i < len(L) and L[i].strip(): t.append(L[i].strip()); i += 1
                sc[-1]["dialogue"].append({"who": who, "text": " ".join(x for x in t if not x.startswith("(")), "paren": [x for x in t if x.startswith("(")]}); continue
            sc[-1]["action"].append(s)
        i += 1
    return sc
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("file"); a.add_argument("--out"); a = a.parse_args(); R = Report("fountain_parse")
    if not Path(a.file).exists(): die("không thấy kịch bản")
    sc = parse(Path(a.file).read_text(encoding="utf-8")); R.need(sc, "không có tiêu đề cảnh NỘI./NGOẠI.")
    for s in sc:
        if not s["time"]: R.err(f"{s['id']} dòng {s['line']}: tiêu đề thiếu thời gian (… - ĐÊM)")
        if not s["action"]: R.err(f"{s['id']}: không có dòng hành động")
        for x in s["action"]:
            if len(x) > 320: R.warn(f"{s['id']}: đoạn hành động {len(x)} ký tự, nên ≤ 320")
            for w in re.findall(r"\b(cảm thấy|nghĩ rằng|nhận ra rằng|nhớ lại)\b", x): R.warn(f"{s['id']}: “{w}” không quay được, đổi thành hành vi")
    R.data = {"scenes": len(sc), "lines": sum(len(s["dialogue"]) for s in sc), "chars": sorted({d["who"] for s in sc for d in s["dialogue"]}), "parsed": sc if a.out else None}; R.data.pop("parsed") if not a.out else None
    if a.out: Path(a.out).write_text(json.dumps(sc, ensure_ascii=False, indent=1), encoding="utf-8")
    R.data.pop("parsed", None); R.done()
