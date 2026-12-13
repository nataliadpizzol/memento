"""Generates the platform Otto places, one look per level theme, all inside the same
gold frame so the player always recognises it as theirs:
objects/prefab/platform.png (forest, the default), themes/beach/, themes/fair/, themes/station/, themes/hollow/, themes/windmill/, themes/chapel/, themes/cabin/, themes/home/, themes/birth/, themes/anniversary/ and themes/hospital/platform.png.
Also repaints the wooden log tiles in the Fair, Station and Hollow tilesets to match their level
(no gold frame: those belong to the level, not the player).
Run from the project root, after the make_*_bg.py scripts (make_late_bg.py makes the last five folders): python3 tools/art/make_platforms.py"""
from PIL import Image, ImageDraw

W, H = 47, 19  # shown at 2x: exactly the platform's 94x38 collision box
GOLD, INK = "#ffd27a", "#2a1a22"


def forest(d, x0, y0, x1, y1):  # stacked planks
    d.rectangle([x0, y0, x1, y1], fill="#8a5a34")
    for y in range(y0 + 5, y1, 6):
        d.line([x0, y, x1, y], fill="#5e3a22")
        d.line([x0, y + 1, x1, y + 1], fill="#a8733f")


def forest_mark(d, cx, cy):  # a leaf
    d.polygon([(cx - 4, cy), (cx, cy - 4), (cx + 4, cy), (cx, cy + 4)], fill="#7fb24e", outline="#3f6a34")
    d.line([cx - 2, cy + 2, cx + 2, cy - 2], fill="#3f6a34")


def beach(d, x0, y0, x1, y1):  # driftwood boards, darker than the sand behind them
    d.rectangle([x0, y0, x1, y1], fill="#b98a5e")
    for x in range(x0 + 7, x1, 8):
        d.line([x, y0, x, y1], fill="#7a5540")
        d.line([x + 1, y0, x + 1, y1], fill="#d9b98c")


def beach_mark(d, cx, cy):  # rope lashings and a starfish
    for y in (cy - 7, cy + 7):
        d.line([2, y, W - 3, y], fill="#fff1dc")
        d.line([2, y + 1, W - 3, y + 1], fill="#b8946a")
    d.line([cx - 4, cy, cx + 4, cy], fill="#ef8a6e", width=2)
    d.line([cx, cy - 4, cx, cy + 4], fill="#ef8a6e", width=2)
    d.point((cx, cy), fill="#fff1dc")


def fair(d, x0, y0, x1, y1):  # big-top stripes
    for x in range(x0, x1 + 1):
        d.line([x, y0, x, y1], fill=("#a8385e", "#f3e2c0")[(x // 4) % 2])
    d.line([x0, y1, x1, y1], fill="#7c2a52")


def fair_mark(d, cx, cy):  # a star on a roundel
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill="#35205f", outline=GOLD)
    d.polygon([(cx, cy - 5), (cx + 2, cy - 1), (cx + 5, cy), (cx + 2, cy + 1), (cx, cy + 5),
               (cx - 2, cy + 1), (cx - 5, cy), (cx - 2, cy - 1)], fill=GOLD)


def station(d, x0, y0, x1, y1):  # steamer trunk
    d.rectangle([x0, y0, x1, y1], fill="#8a4f2e")
    d.line([x0, y0 + 2, x1, y0 + 2], fill="#a86a3e")
    for x in range(x0, x1 + 1):
        if x % 16 in (5, 6):
            d.line([x, y0, x, y1], fill="#3a2218")  # straps


def station_mark(d, cx, cy):  # brass lock and a travel label
    d.rectangle([cx - 2, cy - 3, cx + 2, cy + 2], fill="#d9a441", outline="#3a2218")
    d.point((cx, cy), fill="#3a2218")
    d.rectangle([cx + 6, cy + 2, cx + 13, cy + 7], fill="#fbeecb", outline="#3f6f6a")


def hollow(d, x0, y0, x1, y1):  # weathered coffin-dark boards
    d.rectangle([x0, y0, x1, y1], fill="#4a2e3c")
    for y in range(y0 + 5, y1, 6):
        d.line([x0, y, x1, y], fill="#241a2c")
        d.line([x0, y + 1, x1, y + 1], fill="#6a4252")


def hollow_mark(d, cx, cy):  # a jack-o'-lantern
    d.ellipse([cx - 8, cy - 6, cx + 8, cy + 6], fill="#e0701e", outline="#8a3e10")
    d.line([cx, cy - 8, cx + 1, cy - 6], fill="#3f6a34")
    for ex in (-4, 2):
        d.rectangle([cx + ex, cy - 2, cx + ex + 1, cy - 1], fill="#ffe08a")
    d.line([cx - 4, cy + 2, cx + 4, cy + 2], fill="#ffe08a")


def hay(d, x0, y0, x1, y1):  # a hay bale
    d.rectangle([x0, y0, x1, y1], fill="#dcae4c")
    for y in range(y0 + 1, y1, 3):
        for x in range(x0 + (y * 5) % 7, x1 - 3, 9):
            d.line([x, y, x + 4, y], fill=("#b8843e", "#fff0a8")[(x + y) % 2])


def hay_mark(d, cx, cy):  # twine, and the ring
    for x in (cx - 13, cx + 13):
        d.line([x, 2, x, H - 3], fill="#8a3e2a")
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill="#6e4226", outline=GOLD)
    d.ellipse([cx - 3, cy - 2, cx + 3, cy + 4], outline="#fff0a8")
    d.rectangle([cx - 1, cy - 4, cx + 1, cy - 2], fill="#9fe0ff")


def gift(d, x0, y0, x1, y1):  # wrapping paper
    d.rectangle([x0, y0, x1, y1], fill="#b8303e")
    for x in range(x0 + 3, x1, 6):
        for y in range(y0 + 2 + (x % 4), y1, 6):
            d.point((x, y), fill="#e86a6a")


def gift_mark(d, cx, cy):  # ribbon and bow
    d.rectangle([cx - 1, 2, cx + 1, H - 3], fill="#fff6e6")
    d.rectangle([2, cy - 1, W - 3, cy + 1], fill="#fff6e6")
    for s in (-1, 1):
        d.polygon([(cx, cy), (cx + s * 7, cy - 5), (cx + s * 8, cy), (cx + s * 7, cy + 5)], fill="#2f7a54", outline="#1c4a34")
    d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=GOLD, outline="#1c4a34")


def logs(d, x0, y0, x1, y1):  # cabin logs
    for i, y in enumerate(range(y0, y1 + 1, 6)):
        d.rectangle([x0, y, x1, min(y + 5, y1)], fill=("#9a5e34", "#8a5230")[i % 2])
        d.line([x0, y, x1, y], fill="#5a3420")


def logs_mark(d, cx, cy):  # a snowflake
    for dx, dy in [(5, 0), (0, 5), (4, 4), (4, -4)]:
        d.line([cx - dx, cy - dy, cx + dx, cy + dy], fill="#f4f8ff")
    d.point((cx, cy), fill="#7ae0ff")


def brick(d, x0, y0, x1, y1):  # the first house
    d.rectangle([x0, y0, x1, y1], fill="#a8483e")
    for i, y in enumerate(range(y0 + 3, y1, 4)):
        d.line([x0, y, x1, y], fill="#e8c8b0")
        for x in range(x0 + (i % 2) * 4 + 3, x1, 8):
            d.line([x, y - 3, x, y - 1], fill="#e8c8b0")


def brick_mark(d, cx, cy):  # the front door key
    d.ellipse([cx - 9, cy - 4, cx - 1, cy + 4], outline=GOLD, width=2)
    d.line([cx - 1, cy, cx + 9, cy], fill=GOLD, width=2)
    d.line([cx + 5, cy, cx + 5, cy + 3], fill=GOLD)
    d.line([cx + 8, cy, cx + 8, cy + 3], fill=GOLD)


def quilt(d, x0, y0, x1, y1):  # a baby blanket
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            d.point((x, y), fill=("#f4b8cc", "#b8d8f4", "#fff6e6")[((x - x0) // 6 + (y - y0) // 6) % 3])


def quilt_mark(d, cx, cy):  # moon and star
    d.ellipse([cx - 8, cy - 6, cx + 4, cy + 6], fill=GOLD, outline="#8a6a2a")
    d.ellipse([cx - 4, cy - 6, cx + 6, cy + 4], fill="#35205f")
    d.line([cx + 7, cy + 1, cx + 11, cy + 1], fill=GOLD)
    d.line([cx + 9, cy - 1, cx + 9, cy + 3], fill=GOLD)


def parquet(d, x0, y0, x1, y1):  # the dance floor
    d.rectangle([x0, y0, x1, y1], fill="#9a5a78")
    for x in range(x0, x1 + 1, 4):
        for y in range(y0, y1 + 1, 4):
            if (x // 4 + y // 4) % 2:
                d.rectangle([x, y, min(x + 3, x1), min(y + 3, y1)], fill="#c486a0")


def parquet_mark(d, cx, cy):  # two rings
    d.ellipse([cx - 9, cy - 5, cx + 1, cy + 5], outline=GOLD, width=2)
    d.ellipse([cx - 1, cy - 5, cx + 9, cy + 5], outline="#fff0a8", width=2)


def linen(d, x0, y0, x1, y1):  # a hospital blanket
    d.rectangle([x0, y0, x1, y1], fill="#eef0f4")
    for y in range(y0 + 3, y1, 5):
        d.line([x0, y, x1, y], fill="#9ab4d8")


def linen_mark(d, cx, cy):  # a heart
    d.polygon([(cx - 6, cy - 2), (cx - 3, cy - 5), (cx, cy - 2), (cx + 3, cy - 5), (cx + 6, cy - 2), (cx, cy + 5)], fill="#c2452e", outline="#7a2c28")


def framed(fill, mark):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fill(d, 2, 2, W - 3, H - 3)
    mark(d, W // 2, H // 2)
    d.rectangle([1, 1, W - 2, H - 2], outline=INK)
    d.rectangle([0, 0, W - 1, H - 1], outline=GOLD)
    for x, y in [(2, 2), (W - 4, 2), (2, H - 4), (W - 4, H - 4)]:
        d.rectangle([x, y, x + 1, y + 1], fill=GOLD)  # corner studs
    return im


def log_tiles(tileset, fill):
    """The three 16px log tiles (left end, middle, right end) at x 640..687, y 320..335."""
    im = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fill(d, 0, 2, 47, 13)
    d.line([0, 2, 47, 2], fill=INK)
    d.line([0, 13, 47, 13], fill=INK)
    d.line([0, 2, 0, 13], fill=INK)
    d.line([47, 2, 47, 13], fill=INK)
    t = Image.open(tileset).convert("RGBA")
    t.paste(im, (640, 320))
    t.save(tileset)


framed(forest, forest_mark).save("objects/prefab/platform.png")
framed(beach, beach_mark).save("themes/beach/platform.png")
framed(fair, fair_mark).save("themes/fair/platform.png")
framed(station, station_mark).save("themes/station/platform.png")
log_tiles("themes/fair/tileset.png", fair)
log_tiles("themes/station/tileset.png", station)
framed(hollow, hollow_mark).save("themes/hollow/platform.png")
log_tiles("themes/hollow/tileset.png", hollow)
framed(hay, hay_mark).save("themes/windmill/platform.png")
framed(gift, gift_mark).save("themes/chapel/platform.png")
framed(logs, logs_mark).save("themes/cabin/platform.png")
framed(brick, brick_mark).save("themes/home/platform.png")
framed(quilt, quilt_mark).save("themes/birth/platform.png")
framed(parquet, parquet_mark).save("themes/anniversary/platform.png")
framed(linen, linen_mark).save("themes/hospital/platform.png")
print("wrote platform.png in objects/prefab/, themes/beach/, themes/fair/, themes/station/, themes/hollow/, themes/windmill/, themes/chapel/, themes/cabin/, themes/home/, themes/birth/, themes/anniversary/, themes/hospital/; repainted log tiles in themes/fair/, themes/station/ and themes/hollow/ tilesets")
