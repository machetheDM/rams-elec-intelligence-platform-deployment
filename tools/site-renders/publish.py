"""Turn finished renders into what the website loads.

    py -3.14 tools/site-renders/publish.py RENDER.png NAME [QUALITY]

Writes frontend/public/art/NAME.webp and notes its size in src/content/art-sizes.json, so
the page can keep its place while it loads. If RENDER.parts.json exists (layers=1), also writes
one WebP per part and frontend/src/content/builds/NAME.json, which BuildUp.tsx reads.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

src, name = os.path.abspath(sys.argv[1]), sys.argv[2]
quality = int(sys.argv[3]) if len(sys.argv) > 3 else 80
web = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "frontend")
art, data = os.path.join(web, "public", "art"), os.path.join(web, "src", "content", "builds")
os.makedirs(art, exist_ok=True)
total = 0


def calm(im):
    """Take the render's grain out of see-through places: faded ground and shadow.

    It cannot be seen there, but it is most of the file. Solid pixels are not touched.
    """
    soft = im.filter(ImageFilter.GaussianBlur(2.2))
    a, b = np.asarray(im).astype(float), np.asarray(soft).astype(float)
    # how solid the neighbourhood is, so that the edge of an object stays crisp
    solid = np.asarray(im.getchannel("A").point(lambda v: 255 if v > 246 else 0).filter(ImageFilter.MaxFilter(5))).astype(float)[..., None] / 255
    return Image.fromarray((a * solid + b * (1 - solid)).round().astype("uint8"), "RGBA")


def save(im, file, quality=quality):
    global total
    path = os.path.join(art, file)
    calm(im.convert("RGBA")).save(path, "WEBP", quality=quality, alpha_quality=100, method=6)  # less shows as rings in the fades
    total += os.path.getsize(path)


whole = Image.open(src)
save(whole, f"{name}.webp")
listing = src[:-4] + ".parts.json"
if os.path.exists(listing):
    os.makedirs(data, exist_ok=True)
    with open(listing, encoding="utf-8") as f:
        info = json.load(f)
    for p in info["parts"]:
        save(Image.open(f"{src[:-4]}.{p['name']}.png"), f"{name}.{p['name']}.webp", 60 if p["name"] == "ground" else quality)
    with open(os.path.join(data, f"{name}.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=1)
        f.write("\n")
sizes = os.path.join(web, "src", "content", "art-sizes.json")
known = json.load(open(sizes, encoding="utf-8")) if os.path.exists(sizes) else {}
known[name] = [whole.width, whole.height]
with open(sizes, "w", encoding="utf-8", newline="\n") as f:
    json.dump(dict(sorted(known.items())), f, indent=1)
    f.write("\n")
print(f"{name}: {whole.width}x{whole.height}, {total // 1024} KB in all")
