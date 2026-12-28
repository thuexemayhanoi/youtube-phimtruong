"""CLI with atomic H.264 segments. From cinematic_v3: python -m pipeline.render 1."""

from pathlib import Path
import argparse, hashlib, json, time, subprocess as sp, resource

from characters.lock import check
from camera.direction import CUTS
from pipeline.scene import World, render

OUT = Path("evidence")
FF = ["ffmpeg", "-nostdin", "-y", "-v", "error"]
PROFILE = {"low": (854, 480), "preview": (1280, 720), "final": (1920, 1080)}


def source_key(n, profile, scope):
    digest = hashlib.sha256(f"{n}-{profile}-{scope}".encode())
    files = [
        "pipeline/render.py",
        "pipeline/scene.py",
        "camera/direction.py",
        "characters/actor.py",
        "characters/actor.frag",
        "characters/references.json",
        "motion/acting.py",
        "environment/trail.py",
        "../motion_v2/stage.py",
        "../motion_v2/rig.py",
        "../motion_v2/cast.py",
        "../motion_v2/actor.npz",
        "../motion_v2/speech.py",
        "../motion_v2/movement.py",
        "../motion_v2/plates.py",
    ]
    if n == 3:
        files.extend(["audio/vi.json", "characters/portrait.py"])
    if n >= 4:
        files.append("characters/regalia.py")
    if n == 5:
        files.extend(["vfx/tempest.py", "../assets/vn-sttt/VN-STTT-FX-016.jpg"])
    bg = {1: "EN-010", 2: "EN-012", 3: "FX-005", 4: "EN-014", 5: "FX-002"}[n]
    files.append(f"../assets/vn-sttt/VN-STTT-{bg}.jpg")
    for file in files:
        digest.update(Path(file).read_bytes())
    return digest.hexdigest()


def checked(file, frames):
    if not file.is_file():
        return False
    value = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "csv=p=0",
            str(file),
        ]
    )
    return int(value) == frames


def encode(stage, n, path, start, stop, scope):
    w, h = stage.size
    tmp = path.with_suffix(".part.mp4")
    vf = ["-vf", f"crop={w}:{round(w/2.39/2)*2}"] if scope else []
    proc = sp.Popen(
        FF
        + [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{w}x{h}",
            "-r",
            "24",
            "-i",
            "-",
            *vf,
            "-an",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-threads",
            "2",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-movflags",
            "+faststart",
            str(tmp),
        ],
        stdin=sp.PIPE,
    )
    try:
        for frame in range(start, stop):
            proc.stdin.write(render(stage, n, frame).tobytes())
    finally:
        proc.stdin.close()
        rc = proc.wait()
    if rc or not checked(tmp, stop - start):
        raise RuntimeError(f"Invalid segment {tmp}")
    tmp.replace(path)


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def cache_ok(movie, expected):
    """A partial log, stale cut or altered MP4 is a miss, not a reason to stop."""
    try:
        record = json.loads(movie.with_suffix(".json").read_text())
        return all(record.get(k) == v for k, v in expected.items()) and record[
            "sha256"
        ] == sha(movie)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False


def save_record(movie, record):
    tmp = movie.with_suffix(".json.part")
    tmp.write_text(json.dumps(record, indent=2) + "\n")
    tmp.replace(movie.with_suffix(".json"))


def movie(n, profile, scope):
    check()
    label = f"test-{n:02}" + ("-scope" if scope else "")
    key = source_key(n, profile, scope)
    out = OUT if profile == "preview" and not scope else OUT / profile
    out.mkdir(exist_ok=True, parents=True)
    target = out / (label + ".mp4")
    audio = Path(f"audio/test-{n:02}.wav")
    # Only reuse a verified export. Remux audio from cached segments on sound changes.
    if cache_ok(
        target,
        dict(profile=profile, scope=scope, source_key=key, audio_sha256=sha(audio)),
    ):
        print(label, "verified existing export", flush=True)
        return
    folder = Path(".cache") / label / key
    folder.mkdir(exist_ok=True, parents=True)
    stage = None
    clips = []
    timing = []
    for shot, (a, b) in enumerate(zip(CUTS[n], CUTS[n][1:]), 1):
        for start in range(a, b, 72):
            stop = min(b, start + 72)
            path = folder / f"{start:04}.mp4"
            log = path.with_suffix(".json")
            if not cache_ok(path, dict(shot=shot, start=start, end_exclusive=stop)):
                tic = time.monotonic()
                if stage is None:
                    if n == 3:
                        from characters.portrait import Dialogue

                        stage = Dialogue(*PROFILE[profile], samples=2)
                    else:
                        stage = World(*PROFILE[profile], samples=2)
                encode(stage, n, path, start, stop, scope)
                record = dict(
                    shot=shot,
                    start=start,
                    end_exclusive=stop,
                    wall_s=round(time.monotonic() - tic, 3),
                    python_peak_MiB=round(
                        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1
                    ),
                )
                print(label, record, flush=True)
                record["sha256"] = sha(path)
                save_record(path, record)
            timing.append(json.loads(log.read_text()))
            clips.append(f"file '{path.name}'\n")
    playlist = folder / "join.txt"
    playlist.write_text("".join(clips))
    tmp = folder / "mux.mp4"
    sp.run(
        FF
        + [
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(playlist),
            "-i",
            str(audio),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            str(tmp),
        ],
        check=True,
    )
    if not checked(tmp, CUTS[n][-1]):
        raise RuntimeError("Missing output frames")
    tmp.replace(target)
    report = dict(
        profile=profile,
        scope=scope,
        source_key=key,
        segments=timing,
        audio_sha256=hashlib.sha256(audio.read_bytes()).hexdigest(),
        sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
    )
    save_record(target, report)
    print(label, "wall_s", round(sum(r["wall_s"] for r in timing), 2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("ids", nargs="+", type=int, choices=list(CUTS))
    parser.add_argument("--profile", default="preview", choices=list(PROFILE))
    parser.add_argument("--scope", action="store_true")
    args = parser.parse_args()
    for n in args.ids:
        movie(n, args.profile, args.scope)
