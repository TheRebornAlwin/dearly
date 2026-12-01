"""Build the /to-my-man images from the supplier photos.

    python tools/images_man.py <unzipped-supplier-folder> <edited-box-photo.png> [wide-worn-photo.png]

The supplier folder is AliExpress item 3256808753424774 (main_images/1..6.jpeg). The box photo is
our own edit ("Promise Necklace Gift Box.png"). Writes images/man-<name>-<width>.avif and .jpg,
the wide worn crop for desktop, the sticky-bar thumbnail and the share image.
Same settings as tools/images.py: the first photo is encoded lean (it loads first), the rest richer."""
import sys, pathlib
from PIL import Image, ImageEnhance, ImageOps

SRC, BOX = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
OUT = pathlib.Path(__file__).resolve().parent.parent / "images"
WIDTHS = [400, 800, 1200, 1600]
PHOTOS = {
    "man-box":   BOX,                          # box, card and chain (main photo)
    "man-card":  SRC / "main_images/1.jpeg",   # card with the chain laid around it
    "man-hold":  SRC / "main_images/3.jpeg",   # chain held at the neck, horizontal
    "man-worn":  SRC / "main_images/4.jpeg",   # worn, black tee, diagonal
    "man-chain": SRC / "main_images/5.jpeg",   # chain close-up on dark fabric
    "man-size":  SRC / "main_images/6.jpeg",   # 55 cm by 0.6 cm graphic
}

def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.04)
    return ImageEnhance.Sharpness(im).enhance(1.08)

# The supplier's card photo has a white margin; trim it so the card sits edge to edge on the dark section
TRIM = {"man-card": (48, 48, 1552, 1552)}

def load(p, name=None):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    if name in TRIM: im = im.crop(TRIM[name])
    return grade(im)

for name, path in PHOTOS.items():
    im = load(path, name)
    for w in WIDTHS:
        if w > im.width * 1.3: continue
        r = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        q, sub, sp = (56, "4:2:0", 2) if name == "man-box" else (62, "4:2:0", 2)
        r.save(OUT / f"{name}-{w}.avif", quality=q, subsampling=sub, speed=sp)
        r.save(OUT / f"{name}-{w}.jpg", quality=86, subsampling=0, optimize=True, progressive=True)
    print("built", name)

# Worn section: the sharper wide photo of the chain held at the neck (owner's download, Dec 1),
# passed as the optional third argument. Desktop gets it whole; phones get a square from its middle.
WIDE = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else None
if WIDE:
    band = grade(Image.open(WIDE).convert("RGB"))
    for w in [800, 1200, 1600, band.width]:
        r = band if w == band.width else band.resize((w, round(band.height * w / band.width)), Image.LANCZOS)
        r.save(OUT / f"man-worn-wide-{w}.avif", quality=62, subsampling="4:2:0", speed=2)
        r.save(OUT / f"man-worn-wide-{w}.jpg", quality=86, subsampling=0, optimize=True, progressive=True)
    h = band.height; x = round(band.width * 0.42 - h / 2)  # hand, chain and neck
    sq = band.crop((x, 0, x + h, h))
    for w in [400, 800, h]:
        r = sq if w == h else sq.resize((w, w), Image.LANCZOS)
        r.save(OUT / f"man-worn-sq-{w}.avif", quality=62, subsampling="4:2:0", speed=2)
        r.save(OUT / f"man-worn-sq-{w}.jpg", quality=86, subsampling=0, optimize=True, progressive=True)
    print("built man-worn-wide and man-worn-sq from", WIDE.name, band.size)

box = load(BOX)
th = box.resize((132, 132), Image.LANCZOS); th.save(OUT / "man-thumb-132.avif", quality=70, speed=4); th.save(OUT / "man-thumb-132.jpg", quality=86, optimize=True)
og = Image.new("RGB", (1200, 630), (240, 234, 227)); og.paste(box.resize((630, 630), Image.LANCZOS), (285, 0)); og.save(OUT / "man-og.jpg", quality=86, optimize=True)
print("built man-thumb-132 and man-og.jpg")
