"""Generates level 2's art: the beach at sunset, the summer Otto met Mary.
Writes themes/beach/BACKGROUND.png (384x216, tiles seamlessly in x), themes/beach/tileset.png
(the jungle tileset repainted as sand and sandstone) and themes/beach/urchins.png (this level's spikes).
Run from the project root: python3 tools/art/make_beach_bg.py"""
import math, random
import numpy as np
from PIL import Image, ImageDraw

W, H, HOR, SHORE = 384, 216, 128, 176  # horizon and shoreline rows
SUNX = 236
R = random.Random(7)
YY, XX = np.mgrid[0:H, 0:W]
BAYER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (H // 4, W // 4))


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def ramp(cols, t):
    """Dithered gradient: t in 0..1 picks a colour, Bayer-dithered between neighbours."""
    cols = np.array([rgb(c) for c in cols], np.uint8)
    return cols[np.clip(np.floor(t * (len(cols) - 1) + BAYER), 0, len(cols) - 1).astype(int)]


def wrapped(draw):
    """Draw on a 3x wide canvas, then fold it so shapes wrap around the x edges."""
    im = Image.new("L", (W * 3, H), 0)
    draw(ImageDraw.Draw(im))
    a = np.array(im) > 0
    return a[:, :W] | a[:, W:2 * W] | a[:, 2 * W:]


def wave(seed, amps):
    """Smooth noise that is periodic over the image width."""
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in amps]
    return lambda x: sum(a * np.sin((k + 1) * 2 * math.pi * x / W + p) for k, (a, p) in enumerate(zip(amps, ph)))


# --- sky, sun, clouds --------------------------------------------------------
img = ramp(["#2b2a5e", "#4a3a7c", "#84498a", "#c75f82", "#ef8a6e", "#f9b874", "#fde3a0"], YY / HOR)
SD = np.hypot(XX - SUNX, YY - (HOR - 4))
halo = (SD < 44) & (BAYER < 1.1 - SD / 44)
img[halo] = np.minimum(img[halo].astype(int) + 28, 255)
img[SD < 15] = rgb("#fff6d6")


def clouds(d):
    for _ in range(11):
        x, y, n = R.uniform(0, W), R.uniform(18, 100), R.randint(3, 6)
        for i in range(n):  # a streak of overlapping flat puffs
            w, h = R.uniform(10, 26), R.uniform(2, 5)
            cx = x + i * 11 + R.uniform(-4, 4)
            d.ellipse([W + cx - w, y - h, W + cx + w, y + h], fill=255)


c = wrapped(clouds)
img[c] = ramp(["#3d3470", "#6b4488", "#b45c8c", "#f3987a"], YY / HOR)[c]
img[c & ~np.roll(c, -1, 0)] = rgb("#fbc88a")  # undersides catch the low sun

# --- sea, with the sun's path glittering on it ------------------------------
sea = YY >= HOR
img[sea] = ramp(["#f3a070", "#c4647c", "#7b4a86", "#473c76", "#2e2f5e"], (YY - HOR) / (SHORE - HOR) * 0.95)[sea]
rnd = np.random.default_rng(3).random((H, W))
spread = 5 + (YY - HOR) * 0.55
glit = sea & (YY < SHORE) & (np.abs(XX - SUNX) < spread) & (rnd < 0.75 - np.abs(XX - SUNX) / spread * 0.6) & (YY % 2 == 0)
img[glit] = rgb("#fde3a0")
img[sea & (YY < SHORE) & (rnd < 0.02) & (YY % 3 == 0)] = rgb("#e58a7c")  # stray wave crests

# --- headland, and a sailboat on the horizon --------------
hill = wave(5, (0, 9, 5, 3))(XX) + 14 * np.cos((XX - 70) * 2 * math.pi / W) - 9
img[(YY < HOR + 1) & (YY > HOR - hill)] = rgb("#5b3c78")


def far(d):
    d.polygon([(W + 136, HOR - 1), (W + 136, HOR - 15), (W + 145, HOR - 1)], fill=255)  # sails
    d.polygon([(W + 134, HOR - 1), (W + 134, HOR - 11), (W + 129, HOR - 1)], fill=255)
    d.rectangle([W + 127, HOR, W + 146, HOR + 1], fill=255)


img[wrapped(far)] = rgb("#3f2f66")

# --- beach: foam line, wet sand, dry sand with ripples ----------------------
edge = SHORE + wave(9, (3, 2, 1))(XX)
sand = YY > edge
img[sand] = ramp(["#c98a6a", "#e2ab78", "#f3cc8f", "#e9b97f", "#c98f6e", "#9b6a62"], (YY - edge) / (H - SHORE))[sand]
img[sand & (YY < edge + 2)] = rgb("#fff1dc")
img[sand & (YY > edge + 8) & (rnd < 0.03)] = rgb("#b97c63")  # shells and pebbles

# --- near silhouettes: two leaning palms, a beach umbrella, gulls ---------------
def stroke(d, x, y, ang, n, th, curve, taper=0.8):
    for i in range(n):
        r = max(0.5, th * (1 - taper * i / n))
        d.ellipse([W + x - r, y - r, W + x + r, y + r], fill=255)
        x += math.cos(ang); y += math.sin(ang); ang += curve
    return x, y


def near(d):
    for x, lean, h in [(34, 0.004, 120), (58, -0.003, 96)]:
        tx, ty = stroke(d, x, 206, -math.pi / 2 + lean * 40, h, 3.2, lean, taper=0.45)
        for a in range(7):  # fronds arching out and drooping
            side = -1 if a % 2 else 1
            stroke(d, tx, ty, -math.pi / 2 + side * (0.25 + a * 0.2), R.randint(26, 38), 2.2, side * 0.05, taper=0.95)
    d.line([W + 172, 168, W + 178, 204], fill=255, width=2)  # umbrella
    d.pieslice([W + 150, 156, W + 194, 190], 190, 350, fill=255)
    for x, y in [(120, 52), (131, 46), (268, 70), (20, 84)]:
        d.line([W + x - 3, y - 2, W + x, y, W + x + 3, y - 2], fill=255)


n = wrapped(near)
img[n] = rgb("#33234a")
img[n & ~np.roll(n, -1, 1) & (YY < 190)] = rgb("#7a4668")  # rim light from the sun side

Image.fromarray(img).save("themes/beach/BACKGROUND.png")

# --- tileset: jungle greens -> sunlit sand over dusky sandstone -------------
t = np.array(Image.open("assets/third_party/jungle/jungle tileset/jungle tileset.png").convert("RGBA"))
lum = t[..., :3] @ np.array([0.3, 0.59, 0.11])
lo, hi = lum[t[..., 3] > 0].min(), lum[t[..., 3] > 0].max()
stops = np.array([rgb(c) for c in ["#4a3052", "#70455e", "#a2655f", "#d99a6c", "#f6d391", "#fff3cf"]], float)
k = (lum - lo) / (hi - lo) * (len(stops) - 1)
i = np.clip(k.astype(int), 0, len(stops) - 2)
new = stops[i] + (stops[i + 1] - stops[i]) * (k - i)[..., None]
wood = np.zeros(lum.shape, bool)
wood[320:336, 640:688] = True  # the log platform stays as driftwood
t[..., :3] = np.where(wood[..., None], t[..., :3], new.astype(np.uint8))
Image.fromarray(t).save("themes/beach/tileset.png")

# --- sea urchins: this level's spikes, in ink and coral so they stand out from the sand behind them.
# They hang down, like the spikes texture they replace.
urchins = Image.new("RGBA", (49, 9), (0, 0, 0, 0))
d = ImageDraw.Draw(urchins)
for i, x in enumerate(range(0, 48, 6)):
    length = (7, 5, 7, 6)[i % 4]
    d.polygon([(x, 1), (x + 5, 1), (x + 3, 1 + length), (x + 2, 1 + length)], fill="#e2405a", outline="#1c1030")
    d.line([x + 2, 2, x + 2, length - 1], fill="#ffb0a0")
d.rectangle([0, 0, 48, 1], fill="#1c1030")
urchins.save("themes/beach/urchins.png")
print("wrote themes/beach/BACKGROUND.png, themes/beach/tileset.png, themes/beach/urchins.png")
