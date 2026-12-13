"""Generates level 3's art: the summer night fair where Otto and Mary had their first dance.
Writes themes/fair/BACKGROUND.png (384x216, tiles seamlessly in x) and themes/fair/tileset.png
(the jungle tileset repainted as moonlit stone with lantern-lit tops).
Run from the project root: python3 tools/art/make_fair_bg.py, then tools/art/make_platforms.py (it repaints the log tiles)"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw

W, H, GROUND = 384, 216, 184
R = random.Random(11)
YY, XX = np.mgrid[0:H, 0:W]
BAYER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (H // 4, W // 4))
BULBS = ["#ffd27a", "#ff7a9c", "#7ae0ff", "#b6ff8a"]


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


# --- night sky glowing over the fairground, stars, crescent moon -------------
img = ramp(["#0d0b26", "#141034", "#1f1648", "#35205f", "#5a2b74", "#8f3d7c", "#c2577a"], YY / GROUND)
rnd = np.random.default_rng(5).random((H, W))
img[(rnd < 0.006) & (YY < 130)] = rgb("#8f86c8")
img[(rnd < 0.002) & (YY < 110)] = rgb("#fff6d6")
MD = np.hypot(XX - 318, YY - 36)
halo = (MD < 26) & (BAYER < 0.9 - MD / 26)
img[halo] = np.minimum(img[halo].astype(int) + 22, 255)
img[(MD < 11) & (np.hypot(XX - 323, YY - 33) > 10)] = rgb("#fff1c4")

# --- the town's rooftops behind the fair, a few windows still lit ------------
roofs = np.repeat([R.randint(8, 26) for _ in range(W // 12)], 12)
town = (YY < GROUND) & (YY >= GROUND - roofs[XX])
img[town] = rgb("#1d1640")
img[town & (YY < GROUND - 3) & (XX % 4 == 1) & (YY % 5 == 2) & (rnd > 0.55)] = rgb("#f9b874")

# --- ground: trampled grass, darker towards the viewer -----------------------
g = YY >= GROUND
img[g] = ramp(["#4a3068", "#33234f", "#231a3e", "#17112c"], (YY - GROUND) / (H - GROUND))[g]
img[g & (rnd < 0.03)] = rgb("#6a4a8a")  # confetti


def fair(d):
    # fireworks
    for cx, cy, col in [(52, 46, "#ff7a9c"), (150, 30, "#7ae0ff"), (352, 74, "#ffd27a")]:
        for k in range(14):
            a = k * math.tau / 14
            for r in range(5, 19, 3):
                d.point((W + cx + r * math.cos(a), cy + r * math.sin(a) + r * r * 0.012), fill=col)
        d.point((W + cx, cy), fill="#ffffff")

    # ferris wheel
    cx, cy, rad = 216, 108, 56
    dark, rim = "#231842", "#5d3f86"
    for fx in (cx - 26, cx + 26):
        d.line([W + cx, cy, W + fx, GROUND], fill=dark, width=3)
    for k in range(12):
        a = k * math.tau / 12 + 0.13
        d.line([W + cx, cy, W + cx + rad * math.cos(a), cy + rad * math.sin(a)], fill=dark)
    d.ellipse([W + cx - rad, cy - rad, W + cx + rad, cy + rad], outline=rim, width=2)
    d.ellipse([W + cx - rad + 8, cy - rad + 8, W + cx + rad - 8, cy + rad - 8], outline=dark)
    for k in range(36):  # bulbs around the rim
        a = k * math.tau / 36
        d.point((W + cx + (rad - 1) * math.cos(a), cy + (rad - 1) * math.sin(a)), fill=BULBS[k % 3])
    for k in range(12):  # gondolas hang below their rim point
        a = k * math.tau / 12 + 0.13
        x, y = W + cx + rad * math.cos(a), cy + rad * math.sin(a)
        d.rectangle([x - 3, y + 2, x + 3, y + 7], fill=BULBS[k % 4])
        d.rectangle([x - 4, y + 1, x + 4, y + 2], fill=dark)
        d.point((x, y + 4), fill="#fff6d6")
    d.ellipse([W + cx - 4, cy - 4, W + cx + 4, cy + 4], fill="#ffd27a", outline=dark)

    # big top
    red, cream, x0, x1, top, eave = "#a8385e", "#e6cdb6", 58, 132, 118, 152
    mid, n = (x0 + x1) / 2, 8
    for k in range(n):
        a, b = x0 - 8 + k * (x1 - x0 + 16) / n, x0 - 8 + (k + 1) * (x1 - x0 + 16) / n
        d.polygon([(W + mid, top), (W + a, eave), (W + b, eave)], fill=(red, cream)[k % 2])
        a, b = x0 + k * (x1 - x0) / n, x0 + (k + 1) * (x1 - x0) / n
        d.rectangle([W + a, eave, W + b, GROUND], fill=("#7c2a52", "#b89c9a")[k % 2])
    d.line([W + x0 - 8, eave, W + x1 + 8, eave], fill="#ffd27a")
    d.rectangle([W + mid - 7, GROUND - 20, W + mid + 7, GROUND], fill="#f9b874")  # lit doorway
    d.rectangle([W + mid - 4, GROUND - 17, W + mid + 4, GROUND], fill="#fff1c4")
    d.line([W + mid, top, W + mid, top - 12], fill=dark)
    d.polygon([(W + mid, top - 12), (W + mid + 9, top - 9), (W + mid, top - 6)], fill="#ffd27a")

    # a small stall on the far right, wrapping onto the left edge
    for k in range(6):
        d.rectangle([W + 352 + k * 6, 160, W + 357 + k * 6, 166], fill=("#3f8fa8", "#e6cdb6")[k % 2])
    d.rectangle([W + 354, 167, W + 385, GROUND], fill="#2b2150")
    d.rectangle([W + 358, 169, W + 381, 177], fill="#f9b874")

    # strings of lights between poles (128 px apart, so they repeat seamlessly)
    for p in (24, 152, 280):
        d.line([W + p, 130, W + p, GROUND + 6], fill="#120e28", width=2)
        d.rectangle([W + p - 1, 127, W + p + 1, 129], fill="#fff1c4")
        for i in range(1, 128):
            y = 131 + 15 * math.sin(math.pi * i / 128)
            d.point((W + p + i, y), fill="#120e28")
            if i % 8 == 4:
                d.rectangle([W + p + i - 1, y + 1, W + p + i, y + 2], fill=BULBS[(i // 8) % 4])


layer(fair)
os.makedirs("themes/fair", exist_ok=True)
Image.fromarray(img).save("themes/fair/BACKGROUND.png")

# --- tileset: jungle greens -> moonlit stone, lantern light on the tops ------
t = np.array(Image.open("assets/third_party/jungle/jungle tileset/jungle tileset.png").convert("RGBA"))
lum = t[..., :3] @ np.array([0.3, 0.59, 0.11])
lo, hi = lum[t[..., 3] > 0].min(), lum[t[..., 3] > 0].max()
stops = np.array([rgb(c) for c in ["#1e2a4e", "#2e4a70", "#3c6184", "#5f95a0", "#b5d6a4", "#fff0b8"]], float)
k = (lum - lo) / (hi - lo) * (len(stops) - 1)
i = np.clip(k.astype(int), 0, len(stops) - 2)
new = stops[i] + (stops[i + 1] - stops[i]) * (k - i)[..., None]
wood = np.zeros(lum.shape, bool)
wood[320:336, 640:688] = True  # the log platform stays wooden
t[..., :3] = np.where(wood[..., None], t[..., :3], new.astype(np.uint8))
Image.fromarray(t).save("themes/fair/tileset.png")
print("wrote themes/fair/BACKGROUND.png, themes/fair/tileset.png")
