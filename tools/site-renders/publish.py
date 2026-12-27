"""Turn finished renders into what the website loads.

    py -3.14 tools/site-renders/publish.py RENDER.png NAME [QUALITY]

Writes frontend/public/art/NAME.webp. If RENDER.parts.json exists (layers=1), also writes
one WebP per part and frontend/src/content/builds/NAME.json, which BuildUp.tsx reads.
"""
import json
import os
import sys

from PIL import Image

src, name = os.path.abspath(sys.argv[1]), sys.argv[2]
quality = int(sys.argv[3]) if len(sys.argv) > 3 else 80
web = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "frontend")
art, data = os.path.join(web, "public", "art"), os.path.join(web, "src", "content", "builds")
os.makedirs(art, exist_ok=True)
total = 0


def save(im, file):
    global total
    path = os.path.join(art, file)
    im.save(path, "WEBP", quality=quality, alpha_quality=85, method=6)
    total += os.path.getsize(path)


whole = Image.open(src)
save(whole, f"{name}.webp")
listing = src[:-4] + ".parts.json"
if os.path.exists(listing):
    os.makedirs(data, exist_ok=True)
    with open(listing, encoding="utf-8") as f:
        info = json.load(f)
    for p in info["parts"]:
        save(Image.open(f"{src[:-4]}.{p['name']}.png"), f"{name}.{p['name']}.webp")
    with open(os.path.join(data, f"{name}.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=1)
        f.write("\n")
print(f"{name}: {whole.width}x{whole.height}, {total // 1024} KB in all")
