"""Generates level 5's art: Halloween night at the old Hollow house, where Mary dared Otto to go in.
Writes themes/hollow/BACKGROUND.png (384x216, tiles seamlessly in x), themes/hollow/tileset.png (the jungle
tileset repainted as dark earth under autumn leaves), themes/hollow/bat.png (this level's chaser) and
themes/hollow/ghost.png (the ghost sheet repainted as pale bedsheet ghosts, used by the other levels).
Both sheets keep the frame layout of audios/Ghost/gosth.png.
Run from the project root: python3 tools/art/make_hollow_bg.py, then tools/art/make_platforms.py (it repaints the log tiles)"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw

W, H, GROUND = 384, 216, 178
R = random.Random(13)
YY, XX = np.mgrid[0:H, 0:W]
BAYER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (H // 4, W // 4))
BLACK, GLOW = "#05090d", "#ffb040"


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


# --- sickly green night sky, a huge harvest moon ------------------------------
img = ramp(["#081218", "#0c1c24", "#12303a", "#1f4a4c", "#3d6452", "#6f7a4c", "#a88a48"], YY / GROUND)
rnd = np.random.default_rng(8).random((H, W))
img[(rnd < 0.004) & (YY < 110)] = rgb("#9fc0b0")
MX, MY = 286, 58
MD = np.hypot(XX - MX, YY - MY)
halo = (MD < 64) & (BAYER < 1.05 - MD / 64)
img[halo] = np.minimum(img[halo].astype(int) + np.array([34, 24, 6]), 255)
img[MD < 30] = rgb("#ffe2a8")
for cx, cy, r in [(-10, -8, 7), (9, 4, 5), (-4, 13, 4), (14, -14, 3), (-17, 8, 3)]:  # craters
    img[np.hypot(XX - MX - cx, YY - MY - cy) < r] = rgb("#f3c078")


def sky(d):
    for x, y, n in [(240, 50, 6), (300, 72, 5), (60, 34, 5), (150, 84, 4)]:  # cloud streaks
        for i in range(n):
            w, h = R.uniform(12, 26), R.uniform(2, 4)
            cx = x + i * 13 + R.uniform(-4, 4)
            d.ellipse([W + cx - w, y - h, W + cx + w, y + h], fill="#0c1c24")
    for x, y in [(250, 40), (262, 30), (318, 46), (200, 66), (40, 58), (120, 44)]:  # bats
        d.polygon([(W + x - 5, y - 2), (W + x - 2, y), (W + x, y - 1), (W + x + 2, y), (W + x + 5, y - 2),
                   (W + x + 3, y + 2), (W + x, y + 1), (W + x - 3, y + 2)], fill=BLACK)


layer(sky)

# --- the hill and the Hollow house on top of it ------------------------------
hill = 20 + 16 * np.cos((XX - 110) * 2 * math.pi / W) + 3 * np.sin(XX * 6 * math.pi / W)
img[(YY < GROUND) & (YY >= GROUND - hill)] = rgb("#0a161c")


def house(d):
    wall = "#070d12"
    d.rectangle([W + 92, 112, W + 128, 150], fill=wall)
    d.polygon([(W + 87, 113), (W + 109, 93), (W + 132, 113)], fill=wall)  # gable
    d.rectangle([W + 122, 84, W + 134, 120], fill=wall)  # tower
    d.polygon([(W + 118, 85), (W + 128, 64), (W + 138, 85)], fill=wall)
    d.line([W + 128, 64, W + 128, 58], fill=wall)
    d.rectangle([W + 96, 96, W + 100, 108], fill=wall)  # chimney
    d.rectangle([W + 84, 136, W + 94, 138], fill=wall)  # porch roof
    d.line([W + 85, 138, W + 85, 150], fill=wall)
    for box in [(98, 120, 103, 128), (116, 120, 121, 128), (126, 92, 130, 100), (107, 100, 111, 105)]:
        d.rectangle([W + box[0], box[1], W + box[2], box[3]], fill=GLOW)
        d.line([W + box[0], (box[1] + box[3]) // 2, W + box[2], (box[1] + box[3]) // 2], fill=wall)
    d.rectangle([W + 107, 136, W + 113, 150], fill="#8a4a18")  # door, ajar


layer(house)

# --- graveyard ground, with mist lying on it ---------------------------------
g = YY >= GROUND
img[g] = ramp(["#16262a", "#101c20", "#0a1216"], (YY - GROUND) / (H - GROUND))[g]
img[g & (rnd < 0.035)] = rgb("#b04e14")  # fallen leaves
mist = (np.abs(YY - (GROUND - 4)) < 12) & (BAYER < 0.45 - np.abs(YY - (GROUND - 4)) / 28)
img[mist] = rgb("#3a5c58")


def branch(d, x, y, ang, length, width, depth):
    x2, y2 = x + length * math.cos(ang), y + length * math.sin(ang)
    d.line([x, y, x2, y2], fill=BLACK, width=max(1, round(width)))
    if depth:
        for side in (-1, 1):
            branch(d, x2, y2, ang + side * R.uniform(0.3, 0.7), length * R.uniform(0.62, 0.78), width * 0.6, depth - 1)


def near(d):
    for x in range(0, W, 6):  # iron fence
        d.line([W + x, GROUND - 9, W + x, GROUND], fill=BLACK)
    d.line([W, GROUND - 6, 2 * W, GROUND - 6], fill=BLACK)
    for x, w, h in [(160, 9, 13), (176, 7, 10), (330, 9, 14)]:  # gravestones
        d.rounded_rectangle([W + x, GROUND - h, W + x + w, GROUND + 3], 3, fill="#2a3c40", outline="#4f6664")
        d.line([W + x + w // 2, GROUND - h + 3, W + x + w // 2, GROUND - h + 8], fill="#16262a")
        d.line([W + x + w // 2 - 2, GROUND - h + 5, W + x + w // 2 + 2, GROUND - h + 5], fill="#16262a")
    for x, top in [(28, 96), (214, 110)]:  # bare trees
        branch(d, W + x, GROUND + 8, -math.pi / 2 + R.uniform(-0.1, 0.1), GROUND - top - 40, 6, 5)
    for x, s in [(60, 1), (250, 1), (300, 0), (372, 1)]:  # jack-o'-lanterns
        w, h, y = 7 + s, 5 + s, GROUND + 4
        d.ellipse([W + x - w - 3, y - h - 2, W + x + w + 3, y + h + 2], fill="#5a3418")  # glow on the ground
        d.ellipse([W + x - w, y - h, W + x + w, y + h], fill="#e0701e", outline="#8a3e10")
        d.line([W + x - 3, y - h + 1, W + x - 3, y + h - 1], fill="#b8551a")
        d.line([W + x + 3, y - h + 1, W + x + 3, y + h - 1], fill="#b8551a")
        d.line([W + x, y - h - 2, W + x + 1, y - h], fill="#3f6a34")
        for ex in (-3, 2):
            d.rectangle([W + x + ex, y - 2, W + x + ex + 1, y - 1], fill="#ffe08a")
        d.line([W + x - 3, y + 2, W + x + 3, y + 2], fill="#ffe08a")
        d.point((W + x - 1, y + 3), fill="#ffe08a")
        d.point((W + x + 2, y + 3), fill="#ffe08a")


layer(near)
os.makedirs("themes/hollow", exist_ok=True)
Image.fromarray(img).save("themes/hollow/BACKGROUND.png")


def repaint(src, dst, stops, keep=None):
    """Recolours an image by brightness along a colour ramp; keep = (y0, y1, x0, x1) left untouched."""
    t = np.array(Image.open(src).convert("RGBA"))
    lum = t[..., :3] @ np.array([0.3, 0.59, 0.11])
    lo, hi = lum[t[..., 3] > 0].min(), lum[t[..., 3] > 0].max()
    stops = np.array([rgb(c) for c in stops], float)
    k = (lum - lo) / (hi - lo) * (len(stops) - 1)
    i = np.clip(k.astype(int), 0, len(stops) - 2)
    new = (stops[i] + (stops[i + 1] - stops[i]) * (k - i)[..., None]).astype(np.uint8)
    if keep:
        new[keep[0]:keep[1], keep[2]:keep[3]] = t[keep[0]:keep[1], keep[2]:keep[3], :3]
    t[..., :3] = new
    Image.fromarray(t).save(dst)


# --- tileset: jungle greens -> dark earth under a crust of autumn leaves -----
repaint("assets/third_party/jungle/jungle tileset/jungle tileset.png", "themes/hollow/tileset.png",
        ["#120e1a", "#241a2c", "#44293a", "#8a4a30", "#e0802e", "#ffd27a"], keep=(320, 336, 640, 688))
# --- ghosts: green blobs -> pale bedsheet ghosts (dark eyes stay dark) --------
repaint("tools/art/sources/ghost.png", "themes/hollow/ghost.png", ["#1c1830", "#5d5888", "#aaa6d4", "#e6e3fa", "#ffffff"])


# --- bats: this level's chasers, on the ghost sheet's layout (25px cells; the game uses
# column x=50 for Idle and x=25 for the chase, four frames down each) ----------
def bat(d, ox, oy, flap, chasing):
    cx, cy, ink = ox + 12, oy + 13, "#140f1c"
    for s in (-1, 1):  # wings: flap = 1 raised, -1 lowered
        tip = cy - 3 - 6 * flap
        d.polygon([(cx + s * 2, cy - 2), (cx + s * 7, tip + 1), (cx + s * 11, tip), (cx + s * 11, tip + 4), (cx + s * 9, tip + 3),
                   (cx + s * 8, tip + 6), (cx + s * 6, tip + 5), (cx + s * 5, cy + 4), (cx + s * 2, cy + 3)], fill="#8a62ae", outline=ink)
        d.line([cx + s * 3, cy - 1, cx + s * 8, tip + 2], fill="#4a3168")  # wing bone
        d.polygon([(cx + s * 4, cy - 4), (cx + s * 3, cy - 10), (cx + s * 1, cy - 5)], fill="#6a4a8a", outline=ink)  # ear
    d.ellipse([cx - 4, cy - 6, cx + 4, cy + 6], fill="#6a4a8a", outline=ink)
    d.ellipse([cx - 2, cy + 1, cx + 2, cy + 5], fill="#8a62ae")  # belly
    for s in (-2, 2):
        d.point((cx + s, cy - 2), fill="#ff5a3a" if chasing else "#ffb040")  # eyes
    if chasing:
        d.line([cx - 1, cy + 1, cx + 1, cy + 1], fill=ink)  # open mouth, fangs
        d.point((cx - 1, cy + 2), fill="#ffffff")
        d.point((cx + 1, cy + 2), fill="#ffffff")


sheet = Image.new("RGBA", (200, 150), (0, 0, 0, 0))
d = ImageDraw.Draw(sheet)
for row, (idle, chase) in enumerate(zip([0.3, 0.7, 0.3, -0.1], [1, 0, -1, 0])):
    bat(d, 50, row * 25, idle, False)
    bat(d, 25, row * 25, chase, True)
sheet.save("themes/hollow/bat.png")
print("wrote themes/hollow/BACKGROUND.png, tileset.png, ghost.png, bat.png")
