"""Thư viện dùng chung cho mọi skill phim trường (CPU, không gọi mạng).

Quy ước mã thoát: 0 = đạt, 1 = có lỗi phải sửa, 2 = gọi sai / thiếu đầu vào.
"""
import json, os, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROFILES = {"LOW": (854, 480), "STANDARD": (1280, 720), "HIGH": (1920, 1080)}
FPS = 24
MANIFESTS = ["docs/pilots/manifest-vn-sttt.json", "docs/studios/manifest-us.json",
             "docs/studios/manifest-cn.json", "docs/studios/manifest-kr.json", "docs/studios/manifest-uk.json"]


def die(msg):
    print("LỖI GỌI: " + msg, file=sys.stderr); sys.exit(2)


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"không thấy {path}")
    except json.JSONDecodeError as e:
        die(f"{path} không phải JSON hợp lệ: {e}")


def assets(path):
    d = load_json(path)
    if isinstance(d, dict):
        d = d.get("assets") or max((v for v in d.values() if isinstance(v, list)), key=len, default=[])
    return d


def all_assets():
    out = {}
    for m in MANIFESTS:
        if (REPO / m).exists():
            for a in assets(REPO / m):
                out[a["id"]] = a
    return out


class Report:
    """Gom lỗi/cảnh báo/số đo rồi in một dòng JSON ngắn; lỗi -> mã thoát 1."""
    def __init__(self, tool):
        self.tool, self.errors, self.warnings, self.data = tool, [], [], {}

    def err(self, m): self.errors.append(m)
    def warn(self, m): self.warnings.append(m)
    def need(self, ok, m):
        if not ok: self.errors.append(m)
        return ok

    def done(self, out=None, limit=12):
        r = {"tool": self.tool, "ok": not self.errors, "errors": len(self.errors), "warnings": len(self.warnings), **self.data}
        full = {**r, "error_list": self.errors, "warning_list": self.warnings}
        if out:
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            Path(out).write_text(json.dumps(full, ensure_ascii=False, indent=1), encoding="utf-8")
        for m in self.errors[:limit]: print("  LỖI  " + m)
        for m in self.warnings[:limit]: print("  LƯU Ý " + m)
        print(json.dumps(r, ensure_ascii=False))
        sys.exit(1 if self.errors else 0)


def run(cmd, **k):
    return subprocess.run([str(c) for c in cmd], capture_output=True, **k)


def probe(path):
    if not os.path.exists(path): die(f"không thấy {path}")
    p = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    if p.returncode: die(f"ffprobe không đọc được {path}")
    j = json.loads(p.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    r = {"dur": float(j["format"].get("duration", 0)), "size": int(j["format"].get("size", 0)), "audio": a, "video": v}
    if v:
        n, d = v["r_frame_rate"].split("/")
        r.update(w=v["width"], h=v["height"], fps=float(n) / float(d or 1), vcodec=v["codec_name"], pix=v.get("pix_fmt"))
    return r


class Writer:
    """Đẩy khung RGB uint8 thẳng vào ffmpeg (H.264, yuv420p, bt709)."""
    def __init__(self, path, w, h, fps=FPS, crf=18, audio=None):
        w2, h2 = w - w % 2, h - h % 2
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"]
        if audio: cmd += ["-i", str(audio)]
        cmd += ["-vf", f"crop={w2}:{h2}:0:0,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
        if audio: cmd += ["-c:a", "aac", "-b:a", "160k", "-shortest"]
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.p = subprocess.Popen(cmd + [str(path)], stdin=subprocess.PIPE)

    def write(self, frame): self.p.stdin.write(frame.tobytes())
    def close(self):
        self.p.stdin.close()
        if self.p.wait(): raise RuntimeError("ffmpeg mã hoá lỗi")


def imread(path, size=None):
    import cv2
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im is None: die(f"không đọc được ảnh {path}")
    im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA if im.ndim == 3 and im.shape[2] == 4 else cv2.COLOR_BGR2RGB) if im.ndim == 3 else im
    if size: im = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
    return im


def cover(im, w, h):
    """Phóng/cắt giữa để phủ kín khung w×h."""
    import cv2
    H, W = im.shape[:2]; s = max(w / W, h / H)
    im = cv2.resize(im, (round(W * s), round(H * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y, x = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2
    return im[y:y + h, x:x + w]


def noise(h, w, cell, seed, tile=True):
    """Nhiễu mây nhiều quãng, ghép liền mép, 0..1 float32."""
    import cv2, numpy as np
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = tot = 1.0; tot = 0
    while cell >= 4:
        gh, gw = max(2, h // cell), max(2, w // cell)
        g = r.random((gh, gw), np.float32); g = np.pad(g, 2, mode="wrap")
        big = cv2.resize(g, (round((gw + 4) * w / gw), round((gh + 4) * h / gh)), interpolation=cv2.INTER_CUBIC)
        oy, ox = round(2 * h / gh), round(2 * w / gw)
        out += amp * big[oy:oy + h, ox:ox + w]; tot += amp; amp *= .5; cell //= 2
    out /= tot; lo, hi = out.min(), out.max()
    return (out - lo) / (hi - lo)
