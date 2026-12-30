"""Make the website's own copies of its photographs.

    py -3.14 tools/site-photos/publish.py FOLDER

FOLDER holds one JPG or PNG per entry of frontend/src/lib/photos.ts, named after it
("cold-stock.jpg"). For each, this writes frontend/public/photos/cold-stock-384.webp and so on,
one file per width in frontend/src/content/photo-widths.json, so a phone downloads a phone's size.

Look at every photo before you run this, and write its alt text by looking at it.

Only the picture itself is kept. A phone writes the place and the time into a photo, and at a
job that place is a customer's address, so none of that may reach a public website.
"""
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageCms, ImageOps

WEB = Path(__file__).resolve().parents[2] / "frontend"
OUT = WEB / "public" / "photos"
WIDTHS = json.loads((WEB / "src" / "content" / "photo-widths.json").read_text(encoding="utf-8"))
QUALITY = 74


def opened(path):
    """The photo the right way up, in the web's own colours, with nothing else attached."""
    im = Image.open(path)
    profile = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im)
    if profile:
        im = ImageCms.profileToProfile(
            im, ImageCms.ImageCmsProfile(io.BytesIO(profile)), ImageCms.createProfile("sRGB"), outputMode="RGB"
        )
    im = im.convert("RGB")
    # The tallest box on the site is 4:3 and shows the middle, so what is above and below never shows.
    tallest = round(im.width * 3 / 4)
    if im.height > tallest:
        top = (im.height - tallest) // 2
        im = im.crop((0, top, im.width, top + tallest))
    return im


def save(im, name, width):
    """One copy. A photo narrower than this width is kept as it is: enlarging it adds nothing."""
    copy = im if width >= im.width else im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    target = OUT / f"{name}-{width}.webp"
    copy.save(target, "WEBP", quality=QUALITY, method=6)
    return target.stat().st_size


def main(folder):
    photos = sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
    if not photos:
        sys.exit(f"no JPG or PNG in {folder}")
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for path in photos:
        im = opened(path)
        with ThreadPoolExecutor(2) as pool:
            sizes = list(pool.map(lambda width: save(im, path.stem, width), WIDTHS))
        total += sum(sizes)
        small = "" if im.width >= WIDTHS[-1] else f"  only {im.width} px wide: soft on a big screen"
        print(f"{path.stem:22} {im.width}x{im.height}  " + "  ".join(f"{s // 1024} KB" for s in sizes) + small)
    print(f"{len(photos)} photos, {len(photos) * len(WIDTHS)} files, {total / 1e6:.1f} MB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
