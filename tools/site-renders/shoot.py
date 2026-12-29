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
    # The finished picture, then (with layers=1) its parts, each in a Blender of its own.
    # layers=only leaves out the finished picture, for one that is already there, and so does
    # layers=drive: the layers of a vehicle that drives in.
    plain = [a for a in sys.argv[1:] if not a.startswith("layers=")]
    drives = "layers=drive" in sys.argv
    only, parts_too = drives or "layers=only" in sys.argv, any(a in sys.argv for a in ("layers=1", "layers=only"))
    for run in ([] if only else [plain]) + ([plain + ["layers=1"]] if parts_too else []) + ([plain + ["layers=drive"]] if drives else []):
        p = subprocess.run(
            [blender, "-b", "--factory-startup", "-P", os.path.join(here, "stage.py"), "--python-exit-code", "1", "--", *run],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        text = p.stdout + p.stderr
        if p.returncode or "SHOT" not in text:
            print(text[-3500:])
            sys.exit(1)


def clean(path):
    """Drop the faint grey haze the shadow floor leaves, keeping real shadows and soft edges."""
    import numpy as np
    from PIL import Image

    px = np.asarray(Image.open(path).convert("RGBA")).astype(float)
    alpha = px[..., 3]
    # Shadow is black AND see-through; a black part of an object is solid. Where shadow
    # runs into fading ground the pixel is a bit of both, so the change is gradual.
    dark = np.clip(1 - px[..., :3].max(axis=2) / 48, 0, 1) * (alpha < 246)
    px[..., 3] = alpha + (np.clip((alpha - 34) / 221, 0, 1) * 235 - alpha) * dark
    im = Image.fromarray(px.round().astype("uint8"), "RGBA")
    im.save(path)
    return im


out = os.path.abspath(sys.argv[2])
if not only:
    clean(out)
if parts_too:
    import json

    stem = out[:-4]
    with open(f"{stem}.parts.json", encoding="utf-8") as f:
        parts = json.load(f)
    for p in parts:  # trim each layer to what is in it, and note where it belongs
        im = clean(f"{stem}.{p['name']}.png")
        W, H = im.size
        x0, y0, x1, y1 = im.getbbox() or (0, 0, 1, 1)
        im.crop((x0, y0, x1, y1)).save(f"{stem}.{p['name']}.png")
        p["box"] = [round(x0 / W, 4), round(y0 / H, 4), round((x1 - x0) / W, 4), round((y1 - y0) / H, 4)]
    with open(f"{stem}.parts.json", "w", encoding="utf-8") as f:
        json.dump({"width": W, "height": H, "parts": parts}, f, indent=1)
if drives:
    for name in ("shadow", "ground"):
        clean(f"{out[:-4]}.{name}.png")
print(f"done in {time.time() - start:.0f}s: {sys.argv[2]}")
