"""Offline acceptance checks. Do not modify delivered movies or grades."""

from pathlib import Path
import csv, json, tempfile
from unittest import TestCase, main
from unittest.mock import patch

from characters.lock import check
from pipeline import render
from pipeline.screen import timing
from camera.direction import CUTS


class Checks(TestCase):
    def test_sources(self):
        check()
        keys = [render.source_key(n, "preview", False) for n in CUTS]
        self.assertEqual(len(set(keys)), 5)
        self.assertNotIn(render.source_key(3, "preview", True), keys)
        self.assertNotIn(render.source_key(3, "final", False), keys)

    def test_resume(self):
        with tempfile.TemporaryDirectory(dir=".") as d:
            test = Path(d) / "test-01.mp4"
            test.write_bytes(b"example")
            rec = dict(
                profile="preview",
                scope=False,
                source_key=render.source_key(1, "preview", False),
                audio_sha256=render.sha(Path("audio/test-01.wav")),
                sha256=render.sha(test),
            )
            render.save_record(test, rec)
            with patch.object(render, "OUT", test.parent), patch.object(
                render, "encode", side_effect=AssertionError
            ):
                render.movie(1, "preview", False)
            self.assertFalse(render.cache_ok(test, {"profile": "final"}))
            test.write_bytes(b"broken")
            self.assertFalse(render.cache_ok(test, {}))
            test.with_suffix(".json").write_text("{")
            self.assertFalse(render.cache_ok(test, {}))

    def test_outputs(self):
        for row in json.loads(Path("evidence/qa/movies.json").read_text()):
            path = Path(row["file"])
            self.assertEqual(render.sha(path), row["sha256"])
            self.assertEqual(timing(path, row["frames"])["fps"], 24)
        self.assertEqual(sum(v[-1] for v in CUTS.values()), 1320)

    def test_matrix(self):
        with open("../docs/v3/QA_REPORT.csv") as f:
            table = list(csv.reader(f))
        self.assertEqual(len(table), 17)
        for row in table[1:]:
            self.assertEqual(len(row), 9)
            self.assertTrue(row[-1])
            self.assertTrue(all(v == "N/A" or 0 <= float(v) <= 10 for v in row[2:7]))
        with open("../docs/v3/MOTION_AUDIT.csv") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(set(r["id"] for r in rows)), 500)
        self.assertTrue(all(r["production"] == "HOLD" for r in rows))


if __name__ == "__main__":
    main()
