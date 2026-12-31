#!/usr/bin/env python3
"""Kịch bản vào, phim ra: python3 studio.py --script motion_v5/scripts/hung-dao-15s.json --auto"""
import runpy
import sys
from pathlib import Path

entry = Path(__file__).resolve().parent / "motion_v5" / "studio.py"
sys.path.insert(0, str(entry.parent))
runpy.run_path(str(entry), run_name="__main__")
