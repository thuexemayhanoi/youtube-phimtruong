#!/usr/bin/env python3
"""Auto Film Engine V6: V5's film with living bodies. Same script, same command line:

    python3 motion_v6/studio.py --script motion_v5/scripts/hung-dao-15s.json --auto

Plan, voice, faces, sets, sound and editing are V5's own code. Shots go through
living/ and are kept under ~/.cache/motion_v6 by a fingerprint that holds the V6
version, the seed, the recording and every number that shapes the motion, so the
two engines can never hand each other an old picture."""

import json
import os
import shutil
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
        if not a.out:  # V5 would write over its own film of the same name
            a.out = str(HERE / "out" / f"{Path(a.script).stem}.mp4")
        self.voices = self.work  # lines spoken for V5 are the same lines
        self.work = HOME / "work"
        for d in ("voice", "text", "shots", "paint"):
            (self.work / d).mkdir(parents=True, exist_ok=True)

    def voice(self, text, who, mood):
        for f in (HERE / "voices").glob("*.*"):  # lines of V6's own scripts, spoken once and kept here
            if not (self.work / "voice" / f.name).exists():
                shutil.copy(f, self.work / "voice" / f.name)
        return super().voice(text, who, mood)

    def spec(self, sh):
        if sh["kind"] == "walk" and "back" not in self.cast[sh["who"]]["plates"]:
            raise SystemExit(f"Cảnh {sh['id']}: {self.cast[sh['who']]['name']} chưa có ảnh nhìn từ sau lưng nên V6 không dựng được cảnh đi. Làm ảnh đó bằng motion_v5/cast/make_back.py, hoặc dựng bằng V5.")
        if sh["kind"] == "walk" and sh.get("clip") == "st-di-rung" and sh["seconds"] <= 4.4:
            sh = dict(sh, clip=play.WALK[0], clip_start=play.WALK[1])  # a sounder recording, long enough for this shot
        s = super().spec(dict(sh, clip="st-di-rung") if sh.get("clip", "").startswith("v6:") else sh)
        if sh["kind"] == "walk":
            s["clip"] = sh["clip"]
            s.setdefault("free", dict(cloth=1.0, foot=0.25, hall=0.12))
        # A new walk must not have the close shots made again, nor the other way round.
        other = {"close": ("walkshot.py", "gait.py", "boots.py", "hall.py"), "walk": ("body.py", "hand.py")}[s["kind"]]
        files = [f for f in sorted((HERE / "living").glob("*.py")) if f.name not in other]
        V4 = HERE.parent / "motion_v4"
        files += [V4 / "clips.py", V4 / "skeleton.py", V4 / "retarget.py", V4 / "live.py", V4 / "data" / "100s-dung-tho.npz"]
        files += [HERE.parent / "motion_v2" / "rig.py", HERE.parent / "motion_v2" / "actor.npz"]
        if s["kind"] == "close":
            files += [V5 / "engine" / "video.py", V5 / "engine" / "cutout.py", V4 / "data" / f"{play.body_keys(sh)[3]}.npz"]
            c, place = s["cast_spec"], s["set_spec"]
            files += (HERE / "cast").glob(f"{c['plates'][s['size']]['file']}-ao.webp")  # his robe without his head
            size = "Close-up" if s["size"] == "close" else "Medium shot from head to waist"
            doing = sh.get("shows") or ("speaks quietly, worried, his chest rising and sinking" if s.get("say") and s["mood"] in ("lo lắng", "buồn") else
                                        "speaks firmly, his chest filling and his shoulders settling" if s.get("say") else
                                        "lifts one hand off his belt to shoulder height, open palm facing forward, holds it, then slowly lowers it back" if s.get("gesture") else
                                        "bows his head in thought, his chest sinking, then draws a deep breath and lifts his head, his shoulders opening" if all(play.bows(sh.get("do"))) else
                                        "bows his head, his chest sinking, and stays bowed" if play.bows(sh.get("do"))[0] else
                                        "stands and listens, breathing slowly, his chest and shoulders rising and sinking a little")
            if s.get("gesture"):  # an arm that was never in the photograph: one more step, more freedom, only there
                s.setdefault("painter", dict(steps=[880, 757, 522], cloth=0.78, hall=0.12, skin=0.0, arm=0.88))
            s.setdefault("painter", dict(steps=[800, 522], cloth=0.80, hall=0.12, skin=0.0))
            s["prompt"] = sh.get("prompt") or LOOK + f"{size} of {c['look']}, dressed in {c['wears']}, standing in {place['look']}. He {doing}. " + CLOTH + "The camera is almost still."
        else:
            files.append(V4 / "data" / "cmu-82-08.npz")
            files += sorted((HERE / "sets").glob(f"{sh['set']}-*.*"))
            if s.get("tripod") is not None:
                files.append(HERE.parent / s["tripod"]["photo"] if s["tripod"].get("photo") else V5 / "sets" / s["set_spec"]["plate"])
            if s["clip"].startswith("v6:"):
                s["prompt"] = s["prompt"].replace("turns away and walks", "stands, takes three steps and stops, walking").replace("The camera follows slowly behind him.", "The camera stands still.")
        plain = {k: v for k, v in s.items() if k not in ("id", "models", "start", "voice", "key", "out", "text")}
        s["key"] = base.sha(VERSION, s["key"], plain, *files)
        s["out"] = str(self.work / "shots" / f"{s['key']}.mkv")
        return s

    def room_for_a_hand(self, sh, asked):
        """A gesture needs a picture that shows the belt, and time to come down again.
        Said before anything is rendered, not found out an hour later."""
        from engine import plan

        if sh["size"] != "medium" and "size" not in asked:
            left = sh["facing"] > 0
            sh.update(size="medium", over=None, framing=dict(face=0.200, x=0.41 if left else 0.59, y=0.300), camera=dict(push=0.045, slide=10 * sh["facing"], rise=-6))
        p = self.cast[sh["who"]]["plates"].get(sh["size"], {})
        if sh["kind"] != "close" or not (p.get("waist") or p.get("file") in play.WAIST):
            raise SystemExit(f"Cảnh {sh['id']}: ảnh cỡ {sh['size']} của {self.cast[sh['who']]['name']} không thấy đai lưng nên không làm được động tác tay. Dùng cỡ medium, hoặc ghi thêm \"waist\" cho ảnh đó trong cast.json.")
        if sh["seconds"] < play.NEEDS:
            base.say(f"  {sh['id']}: kéo dài từ {sh['seconds']:.1f} lên {play.NEEDS:.1f} giây để tay kịp hạ xuống")
            sh["frames"] = round(play.NEEDS * 24)
            sh["seconds"] = sh["frames"] / 24
            if "beats" not in asked:
                sh["beats"] = plan.talk_beats(sh["mood"], sh["voice_at"], sh["voice_at"] + sh["voice_len"], sh["seconds"]) if sh.get("say") else plan.beats_for(sh["do"], sh["mood"], sh["seconds"])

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
                Path(s["out"]).with_suffix(".json").unlink(missing_ok=True)  # a take cut short must not pass for the one before it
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
        if m["sound"]["true_peak"] > -1.2:
            m = self.quieter(m, out)
        if any(s.get("clip", "").startswith(("cmu-", "v6:")) for s in specs):
            part = out.with_suffix(".part.mp4")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-map", "0", "-c", "copy", "-movflags", "+faststart", "-metadata", "comment=" + CREDIT, str(part)], check=True)
            part.replace(out)
        return m

    def quieter(self, m, out):
        """Boots that land on time land harder, and the peaks came out over the limit. The
        same mix once more, same loudness, with more room above it."""
        from engine import qa

        raw = self.work / "mix.wav"
        goal = "loudnorm=I=-15.7:TP=-2:LRA=11"
        probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af", goal + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
        j = json.loads(probe[probe.rfind("{"):probe.rfind("}") + 1])
        norm = goal + f":linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}"
        part = out.with_suffix(".part.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-i", str(raw), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", norm + ",alimiter=limit=0.80:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", "-map_metadata", "0", str(part)], check=True)
        part.replace(out)
        m["sound"] = qa.sound(out)
        good = -18 < m["sound"]["lufs"] < -14 and m["sound"]["true_peak"] <= -0.9
        m["faults"] = [q for q in m["faults"] if q != "âm lượng ngoài chuẩn"] + ([] if good else ["âm lượng ngoài chuẩn"])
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
                    if "beats" in q.get("v6", {}):
                        sh["own_beats"] = True
                    if sh.get("gesture"):
                        self.room_for_a_hand(sh, q["v6"])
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
