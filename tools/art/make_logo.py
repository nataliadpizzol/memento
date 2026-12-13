"""Draws the game's logo and icon as pixel art, in the menus' palette and font:
logo.png  - the MEMENTO wordmark, whose O is a gold locket with a heart inside (a keepsake: a memento of Mary)
icon.png  - the locket alone on the menu's night background, for the window/app icon
Drawn at native pixel size, then scaled up with hard edges. Run from the project root: python3 tools/art/make_logo.py"""
from PIL import Image, ImageDraw, ImageFont

INK = "#2a1a22"         # outlines, as on the platforms
CREAM = "#ffe08c"       # title text (Utils.CREAM)
GOLD = "#ffd27a"        # Utils.GOLD
GOLD_DARK = "#c98a3a"
GOLD_LIGHT = "#fff3c4"
SHADOW = "#6b54b8"      # Utils.LAVENDER-ish drop shadow
NIGHT = "#150b2a"       # menu background
PANEL = "#35205f"
HEART = "#e8637a"
HEART_LIGHT = "#ffb3be"
SCALE = 6
FONT = ImageFont.truetype("tools/art/sources/Minecraft.ttf", 32)


def outline(im, color):
    """1px outline (4-neighbour) around every opaque pixel."""
    src = im.copy()
    px, out = src.load(), im.load()
    ink = Image.new("RGBA", (1, 1), color).getpixel((0, 0))
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < im.width and 0 <= y + dy < im.height and px[x + dx, y + dy][3]:
                    out[x, y] = ink
                    break


SMALL_HEART = ["  ## ##  ", " ####### ", "#########", "#########", " ####### ", "  #####  ", "   ###   ", "    #    "]
MEDIUM_HEART = [" ##   ## ", "#### ####", "#########", "#########", " ####### ", "  #####  ", "   ###   ", "    #    "]
BIG_HEART = ["  ###   ###  ", " ##### ##### ", "#############", "#############", "#############", " ########### ",
             "  #########  ", "   #######   ", "    #####    ", "     ###     ", "      #      "]


def heart(d, cx, cy, rows, fill, shine):
    """A heart drawn pixel by pixel (never scaled, so it keeps the same pixel size as everything else)."""
    left, top = cx - len(rows[0]) // 2, cy - len(rows) // 2
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == "#":
                d.point((left + i, top + j), fill=fill)
    for dx, dy in ((2, 1), (1, 2), (2, 2)):  # a glint on the upper-left lobe
        d.point((left + dx, top + dy), fill=shine)


def locket(size):
    """A round gold locket with a bail on top and a heart inside; size = diameter of the case in pixels."""
    pad = 4
    im = Image.new("RGBA", (size + 2 * pad, size + 2 * pad + 5), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = pad, pad + 5
    d.ellipse([x0 + size // 2 - 3, y0 - 6, x0 + size // 2 + 3, y0], outline=GOLD, width=2)  # the bail the chain goes through
    d.ellipse([x0, y0, x0 + size - 1, y0 + size - 1], fill=GOLD_DARK)
    d.ellipse([x0, y0, x0 + size - 2, y0 + size - 2], fill=GOLD)                        # lit from the top left
    d.ellipse([x0 + 4, y0 + 4, x0 + size - 5, y0 + size - 5], fill=PANEL)              # the open case
    d.arc([x0 + 1, y0 + 1, x0 + size - 3, y0 + size - 3], 190, 260, fill=GOLD_LIGHT, width=1)
    heart(d, x0 + size // 2, y0 + size // 2 + 1, BIG_HEART if size >= 26 else MEDIUM_HEART if size >= 21 else SMALL_HEART, HEART, HEART_LIGHT)
    outline(im, INK)
    return im


def sparkle(d, x, y, color=GOLD_LIGHT):  # the menus' "+" specks
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        d.point((x + dx, y + dy), fill=color)


def wordmark():
    # Letters first, on a roomy canvas, then measured from their actual pixels (the font's boxes include spacing).
    letters = Image.new("RGBA", (400, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(letters)
    d.fontmode = "1"  # hard pixel edges, no anti-aliasing
    d.text((10, 30), "MEMENT", font=FONT, fill=CREAM)
    x0, y0, x1, y1 = letters.getbbox()
    cap = y1 - y0
    o = locket(cap)  # the O: as tall as the capitals, its bail sticking up above them
    pad = 4          # locket() leaves this much room around the case
    gap = 5          # a little more than the font's spacing: the round case bulges toward the T
    W = (x1 - x0) + gap + o.width - pad + 6
    top = o.height - pad - cap  # how far the bail rises above the capitals
    H = top + cap + 10
    text = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    text.alpha_composite(letters.crop((x0, y0, x1, y1)), (3, top + 3))
    # two-tone fill: the lower half of each letter in gold
    px = text.load()
    gold = Image.new("RGBA", (1, 1), GOLD).getpixel((0, 0))
    for y in range(top + 3 + cap // 2, H):
        for x in range(W):
            if px[x, y][3]:
                px[x, y] = gold
    outline(text, INK)
    text.alpha_composite(o, (3 + (x1 - x0) + gap - pad, 3 + top + cap + pad - o.height))  # case bottom on the baseline

    logo = Image.new("RGBA", (W + 2, H + 2), (0, 0, 0, 0))
    shadow = Image.new("RGBA", text.size, SHADOW)
    shadow.putalpha(text.getchannel("A"))
    logo.alpha_composite(shadow, (2, 2))
    logo.alpha_composite(text, (0, 0))
    d = ImageDraw.Draw(logo)
    for x, y in ((W - 3, 3), (W - 14, 1), (4, 4)):
        sparkle(d, x, y)
    return logo


def icon():
    size = 32
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=6, fill=NIGHT, outline=SHADOW)
    o = locket(20)
    im.alpha_composite(o, ((size - o.width) // 2, (size - o.height) // 2 + 1))
    sparkle(d, 26, 6)
    sparkle(d, 5, 27, GOLD)
    return im


def up(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


up(wordmark(), SCALE).save("ui/logo.png")
up(icon(), 8).save("icon.png")
print("wrote logo.png and icon.png")
