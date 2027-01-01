---
name: reelkit
description: Finish user-provided local video clips into a short vertical export with timed captions, storyboard, cover and measured QA.
---
Use ReelKit only for authorized local clips. Confirm the source and user-requested
duration. Write project.json with local relative paths, clip timings and
nonoverlapping captions; clip boundaries are aligned to the output frame rate.
Run python3 reelkit.py validate PROJECT before rendering. Then run
python3 reelkit.py render PROJECT --out NEW_DIR. Never overwrite the source,
upload private assets, publish, or spend credits. Inspect qa.json and visually
check actual exports. If the user requests animated footage not present in the
sources, identify that limitation. Optional tools are catalog entries, not
install instructions; review licenses and permissions separately.
