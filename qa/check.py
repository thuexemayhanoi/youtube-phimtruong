"""Read-only checks for the 26-second exercise."""
import json
import sys
from pathlib import Path

sample = json.loads(Path("qa/pilot.json").read_text())
assets = {a["id"][8:]: a for a in json.loads(
    Path("docs/pilots/manifest-vn-sttt.json").read_text())["assets"]}


def ready(code):
    item = assets[code]
    return item["status"] == "PASS" and item["qa_total"] >= 7 and item["drive_file_id"]


def valid(plan, role):
    try:
        x = plan[role]
        for field, example in sample[role].items():
            value = x[field]
            if type(value) != type(example):
                return False
            if isinstance(value, str) and not value.strip():
                return False
            if isinstance(value, list) and (len(value) != len(example) or any(
                    type(v) != type(e) or not str(v).strip() for v, e in zip(value, example))):
                return False
        if role == "producer":
            return x == sample[role] and len(assets) == 120
        if role == "screenwriter":
            return min(x["acts"]) > 0 and sum(x["acts"]) == plan["producer"]["minutes"]
        if role == "director":
            return (x["shots"] == ["S01","S02","S03"] and len(set(x["actions"])) == 3
                    and x["sizes"] == ["wide","medium","close"]
                    and set(x["axis"]) in ({"right"}, {"left"}))
        if role == "cinematographer":
            return (x["size"] in ([854,480],[1280,720],[1920,1080])
                    and all(14 <= n <= 200 for n in x["lens_mm"])
                    and set(x["key"]) in ({"left"}, {"right"})
                    and set(x["moves"]) <= {"static","track","dolly"})
        if role == "production-designer":
            return (sorted(k[:3] for k in x["locks"]) == ["CH-","CO-","EN-","PR-"]
                    and all(ready(k) and assets[k]["version"] == v for k,v in x["locks"].items())
                    and set(x["hand"]) in ({"left"}, {"right"}))
        if role == "vfx-supervisor":
            return (x["layers"] == sample[role]["layers"] and all(map(ready,x["layers"]))
                    and 144 <= x["contact"] < x["debris"] < 408 and x["motion"] == "HOLD")
        if role == "post-production":
            return (x["cuts"] == [0,144,408,624] and x["audio"] == sample[role]["audio"]
                    and all(map(ready,x["audio"])) and 144 <= x["dub"][0] < x["dub"][1] <= 408
                    and x["impact"] == plan["vfx-supervisor"]["contact"])
        if role == "distribution":
            return (x["query"].casefold() in x["title"].casefold() and len(x["title"]) <= 100
                    and x["visibility"] == "draft" and x["rights"] == "pending")
    except (KeyError, TypeError, IndexError):
        return False
    return False


if __name__ == "__main__":
    plan = json.loads(Path(sys.argv[1]).read_text())
    failed = [r for r in sys.argv[2:] or sample if not valid(plan,r)]
    if failed:
        sys.exit("HOLD: " + ", ".join(failed))
    print("OK: planning checks only")
