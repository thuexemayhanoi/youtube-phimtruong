"""Motion V6: natural bodies. Reads V5 (package `engine`) and the V4 recordings,
and changes neither."""

import sys
from pathlib import Path

VERSION = "v6.0"
ROOT = Path(__file__).resolve().parents[2]
V5 = ROOT / "motion_v5"
for p in (V5, ROOT / "motion_v2", ROOT / "motion_v4"):
    if str(p) not in sys.path:
        sys.path.append(str(p))
