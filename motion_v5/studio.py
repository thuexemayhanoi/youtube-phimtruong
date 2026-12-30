#!/usr/bin/env python3
"""Auto Film Engine V5. One command from a script to a finished film:

    python3 studio.py --script motion_v5/scripts/hung-dao-15s.json --auto

script -> shots -> cast -> set -> action -> voice -> lips -> acting -> camera ->
light -> effects -> sound -> render -> edit -> QA -> MP4.

Everything is kept by the fingerprint of what went into it. Run it again after a
power cut and it goes on; change one line and only what depends on that line is
made again. No paid service, no graphics card needed."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
HOME = Path(os.environ.get("V5_HOME", Path.home() / ".cache" / "motion_v5"))


def say(*a):
    print(*a, flush=True)


def sha(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p.read_bytes() if isinstance(p, Path) else json.dumps(p, sort_keys=True, ensure_ascii=False).encode())
    return h.hexdigest()[:16]


def machine():
    info = Path("/proc/cpuinfo").read_text() if Path("/proc/cpuinfo").exists() else ""
    mem = Path("/proc/meminfo").read_text() if Path("/proc/meminfo").exists() else "MemAvailable: 8000000"
    ram = int(mem.split("MemAvailable:")[1].split()[0]) / 1e6
    gpu = shutil.which("nvidia-smi") is not None and subprocess.run(["nvidia-smi"], capture_output=True).returncode == 0
    return dict(cpu=os.cpu_count(), ram_free_gb=round(ram, 1), matrix_unit="amx_bf16" in info, bf16="avx512_bf16" in info or "amx_bf16" in info, gpu=gpu,
                disk_free_gb=round(shutil.disk_usage(HOME if HOME.exists() else Path.home()).free / 1e9, 1))


class Studio:
    def __init__(self, a):
        self.a = a
        self.cast = json.loads((HERE / "cast" / "cast.json").read_text())
        self.sets = json.loads((HERE / "sets" / "sets.json").read_text())
        self.models = Path(a.models)
        self.work = HOME / "work"
        for d in ("voice", "text", "shots"):
            (self.work / d).mkdir(parents=True, exist_ok=True)
        self.py = sys.executable
        self.log = dict(machine=machine(), made=[], reused=[], seconds={})
        self.hw = self.log["machine"]

    def clock(self, name, t):
        self.log["seconds"][name] = round(self.log["seconds"].get(name, 0) + time.time() - t, 1)

    # ------------------------------------------------------------------ voice
    def voice(self, text, who, mood):
        """Speak a line (VieNeu-TTS, Apache-2.0, on this machine) and time its sounds."""
        c = self.cast[who]
        speed = round(c.get("speed", 1.0) * {"lo lắng": 1.03, "tức giận": 1.05, "buồn": 0.92, "suy tư": 0.94, "cương quyết": 0.97}.get(mood, 1.0), 3)
        key = sha("voice3", text, c["voice"], speed)
        wav, meta = self.work / "voice" / f"{key}.wav", self.work / "voice" / f"{key}.json"
        t = time.time()
        shipped = HERE / "voices" / f"{key}.json"  # lines already spoken and kept in the repository
        if not meta.exists() and shipped.exists():
            shutil.copy(shipped.with_suffix(".wav"), wav)
            shutil.copy(shipped, meta)
        if not meta.exists():
            tts = Path(self.a.tts)
            py = Path(os.environ.get("VIENEU_TTS_HOME", Path.home() / ".vieneu-tts")) / "venv" / "bin" / "python"
            box = self.work / "voice" / f"{key}.d"
            box.mkdir(exist_ok=True)
            (box / "lines.json").write_text(json.dumps([dict(id="v", text=text, voice=c["voice"], speed=speed)], ensure_ascii=False))
            if not (tts.exists() and py.exists()):
                raise SystemExit("Chưa cài giọng đọc tiếng Việt. Chạy: python3 motion_v5/setup_models.py --voice")
            r = subprocess.run([str(py), str(tts), "lines", str(box / "lines.json"), str(box / "out")], capture_output=True, text=True)
            if r.returncode or not (box / "out" / "v.wav").exists():
                raise SystemExit("Giọng đọc lỗi:\n" + r.stderr[-800:])
            import soundfile as sf

            from engine.act import phones

            shutil.copy(box / "out" / "v.wav", wav)
            w, sr = sf.read(wav)
            ph, miss = phones(w if w.ndim == 1 else w.mean(1), sr, text)
            meta.write_text(json.dumps(dict(text=text, who=who, seconds=len(w) / sr, phones=ph, misfit=round(miss, 2)), ensure_ascii=False))
            shutil.rmtree(box)
            self.log["made"].append(f"giọng: {text[:40]}")
        else:
            self.log["reused"].append(f"giọng: {text[:40]}")
        self.clock("voice", t)
        return dict(json.loads(meta.read_text()), wav=str(wav))

    # ------------------------------------------------------------------- shots
    def spec(self, sh):
        """Everything a shot depends on, and nothing it does not."""
        c = self.cast[sh["who"]]
        s = dict(sh, cast_spec=c, set_spec=self.sets[sh["set"]], models=str(self.models))
        place = self.sets[sh["set"]]
        files = [HERE / "sets" / (sh["kind"] == "walk" and place.get("walk_plate") or place["plate"])]
        code = ["shot", "walk", "worker", "air"] + (["act", "face"] if sh["kind"] == "close" else ["cloth", "video", "cutout"])
        files += [HERE / "engine" / f"{m}.py" for m in code]
        if sh["kind"] == "close":
            f = c["plates"][sh["size"]]["file"]
            files += [HERE / "cast" / f"{f}.webp", HERE / "cast" / f"{f}.parts.webp"]
            other = self.cast.get(sh.get("over"), {}).get("plates", {}).get("back")
            if other:
                s["over_plate"] = other
                files.append(HERE / "cast" / f"{other['file']}.webp")
            text = sh.get("say") or sh.get("hears")
            if text:
                v = self.voice(text, sh.get("hears_who") or sh["who"], sh.get("hears_mood") or sh["mood"])
                s["voice"] = v
                files.append(Path(v["wav"]))
        else:
            files.append(HERE.parent / "motion_v4" / "data" / f"{sh['clip']}.npz")
            from engine.plan import whole

            fine, back = self.a.quality == "final", c["plates"].get("back")
            if back:
                files.append(HERE / "cast" / f"{back['file']}.webp")
            # How far the painter may leave the guide. A robe cut from the actor's own
            # photograph needs little; a bare figure needs a lot.
            steps = [650, 400] if back and whole(back) else [820, 522] if back else [700, 522]
            s.update(paint_size=[1280, 704] if fine else [832, 480], paint_steps=steps, strength=steps[0] / 1000, hold=0.30,
                     prompt=f"Photorealistic historical drama film, 35mm, low key lighting. Rear view of {c['look']} who turns away and {sh['pace']} into {place['look']}. "
                            "He is backlit: his figure is dark against warm glowing haze, with a thin rim of amber lamplight on his shoulders and sleeves. "
                            f"He wears {c['wears']}. The hem and the sleeves swing with every step. {place['detail'] if sh['facing'] > 0 else place['detail'].replace('left', 'right')}. "
                            "Muted brown and amber colours, deep shadows, soft contrast, film grain. The camera follows slowly behind him.")
        plain = {k: v for k, v in s.items() if k not in ("id", "models", "start", "voice")}
        s["key"] = sha(plain, s.get("voice", {}).get("text", ""), *files)
        s["out"] = str(self.work / "shots" / f"{s['key']}.mkv")
        return s

    def prompts(self, specs):
        need = []
        for s in specs:
            if s["kind"] == "walk":
                f = self.work / "text" / f"{sha(s['prompt'])}.npy"
                s["text"] = str(f)
                if not f.exists() and not Path(s["out"]).exists():
                    need.append((s["prompt"], f))
        if need:
            t = time.time()
            job = self.work / "text" / "job.json"
            job.write_text(json.dumps([[p, str(f)] for p, f in need]))
            code = ("import json,sys,numpy as np;from engine.video import encode_text as e;j=json.load(open(sys.argv[2]));"
                    "[np.save(f,x) for (p,f),x in zip(j,e(sys.argv[1],[p for p,f in j]))]")
            subprocess.run([self.py, "-W", "ignore", "-c", code, str(self.models), str(job)], cwd=HERE, check=True)
            self.clock("prompt", t)

    def render(self, specs):
        """Shots are independent: run as many at once as the memory allows. The
        painter needs the machine to itself."""
        todo = [s for s in specs if not (Path(s["out"]).exists() and Path(s["out"]).with_suffix(".json").exists())]
        for s in specs:
            (self.log["made"] if s in todo else self.log["reused"]).append(f"{s['id']} {s['kind']}")
        side = max(1, min(self.hw["cpu"] // 2, int(self.hw["ram_free_gb"] // 3.2)))
        if self.a.jobs:
            side = self.a.jobs
        t = time.time()
        for kind, width in (("close", side), ("walk", 1)):
            queue = [(s, 0) for s in todo if s["kind"] == kind]
            live = []
            while queue or live:
                while queue and len(live) < width:
                    s, take = queue.pop(0)
                    f = Path(s["out"]).with_suffix(".spec.json")
                    f.write_text(json.dumps(dict(s, seed=s["seed"] + 1000 * take), ensure_ascii=False))
                    say(f"  {s['id']} {kind}: dựng {s['frames']} khung" + (f" (lần {take + 1})" if take else ""))
                    lg = open(Path(s["out"]).with_suffix(".log"), "a")
                    live.append((subprocess.Popen([self.py, "-W", "ignore", "-m", "engine.worker", str(f)], cwd=HERE, stdout=lg, stderr=lg), s, take, time.time()))
                time.sleep(0.5)
                for q in list(live):
                    p, s, take, t0 = q
                    if p.poll() is None:
                        continue
                    live.remove(q)
                    f = Path(s["out"]).with_suffix(".json")
                    faults = json.loads(f.read_text())["faults"] if p.returncode == 0 and f.exists() else ["máy dừng giữa chừng"]
                    say(f"  {s['id']} xong sau {time.time() - t0:.0f} giây" + (f", lỗi: {', '.join(faults)}" if faults else ", kỹ thuật đạt"))
                    if faults and take < self.a.retries:
                        queue.append((s, take + 1))
                    elif p.returncode:
                        tail = Path(s["out"]).with_suffix(".log").read_text()[-900:]
                        raise SystemExit(f"Cảnh {s['id']} không dựng được sau {take + 1} lần:\n{tail}")
        self.clock("render", t)

    # -------------------------------------------------------------------- film
    def finish(self, specs, out):
        import soundfile as sf

        from engine import qa, sound
        from engine.act import FPS

        t = time.time()
        total = sum(s["frames"] for s in specs)
        voices, steps, cloth, heard = [], [], None, set()
        for s in specs:
            at0 = s["start"] / FPS
            if "voice" in s and s["voice"]["wav"] not in heard:
                w, sr = sf.read(s["voice"]["wav"])
                voices.append((w if w.ndim == 1 else w.mean(1), sr, at0 + s["voice_at"], 0.5 - 0.07 * s["facing"], 0.3))
                heard.add(s["voice"]["wav"])
            if s["kind"] == "walk":
                m = json.loads(Path(s["out"]).with_suffix(".json").read_text())
                steps += [(at0 + a, k, w) for a, k, w in m["steps"]]
                import numpy as np

                cloth = (FPS, np.array(m["cloth"]), at0) if cloth is None else cloth
        cuts = [s["start"] / FPS for s in specs[1:]]
        accents = [c for c, s in zip(cuts, specs[1:]) if s["kind"] == "walk"]  # one stroke, where the scene turns
        x = sound.mix(total / FPS, voices, steps, cloth, accents, music=not self.a.no_music)
        base = out.with_suffix("")
        raw = self.work / "mix.wav"
        sound.save(raw, x)
        probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
        j = json.loads(probe[probe.rfind("{"):probe.rfind("}") + 1])
        norm = (f"loudnorm=I=-16:TP=-1.5:LRA=11:linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
                f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}")
        lst = self.work / "cut.txt"
        lst.write_text("".join(f"file '{s['out']}'\n" for s in specs))
        size = "" if self.a.quality == "final" else ",scale=854:480:flags=lanczos"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(raw), "-map", "0:v", "-map", "1:a",
                        "-vf", "format=gbrp,scale=out_color_matrix=bt709:out_range=tv" + size + ",format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-maxrate", "9M", "-bufsize", "18M",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-r", str(FPS),
                        "-af", norm, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-frames:v", str(total), "-movflags", "+faststart",
                        "-metadata", f"title={self.title}", "-metadata", "comment=Hình và giọng do AI tạo (AI-generated). Motion data: The 100STYLE Dataset, Ian Mason (CC BY 4.0), modified.",
                        str(out)], check=True)
        srt = []
        stamp = lambda q: f"{int(q // 3600):02d}:{int(q // 60 % 60):02d}:{int(q % 60):02d},{int(round(q % 1 * 1000)) % 1000:03d}"
        for s in specs:
            if s.get("say") and s.get("part", 0) == 0:
                a = s["start"] / FPS + s["voice_at"]
                srt.append(f"{len(srt) + 1}\n{stamp(a)} --> {stamp(a + s['voice_len'] + 0.25)}\n{s['say']}\n")
        Path(str(base) + ".srt").write_text("\n".join(srt), encoding="utf-8")
        self.clock("edit", t)
        probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate,nb_frames,duration", "-of", "json", str(out)], capture_output=True, text=True).stdout)
        v = next(q for q in probe["streams"] if q["codec_type"] == "video")
        au = next(q for q in probe["streams"] if q["codec_type"] == "audio")
        faults = []
        if int(v["nb_frames"]) != total:
            faults.append(f"thiếu khung: {v['nb_frames']}/{total}")
        if abs(float(au["duration"]) - total / FPS) > 0.06:
            faults.append("tiếng và hình không bằng nhau")
        snd = qa.sound(out)
        if not -18 < snd["lufs"] < -14 or snd["true_peak"] > -0.9:
            faults.append("âm lượng ngoài chuẩn")
        return dict(file=str(out), width=v["width"], height=v["height"], fps=v["avg_frame_rate"], frames=int(v["nb_frames"]), seconds=total / FPS, sound=snd, faults=faults)

    def run(self):
        from engine import plan

        t0 = time.time()
        a = self.a
        src = Path(a.script)
        script = plan.read(src)
        self.title = script.get("title") or src.stem
        if self.hw["disk_free_gb"] < 3:
            raise SystemExit("Ổ đĩa còn dưới 3 GB, cần dọn trước khi dựng.")
        shots = plan.direct(script, self.cast, self.sets, lambda text, who, mood: self.voice(text, who, mood)["seconds"])
        specs = [self.spec(s) for s in shots]
        out = Path(a.out or HERE / "out" / f"{src.stem}.mp4").resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        say(f"{self.title}: {len(specs)} cảnh, {sum(s['frames'] for s in specs) / 24:.1f} giây")
        for s in specs:
            say(f"  {s['id']} {s['seconds']:.1f}s {self.cast[s['who']]['name']}: " + (f"“{s['say']}” ({s['mood']})" if s.get("say") else s.get("do") or "nghe") + (f" (chú ý: {s['note']})" if s.get("note") else ""))
        if a.plan:
            return
        if a.shots:
            pick = [s for s in specs if s["id"] in a.shots.split(",")]
            self.prompts(pick)
            self.render(pick)
            for s in pick:
                say(s["id"], s["out"])
            return
        self.prompts(specs)
        self.render(specs)
        film = self.finish(specs, out)
        self.log["seconds"]["total"] = round(time.time() - t0, 1)
        report = dict(film=film, run=self.log, shots=[dict(id=s["id"], kind=s["kind"], key=s["key"], seconds=s["seconds"], **json.loads(Path(s["out"]).with_suffix(".json").read_text())) for s in specs])
        out.with_suffix(".qa.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
        bad = film["faults"] + [f"{s['id']}: {f}" for s in report["shots"] for f in s["faults"]]
        say(f"Xong {self.log['seconds']['total']:.0f} giây. Dựng mới: {len(self.log['made'])}, dùng lại: {len(self.log['reused'])}.")
        say("Kỹ thuật: " + ("còn lỗi: " + "; ".join(bad) if bad else "đạt") + ". Diễn xuất và độ thật cần người xem duyệt.")
        say(str(out))
        return 1 if bad else 0


def main():
    p = argparse.ArgumentParser(description="Kịch bản vào, phim ra. Không cần card đồ họa, không dùng dịch vụ trả phí.")
    p.add_argument("--script", required=True, help="kịch bản .json, .txt hoặc .xlsx")
    p.add_argument("--auto", action="store_true", help="tự làm hết, không hỏi (đây là cách chạy duy nhất hiện nay)")
    p.add_argument("--quality", choices=("preview", "final"), default="final", help="preview: 480p, cảnh đi xong nhanh gần gấp đôi; final: 720p")
    p.add_argument("--out")
    p.add_argument("--plan", action="store_true", help="chỉ in danh sách cảnh")
    p.add_argument("--shots", help="chỉ dựng các cảnh này, ví dụ S02,S03")
    p.add_argument("--retries", type=int, default=1, help="số lần dựng lại một cảnh lỗi")
    p.add_argument("--jobs", type=int, default=0, help="số cảnh cận dựng cùng lúc (0 = tự tính)")
    p.add_argument("--no-music", action="store_true")
    p.add_argument("--models", default=str(HOME / "models"))
    p.add_argument("--tts", default=os.environ.get("VIENEU_TTS", str(HOME / "vieneu-tts" / "scripts" / "vieneu_tts.py")))
    return Studio(p.parse_args()).run() or 0


if __name__ == "__main__":
    sys.exit(main())
