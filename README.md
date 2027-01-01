# Sava ReelKit

**A local, repeatable finishing pipeline for vertical video.**

Turn a JSON shot list and media you already have into a Reel-ready MP4, subtitles,
a visual storyboard and a quality report. Designed for independent creators who
work with phone footage, pre-rendered AI clips and a separate voice track.

**Early-stage v0.1.0** · Python 3.10+ · FFmpeg with libx264, AAC and libass · no API key or GPU required.

## Why this exists

Generated clips rarely arrive ready for publication. Timings, aspect ratio,
captions, dialogue levels and output checks tend to be scattered across tools.
ReelKit makes these last-mile steps reproducible, without uploading source media.

| Input | Output |
|---|---|
| Local clips + shot timings | H.264/AAC MP4 (default 1080×1920, 25 fps) |
| Timestamped lines, any Unicode language | SRT + burned high-contrast subtitles |
| Shot actions and optional generator prompts | HTML/CSV storyboard with extracted frames |
| Original audio or local replacement audio | Loudness target and measured QC report |

ReelKit **does not generate moving images, clone voices, publish social posts,
or install external agent skills**. It is an offline editor for existing assets.

## Quick start

Install Python 3.10 or later and an FFmpeg build including the `libx264`,
`subtitles` and `loudnorm` filters; `ffprobe` must be on PATH.
DejaVu Sans is recommended for Cyrillic subtitles. On Debian/Ubuntu:

    sudo apt install python3 ffmpeg fonts-dejavu-core

From the repository directory, generate the synthetic six-second example:

    python3 examples/make_demo.py
    python3 reelkit.py validate examples/project.json
    python3 reelkit.py render examples/project.json --out my-demo

Open `my-demo/storyboard.html`, play `my-demo/reel.mp4`, and inspect
`my-demo/qa.json`. All example clips are procedurally generated and use silence;
no family photos, recognizable people, private files or copyrighted music are
included.

## Use your own footage

Create a directory with `project.json` and media files. An example:

```json
{
  "version": 1,
  "title": "A small story",
  "settings": {"width": 1080, "height": 1920, "fps": 25, "fit": "crop"},
  "clips": [
    {"file": "intro.mp4", "start": 0.4, "end": 2.4, "action": "Hook", "prompt": "One stable camera movement"},
    {"file": "ending.mp4", "start": 1, "end": 4, "action": "Reveal"}
  ],
  "captions": [{"start": 0.1, "end": 1.8, "text": "Что внутри?"}]
}
```

All clip and optional `audio` paths must be relative to the project file and
resolve to an existing local file inside its directory. Set `"audio": "voice.wav"`
at the top level to replace source sound. Without it, source audio remains,
with silence for silent clips. Set `fit` to `pad` to avoid crop. Per-clip fit
is supported. Caption timestamps use the completed timeline, not source time.
Clip durations are rounded to the closest frame. Captions must be in order and
non-overlapping. Font style is intentionally conservative in this release.

Optional settings: `crf` (default 18; lower is larger/better), `target_lufs`
(default -16), `true_peak` (default -1.5). Normalization is best effort; always
consult the measured loudness. Silence is retained, not amplified into noise.

    python3 reelkit.py plan /path/to/project.json --out board-only
    python3 reelkit.py render /path/to/project.json --out release-01
    python3 reelkit.py qa release-01/reel.mp4

A new output directory is required. Existing media and previous releases are not
overwritten. Review the final clip on the target device; codecs, measured
loudness, and duration alone cannot judge artistic quality or lip-sync. Keep
source files private, use only media you have rights to use, and never publish
private media automatically.

## Optional ecosystem tools

The project ships an external-tool catalog (`tools/catalog.json` and
`docs/ecosystem.md`), not their code. It maps planning, design, research and
content workflows to independently managed upstream projects. Use
`python3 tools/catalog.py --group content` to view candidates. No installation,
external requests, credential access, or third-party code execution occurs.
These are **not built-in integrations** in v0.1.

## Test

    python3 -m unittest discover -s tests -v
    python3 examples/make_demo.py
    python3 reelkit.py render examples/project.json --out ci-demo

The CI workflow runs unit tests and a synthetic export. FFmpeg is an external
dependency; its build and codec licenses apply separately.

## Contributing

See CONTRIBUTING.md and SECURITY.md. Priorities: more input fixtures (mixed
orientation and audio), safer/verifiable external-tool adapters, editable
timeline export, alternative caption styles, accessibility and performance.
There is no established adoption or external contributor base yet.

## License

MIT (proposed for the release; see LICENSE). Third-party tools remain under their
own respective licenses. Names and links in the catalog do not imply affiliation.
