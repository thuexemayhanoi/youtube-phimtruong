import unittest
from movement import *
from rig import *
from speech import lips


class Engine(unittest.TestCase):
    def test_bones(self):
        for mode in [
            dict(),
            dict(rise=0.122, length=0.29),
            dict(rise=-0.122, length=0.29),
            dict(run=True, pace=0.32, length=0.56),
        ]:
            for t in np.arange(0, 4.2, 1 / 24):
                c = stride(t, **mode)
                T = solve(c)
                for side in "lr":
                    a, b, d = [side + "-" + k for k in ("upper-leg", "knee", "ankle")]
                    for u, v in [(a, b), (b, d)]:
                        self.assertAlmostEqual(
                            np.linalg.norm(point(T[u], J[u]) - point(T[v], J[v])),
                            np.linalg.norm(J[u] - J[v]),
                            places=6,
                        )
                    np.testing.assert_allclose(
                        point(T[d], J[d]), c[side + "-foot"], atol=0.0015
                    )

    def test_closure(self):
        self.assertEqual(lips([(0, "m"), (0.1, "a"), (0.3, "_")], 0.09)["jaw"], 0)

    def test_reach(self):
        for p in [[0, 0, 0], [0, 25, 0]]:
            a, b = ik(np.zeros(3), p, I[1], 0.24, 0.28)
            self.assertAlmostEqual(np.linalg.norm(b - a), 0.28)

    def test_reject_rename(self):
        from library import CLIPS
        from dataclasses import replace
        from audit import check

        with self.assertRaises(AssertionError):
            check([CLIPS[10], replace(CLIPS[10], id="other", seconds=5, name="other")])

    def test_library(self):
        from verify import verify_library

        verify_library()

    def test_crossfade_contact(self):
        from film import chain

        for i in range(100):
            c = chain([101, 107, 118, 221], i / 10)
            for side in "lr":
                k = side + "-ankle"
                anchor = point(solve(c)[k], J[k])
                np.testing.assert_allclose(anchor, c[side + "-foot"], atol=0.001)

    def test_ballistic(self):
        from library import CLIPS

        p = CLIPS[430]
        heights = [p.sample(u)["y"] for u in (0.4, 0.5, 0.6)]
        self.assertAlmostEqual(
            float(np.diff(heights, 2)[0]) / (0.1 * p.seconds) ** 2, -9.81, delta=0.03
        )

    def test_roll_and_wrist_crossings(self):
        from probe_tracks import audit
        import json

        for i in [13, 19, 32, 115, 205, 272, 283, 293, 302, 322, 464, 470, 484]:
            batch = Path("batches") / f"{(i-1)//25+1:02}"
            record = json.loads((batch / "manifest.json").read_text())[(i - 1) % 25]
            m = audit(record)
            self.assertLess(m["rotation_deg"], 65, record["id"])
            self.assertGreater(m["separation_mm"], 55, record["id"])

    def test_sole(self):
        self.assertLess(abs(float(skin(solve(REST), REST)[:, 1].min())), 0.003)


if __name__ == "__main__":
    unittest.main()
