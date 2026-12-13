"""Generates level 7's art: the little chapel in the snow, where Otto and Mary married on Christmas Eve.
Writes themes/chapel/BACKGROUND.png (384x216, tiles seamlessly in x) and themes/chapel/icicles.png (this level's
spikes). The level keeps the snow-capped tileset it already had (audios/snow/Snowyts.png).
Run from the project root: python3 tools/art/make_chapel_bg.py, then tools/art/make_platforms.py"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw

W, H, GROUND = 384, 216, 166
R = random.Random(24)
YY, XX = np.mgrid[0:H, 0:W]
BAYER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (H // 4, W // 4))
SNOW, GOLD, NIGHT = "#f4f8ff", "#ffd27a", "#232a4e"
BULBS = ["#ffd27a", "#ff6a6a", "#7ae0ff", "#9cf07a"]


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def ramp(cols, t):
    """Dithered gradient: t in 0..1 picks a colour, Bayer-dithered between neighbours."""
    cols = np.array([rgb(c) for c in cols], np.uint8)
    return cols[np.clip(np.floor(t * (len(cols) - 1) + BAYER), 0, len(cols) - 1).astype(int)]


def layer(draw):
    """Draw in colour on a 3x wide canvas (offset x by W), then fold it so shapes wrap around the x edges."""
    im = Image.new("RGBA", (W * 3, H), (0, 0, 0, 0))
    draw(ImageDraw.Draw(im))
    a = np.array(im)
    for s in (a[:, :W], a[:, W:2 * W], a[:, 2 * W:]):
        m = s[..., 3] > 0
        img[m] = s[..., :3][m]


def wave(seed, amps):
    """Smooth noise that is periodic over the image width."""
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in amps]
    return lambda x: sum(a * np.sin((k + 1) * 2 * math.pi * x / W + p) for k, (a, p) in enumerate(zip(amps, ph)))


def pine(d, x, y, h, body="#1f4a48", snowy=True):
    """A snow-laden pine with its base at (x, y)."""
    d.line([x, y, x, y - h * 0.2], fill="#3a2a2e", width=max(1, h // 14))
    for i in range(4):
        top, bot, w = y - h + i * h * 0.2, y - h * 0.15 - (3 - i) * h * 0.2 + h * 0.1, h * (0.14 + i * 0.07)
        d.polygon([(x, top), (x + w, bot), (x - w, bot)], fill=body)
        if snowy:
            d.polygon([(x, top), (x + w * 0.55, top + (bot - top) * 0.55), (x, top + (bot - top) * 0.4),
                       (x - w * 0.55, top + (bot - top) * 0.55)], fill=SNOW)


# --- winter dusk: deep blue above, the last warm light at the horizon ---------
img = ramp(["#121838", "#1a2450", "#27386e", "#3f5a96", "#7088b8", "#b0a8c4", "#f0c8b0"], YY / GROUND)
rnd = np.random.default_rng(12).random((H, W))
img[(rnd < 0.006) & (YY < 80)] = rgb("#dfe8ff")

# --- far mountains, then the dark line of the pine wood ----------------------
peaks = 46 + wave(5, (10, 9, 6, 4))(XX)
m = (YY < GROUND) & (YY >= GROUND - peaks)
img[m] = rgb("#6c84b8")
img[m & (YY < GROUND - peaks + 7 + 3 * np.sin(XX / 5))] = rgb("#d4def4")  # snow caps


def wood(d):
    for x in range(0, W, 9):
        pine(d, W + x + R.randint(-2, 2), GROUND + 2, R.randint(22, 38), R.choice(["#1c3f48", "#234c50", "#18363f"]))


layer(wood)

# --- snowfield with soft drifts ----------------------------------------------
edge = GROUND + wave(9, (3, 2))(XX)
s = YY >= edge
img[s] = ramp(["#f4f8ff", "#dde7f8", "#bccbea", "#93a8d2", "#6f86b8"], (YY - edge) / (H - GROUND) * 0.9)[s]
drift = np.abs(YY - (GROUND + 22 + wave(4, (4, 3, 2))(XX))) < 1
img[s & drift] = rgb("#a9bbe0")


def village(d):
    # the chapel
    x, y, wall, shade = W + 236, GROUND + 6, "#cfd6ea", "#a4aecd"
    d.rectangle([x, y - 34, x + 62, y], fill=wall)  # nave
    d.rectangle([x + 44, y - 34, x + 62, y], fill=shade)
    d.polygon([(x - 4, y - 34), (x + 31, y - 58), (x + 66, y - 34)], fill=SNOW)  # snowy roof
    d.line([x - 4, y - 34, x + 66, y - 34], fill=NIGHT)
    d.rectangle([x + 8, y - 66, x + 26, y], fill=wall)  # bell tower
    d.rectangle([x + 20, y - 66, x + 26, y], fill=shade)
    d.polygon([(x + 5, y - 66), (x + 17, y - 96), (x + 29, y - 66)], fill=SNOW)  # spire
    d.polygon([(x + 17, y - 96), (x + 29, y - 66), (x + 21, y - 66)], fill="#bccbea")
    d.line([x + 17, y - 104, x + 17, y - 96], fill=NIGHT)
    d.line([x + 14, y - 101, x + 20, y - 101], fill=NIGHT)
    d.rectangle([x + 13, y - 60, x + 21, y - 50], fill=NIGHT)  # belfry, with the bell
    d.ellipse([x + 15, y - 57, x + 19, y - 52], fill=GOLD)
    for wx in (34, 44, 54):  # arched windows, lit from inside
        d.rounded_rectangle([x + wx, y - 26, x + wx + 6, y - 8], 3, fill=GOLD)
        d.line([x + wx + 3, y - 26, x + wx + 3, y - 8], fill="#c9703a")
        d.line([x + wx, y - 17, x + wx + 6, y - 17], fill="#c9703a")
    d.ellipse([x + 26, y - 50, x + 36, y - 40], fill=GOLD, outline=NIGHT)  # rose window
    d.line([x + 31, y - 50, x + 31, y - 40], fill="#c9703a")
    d.line([x + 26, y - 45, x + 36, y - 45], fill="#c9703a")
    d.rounded_rectangle([x + 11, y - 20, x + 23, y], 5, fill="#8a2e36", outline=NIGHT)  # door
    d.ellipse([x + 14, y - 16, x + 20, y - 10], outline="#2f7a54", width=2)  # wreath
    d.point((x + 17, y - 10), fill="#ff6a6a")
    for i, bx in enumerate(range(-2, 66, 5)):  # fairy lights along the eaves
        d.point((x + bx, y - 32), fill=BULBS[i % 4])
    d.polygon([(x + 9, y), (x + 25, y), (x + 40, y + 40), (x - 14, y + 40)], fill="#c9d6f0")  # trodden path

    # the big tree outside
    tx, ty = W + 120, GROUND + 14
    pine(d, tx, ty, 70, "#1f5a44", snowy=False)
    for i in range(26):
        f = R.uniform(0.12, 0.92)
        d.point((tx + R.uniform(-1, 1) * f * 15, ty - 70 + f * 62), fill=BULBS[i % 4])
    for i in range(4):  # snow on the bough tips
        yy, w = ty - 70 * 0.15 - (3 - i) * 14 + 7, 70 * (0.14 + i * 0.07)
        d.line([tx - w, yy, tx - w + 5, yy], fill=SNOW)
        d.line([tx + w - 5, yy, tx + w, yy], fill=SNOW)
    d.polygon([(tx, ty - 79), (tx + 2, ty - 73), (tx + 7, ty - 72), (tx + 2, ty - 70), (tx, ty - 65),
               (tx - 2, ty - 70), (tx - 7, ty - 72), (tx - 2, ty - 73)], fill=GOLD)  # star

    # lamp posts and a snowman
    for p in (184, 336):
        d.line([W + p, GROUND - 20, W + p, GROUND + 14], fill=NIGHT, width=2)
        d.ellipse([W + p - 5, GROUND - 29, W + p + 5, GROUND - 19], fill="#f9c874")
        d.ellipse([W + p - 3, GROUND - 27, W + p + 3, GROUND - 21], fill="#fff6e6")
        d.line([W + p - 4, GROUND - 30, W + p + 4, GROUND - 30], fill=SNOW)
    sx, sy = W + 44, GROUND + 22
    d.ellipse([sx - 8, sy - 14, sx + 8, sy + 2], fill=SNOW, outline="#93a8d2")
    d.ellipse([sx - 6, sy - 24, sx + 6, sy - 12], fill=SNOW, outline="#93a8d2")
    d.ellipse([sx - 4, sy - 31, sx + 4, sy - 23], fill=SNOW, outline="#93a8d2")
    d.rectangle([sx - 3, sy - 36, sx + 3, sy - 31], fill=NIGHT)
    d.line([sx - 5, sy - 31, sx + 5, sy - 31], fill=NIGHT)
    d.line([sx - 4, sy - 23, sx + 4, sy - 23], fill="#c2452e", width=2)  # scarf
    d.point((sx - 1, sy - 28), fill=NIGHT)
    d.point((sx + 2, sy - 28), fill=NIGHT)
    d.line([sx + 1, sy - 26, sx + 4, sy - 26], fill="#f08a3c")  # carrot
    for a, b in [(60, 198), (66, 202), (72, 198), (78, 202), (84, 199)]:  # footprints to the path
        d.line([W + a * 3, b, W + a * 3 + 2, b], fill="#93a8d2")


layer(village)
flakes = np.random.default_rng(30).random((H, W))
img[flakes < 0.012] = rgb("#ffffff")  # snow falling in front of everything
os.makedirs("themes/chapel", exist_ok=True)
Image.fromarray(img).save("themes/chapel/BACKGROUND.png")

# --- icicles: this level's spikes; they hang down, like the spikes texture they replace ---
ice = Image.new("RGBA", (49, 9), (0, 0, 0, 0))
d = ImageDraw.Draw(ice)
for i, x in enumerate(range(0, 48, 6)):  # chunky and dark-edged, so they read against the snow behind them
    length = (7, 5, 7, 6)[i % 4]
    d.polygon([(x, 1), (x + 5, 1), (x + 3, 1 + length), (x + 2, 1 + length)], fill="#3ab4ff", outline="#141a3a")
    d.line([x + 2, 2, x + 2, length - 1], fill="#dff4ff")
d.rectangle([0, 0, 48, 1], fill="#141a3a")
ice.save("themes/chapel/icicles.png")
print("wrote themes/chapel/BACKGROUND.png, icicles.png")
