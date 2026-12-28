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

    def test_sole(self):
        self.assertLess(abs(float(skin(solve(REST), REST)[:, 1].min())), 0.003)


if __name__ == "__main__":
    unittest.main()
