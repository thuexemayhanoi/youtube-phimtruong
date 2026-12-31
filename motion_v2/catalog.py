"""Emit a local JS data file for offline use even without a web server."""

from pathlib import Path
import json
from collections import Counter


def catalog():
    rows = []
    for n in range(1, 21):
        folder = Path("batches") / f"{n:02}"
        records = json.loads((folder / "manifest.json").read_text())
        metrics = json.loads((folder / "screening.json").read_text())
        cuts = json.loads((folder / "cuts.json").read_text())
        for r in records:
            m = metrics[r["id"]]
            assert (
                [m["start"], m["end_exclusive"]]
                == cuts[r["id"]]
                == [r["first_frame"], r["end_exclusive"]]
            )
            assert m["technical_score"] == r["technical_score"]
            rows.append(
                dict(
                    id=r["id"],
                    group=r["group"],
                    name=r["name"],
                    asset=r["path"],
                    movie=r["video"],
                    start=m["start"],
                    end=m["end_exclusive"],
                    score=m["technical_score"],
                    step=m["hand_step_mm"],
                    roll=m["rotation_deg"],
                )
            )
    assert len(rows) == 500
    Path("catalog.js").write_text(
        "const catalog = " + json.dumps(rows, ensure_ascii=False, indent=1) + ";\n"
    )
    print(Counter(r["score"] for r in rows), sum(r["end"] - r["start"] for r in rows))


if __name__ == "__main__":
    catalog()
