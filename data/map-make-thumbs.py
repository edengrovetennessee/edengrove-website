"""Builds the thumbnails the neighborhoods map's hover cards use.

Every pin in data/map-pins.json with an "img" value names a photograph that
already lives in media/ - media/hood-7.jpg becomes media/thumb/hood-7.webp.
Nothing new is sourced here; this only makes a small version of a picture the
site already shows, so a card that opens on hover is not pulling down a
900 KB hero.

560x370 is the card's photograph at 2x. Cover-crop, never letterbox: a band
of background above a house looks like a mistake. At quality 74 the whole set
is about 1.1 MB and each card is 30-50 KB, loaded lazily when the card opens.

Eleven listings have no "img" at all - there is no photograph of them yet,
and the card says so rather than borrowing one from somewhere else.

The list of names is NOT hand-kept any more. It is read from the two pin
sources themselves - the mp-data block inside properties.html, which is what
the properties map actually loads, and data/map-pins.json for the
neighborhoods map - so adding a pin with an "img" is the only step needed and
a thumbnail can never go missing because someone forgot this file. Run from
anywhere:  python3 data/map-make-thumbs.py
"""
import io, json, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = os.path.join(ROOT, "data")
SRC, OUT = os.path.join(ROOT, "media"), os.path.join(ROOT, "media", "thumb")
W, H, Q = 560, 370, 74

def wanted():
    """Every "img" named by either map, in a stable order."""
    names = set()
    # Both maps that live in a page: the listings on properties.html and the
    # past sales on past-transactions.html. Read from the pages rather than
    # listed here, which is the whole point of this function -- a pin with an
    # img cannot be added without its thumbnail being built.
    for page in ("properties.html", "past-transactions.html"):
        p = os.path.join(ROOT, page)
        if not os.path.exists(p):
            continue
        h = io.open(p, encoding="utf-8").read()
        m = re.search(r'<script id="mp-data"[^>]*>(.*?)</script>', h, re.S)
        if not m:
            continue
        for pin in json.loads(m.group(1))["pins"]:
            if pin.get("img"):
                names.add(pin["img"])
    for pin in json.load(io.open(os.path.join(U, "map-pins.json"),
                                 encoding="utf-8"))["pins"]:
        if pin.get("img"):
            names.add(pin["img"])
    return sorted(names)


# Two thumbnails were built from files that are not in media/ any more, so a
# plain name lookup misses them. dv607-hero is the 607 Davis card photograph
# under another name; dv715-hero has no source left on disk at all, and a
# rerun leaves the existing webp alone rather than dropping the card's picture.
# Both of these used to borrow the card photograph, because neither property
# had a hero file. They have one now, so the map reads the same picture the
# page does. dv715-hero still has no source on disk at all.
SOURCE = {}
KEEP = {"dv715-hero"}

names = wanted()

os.makedirs(OUT, exist_ok=True)
total = 0
for n in names:
    s = os.path.join(SRC, SOURCE.get(n, n + ".jpg"))
    if not os.path.exists(s):
        if n not in KEEP:
            print("  missing", n)
        continue
    im = Image.open(s).convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im.crop((l, t, l + W, t + H)).save(
        os.path.join(OUT, n + ".webp"), "WEBP", quality=Q, method=6)
    total += os.path.getsize(os.path.join(OUT, n + ".webp"))
print(f"{len(names)} thumbnails, {total / 1024:.0f} KB")
