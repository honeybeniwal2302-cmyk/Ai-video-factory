import glob
import os
from pathlib import Path

from core.tts import run_voice_generation

OUTPUT = Path("output")
files = sorted(OUTPUT.glob("*.txt"), key=os.path.getctime)
if not files:
    print("No script files found in output/")
else:
    latest = files[-1]
    print(f"Processing: {latest}")
    script_text = latest.read_text(encoding="utf-8")
    session_name = latest.stem.replace("_script", "")
    run_voice_generation([{"narration": script_text, "scene_number": 1}], session_name)
    print(f"Done — assets/{session_name}/")
