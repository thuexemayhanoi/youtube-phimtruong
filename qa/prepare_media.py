"""Gom media cho qa/run_tool_tests.py từ chính repo (assets/vn-sttt), không cần tải Drive.

Dùng: python3 qa/prepare_media.py --out /thu/muc/ngoai/repo
Hai file voice1.wav, voice2.wav tạo riêng bằng VieNeu-TTS theo mục "generate" của qa/tool_fixtures/media.json; thiếu thì báo ở voice_missing.
Đối chiếu git_blob_sha trong assets/MEDIA.csv trước khi dùng; sai mã thì dừng. Mã thoát: 0 đủ, 1 thiếu hoặc sai, 2 gọi sai.
"""
import argparse, csv, hashlib, json, os, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
MAP = {"CL-001.jpg": "VN-STTT-CL-001.jpg", "CL-004.jpg": "VN-STTT-CL-004.jpg", "CL-007.jpg": "VN-STTT-CL-007.jpg", "EN-014.jpg": "VN-STTT-EN-014.jpg", "CH-001.jpg": "VN-STTT-CH-001.jpg",
       "CH-001-alpha.png": "alpha/VN-STTT-CH-001-alpha.png", "AU-001.wav": "VN-STTT-AU-001-ambience.wav", "animatic.mp4": "vn-sttt-animatic-test-480p.mp4"}
def main():
    a = argparse.ArgumentParser(); a.add_argument("--out", required=True); a = a.parse_args()
    O = Path(a.out).resolve(); lỗi = []
    if O == R or R in O.parents: print(json.dumps({"tool": "prepare_media", "ok": False, "error": "--out phải nằm ngoài repo"}, ensure_ascii=False)); return 2
    O.mkdir(parents=True, exist_ok=True); so = {r["path"]: r["git_blob_sha"] for r in csv.DictReader(open(R / "assets/MEDIA.csv", encoding="utf-8"))}
    for ten, goc in MAP.items():
        p = R / "assets/vn-sttt" / goc
        if not p.exists(): lỗi.append(f"thiếu {goc}"); continue
        b = p.read_bytes(); h = hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
        if so.get(f"assets/vn-sttt/{goc}") != h: lỗi.append(f"sai mã {goc}"); continue
        d = O / ten; d.unlink(missing_ok=True); os.symlink(p, d)
    G = json.loads((R / "qa/tool_fixtures/media.json").read_text(encoding="utf-8"))["generate"]
    thieu = [g["save_as"] for g in G if not (O / g["save_as"]).exists()]
    print(json.dumps({"tool": "prepare_media", "ok": not lỗi, "files": len(MAP) - len(lỗi), "voice_missing": thieu, "errors": lỗi, "out": str(O)}, ensure_ascii=False)); return 1 if lỗi else 0
if __name__ == "__main__": sys.exit(main())
