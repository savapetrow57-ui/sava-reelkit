#!/usr/bin/env python3
"""Make a fully synthetic, license-safe six-second demo with no personal media."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
assets = ROOT / "assets"
assets.mkdir(exist_ok=True)
for i, (color, box) in enumerate([("0x142A3A", "0xE2B55B"), ("0x18342D", "0x98D0B3"), ("0x271A38", "0xB69DE8")], 1):
    output = assets / f"clip{i}.mp4"
    if output.exists():
        continue
    vf = f"drawbox=x=30:y=30:w=260:h=500:color={box}:t=3,drawbox=x=80:y=185:w=160:h=160:color={box}:t=fill"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", f"color=c={color}:s=320x568:r=25:d=2.2",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-vf", vf, "-t", "2.2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", str(output)], check=True)
print("Created three local synthetic test clips.")
