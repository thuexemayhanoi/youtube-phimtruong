"""Dựng video so sánh bản cũ và V5: python3 motion_v5/compare.py out/V5-HungDao-15s.mp4 out/V4-vs-V5.mp4"""

import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
V4, V3 = HERE.parent / "motion_v4/evidence/v4-demo.mp4", HERE.parent / "cinematic_v3/evidence/test-03.mp4"
# title, old film, old label, its start, V5 start, seconds
PARTS = [
    ("Nói tiếng Việt", V3, "V3 (V4 không có cảnh nói)", 1.0, 6.0, 5.0),
    ("Suy nghĩ, không lời", V4, "V4", 7.2, 3.0, 3.0),
    ("Bước đi", V4, "V4", 0.5, 11.0, 4.0),
]
FONT = next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf") if Path(p).exists())


def main(new, out):
    with tempfile.TemporaryDirectory() as d:
        cuts = []
        for k, (title, old, label, a, b, sec) in enumerate(PARTS):
            im = Image.new("RGB", (1920, 720), (14, 14, 16))
            t = ImageDraw.Draw(im)
            t.text((960, 50), title, font=ImageFont.truetype(FONT, 40), fill=(240, 236, 228), anchor="mm")
            t.text((480, 672), label, font=ImageFont.truetype(FONT, 32), fill=(170, 168, 162), anchor="mm")
            t.text((1440, 672), "V5", font=ImageFont.truetype(FONT, 32), fill=(244, 200, 110), anchor="mm")
            im.save(f"{d}/{k}.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "24", "-t", str(sec), "-i", f"{d}/{k}.png", "-ss", str(a), "-t", str(sec), "-i", str(old),
                            "-ss", str(b), "-t", str(sec), "-i", str(new), "-filter_complex",
                            "[1:v]scale=948:534[l];[2:v]scale=948:534[r];[0:v][l]overlay=6:100[x];[x][r]overlay=966:100,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
                            "-r", "24", "-frames:v", str(round(sec * 24)), "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "pcm_s16le", f"{d}/{k}.mkv"], check=True)
            cuts.append(f"file '{d}/{k}.mkv'\n")
        Path(d, "l.txt").write_text("".join(cuts))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{d}/l.txt", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                        "-metadata", "comment=Hình và giọng do AI tạo (AI-generated). Motion data: The 100STYLE Dataset, Ian Mason (CC BY 4.0), modified.", str(out)], check=True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
