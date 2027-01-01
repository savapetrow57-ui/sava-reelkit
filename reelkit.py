#!/usr/bin/env python3
"""Sava ReelKit: reproducible, offline vertical-video finishing."""
from __future__ import annotations

import argparse
import csv
import html
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

__version__ = "0.1.0"
DEFAULTS = {"width": 1080, "height": 1920, "fps": 25, "crf": 18,
            "fit": "crop", "target_lufs": -16.0, "true_peak": -1.5}

class ProjectError(Exception):
    """A user-correctable error."""


def run(argv: list[str], cwd: Path | None = None, capture: bool = True) -> str:
    try:
        proc = subprocess.run(argv, cwd=cwd, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE if capture else None,
                              stderr=subprocess.PIPE, text=True, check=True)
        return proc.stdout or ""
    except FileNotFoundError as e:
        raise ProjectError(f"Missing executable: {argv[0]}") from e
    except subprocess.CalledProcessError as e:
        raise ProjectError(f"{argv[0]} failed: {(e.stderr or '').strip()[-1800:]}") from e


def ffprobe(path: Path) -> dict[str, Any]:
    return json.loads(run(["ffprobe", "-v", "error", "-show_format",
                           "-show_streams", "-of", "json", str(path)]))


def seconds(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ProjectError(f"{label} must be a number of seconds")
    v = float(value)
    if not math.isfinite(v) or v < 0:
        raise ProjectError(f"{label} must be finite and nonnegative")
    return v


def asset(root: Path, value: Any) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ProjectError("Asset must be a nonempty relative file path")
    p = Path(value)
    if p.is_absolute() or "://" in value:
        raise ProjectError(f"Only local relative files are allowed: {value}")
    resolved = (root / p).resolve()
    if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
        raise ProjectError(f"Asset not found in project: {value}")
    return resolved


def probe_duration(meta: dict[str, Any]) -> float:
    try:
        return float(meta["format"]["duration"])
    except (KeyError, ValueError, TypeError) as e:
        raise ProjectError("Input must have a known duration") from e


def stream(meta: dict[str, Any], kind: str) -> dict[str, Any] | None:
    return next((s for s in meta.get("streams", []) if s.get("codec_type") == kind), None)


def load_project(path: Path, inspect_assets: bool = True) -> dict[str, Any]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProjectError(f"Cannot read project JSON: {exc}") from exc
    if not isinstance(raw, dict) or raw.get("version") != 1:
        raise ProjectError("Project must be an object with version: 1")
    if not isinstance(raw.get("title"), str) or not raw["title"].strip():
        raise ProjectError("Project title is required")
    settings = {**DEFAULTS, **raw.get("settings", {})}
    for key in ("width", "height", "fps", "crf"):
        if type(settings[key]) is not int:
            raise ProjectError(f"{key} must be an integer")
    w, h = settings["width"], settings["height"]
    if not (160 <= w <= 2160 and 160 <= h <= 3840 and w % 2 == h % 2 == 0):
        raise ProjectError("Dimensions must be positive even integers within supported range")
    if not (1 <= settings["fps"] <= 60 and 0 <= settings["crf"] <= 35):
        raise ProjectError("FPS must be 1–60 and CRF 0–35")
    if settings["fit"] not in ("crop", "pad"):
        raise ProjectError("fit must be crop or pad")
    for key, lo, hi in (("target_lufs", -30, -10), ("true_peak", -8, -0.5)):
        v = settings[key]
        if type(v) not in (int, float) or not math.isfinite(v) or not lo <= v <= hi:
            raise ProjectError(f"{key} must be between {lo} and {hi}")
    if not isinstance(raw.get("clips"), list) or not raw["clips"]:
        raise ProjectError("clips must contain at least one clip")
    if len(raw["clips"]) > 200:
        raise ProjectError("At most 200 clips are supported")
    clips = []
    timeline = 0.0
    root = path.resolve().parent
    probes = {}
    for i, clip in enumerate(raw["clips"]):
        if not isinstance(clip, dict):
            raise ProjectError(f"Clip {i+1} must be an object")
        start, end = seconds(clip.get("start", 0), "start"), seconds(clip.get("end"), "end")
        if end <= start or end - start < 1 / settings["fps"]:
            raise ProjectError(f"Clip {i+1} needs at least one frame")
        local = asset(root, clip.get("file"))
        fit = clip.get("fit", settings["fit"])
        if fit not in ("crop", "pad"):
            raise ProjectError(f"Invalid fit for clip {i+1}")
        dur = end - start
        # Round each clip to the target frame grid so captions and cuts agree.
        frames = max(1, round(dur * settings["fps"]))
        dur = frames / settings["fps"]
        if inspect_assets:
            if local not in probes:
                probes[local] = ffprobe(local)
            meta = probes[local]
            if not stream(meta, "video"):
                raise ProjectError(f"No video stream: {clip['file']}")
            if end > probe_duration(meta) + 0.04:
                raise ProjectError(f"Clip {i+1} exceeds source duration")
        else:
            meta = {}
        clips.append({**clip, "path": local, "start": start, "end": end,
                      "duration": dur, "frames": frames, "timeline_in": timeline,
                      "timeline_out": timeline + dur, "fit": fit, "meta": meta})
        timeline += dur
    captions = raw.get("captions", [])
    if not isinstance(captions, list):
        raise ProjectError("captions must be a list")
    checked = []
    prev_end = 0.0
    for i, cap in enumerate(captions):
        if not isinstance(cap, dict):
            raise ProjectError("Each caption must be an object")
        a, b = seconds(cap.get("start"), "caption start"), seconds(cap.get("end"), "caption end")
        txt = cap.get("text")
        if b <= a or b > timeline + .001 or a < prev_end - .001:
            raise ProjectError(f"Caption {i+1} is overlapping or outside timeline")
        if not isinstance(txt, str) or not txt.strip() or len(txt) > 250 or "\n\n" in txt:
            raise ProjectError("Captions must be nonempty text (≤250 characters, no blank lines)")
        # Prevent subtitle markup and injected SRT blocks. Newlines remain allowed.
        txt = txt.replace("<", "‹").replace(">", "›").replace("{", "(").replace("}", ")").replace("\r", "")
        checked.append({"start": a, "end": b, "text": txt})
        prev_end = b
    voice = raw.get("audio")
    if voice is not None:
        voice = asset(root, voice)
        if inspect_assets and not stream(ffprobe(voice), "audio"):
            raise ProjectError("Replacement audio has no audio stream")
    return {"title": raw["title"], "settings": settings, "clips": clips,
            "captions": checked, "duration": timeline, "audio": voice}


def tc(t: float) -> str:
    ms = round(t * 1000)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{sec:02},{ms:03}"


def srt(captions: list[dict[str, Any]]) -> str:
    return "\n\n".join(f"{i}\n{tc(c['start'])} --> {tc(c['end'])}\n{c['text']}"
                         for i, c in enumerate(captions, 1)) + ("\n" if captions else "")


def output_dir(path: Path) -> Path:
    # Never overwrite existing files; a new release is always a new directory.
    path = path.resolve()
    try:
        path.mkdir(parents=True, exist_ok=False)
    except FileExistsError as e:
        raise ProjectError(f"Output directory already exists: {path}. Choose a new directory.") from e
    return path


def filter_video(settings: dict[str, Any], clip: dict[str, Any]) -> str:
    w, h, fps = settings["width"], settings["height"], settings["fps"]
    if clip["fit"] == "crop":
        geometry = f"scale={w}:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,crop={w}:{h}"
    else:
        geometry = f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2"
    return f"{geometry},setsar=1,fps={fps},tpad=stop_mode=clone:stop_duration=0.1,format=yuv420p"


def ffmpeg(args: list[str], cwd: Path | None = None) -> str:
    return run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-filter_threads", "2", "-filter_complex_threads", "2", *args], cwd)


def build_storyboard(project: dict[str, Any], out: Path) -> None:
    thumbs = out / "frames"
    thumbs.mkdir(exist_ok=True)
    records = []
    for i, c in enumerate(project["clips"], 1):
        thumb = thumbs / f"{i:03}.jpg"
        timestamp = min(c["end"] - .01, c["start"] + (c["end"] - c["start"]) / 2)
        ffmpeg(["-ss", f"{timestamp:.6f}", "-i", str(c["path"]), "-frames:v", "1",
                "-vf", filter_video({**project["settings"], "width": 270, "height": 480}, c),
                "-q:v", "3", str(thumb)])
        records.append({"shot": i, "from": round(c["timeline_in"], 3), "to": round(c["timeline_out"], 3),
                        "source": c["file"], "action": str(c.get("action", "")),
                        "prompt": str(c.get("prompt", "")), "frame": f"frames/{i:03}.jpg"})
    with (out / "storyboard.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    cards = []
    for r in records:
        cards.append(f"""<article><img src="{r['frame']}" alt="Shot {r['shot']}">
<p class="num">SHOT {r['shot']:02d} · {r['from']:.2f}–{r['to']:.2f}s</p>
<h2>{html.escape(r['action'] or r['source'])}</h2><p>{html.escape(r['prompt'])}</p></article>""")
    title = html.escape(project["title"])
    (out / "storyboard.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<style>body{{margin:0;padding:24px;background:#121b22;color:#e9edf0;font:16px system-ui,sans-serif}}main{{max-width:1300px;margin:auto}}h1{{line-height:1.15}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px}}article{{background:#1e2a32;border-radius:12px;padding:12px}}img{{width:100%;border-radius:8px;display:block}}.num{{color:#f3c985;font-weight:600;font-size:13px}}h2{{font-size:19px}}p{{line-height:1.45;overflow-wrap:anywhere}}</style>
<main><p>SAVA REELKIT · STORYBOARD</p><h1>{title}</h1><p>{project['duration']:.2f}s · {project['settings']['width']}×{project['settings']['height']} · {project['settings']['fps']} fps</p>
<div class="grid">{''.join(cards)}</div></main></html>""", encoding="utf-8")
    (out / "captions.srt").write_text(srt(project["captions"]), encoding="utf-8")


def loudness(path: Path, target: float = -16.0, peak: float = -1.5, duration: float | None = None) -> dict[str, Any]:
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path),
        *(["-t", f"{duration:.6f}"] if duration is not None else []),
        "-vn", "-af", f"loudnorm=I={target}:TP={peak}:LRA=11:print_format=json",
        "-f", "null", "-"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if proc.returncode:
        raise ProjectError("Audio analysis failed: " + proc.stderr[-1000:])
    match = re.findall(r'\{[^{}]*"input_i"[^{}]*\}', proc.stderr, re.S)
    if not match:
        raise ProjectError("Could not read loudness report")
    return json.loads(match[-1])


def inspect_export(path: Path, full_decode: bool = True, expected: dict | None = None) -> dict[str, Any]:
    meta = ffprobe(path)
    vis, aud = stream(meta, "video"), stream(meta, "audio")
    if not vis:
        raise ProjectError("No video track in export")
    duration = probe_duration(meta)
    result = {"file": path.name, "duration": duration, "bytes": path.stat().st_size,
              "width": vis["width"], "height": vis["height"], "fps": vis.get("avg_frame_rate"),
              "video_codec": vis.get("codec_name"), "audio_codec": aud.get("codec_name") if aud else None,
              "decode_ok": None, "checks": []}
    if full_decode:
        ffmpeg(["-xerror", "-i", str(path), "-f", "null", "-"])
        result["decode_ok"] = True
    if aud:
        result["audio_loudness"] = loudness(path)
    checks = result["checks"]
    if expected:
        setting = expected["settings"]
        checks += [{"name": "resolution", "pass": (result["width"], result["height"]) == (setting["width"], setting["height"])},
                   {"name": "duration", "pass": abs(duration - expected["duration"]) <= 2 / setting["fps"]},
                   {"name": "H264/AAC", "pass": result["video_codec"] == "h264" and result["audio_codec"] == "aac"}]
        if not all(c["pass"] for c in checks):
            raise ProjectError(f"Export did not match project: {checks}")
    return result


def render(project: dict[str, Any], out: Path) -> dict[str, Any]:
    st = project["settings"]
    build_storyboard(project, out)
    with tempfile.TemporaryDirectory(prefix="reelkit-", dir=out) as name:
        work = Path(name)
        parts = []
        for i, clip in enumerate(project["clips"]):
            part = work / f"part{i:03}.mp4"
            # Every normalized clip has a stereo audio track, even silent inputs.
            args = ["-ss", f"{clip['start']:.6f}", "-i", str(clip["path"])]
            has_audio = bool(stream(clip["meta"], "audio"))
            if not has_audio:
                args += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            args += ["-map", "0:v:0", "-map", "0:a:0" if has_audio else "1:a:0",
                     "-t", f"{clip['duration']:.6f}", "-vf", filter_video(st, clip),
                     "-af", "aresample=48000,apad", "-ac", "2", "-ar", "48000",
                     "-c:v", "libx264", "-threads", "2", "-preset", "fast",
                     "-crf", str(max(10, st["crf"] - 3)), "-c:a", "aac", "-b:a", "192k", str(part)]
            ffmpeg(args)
            parts.append(part)
        # Controlled filenames avoid shell and concat-list injection.
        (work / "concat.txt").write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
        joined = work / "joined.mp4"
        ffmpeg(["-f", "concat", "-safe", "1", "-i", str(work / "concat.txt"), "-c", "copy", str(joined)])
        shutil.copyfile(out / "captions.srt", work / "captions.srt")
        audio_input = project["audio"] or joined
        analysis = loudness(audio_input, st["target_lufs"], st["true_peak"], project["duration"])
        mode = ""
        if analysis["input_i"] not in ("-inf", "inf", "nan"):
            mode = (f"loudnorm=I={st['target_lufs']}:TP={st['true_peak']}:LRA=11:"
                    f"measured_I={analysis['input_i']}:measured_TP={analysis['input_tp']}:"
                    f"measured_LRA={analysis['input_lra']}:measured_thresh={analysis['input_thresh']}:"
                    f"offset={analysis['target_offset']}:linear=true,")
        args = ["-i", str(joined)]
        if project["audio"]:
            args += ["-i", str(project["audio"])]
        args += ["-map", "0:v:0", "-map", "1:a:0" if project["audio"] else "0:a:0",
                 "-t", f"{project['duration']:.6f}"]
        if project["captions"]:
            # Force an ordinary high-contrast safe-area style using libass.
            args += ["-vf", "subtitles=captions.srt:force_style='FontName=DejaVu Sans,FontSize=17,Outline=2,Shadow=1,Alignment=2,MarginV=64'"]
        args += ["-af", mode + "aresample=48000,apad", "-ac", "2", "-ar", "48000",
                 "-c:v", "libx264", "-threads", "3", "-preset", "fast", "-crf", str(st["crf"]),
                 "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                 str(out / "reel.mp4")]
        ffmpeg(args, cwd=work)
    report = inspect_export(out / "reel.mp4", expected=project)
    (out / "qa.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    ffmpeg(["-ss", "0.2", "-i", str(out / "reel.mp4"), "-frames:v", "1", "-q:v", "2", str(out / "cover.jpg")])
    return report


def print_json(obj: Any) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("validate", "plan", "render"):
        sub = commands.add_parser(command)
        sub.add_argument("project", type=Path)
        if command != "validate":
            sub.add_argument("--out", type=Path, required=True)
    qa = commands.add_parser("qa")
    qa.add_argument("video", type=Path)
    qa.add_argument("--metadata-only", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "qa":
            print_json(inspect_export(args.video.resolve(), not args.metadata_only))
        else:
            project = load_project(args.project)
            if args.command == "validate":
                print_json({"title": project["title"], "duration": project["duration"],
                            "shots": len(project["clips"]), "captions": len(project["captions"])})
            elif args.command == "plan":
                out = output_dir(args.out)
                build_storyboard(project, out)
                print(f"Storyboard ready: {out}")
            else:
                print_json(render(project, output_dir(args.out)))
        return 0
    except (ProjectError, OSError, ValueError, TypeError) as exc:
        print(f"reelkit: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
