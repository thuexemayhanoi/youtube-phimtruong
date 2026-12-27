"""Dựng thumbnail 1280×720 từ khung phim, tự kiểm độ đọc được ở cỡ điện thoại. Dùng: thumbnail.py frame.jpg --text 'NƯỚC DÂNG' --out t.jpg [--side left] [--zoom 1.2 --focus 0.5,0.4]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = [REPO / "skills/_vendor/fonts/Inter.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
def font(sz):
    for p in FONT:
        if Path(p).exists():
            f = ImageFont.truetype(str(p), sz)
            try: f.set_variation_by_axes([32, 900] if len(f.get_variation_axes()) == 2 else [900])
            except Exception: pass
            return f
    die("không có font chữ tiếng Việt")
a = argparse.ArgumentParser(); a.add_argument("frame"); a.add_argument("--text", required=True); a.add_argument("--title", default=""); a.add_argument("--out", required=True); a.add_argument("--side", choices=["left", "right"], default="left"); a.add_argument("--zoom", type=float, default=1); a.add_argument("--focus", default="0.5,0.5"); a.add_argument("--color", default="255,226,120"); a.add_argument("--preview"); a = a.parse_args(); R = Report("thumbnail"); W, H = 1280, 720; words = a.text.split()
R.need(1 <= len(words) <= 5, f"{len(words)} chữ, chỉ nên 2-5"); 
if a.title and set(w.lower() for w in words) <= set(a.title.lower().split()): R.warn("chữ thumbnail lặp lại tiêu đề")
if R.errors: R.done()
im = imread(a.frame)[..., :3]
if im.shape[1] < 1280: R.warn(f"khung nguồn chỉ rộng {im.shape[1]}px")
fx, fy = map(float, a.focus.split(",")); h, w = im.shape[:2]; cw, ch = min(w, h * 16 / 9) / a.zoom, min(h, w * 9 / 16) / a.zoom; x = int(np.clip(fx * w - cw / 2, 0, w - cw)); y = int(np.clip(fy * h - ch / 2, 0, h - ch)); im = cv2.resize(im[y:y + int(ch), x:x + int(cw)], (W, H), interpolation=cv2.INTER_AREA if cw > W else cv2.INTER_CUBIC)
g = np.linspace(1, 0, W, dtype=np.float32) if a.side == "left" else np.linspace(0, 1, W, dtype=np.float32); k = np.clip((g - .42) / .4, 0, 1); im = (im * (1 - .68 * k)[None, :, None]).astype(np.uint8); base = im.copy(); P = Image.fromarray(im); d = ImageDraw.Draw(P); mid = -(-len(words) // 2); L = [" ".join(words[:mid]), " ".join(words[mid:])] if len(words) > 2 else words; L = [l for l in L if l]; box = W * .5; sz = 190
while sz > 60 and (max(d.textlength(l, font=font(sz)) for l in L) > box or len(L) * sz * 1.18 > H * .8): sz -= 6
f = font(sz); hh = sz * 1.18; y = (H - hh * len(L)) / 2 - sz * .08; X0 = 54 if a.side == "left" else W - 54; C = tuple(int(v) for v in a.color.split(",")); B = []
for i, l in enumerate(L):
    x = X0 if a.side == "left" else X0 - d.textlength(l, font=f); d.text((x, y), l, font=f, fill=(255, 255, 255) if i % 2 == 0 else C, stroke_width=max(4, sz // 22), stroke_fill=(8, 12, 16)); B.append(d.textbbox((x, y), l, font=f)); y += hh
q = 92; P.save(a.out, quality=q, subsampling=0)
while os.path.getsize(a.out) > 2_000_000: q -= 6; P.save(a.out, quality=q)
cap = sz * .72 * 168 / W; R.need(cap >= 9, f"chữ chỉ cao {cap:.0f}px khi hiện ở 168px, không đọc được"); x0, y0, x1, y1 = [int(v) for v in (min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B))]; bg = (base[max(0, y0):y1, max(0, x0):x1] / 255.) ** 2.2 @ [.2126, .7152, .0722]; cr = 1.05 / (np.percentile(bg, 90) + .05); R.need(cr >= 3, f"tương phản chữ/nền {cr:.1f}"); R.need(not (x1 > W - 190 and y1 > H - 70), "chữ đè góc thời lượng video")
if a.preview: cv = Image.new("RGB", (560, 330), (18, 18, 18)); cv.paste(P.resize((336, 189), Image.LANCZOS), (12, 12)); cv.paste(P.resize((168, 94), Image.LANCZOS), (372, 12)); ImageDraw.Draw(cv).text((12, 212), (a.title or "")[:60], font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14) if Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf").exists() else font(14), fill=(240, 240, 240)); cv.save(a.preview)
R.data = {"size": f"{W}x{H}", "bytes": os.path.getsize(a.out), "font_px": sz, "cap_px_on_phone": round(cap, 1), "contrast": round(float(cr), 1)}; R.done()
