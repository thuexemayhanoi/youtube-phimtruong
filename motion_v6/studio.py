#!/usr/bin/env python3
"""Auto Film Engine V6: V5's film with living bodies. Same script, same command line:

    python3 motion_v6/studio.py --script motion_v5/scripts/hung-dao-15s.json --auto

Plan, voice, faces, sets, sound and editing are V5's own code. Shots go through
living/ and are kept under ~/.cache/motion_v6 by a fingerprint that holds the V6
version, the seed, the recording and every number that shapes the motion, so the
two engines can never hand each other an old picture."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

# V5's setup script put everything both engines need into one environment of its own.
VENV = Path(os.environ.get("V5_HOME", Path.home() / ".cache" / "motion_v5")) / "venv"
if __name__ == "__main__" and Path(sys.prefix) != VENV and (VENV / "bin" / "python").exists():
    os.execv(VENV / "bin" / "python", [str(VENV / "bin" / "python"), "-W", "ignore", *sys.argv])

HERE = Path(__file__).resolve().parent
V5 = HERE.parent / "motion_v5"
for p in (str(HERE), str(V5)):
    if p not in sys.path:
        sys.path.append(p)

import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location("studio_v5", V5 / "studio.py")
base = importlib.util.module_from_spec(_s)
sys.modules["studio_v5"] = base
_s.loader.exec_module(base)

from living import VERSION, play  # noqa: E402

HOME = Path(os.environ.get("V6_HOME", Path.home() / ".cache" / "motion_v6"))
LOOK = "Photorealistic historical drama film still, 35mm, low key warm lantern light, natural muted colours. "
CREDIT = ("Hình và giọng do AI tạo (AI-generated). Motion data: The 100STYLE Dataset, Ian Mason (CC BY 4.0), modified. "
          "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.")
CLOTH = "The heavy linen folds shift, crease and relax with every breath and movement of his shoulders. "


class Studio(base.Studio):
    def __init__(self, a):
        super().__init__(a)
        self.voices = self.work  # lines spoken for V5 are the same lines
        self.work = HOME / "work"
        for d in ("voice", "text", "shots", "paint"):
            (self.work / d).mkdir(parents=True, exist_ok=True)

    def spec(self, sh):
        if sh["kind"] == "walk" and sh.get("clip") == "st-di-rung" and sh["seconds"] <= 4.4:
            sh = dict(sh, clip=play.WALK[0], clip_start=play.WALK[1])  # a sounder recording, long enough for this shot
        s = super().spec(dict(sh, clip="st-di-rung") if sh.get("clip", "").startswith("v6:") else sh)
        if sh["kind"] == "walk":
            s["clip"] = sh["clip"]
            s.setdefault("free", dict(cloth=1.0, hall=0.40))
        files = sorted((HERE / "living").glob("*.py"))
        if s["kind"] == "close":
            files.append(V5 / "engine" / "video.py")
            c, place = s["cast_spec"], s["set_spec"]
            size = "Close-up" if s["size"] == "close" else "Medium shot from head to waist"
            doing = sh.get("shows") or ("speaks quietly, worried, his chest rising and sinking" if s.get("say") and s["mood"] in ("lo lắng", "buồn") else
                                        "speaks firmly, his chest filling and his shoulders settling" if s.get("say") else
                                        "bows his head in thought, his chest sinking, then draws a deep breath and lifts his head, his shoulders opening")
            if s.get("gesture"):  # an arm that was never in the photograph: one more step, more freedom, only there
                s.setdefault("painter", dict(steps=[880, 757, 522], cloth=0.78, hall=0.12, skin=0.0, arm=0.88))
            s.setdefault("painter", dict(steps=[800, 522], cloth=0.80, hall=0.12, skin=0.0))
            s["prompt"] = sh.get("prompt") or LOOK + f"{size} of {c['look']}, dressed in {c['wears']}, standing in {place['look']}. He {doing}. " + CLOTH + "The camera is almost still."
        else:
            files.append(HERE.parent / "motion_v4" / "data" / "cmu-82-08.npz")
            if s["clip"].startswith("v6:"):
                s["prompt"] = s["prompt"].replace("turns away and walks", "stands, takes three steps and stops, walking").replace("The camera follows slowly behind him.", "The camera stands still.")
        plain = {k: v for k, v in s.items() if k not in ("id", "models", "start", "voice", "key", "out", "text")}
        s["key"] = base.sha(VERSION, s["key"] if not s.get("clip", "").startswith("v6:") else "", plain, *files)
        s["out"] = str(self.work / "shots" / f"{s['key']}.mkv")
        return s

    def prompts(self, specs):
        for s in specs:
            s["kind_"], s["kind"] = s["kind"], "walk"  # V5 encodes prompts for walking shots only
        try:
            super().prompts(specs)
        finally:
            for s in specs:
                s["kind"] = s.pop("kind_")

    def render(self, specs):
        """One shot at a time: every V6 shot goes through the painter, and he needs
        the machine to himself."""
        ready = lambda s: Path(s["out"]).exists() and Path(s["out"]).with_suffix(".json").exists()
        t = time.time()
        for s in specs:
            if ready(s):
                self.log["reused"].append(f"{s['id']} {s['kind']}")
                continue
            self.log["made"].append(f"{s['id']} {s['kind']}")
            for take in range(self.a.retries + 1):
                f, t0 = Path(s["out"]).with_suffix(".spec.json"), time.time()
                f.write_text(json.dumps(dict(s, seed=s["seed"] + 1000 * take), ensure_ascii=False))
                base.say(f"  {s['id']} {s['kind']}: dựng {s['frames']} khung" + (f" (lần {take + 1})" if take else ""))
                with open(Path(s["out"]).with_suffix(".log"), "a") as lg:
                    code = subprocess.run([self.py, "-W", "ignore", "-m", "living.worker", str(f)], cwd=HERE, stdout=lg, stderr=lg).returncode
                j = Path(s["out"]).with_suffix(".json")
                faults = json.loads(j.read_text())["faults"] if code == 0 and j.exists() else ["máy dừng giữa chừng"]
                base.say(f"  {s['id']} xong sau {time.time() - t0:.0f} giây" + (f", lỗi: {', '.join(faults)}" if faults else ", kỹ thuật đạt"))
                if not faults:
                    break
            if code:
                raise SystemExit(f"Cảnh {s['id']} không dựng được:\n" + Path(s["out"]).with_suffix(".log").read_text()[-900:])
        self.clock("render", t)

    def finish(self, specs, out):
        """V5's editing; a film that uses CMU's recordings says so."""
        m = super().finish(specs, out)
        if any(s.get("clip", "").startswith(("cmu-", "v6:")) for s in specs):
            part = out.with_suffix(".part.mp4")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-map", "0", "-c", "copy", "-movflags", "+faststart", "-metadata", "comment=" + CREDIT, str(part)], check=True)
            part.replace(out)
        return m

    def run(self):
        """V5's run, with what a V6 script may add to a shot: joints, tripod, clip..."""
        from engine import plan

        script = plan.read(Path(self.a.script))
        extra = [q for sc in script["scenes"] for q in sc["shots"]]
        real = plan.direct

        def direct(*a, **k):
            out = real(*a, **k)
            if any("v6" in q for q in extra):
                assert len(out) == len(extra), "cảnh dài bị cắt đôi thì không ghép được phần v6"
                for sh, q in zip(out, extra):
                    sh.update(q.get("v6", {}))
                at = 0
                for sh in out:  # shots may have changed length
                    sh["start"], at = at, at + sh["frames"]
            return out

        plan.direct = direct
        try:
            return super().run()
        finally:
            plan.direct = real


def _v5_studio(a):
    return base.Studio(a)


def main():
    real = base.Studio
    base.Studio = Studio
    try:
        return base.main()
    finally:
        base.Studio = real


if __name__ == "__main__":
    sys.exit(main())
