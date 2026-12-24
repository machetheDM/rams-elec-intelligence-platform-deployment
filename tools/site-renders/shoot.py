"""Queue a render. Only one runs at a time, however many people ask.

    py -3.14 tools/site-renders/shoot.py OBJECT OUT.png [WIDTH] [SAMPLES] [key=value ...]

Needs the BLENDER environment variable to point at blender.exe. This folder is the
source of the pictures in frontend/public/art; the site never loads any of it.
"""
import msvcrt
import os
import subprocess
import sys
import tempfile
import time

here = os.path.dirname(os.path.abspath(__file__))
blender = os.environ["BLENDER"]
with open(os.path.join(tempfile.gettempdir(), "rams-render.lock"), "w") as lock:
    while True:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            break
        except OSError:
            time.sleep(1)
    start = time.time()
    p = subprocess.run(
        [blender, "-b", "--factory-startup", "-P", os.path.join(here, "stage.py"), "--python-exit-code", "1", "--", *sys.argv[1:]],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
text = p.stdout + p.stderr
if p.returncode or "SHOT" not in text:
    print(text[-3500:])
    sys.exit(1)
print(f"done in {time.time() - start:.0f}s: {sys.argv[2]}")
