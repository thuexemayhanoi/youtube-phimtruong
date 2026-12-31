"""Fast checks on the shipped data. No network, no GPU."""

import json
import unittest
from pathlib import Path

import numpy as np

import live
from clips import JOINTS, PARENT, load
from skeleton import ALL, J, PIVOT, W4, skin

HERE = Path(__file__).resolve().parent
RECORDS = json.loads((HERE / "manifest.json").read_text())


class Rig(unittest.TestCase):
    def test_weights(self):
        self.assertTrue(np.allclose(W4.sum(1), 1))
        self.assertGreaterEqual(W4.min(), 0)

    def test_files_match_manifest(self):
        self.assertEqual({p.stem for p in (HERE / "data").glob("*.npz")}, {r["id"] for r in RECORDS})

    def test_every_clip(self):
        for r in RECORDS:
            with self.subTest(r["id"]):
                m = load(r["id"])
                self.assertAlmostEqual(m.seconds, r["seconds"], delta=0.05)
                for k in JOINTS:
                    self.assertTrue(np.isfinite(m.pos[k]).all())
                # Bone lengths never change.
                for k, p in PARENT.items():
                    d = np.linalg.norm(m.pos[k] - m.pos[p], axis=1)
                    self.assertLess(np.abs(d - np.linalg.norm(PIVOT[k] - PIVOT[p])).max(), 1e-6)
                if r["status"] != "HOLD":
                    for t in np.linspace(0, m.seconds, 5):
                        v = skin(live.fingers(m.at(t), t), {})
                        self.assertGreater(v[:, 1].min(), -0.006)

    def test_staff_in_both_hands(self):
        m = load("st-mua-truong")
        for s in "lr":
            palm = 0.35 * np.array(J[s + "-hand"], float) + 0.65 * np.array(J[s + "-finger-3-1"], float)
            p = m.pos[s + "-hand"] + np.einsum("nij,j->ni", m.rot[s + "-hand"], palm - PIVOT[s + "-hand"])
            d = p - m.report["grip"]
            off = d - np.sum(d * m.report["staff"], 1, keepdims=True) * m.report["staff"]
            self.assertLess(np.percentile(np.linalg.norm(off, axis=1), 95), 0.045)

    def test_pose_has_every_bone(self):
        m = load("st-di-rung")
        self.assertEqual(set(ALL) - set(live.fingers(m.at(1.0), 1.0)), set())


if __name__ == "__main__":
    unittest.main()
