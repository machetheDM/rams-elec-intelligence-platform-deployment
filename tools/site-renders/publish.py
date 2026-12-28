"""Turn finished renders into what the website loads.

    py -3.14 tools/site-renders/publish.py RENDER.png NAME [QUALITY]
    py -3.14 tools/site-renders/publish.py --small      makes public/art/small/ again

Writes frontend/public/art/NAME.webp and notes its size in src/content/art-sizes.json, so
the page can keep its place while it loads. If RENDER.parts.json exists (layers=1), also writes
one WebP per part and frontend/src/content/builds/NAME.json, which BuildUp.tsx reads.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

web = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "frontend")
art, data = os.path.join(web, "public", "art"), os.path.join(web, "src", "content", "builds")

# The pictures of the services, at the size the menu shows them: 3 KB each instead of 90.
SMALL = ("chiller", "board", "aircon", "generator", "oven", "bakkie")


def small(name):
    im = Image.open(os.path.join(art, f"{name}.webp"))
    im.thumbnail((224, 224), Image.LANCZOS)
    os.makedirs(os.path.join(art, "small"), exist_ok=True)
    im.save(os.path.join(art, "small", f"{name}.webp"), "WEBP", quality=82, method=6)


if sys.argv[1:] == ["--small"]:
    for each in SMALL:
        small(each)
    sys.exit()

src, name = os.path.abspath(sys.argv[1]), sys.argv[2]
quality = int(sys.argv[3]) if len(sys.argv) > 3 else 80
os.makedirs(art, exist_ok=True)
total = 0


def calm(im):
    """Tidy the see-through places: faded ground and shadow. Solid pixels are not touched.

    Their grain cannot be seen but is most of the file, so it is smoothed, taking in only other
    see-through pixels: letting the object in smears a grey ring around it. Shadow that runs
    off the right or the bottom of the picture is faded out first, or it ends in a hard line.
    """
    px = np.asarray(im).astype(float)
    # an object and the two pixels around it, so that its edge stays crisp
    near = np.asarray(im.getchannel("A").point(lambda v: 255 if v > 246 else 0).filter(ImageFilter.MaxFilter(5)))[..., None] > 0
    use, alpha = 1.0 - near, px[..., 3:]

    def blur(plane):
        return ndimage.gaussian_filter(plane, (2.2, 2.2, 0), mode="nearest", truncate=3)

    amount, share = blur(alpha * use), blur(use)
    colour = np.concatenate([blur(px[..., i:i + 1] * alpha * use) for i in range(3)], axis=2) / np.maximum(amount, 1e-3)
    soft = np.concatenate([np.where(amount > .5, colour, px[..., :3]), amount / np.maximum(share, 1e-3)], axis=2)

    h, w = alpha.shape[:2]
    ease = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
    left = np.minimum(np.arange(w)[::-1][None, :], np.arange(h)[::-1][:, None])  # pixels left before the right or bottom end
    away = ndimage.distance_transform_edt(~near[..., 0])  # from anything solid, so that no line shows where the fade begins
    fade = (ease(left / (.05 * w)) * (1 - ease(away / (.12 * w)) * (1 - ease(left / (.3 * w)))))[..., None]
    out = np.where(near, px, soft)
    out[..., 3:] = np.where(near, alpha, out[..., 3:] * fade)
    return Image.fromarray(out.clip(0, 255).round().astype("uint8"), "RGBA")


def save(im, file, quality=quality):
    global total
    path = os.path.join(art, file)
    calm(im.convert("RGBA")).save(path, "WEBP", quality=quality, alpha_quality=100, method=6)  # less shows as rings in the fades
    total += os.path.getsize(path)


whole = Image.open(src)
save(whole, f"{name}.webp")
if name in SMALL:
    small(name)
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
