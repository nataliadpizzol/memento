"""Generates level 6's art: windmill hill in late autumn, where Otto proposed to Mary.
Writes into themes/windmill/: BACKGROUND.png (384x216, tiles seamlessly in x), tileset.png (the jungle
tileset repainted as earth under ripe wheat), mill.png (the tower that stands behind the rotating
hazard), sail.png (the hazard itself: a pair of sails), sacks.png (flour sacks, the dropper)
and harrow.png (the floor spikes: dark iron teeth that stand out against the wheat).
Run from the project root: python3 tools/art/make_windmill_bg.py, then tools/art/make_platforms.py"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw

W, H, HOR = 384, 216, 138  # HOR: where the wheat field starts
R = random.Random(21)
YY, XX = np.mgrid[0:H, 0:W]
BAYER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (H // 4, W // 4))
WOOD, DARK, CREAM = "#8a5a34", "#5e3a22", "#f3e2c0"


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


def mill(d, x, y, s, body=CREAM, shade="#c9b890"):
    """A windmill with its base centred at (x, y); s = tower height."""
    w = s * 0.32
    d.polygon([(x - w * 0.55, y - s), (x + w * 0.55, y - s), (x + w, y), (x - w, y)], fill=body)
    d.polygon([(x + w * 0.15, y - s), (x + w * 0.55, y - s), (x + w, y), (x + w * 0.45, y)], fill=shade)
    d.pieslice([x - w * 0.7, y - s - w * 0.9, x + w * 0.7, y - s + w * 0.9], 180, 360, fill=DARK)
    for a in (0.5, 0.5 + math.pi / 2, 0.5 + math.pi, 0.5 + 3 * math.pi / 2):  # sails
        ex, ey = x + s * 0.8 * math.cos(a), y - s + s * 0.8 * math.sin(a)
        d.line([x, y - s, ex, ey], fill=DARK, width=max(1, round(s / 14)))
        px, py = -math.sin(a) * s * 0.14, math.cos(a) * s * 0.14
        d.polygon([(x + (ex - x) * 0.3, y - s + (ey - y + s) * 0.3), (ex, ey), (ex + px, ey + py),
                   (x + (ex - x) * 0.3 + px, y - s + (ey - y + s) * 0.3 + py)], fill=CREAM, outline=DARK)


# --- clear late-afternoon sky, soft clouds -----------------------------------
img = ramp(["#4f86bc", "#6fa3d0", "#97c3e0", "#c4dfe2", "#ecead0", "#f9dca0", "#fbc97c"], YY / HOR)


def clouds(d):
    for x, y, n in [(40, 30, 5), (170, 52, 4), (280, 24, 6), (340, 70, 3), (110, 84, 3)]:
        for i in range(n):
            w, h = R.uniform(9, 20), R.uniform(4, 8)
            cx = x + i * 10 + R.uniform(-3, 3)
            d.ellipse([W + cx - w, y - h, W + cx + w, y + h], fill="#fff8e6")
            d.ellipse([W + cx - w + 2, y + h - 3, W + cx + w - 2, y + h + 1], fill="#f6d9b0")
    for x, y in [(200, 30), (208, 26), (216, 30), (224, 35), (192, 35)]:  # geese heading south
        d.line([W + x - 2, y - 1, W + x, y, W + x + 2, y - 1], fill="#4a5a6a")


layer(clouds)

# --- far hills, then the nearer ridge with its village and mills -------------
far = 26 + wave(3, (8, 5, 3))(XX)
img[(YY < HOR) & (YY >= HOR - far)] = rgb("#8fb0a8")
ridge = 14 + wave(7, (5, 4, 2))(XX)
img[(YY < HOR + 2) & (YY >= HOR - ridge)] = rgb("#a8a04c")


def ridge_y(x):
    return HOR - ridge[0, int(x) % W]


def country(d):
    for x in range(0, W, 7):  # autumn trees along the ridge
        if R.random() < 0.55:
            r, y = R.randint(3, 6), ridge_y(x)
            d.ellipse([W + x - r, y - r * 2, W + x + r, y + 1], fill=R.choice(["#d9702e", "#c2452e", "#e6a23c", "#a8562a"]))
    for x, roof in [(246, "#b8452e"), (256, "#8a3e2a"), (268, "#b8452e"), (283, "#c2452e")]:  # village
        y = ridge_y(x)
        d.rectangle([W + x, y - 6, W + x + 8, y + 1], fill="#f3e2c0")
        d.polygon([(W + x - 1, y - 6), (W + x + 4, y - 11), (W + x + 9, y - 6)], fill=roof)
    y = ridge_y(275)
    d.rectangle([W + 275, y - 16, W + 279, y], fill="#f3e2c0")  # church spire
    d.polygon([(W + 274, y - 16), (W + 277, y - 26), (W + 280, y - 16)], fill="#5a6a7a")
    mill(d, W + 60, ridge_y(60) + 1, 22)
    mill(d, W + 150, ridge_y(150) + 1, 15, "#e0d4b8", "#b8a888")
    mill(d, W + 335, ridge_y(335) + 1, 30)


layer(country)

# --- the wheat field, in rows running towards the viewer ---------------------
f = YY >= HOR + 2
depth = (YY - HOR) / (H - HOR)
img[f] = ramp(["#f0cf6a", "#e6b84e", "#d49a3c", "#b87a34", "#8f5a2c"], depth * 0.95)[f]
rows = ((XX - W / 2) / (0.25 + depth * 1.6) + 4000).astype(int) % 14 == 0
img[f & rows] = rgb("#a86a30")
rnd = np.random.default_rng(2).random((H, W))
img[f & (rnd < 0.05)] = rgb("#fff0a8")  # ears catching the light


def near(d):
    for x in range(0, W, 24):  # rail fence
        d.line([W + x, 176, W + x, 196], fill=DARK, width=2)
    for y in (180, 188):
        d.line([W, y, 2 * W, y], fill=WOOD, width=2)
    for x, r in [(96, 11), (300, 9), (330, 12)]:  # rolled hay bales
        y = 200
        d.ellipse([W + x - r, y - r, W + x + r, y + r], fill="#e6b84e", outline="#8f5a2c")
        d.arc([W + x - r + 3, y - r + 3, W + x + r - 3, y + r - 3], 0, 300, fill="#b87a34")
        d.arc([W + x - r + 6, y - r + 6, W + x + r - 6, y + r - 6], 90, 360, fill="#b87a34")
    for _ in range(40):  # leaves on the wind
        x, y = R.uniform(0, W), R.uniform(100, 212)
        d.point((W + x, y), fill=R.choice(["#d9702e", "#c2452e", "#e6a23c"]))


layer(near)
os.makedirs("themes/windmill", exist_ok=True)
Image.fromarray(img).save("themes/windmill/BACKGROUND.png")

# --- the mill that stands behind the rotating hazard: its sails are the hazard ---
tower = Image.new("RGBA", (56, 124), (0, 0, 0, 0))
d = ImageDraw.Draw(tower)
d.polygon([(17, 12), (39, 12), (52, 123), (4, 123)], fill="#eadfc4", outline=DARK)
d.polygon([(31, 13), (38, 13), (51, 122), (38, 122)], fill="#cdbd98")
for y in range(24, 120, 9):  # stonework
    inset = 19 - (y - 12) * 13 // 111  # the tower widens towards its base
    for x in range(inset + (y % 2) * 5, 52 - inset, 11):
        d.line([x, y, x + 3, y], fill="#b8a888")
d.pieslice([13, -4, 43, 26], 180, 360, fill="#7a4630", outline=DARK)  # cap
d.line([13, 12, 43, 12], fill=DARK)
d.rectangle([3, 62, 52, 64], fill=WOOD, outline=DARK)  # gallery
for x in range(4, 53, 6):
    d.line([x, 56, x, 62], fill=DARK)
d.line([3, 56, 52, 56], fill=DARK)
for wx, wy in [(25, 34), (25, 80)]:
    d.rectangle([wx, wy, wx + 5, wy + 8], fill="#4a5a6a", outline=DARK)
d.rounded_rectangle([21, 104, 34, 123], 5, fill=WOOD, outline=DARK)  # door
tower.save("themes/windmill/mill.png")

sail = Image.new("RGBA", (100, 10), (0, 0, 0, 0))  # same footprint as the spike bar it replaces
d = ImageDraw.Draw(sail)
for x0, x1 in [(2, 42), (57, 97)]:
    d.rectangle([x0, 0, x1, 9], fill=CREAM, outline=DARK)
    for x in range(x0 + 5, x1, 5):
        d.line([x, 1, x, 8], fill="#c9b890")
d.rectangle([0, 4, 99, 5], fill=DARK)  # the stock running through both sails
d.ellipse([45, 0, 54, 9], fill=WOOD, outline=DARK)  # hub
d.point((49, 4), fill="#f0b84a")
sail.save("themes/windmill/sail.png")

sacks = Image.new("RGBA", (49, 9), (0, 0, 0, 0))  # drawn at half size: the dropper is 98x18
d = ImageDraw.Draw(sacks)
for x in (1, 18, 35):
    d.rounded_rectangle([x, 2, x + 13, 8], 2, fill="#eadfc4", outline="#8a7a5a")
    d.line([x + 4, 1, x + 9, 1], fill="#8a7a5a")  # tied neck
    d.line([x + 5, 2, x + 8, 2], fill="#8a3e2a")
    d.line([x + 9, 4, x + 11, 7], fill="#cdbd98")
    d.rectangle([x + 4, 5, x + 6, 6], fill="#8a3e2a")  # miller's stamp
sacks.save("themes/windmill/sacks.png")

harrow = Image.new("RGBA", (49, 9), (0, 0, 0, 0))  # teeth point down, like the spikes texture it replaces
d = ImageDraw.Draw(harrow)
for x in range(1, 48, 6):
    d.polygon([(x, 2), (x + 4, 2), (x + 2, 8)], fill="#2a2430", outline="#14101a")
    d.line([x + 1, 3, x + 2, 6], fill="#c8d0d8")  # glint
d.rectangle([0, 0, 48, 2], fill="#7a2e2a", outline="#14101a")  # red-painted frame
harrow.save("themes/windmill/harrow.png")

# --- tileset: jungle greens -> earth under ripe wheat -------------------------
t = np.array(Image.open("assets/third_party/jungle/jungle tileset/jungle tileset.png").convert("RGBA"))
lum = t[..., :3] @ np.array([0.3, 0.59, 0.11])
lo, hi = lum[t[..., 3] > 0].min(), lum[t[..., 3] > 0].max()
stops = np.array([rgb(c) for c in ["#2a1a14", "#48291c", "#6e4226", "#a06c34", "#dcae4c", "#fff0a8"]], float)
k = (lum - lo) / (hi - lo) * (len(stops) - 1)
i = np.clip(k.astype(int), 0, len(stops) - 2)
new = stops[i] + (stops[i + 1] - stops[i]) * (k - i)[..., None]
wood = np.zeros(lum.shape, bool)
wood[320:336, 640:688] = True  # the log platform stays wooden: it suits a mill
t[..., :3] = np.where(wood[..., None], t[..., :3], new.astype(np.uint8))
Image.fromarray(t).save("themes/windmill/tileset.png")
print("wrote themes/windmill/BACKGROUND.png, tileset.png, mill.png, sail.png, sacks.png, harrow.png")
