"""Turn finished renders into what the website loads.

    py -3.14 tools/site-renders/publish.py RENDER.png NAME [QUALITY]
    py -3.14 tools/site-renders/publish.py --small      makes public/art/small/ again
    py -3.14 tools/site-renders/publish.py --half NAME ...   makes its parts in public/art/half/ again

Writes frontend/public/art/NAME.webp and notes its size in src/content/art-sizes.json, so
the page can keep its place while it loads. If RENDER.parts.json exists (layers=1), also writes
one WebP per part, the same at half the size in half/, and frontend/src/content/builds/NAME.json,
which the scenes read (components/motion). For a vehicle (RENDER.drive.json, layers=drive) these are
its layers, and one picture with its wheels at every angle.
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
# Only in the row of machines on the front page, never large: their parts are published at half size only,
# so they can be rendered at half size too (WIDTH=450 with LAYERS=only, a quarter of the time).
NEVER_LARGE = ("ice_machine", "chest_freezer", "control_panel")


def small(name):
    im = Image.open(os.path.join(art, f"{name}.webp"))
    im.thumbnail((224, 224), Image.LANCZOS)
    os.makedirs(os.path.join(art, "small"), exist_ok=True)
    im.save(os.path.join(art, "small", f"{name}.webp"), "WEBP", quality=82, method=6)


def half(im, file, scale=.5):
    """A part at half the size and well under half the bytes. Parts are seen only while they move."""
    os.makedirs(os.path.join(art, "half"), exist_ok=True)
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    im.save(os.path.join(art, "half", file), "WEBP", quality=62, alpha_quality=75, method=4)


if sys.argv[1:] == ["--small"]:
    for each in SMALL:
        small(each)
    sys.exit()
if sys.argv[1:2] == ["--half"]:
    for each in sys.argv[2:]:
        with open(os.path.join(data, f"{each}.json"), encoding="utf-8") as f:
            for p in json.load(f)["parts"]:
                file = f"{each}.{p['name']}.webp"
                half(Image.open(os.path.join(art, file)).convert("RGBA"), file)
    sys.exit()

src, name = os.path.abspath(sys.argv[1]), sys.argv[2]
quality = int(sys.argv[3]) if len(sys.argv) > 3 else 80
os.makedirs(art, exist_ok=True)
total = 0


def calm(im, ends=True):
    """Tidy the see-through places: faded ground and shadow. Solid pixels are not touched.

    Their grain cannot be seen but is most of the file, so it is smoothed, taking in only other
    see-through pixels: letting the object in smears a grey ring around it. Shadow that runs
    off the right or the bottom of the picture is faded out first, or it ends in a hard line. Not
    (ends=False) where the shadow is all there is: how far it is from the object cannot be seen then.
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
    out[..., 3:] = np.where(near, alpha, out[..., 3:] * (fade if ends else 1))
    return Image.fromarray(out.clip(0, 255).round().astype("uint8"), "RGBA")


def save(im, file, quality=quality):
    global total
    path = os.path.join(art, file)
    im.save(path, "WEBP", quality=quality, alpha_quality=100, method=6)  # less shows as rings in the fades
    total += os.path.getsize(path)


whole = Image.open(src)
save(calm(whole.convert("RGBA")), f"{name}.webp")
if name in SMALL:
    small(name)
listing = src[:-4] + ".parts.json"
if os.path.exists(listing):
    os.makedirs(data, exist_ok=True)
    with open(listing, encoding="utf-8") as f:
        info = json.load(f)
    for p in info["parts"]:
        file, im = f"{name}.{p['name']}.webp", calm(Image.open(f"{src[:-4]}.{p['name']}.png").convert("RGBA"))
        half(im, file, min(1, whole.width / 2 / info["width"]))
        if name not in NEVER_LARGE:
            save(im, file, 60 if p["name"] == "ground" else quality)
    with open(os.path.join(data, f"{name}.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=1)
        f.write("\n")
drive = src[:-4] + ".drive.json"
if os.path.exists(drive):
    with open(drive, encoding="utf-8") as f:
        info = json.load(f)
    W, H = info["width"], info["height"]
    to_half = min(1, whole.width / 2 / W)

    def both(im, file, quality):
        half(im, file, to_half)
        save(im, file, quality)

    layers = []
    for layer in ("ground", "shadow", "under", "over"):
        im = Image.open(f"{src[:-4]}.{layer}.png").convert("RGBA")
        if layer in ("ground", "shadow"):
            im = calm(im, ends=layer == "ground")
        x0, y0, x1, y1 = im.getbbox()
        # even sizes: half of them is a whole number of pixels too, and nothing shifts
        x0, y0, x1, y1 = x0 - x0 % 2, y0 - y0 % 2, x1 + x1 % 2, y1 + y1 % 2
        both(im.crop((x0, y0, x1, y1)), f"{name}.{layer}.webp", 60 if layer == "ground" else quality)
        layers.append({"name": layer, "box": [round(v, 4) for v in (x0 / W, y0 / H, (x1 - x0) / W, (y1 - y0) / H)]})
    # a row for each wheel, a column for each angle, and last what it looks like when it spins too fast to see
    turns = info["wheels"]["turns"]
    seen = [np.asarray(Image.open(f"{src[:-4]}.wheel{i}.png").convert("RGBA")).astype(float) for i in range(turns)]
    side = 2 * round(info["wheels"]["boxes"][0][2] * W / 2)
    sheet, boxes = Image.new("RGBA", (side * (turns + 1), side * len(info["wheels"]["boxes"]))), []
    for row, (x, y, _, _) in enumerate(info["wheels"]["boxes"]):
        x, y = round(x * W), round(y * H)
        cells = [px[y:y + side, x:x + side] for px in seen]
        solid = sum(c[..., 3:] for c in cells)
        spun = np.concatenate([sum(c[..., :3] * c[..., 3:] for c in cells) / np.maximum(solid, 1e-3), solid / turns], axis=2)
        for column, cell in enumerate([*cells, spun]):
            sheet.paste(Image.fromarray(cell.round().astype("uint8"), "RGBA"), (column * side, row * side))
        boxes.append([round(v, 5) for v in (x / W, y / H, side / W, side / H)])
    both(sheet, f"{name}.wheels.webp", quality)
    info = {**info, "layers": layers, "wheels": {**info["wheels"], "boxes": boxes}}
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
