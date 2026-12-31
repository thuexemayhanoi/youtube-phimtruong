"""2.5D environment plates only. Never constructs joints from raster data."""

from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageOps, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parents[1] / "assets" / "vn-sttt"
V1 = ROOT / "previews" / "SON-TINH-THUY-TINH-TEST-15S.mp4"


@lru_cache(20)
def plate(code, radius):
    im = Image.open(ROOT / f"VN-STTT-{code}.jpg").convert("RGB")
    im = ImageOps.fit(im, (950, 536))
    return ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(radius))).enhance(
        0.8
    )


def backdrop(code, t, radius=4):
    im = plate(code, radius)
    a = int(48 + 38 * t)
    return im.crop((a, 28, a + 854, 508))
