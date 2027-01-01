"""Generate mixed-orientation, audio and Cyrillic test assets; never use private media."""
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix="reelkit-e2e-") as name:
        d=Path(name)
        def ff(*args):
            subprocess.run(["ffmpeg","-v","error","-y",*args],check=True)
        ff("-f","lavfi","-i","testsrc2=s=640x360:r=30:d=1.6","-c:v","libx264","-pix_fmt","yuv420p","-an",str(d/"landscape.mp4"))
        ff("-f","lavfi","-i","color=c=0x5E2937:s=360x640:r=24:d=1.6","-f","lavfi","-i","anoisesrc=color=pink:amplitude=0.03:r=48000","-t","1.6","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac",str(d/"portrait.mp4"))
        ff("-f","lavfi","-i","anoisesrc=color=pink:amplitude=0.03:r=48000:d=3","-c:a","pcm_s16le",str(d/"test-signal.wav"))
        p={"version":1,"title":"Integration test","settings":{"width":1080,"height":1920,"fps":25,"crf":21},
          "clips":[{"file":"landscape.mp4","start":.2,"end":1.4,"fit":"crop"},{"file":"portrait.mp4","start":0,"end":1.4,"fit":"pad"}],
          "captions":[{"start":.08,"end":1.1,"text":"Проверка кадра"},{"start":1.28,"end":2.5,"text":"Звук и субтитры"}],"audio":"test-signal.wav"}
        (d/"project.json").write_text(json.dumps(p),encoding="utf-8")
        subprocess.run(["python3",str(ROOT/"reelkit.py"),"render",str(d/"project.json"),"--out",str(d/"export")],check=True)
        q=json.loads((d/"export"/"qa.json").read_text())
        assert q["decode_ok"] and all(c["pass"] for c in q["checks"])
        assert abs(float(q["audio_loudness"]["input_i"])+16)<1.5
        assert "Звук" in (d/"export"/"captions.srt").read_text()
        print("PASS: mixed inputs, 1080p, audio normalization, Cyrillic captions")
if __name__=="__main__":
    main()
