"""Tính góc nhìn, khoảng cách đặt máy và vùng nét cho cỡ cảnh. Dùng: lens_calc.py --size CU --lens 85 --f 2.8 [--height 1.7]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import math
COVER = {"EWS": 12, "WS": 2.4, "MWS": 1.35, "MS": .95, "MCU": .62, "CU": .38, "ECU": .16}  # chiều cao khung tính bằng mét cho người 1,7 m
a = argparse.ArgumentParser(); a.add_argument("--size", required=True, choices=COVER); a.add_argument("--lens", type=float, required=True); a.add_argument("--f", type=float, default=4); a.add_argument("--sensor", default="36x20.25"); a.add_argument("--height", type=float, default=1.7); a.add_argument("--room", type=float, help="chiều sâu bối cảnh, mét"); a = a.parse_args()
R = Report("lens_calc"); sw, shh = map(float, a.sensor.split("x")); Hh = COVER[a.size] * a.height / 1.7; dist = Hh * a.lens / shh; coc = sw / 1500 / 1.0
H = a.lens ** 2 / (a.f * coc) + a.lens; s = dist * 1000; near = s * (H - a.lens) / (H + s - 2 * a.lens); far = s * (H - a.lens) / (H - s) if s < H else math.inf
if a.size in ("CU", "ECU") and a.lens < 50: R.warn("cận mặt với ống < 50mm làm méo mặt")
if a.size == "CU" and (far - near) < 60: R.warn("vùng nét < 6 cm: mắt nét, tai mờ")
if a.room and dist > a.room: R.err(f"cần lùi {dist:.1f} m nhưng bối cảnh chỉ sâu {a.room} m")
R.data = {"hfov_deg": round(2 * math.degrees(math.atan(sw / 2 / a.lens)), 1), "distance_m": round(dist, 2), "frame_h_m": round(Hh, 2), "dof_m": [round(near / 1000, 2), "vô cực" if far == math.inf else round(far / 1000, 2)]}; R.done()
