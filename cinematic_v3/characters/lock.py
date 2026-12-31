"""Refuse silent changes to identity or reference art during a render."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
LOCK = Path(__file__).with_name('references.json')


def check():
    for name, digest in json.loads(LOCK.read_text()).items():
        asset = ROOT / name
        if hashlib.sha256(asset.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Identity reference changed: {name}. Review before relocking.')


if __name__ == '__main__':
    check()
