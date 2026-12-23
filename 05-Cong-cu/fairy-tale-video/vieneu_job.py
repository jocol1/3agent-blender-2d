"""Run inside the VieNeu environment (yoiut's .venv-vieneu): python vieneu_job.py job.json

job.json: [{"text": "...", "voice": "Quỳnh Anh", "out": "path.wav", "temperature": 0.95}, ...]
Like yoiut's tools/vieneu_worker.py, plus a per-line temperature (higher = livelier, less even reading).
Prints "OK i/n" or "FAIL i error" per line.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from vieneu import Vieneu

jobs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
tts = Vieneu()
for i, job in enumerate(jobs, 1):
    try:
        audio = tts.infer(job["text"], voice=job["voice"], temperature=float(job.get("temperature", 0.8)))
        tmp = job["out"] + ".part"
        sf.write(tmp, np.asarray(audio, dtype=np.float32), 48000, format="WAV")
        os.replace(tmp, job["out"])
        print(f"OK {i}/{len(jobs)}", flush=True)
    except Exception as e:
        print(f"FAIL {i} {e!r}", flush=True)
