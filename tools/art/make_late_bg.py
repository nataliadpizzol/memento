"""Generates the art for levels 8-12, the life Otto and Mary shared after the wedding:
themes/cabin/ (honeymoon), themes/home/ (first house), themes/birth/ (the night their daughter was born),
themes/anniversary/ (forty winters on) and themes/hospital/ (the goodbye).
Each folder gets BACKGROUND.png (384x216, tiles seamlessly in x) and tileset.png, the snow-capped
tileset (audios/snow/Snowyts.png) with its rock repainted in the level's colours.
Also writes hazards/shots/snow_cannon.png and hazards/shots/snowball.png: the shooters in these levels and what they throw.
Run from the project root: python3 tools/art/make_late_bg.py, then tools/art/make_platforms.py"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw

W, H, GROUND = 384, 216, 166
YY, XX = np.mgrid[0:H, 0:W]
BAYER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (H // 4, W // 4))
SNOW, GOLD, INK = "#f4f8ff", "#ffd27a", "#232a4e"
BULBS = ["#ffd27a", "#ff6a6a", "#7ae0ff", "#9cf07a"]
R = random.Random(8)
img = None  # the background being painted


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


def start(sky, stars=0.0):
    global img
    img = ramp(sky, YY / GROUND)
    if stars:
        img[(np.random.default_rng(12).random((H, W)) < stars) & (YY < 90)] = rgb("#dfe8ff")


def hills(seed, height, col, cap=None):
    peaks = height + wave(seed, (10, 9, 6, 4))(XX)
    m = (YY < GROUND + 4) & (YY >= GROUND - peaks)
    img[m] = rgb(col)
    if cap:
        img[m & (YY < GROUND - peaks + 7 + 3 * np.sin(XX / 5))] = rgb(cap)


def snowfield(cols, drift):
    edge = GROUND + wave(9, (3, 2))(XX)
    s = YY >= edge
    img[s] = ramp(cols, (YY - edge) / (H - GROUND) * 0.9)[s]
    img[s & (np.abs(YY - (GROUND + 22 + wave(4, (4, 3, 2))(XX))) < 1)] = rgb(drift)


def flakes(seed, amount, col="#ffffff"):
    img[np.random.default_rng(seed).random((H, W)) < amount] = rgb(col)


def disc(cx, cy, r, col, halo=None):
    d2 = (np.minimum(np.abs(XX - cx), W - np.abs(XX - cx))) ** 2 + (YY - cy) ** 2
    if halo:
        m = (d2 < (r * 2.2) ** 2) & (BAYER < 0.5 - (np.sqrt(d2) - r) / (r * 2.6)) & (YY < GROUND)
        img[m] = rgb(halo)
    img[(d2 < r * r) & (YY < GROUND)] = rgb(col)


def pine(d, x, y, h, body="#1f4a48", snowy=True):
    d.line([x, y, x, y - h * 0.2], fill="#3a2a2e", width=max(1, h // 14))
    for i in range(4):
        top, bot, w = y - h + i * h * 0.2, y - h * 0.15 - (3 - i) * h * 0.2 + h * 0.1, h * (0.14 + i * 0.07)
        d.polygon([(x, top), (x + w, bot), (x - w, bot)], fill=body)
        if snowy:
            d.polygon([(x, top), (x + w * 0.55, top + (bot - top) * 0.55), (x, top + (bot - top) * 0.4),
                       (x - w * 0.55, top + (bot - top) * 0.55)], fill=SNOW)


def bare_tree(d, x, y, h, col, snow=SNOW):
    d.line([x, y, x, y - h], fill=col, width=max(2, h // 12))
    for i, f in enumerate((0.45, 0.6, 0.75, 0.9)):
        s = 1 if i % 2 else -1
        bx, by = x + s * h * 0.32 * (1.1 - f * 0.5), y - h * f - h * 0.18
        d.line([x, y - h * f, bx, by], fill=col)
        d.line([bx, by, bx + s * h * 0.1, by - h * 0.12], fill=col)
        d.line([x + s * 2, y - h * f - 2, bx - s, by - 1], fill=snow)


def wood(cols, step=9, lo=22, hi=38):
    layer(lambda d: [pine(d, W + x + R.randint(-2, 2), GROUND + 2, R.randint(lo, hi), R.choice(cols)) for x in range(0, W, step)])


def lamp(d, x, top=GROUND - 20, glow="#f9c874"):
    d.line([x, top, x, GROUND + 14], fill=INK, width=2)
    d.ellipse([x - 5, top - 9, x + 5, top + 1], fill=glow)
    d.ellipse([x - 3, top - 7, x + 3, top - 1], fill="#fff6e6")
    d.line([x - 4, top - 10, x + 4, top - 10], fill=SNOW)


def window(d, x, y, w, h, lit=GOLD, bar="#c9703a"):
    d.rectangle([x, y, x + w, y + h], fill=lit, outline=INK)
    d.line([x + w // 2, y, x + w // 2, y + h], fill=bar)
    d.line([x, y + h // 2, x + w, y + h // 2], fill=bar)


def save(folder, rock, cap=None):
    """Writes the background and the level's tileset: the snow tiles with their brown rock repainted,
    and (cap: light, dark) their snow caps too."""
    os.makedirs(folder, exist_ok=True)
    Image.fromarray(img).save(folder + "/BACKGROUND.png")
    t = np.array(Image.open("assets/tilesets/snowy.png").convert("RGBA"))
    r, g, b = (t[..., i].astype(int) for i in range(3))
    brown = (t[..., 3] > 0) & (r - b > 12) & (r - g > 12) & (r < 200) & (XX[:96, :176] < 96)  # the terrain tiles only
    shades = np.array([rgb(c) for c in rock], np.uint8)  # dark, mid, light
    t[..., :3][brown] = shades[np.digitize((r + g + b)[brown] / 3, (62, 85))]
    if cap:
        snow = (t[..., 3] > 0) & (r > 180) & (abs(r - b) < 20) & (XX[:96, :176] < 96)
        t[..., :3][snow] = np.array([rgb(c) for c in cap[::-1]], np.uint8)[(r[snow] > 230).astype(int)]
    Image.fromarray(t).save(folder + "/tileset.png")


# ============ level 8: the honeymoon cabin, a bright winter morning ============
start(["#4f9be6", "#6fb2ee", "#93c8f4", "#b9dcf8", "#dcecfb", "#fff2d8"])
disc(306, 44, 11, "#fff6c8", "#ffe9a8")
hills(5, 52, "#8fb4e0", "#f4f8ff")
wood(["#2a6a58", "#347a62", "#22584c"])
snowfield(["#ffffff", "#eaf3ff", "#cfe0f8", "#a9c2ea", "#86a4d6"], "#bcd0f0")


def cabin(d):
    d.ellipse([W + 16, GROUND + 18, W + 132, GROUND + 40], fill="#bfe6f4", outline="#8fc4e0")  # frozen lake
    for a, b, c in [(34, 26, 30), (70, 30, 22), (58, 35, 34), (96, 24, 16)]:
        d.line([W + a, GROUND + b, W + a + c, GROUND + b], fill="#ffffff")
    x, y = W + 214, GROUND + 10
    for i in range(7):  # log walls
        d.rectangle([x, y - 6 - i * 6, x + 78, y - i * 6], fill=("#9a5e34", "#8a5230")[i % 2])
        d.line([x, y - i * 6, x + 78, y - i * 6], fill="#5a3420")
        for ex in (x - 2, x + 76):
            d.ellipse([ex, y - 6 - i * 6, ex + 5, y - 1 - i * 6], fill="#c48a52", outline="#5a3420")  # log ends
    d.rectangle([x + 58, y - 78, x + 68, y - 44], fill="#7a6a72", outline=INK)  # chimney
    d.rectangle([x + 56, y - 81, x + 70, y - 78], fill=SNOW)
    for i, (sx, sy, r) in enumerate([(64, 88, 4), (69, 97, 5), (63, 108, 6), (71, 120, 7), (66, 134, 8)]):
        d.ellipse([x + sx - r, y - sy - r, x + sx + r, y - sy + r], fill=("#ffffff", "#eef4fc")[i % 2])  # smoke
    d.polygon([(x - 8, y - 42), (x + 39, y - 74), (x + 86, y - 42)], fill=SNOW)  # snowy roof
    d.polygon([(x + 39, y - 74), (x + 86, y - 42), (x + 60, y - 42)], fill="#cfe0f8")
    d.line([x - 8, y - 42, x + 86, y - 42], fill="#5a3420", width=2)
    window(d, x + 10, y - 30, 16, 14)
    window(d, x + 54, y - 30, 16, 14)
    d.polygon([(x + 37, y - 54), (x + 40, y - 57), (x + 43, y - 54), (x + 40, y - 50)], fill="#e2506a")  # a heart under the gable
    d.rectangle([x + 32, y - 28, x + 46, y], fill="#6a3a22", outline=INK)  # door
    d.point((x + 43, y - 14), fill=GOLD)
    d.ellipse([x + 35, y - 24, x + 43, y - 16], outline="#2f7a54", width=2)
    for i, lx in enumerate(range(-6, 86, 5)):
        d.point((x + lx, y - 40), fill=BULBS[i % 4])
    for sx in (x + 90, x + 94):  # two pairs of skis by the wall
        d.line([sx, y - 40, sx + 3, y + 2], fill=("#e2506a", "#3a78d8")[sx % 2], width=1)
    for i in range(3):  # woodpile
        for j in range(4 - i):
            d.ellipse([x - 34 + j * 7 + i * 3, y - 6 - i * 6, x - 28 + j * 7 + i * 3, y - i * 6], fill="#c48a52", outline="#5a3420")
    d.line([x - 36, y - 19, x - 8, y - 19], fill=SNOW, width=2)
    fx, fy = W + 160, GROUND + 30  # the snowball fight: a fort, a stack of snowballs, one in the air
    d.pieslice([fx - 18, fy - 14, fx + 18, fy + 14], 180, 360, fill=SNOW, outline="#a9c2ea")
    for bx, by in [(26, 0), (31, 0), (36, 0), (28, -4), (33, -4), (31, -8)]:
        d.ellipse([fx + bx, fy + by - 4, fx + bx + 4, fy + by], fill="#ffffff", outline="#a9c2ea")
    d.ellipse([W + 190, GROUND - 12, W + 194, GROUND - 8], fill="#ffffff", outline="#a9c2ea")
    for a, b in [(140, 196), (148, 200), (156, 196), (164, 200), (172, 197), (180, 201)]:
        d.line([W + a * 2 - 60, b + 6, W + a * 2 - 58, b + 6], fill="#93a8d2")


layer(cabin)
flakes(31, 0.004)
save("themes/cabin", ["#5a3420", "#8a5230", "#b0743e"])

# ============ level 9: the first house, a golden afternoon ====================
start(["#e8904e", "#f2a660", "#f8be7c", "#fbd49c", "#fde6bc", "#fff2d8"])
disc(70, 96, 14, "#fff0b0", "#ffd890")
hills(7, 34, "#c98a8a")


def town(d):
    for x in range(0, W, 26):  # the neighbours' roofs
        hgt, col = R.randint(18, 30), R.choice(["#a8707c", "#9a6478", "#b47c80"])
        d.rectangle([W + x, GROUND - hgt, W + x + 20, GROUND + 4], fill=col)
        d.polygon([(W + x - 3, GROUND - hgt), (W + x + 10, GROUND - hgt - 10), (W + x + 23, GROUND - hgt)], fill="#fff2e2")
        d.rectangle([W + x + 4, GROUND - hgt + 6, W + x + 8, GROUND - hgt + 11], fill="#ffd27a")
    for x in (30, 150, 336):
        bare_tree(d, W + x, GROUND + 8, R.randint(46, 60), "#5a3a40", "#fff2e2")


layer(town)
snowfield(["#fff8ee", "#fbe6d6", "#ecc8bc", "#d2a4a6", "#b08494"], "#e0b8b0")


def home(d):
    x, y = W + 196, GROUND + 14
    d.rectangle([x, y - 46, x + 92, y], fill="#f4e2c0")  # walls
    d.rectangle([x + 70, y - 46, x + 92, y], fill="#dcc09c")
    for by in range(y - 40, y, 8):
        d.line([x, by, x + 92, by], fill="#e2c8a0")
    d.polygon([(x - 8, y - 46), (x + 20, y - 78), (x + 72, y - 78), (x + 100, y - 46)], fill="#b8483e")  # roof
    d.polygon([(x - 8, y - 46), (x + 20, y - 78), (x + 44, y - 78), (x + 30, y - 62), (x + 14, y - 58), (x + 8, y - 46)], fill="#fff8ee")  # snow still on half of it
    d.polygon([(x + 58, y - 70), (x + 70, y - 70), (x + 74, y - 60), (x + 60, y - 58)], fill="#3a2228")  # the hole
    d.polygon([(x + 50, y - 74), (x + 64, y - 76), (x + 62, y - 64), (x + 52, y - 62)], fill="#4a8ad0")  # tarp
    d.line([x - 8, y - 46, x + 100, y - 46], fill="#7a2c28", width=2)
    d.rectangle([x + 78, y - 90, x + 84, y - 66], fill="#6a6a72", outline=INK)  # stove pipe, smoking
    for i, (sx, sy, r) in enumerate([(82, 96, 4), (88, 104, 5), (84, 114, 6), (92, 124, 7)]):
        d.ellipse([x + sx - r, y - sy - r, x + sx + r, y - sy + r], fill=("#8a7a80", "#a4949a")[i % 2])
    window(d, x + 10, y - 34, 18, 16)
    window(d, x + 64, y - 34, 18, 16, "#bfe0f0", "#7a9ab0")
    d.rectangle([x + 38, y - 30, x + 54, y], fill="#3f7a6a", outline=INK)  # door
    d.point((x + 51, y - 15), fill=GOLD)
    d.line([x + 104, y, x + 90, y - 72], fill="#8a5a34", width=2)  # ladder
    d.line([x + 112, y, x + 98, y - 72], fill="#8a5a34", width=2)
    for i in range(1, 9):
        d.line([x + 104 - i * 1.75, y - i * 8, x + 112 - i * 1.75, y - i * 8], fill="#8a5a34")
    for bx, by, s in [(-30, 0, 14), (-14, 0, 11), (-26, -14, 10)]:  # moving boxes
        d.rectangle([x + bx, y + by - s, x + bx + s, y + by], fill="#c89a62", outline="#7a5530")
        d.line([x + bx, y + by - s + 3, x + bx + s, y + by - s + 3], fill="#e8c890")
    d.line([x - 52, y - 22, x - 52, y + 2], fill="#7a5530", width=2)  # mailbox
    d.rectangle([x - 58, y - 28, x - 46, y - 20], fill="#c2452e", outline=INK)
    d.line([x - 58, y - 29, x - 46, y - 29], fill="#fff8ee")
    for px in range(0, W, 6):  # picket fence, all the way round
        if not (x - W + 34 < px < x - W + 60):
            d.polygon([(W + px, GROUND + 34), (W + px, GROUND + 22), (W + px + 2, GROUND + 19), (W + px + 4, GROUND + 22), (W + px + 4, GROUND + 34)], fill="#fffaf0", outline="#c9a8a8")
    d.line([W, GROUND + 27, W * 2, GROUND + 27], fill="#e8d0c8")
    d.polygon([(x + 38, y), (x + 54, y), (x + 64, y + 36), (x + 22, y + 36)], fill="#f0d6c8")  # path


layer(home)
flakes(33, 0.002, "#fffaf0")
save("themes/home", ["#5e2420", "#8e3a32", "#b8584a"], ["#e6b877", "#b8843e"])  # brick walls topped with fresh timber

# --- level 9's hazards are the repair job itself: a nail gun, the nails it fires, and boards full of nails.
# The gun and nail are drawn pointing right, the same sizes as the snow cannon and snowball they replace.
gun = Image.new("RGBA", (25, 25), (0, 0, 0, 0))
d = ImageDraw.Draw(gun)
d.polygon([(6, 12), (11, 12), (9, 22), (3, 22)], fill="#3a3f4e", outline=INK)  # grip
d.polygon([(13, 12), (17, 12), (14, 20), (10, 20)], fill="#8a94a6", outline=INK)  # magazine
d.line([12, 15, 14, 15], fill="#dfe6ee")
d.line([11, 17, 13, 17], fill="#dfe6ee")
d.rectangle([3, 5, 18, 12], fill="#f2b632", outline=INK)  # body
d.line([4, 6, 17, 6], fill="#ffe08a")
d.line([4, 11, 17, 11], fill="#c98a1e")
d.rectangle([6, 8, 9, 9], fill="#c2452e")
d.line([12, 8, 12, 10], fill=INK)
d.line([14, 8, 14, 10], fill=INK)
d.rectangle([18, 7, 22, 11], fill="#8a94a6", outline=INK)  # nose
d.rectangle([22, 8, 24, 10], fill="#dfe6ee", outline=INK)
d.point((11, 13), fill="#c2452e")  # trigger
gun.save("themes/home/nailgun.png")

nail = Image.new("RGBA", (15, 15), (0, 0, 0, 0))
d = ImageDraw.Draw(nail)
d.rectangle([0, 3, 3, 11], fill="#8a94a6", outline=INK)  # head
d.line([1, 4, 1, 10], fill="#dfe6ee")
d.polygon([(3, 5), (11, 5), (14, 7), (11, 9), (3, 9)], fill="#b8c0cc", outline=INK)  # shaft and point
d.line([4, 6, 11, 6], fill="#f4f8ff")
nail.save("themes/home/nail.png")

board = Image.new("RGBA", (49, 9), (0, 0, 0, 0))  # hangs down, like the spikes texture it replaces
d = ImageDraw.Draw(board)
for i, x in enumerate(range(1, 47, 6)):
    length = (7, 5, 6, 7)[i % 4]
    d.polygon([(x, 2), (x + 3, 2), (x + 2, 2 + length), (x + 1, 2 + length)], fill="#b8c0cc", outline=INK)
    d.line([x + 1, 3, x + 1, length], fill="#f4f8ff")
d.rectangle([0, 0, 48, 2], fill="#b8843e", outline="#5a3420")
d.line([1, 1, 47, 1], fill="#e6b877")
board.save("themes/home/nails.png")

# ============ level 10: the night their daughter was born, a blizzard =========
start(["#080a1e", "#0e1232", "#161c4a", "#202a62", "#2e3a7c", "#3e4c92"], 0.008)
disc(78, 46, 16, "#f4f0d8", "#8a94c8")
img[((XX - 72) ** 2 + (YY - 42) ** 2 < 9) | ((XX - 84) ** 2 + (YY - 52) ** 2 < 5)] = rgb("#d8d4bc")  # craters
hills(3, 40, "#1c2452", "#3a4686")


def street(d):
    for x in range(0, W, 30):  # sleeping houses, a window lit here and there
        hgt = R.randint(26, 44)
        d.rectangle([W + x, GROUND - hgt, W + x + 24, GROUND + 6], fill=R.choice(["#161c40", "#1c2248", "#12183a"]))
        d.polygon([(W + x - 3, GROUND - hgt), (W + x + 12, GROUND - hgt - 12), (W + x + 27, GROUND - hgt)], fill="#8e9cd0")
        if R.random() < 0.45:
            wx = W + x + R.choice([4, 14])
            d.rectangle([wx, GROUND - hgt + 8, wx + 5, GROUND - hgt + 15], fill=GOLD)
    x, y = W + 230, GROUND + 8  # the clinic, every light on
    d.rectangle([x, y - 62, x + 70, y], fill="#2a3266", outline=INK)
    d.rectangle([x - 2, y - 66, x + 72, y - 62], fill="#aab8e6")
    for wy in (52, 36):
        for wx in range(6, 62, 12):
            d.rectangle([x + wx, y - wy, x + wx + 7, y - wy + 9], fill=GOLD if (wx, wy) != (30, 52) else "#fff6d8", outline=INK)
    d.rectangle([x + 27, y - 18, x + 43, y], fill="#ffe6a8", outline=INK)
    d.rectangle([x + 30, y - 78, x + 40, y - 68], fill="#f4f8ff", outline=INK)  # sign
    d.rectangle([x + 34, y - 76, x + 36, y - 70], fill="#e2506a")
    d.rectangle([x + 32, y - 74, x + 38, y - 72], fill="#e2506a")
    cx, cy = W + 140, GROUND + 8  # clock tower: long past midnight
    d.rectangle([cx - 9, cy - 84, cx + 9, cy], fill="#1c2248", outline=INK)
    d.polygon([(cx - 12, cy - 84), (cx, cy - 104), (cx + 12, cy - 84)], fill="#8e9cd0")
    d.ellipse([cx - 7, cy - 78, cx + 7, cy - 64], fill="#fff6d8", outline=INK)
    d.line([cx, cy - 71, cx, cy - 76], fill=INK)
    d.line([cx, cy - 71, cx + 4, cy - 69], fill=INK)
    for p in range(20, W, 76):
        lamp(d, W + p, GROUND - 26, "#ffd27a")
        d.polygon([(W + p - 4, GROUND - 26), (W + p + 4, GROUND - 26), (W + p + 20, GROUND + 14), (W + p - 20, GROUND + 14)], fill="#55609a")


layer(street)
snowfield(["#b4c0ea", "#909ed4", "#6c7cba", "#4c5c9c", "#34427e"], "#7888c4")


def run(d):
    for i, px in enumerate(range(0, W, 9)):  # one man's footprints, running the whole way
        d.line([W + px, GROUND + 28 + (i % 2) * 4, W + px + 3, GROUND + 28 + (i % 2) * 4], fill="#34427e")
    for p in range(20, W, 76):
        d.ellipse([W + p - 18, GROUND + 10, W + p + 18, GROUND + 18], fill="#d8d0b8")  # lamplight on the snow
        lamp(d, W + p, GROUND - 26, "#ffd27a")


layer(run)
rs = np.random.default_rng(34)
for _ in range(520):  # snow driven sideways
    x, y, n = rs.integers(0, W), rs.integers(0, H), rs.integers(2, 5)
    for k in range(n):
        img[(y + k) % H, (x + k * 2) % W] = rgb("#e8eeff")
save("themes/birth", ["#262a4e", "#3a3f6e", "#5a62a0"])

# ============ level 11: forty winters on, a rose sunset in the park ===========
start(["#3e3270", "#6a4688", "#a45c98", "#dc7c98", "#f6a694", "#fdd6a8"], 0.003)
disc(186, GROUND - 2, 26, "#ffe0a0", "#ffb890")
hills(11, 30, "#9a6aa0", "#e8b8cc")
snowfield(["#fff2f2", "#f8dce4", "#e2b8d0", "#bc90b8", "#9470a2"], "#d8a8c4")


def park(d):
    d.ellipse([W + 20, GROUND + 22, W + 150, GROUND + 44], fill="#f4b8b8", outline="#c890b0")  # the frozen pond holds the sunset
    for a, b, c in [(40, 30, 40), (86, 34, 30), (60, 38, 50)]:
        d.line([W + a, GROUND + b, W + a + c, GROUND + b], fill="#ffe8c8")
    trees = [(12, 62), (96, 70), (178, 56), (300, 72), (366, 60)]
    for tx, th in trees:
        bare_tree(d, W + tx, GROUND + 10, th, "#4a2e58", "#ffe8ee")
    for (ax, ah), (bx, bh) in zip(trees, trees[1:] + [(trees[0][0] + W, trees[0][1])]):  # lights strung tree to tree
        for i in range(13):
            t = i / 12
            d.point((W + ax + (bx - ax) * t, GROUND + 10 - (ah + (bh - ah) * t) * 0.8 + 14 * math.sin(math.pi * t)), fill=BULBS[i % 4])
    x, y = W + 236, GROUND + 14  # the bandstand
    d.rectangle([x - 4, y - 6, x + 64, y], fill="#e8d8e4", outline="#6a4a78")
    for px in (0, 20, 40, 60):
        d.line([x + px, y - 46, x + px, y - 6], fill="#fff6f6", width=2)
    d.polygon([(x - 10, y - 46), (x + 30, y - 72), (x + 70, y - 46)], fill="#b8587c")
    d.polygon([(x - 10, y - 46), (x + 30, y - 72), (x + 30, y - 62), (x + 6, y - 46)], fill="#fff2f2")
    d.line([x + 30, y - 80, x + 30, y - 72], fill="#6a4a78")
    d.ellipse([x + 28, y - 83, x + 32, y - 79], fill=GOLD)
    for i, bx in enumerate(range(-8, 70, 5)):
        d.point((x + bx, y - 44 + (i % 2)), fill=BULBS[i % 4])
    for px in range(4, 60, 4):
        d.line([x + px, y - 16, x + px, y - 6], fill="#fff6f6")
    d.line([x, y - 16, x + 60, y - 16], fill="#fff6f6")
    # the two of them, dancing
    d.rectangle([x + 24, y - 34, x + 28, y - 18], fill="#2a2440")
    d.ellipse([x + 23, y - 40, x + 29, y - 34], fill="#f0c8a8")
    d.line([x + 23, y - 40, x + 29, y - 40], fill="#f4f8ff")
    d.polygon([(x + 33, y - 34), (x + 37, y - 34), (x + 41, y - 18), (x + 29, y - 18)], fill="#c2456a")
    d.ellipse([x + 32, y - 40, x + 38, y - 34], fill="#f0c8a8")
    d.pieslice([x + 31, y - 42, x + 39, y - 34], 180, 360, fill="#f4f8ff")
    d.line([x + 28, y - 30, x + 33, y - 30], fill="#f0c8a8")
    d.polygon([(x + 30, y - 52), (x + 32, y - 54), (x + 34, y - 52), (x + 32, y - 49)], fill="#ff6a8a")
    bx, by = W + 170, GROUND + 26  # a bench, a gramophone on it
    d.rectangle([bx, by - 8, bx + 30, by - 5], fill="#6a4a58")
    d.rectangle([bx, by - 16, bx + 30, by - 13], fill="#6a4a58")
    d.line([bx, by - 17, bx + 30, by - 17], fill="#fff2f2")
    for lx in (bx + 2, bx + 28):
        d.line([lx, by - 16, lx, by], fill="#3a2a3a")
    d.rectangle([bx + 6, by - 12, bx + 13, by - 8], fill="#8a5a34")
    d.polygon([(bx + 10, by - 12), (bx + 18, by - 24), (bx + 22, by - 18)], fill=GOLD, outline="#8a5a34")
    lamp(d, W + 216, GROUND - 18, "#ffc8a0")
    lamp(d, W + 330, GROUND - 18, "#ffc8a0")


layer(park)
flakes(35, 0.004, "#fff2f2")
save("themes/anniversary", ["#48305a", "#6e4a78", "#9a6aa0"])

# ============ level 12: the hospital, the last snowfall ======================
start(["#343c4e", "#485264", "#606c7e", "#7e8a9a", "#a0a8b4", "#c6c8cc"])
hills(13, 26, "#6a7486")
snowfield(["#eef0f4", "#d8dde6", "#b8c0cc", "#929cac", "#707a8c"], "#a8b0be")


def ward(d):
    for tx, th in [(20, 58), (74, 46), (350, 64)]:
        bare_tree(d, W + tx, GROUND + 10, th, "#2c3240", "#e4e8f0")
    x, y = W + 118, GROUND + 12
    d.rectangle([x - 44, y - 54, x, y], fill="#9aa4b2", outline=INK)  # low wing
    d.rectangle([x - 46, y - 58, x + 2, y - 54], fill="#eef0f4")
    d.rectangle([x, y - 104, x + 190, y], fill="#b4bcc8", outline=INK)  # main block
    d.rectangle([x + 150, y - 104, x + 190, y], fill="#98a2b0")
    d.rectangle([x - 2, y - 109, x + 192, y - 104], fill="#eef0f4")
    for wy in range(94, 20, -18):
        for wx in range(8, 184, 16):
            room = (wx, wy) == (120, 58)  # Mary's window, the only warm one
            dim = (wx * 7 + wy) % 5 == 0
            d.rectangle([x + wx, y - wy, x + wx + 9, y - wy + 11], fill=GOLD if room else ("#8a96a8" if dim else "#4a5466"), outline=INK)
            d.line([x + wx, y - wy - 1, x + wx + 9, y - wy - 1], fill="#eef0f4")
    for wx in range(-38, -4, 12):
        d.rectangle([x + wx, y - 44, x + wx + 7, y - 34], fill="#4a5466", outline=INK)
        d.rectangle([x + wx, y - 24, x + wx + 7, y - 14], fill="#4a5466", outline=INK)
    for gx, gy, gr in [(124, 52, 14), (124, 52, 9)]:  # its glow
        d.ellipse([x + gx - gr, y - gy - gr, x + gx + gr, y - gy + gr], outline="#d8c8a0")
    d.rectangle([x + 76, y - 22, x + 114, y - 18], fill="#eef0f4", outline=INK)  # entrance canopy
    d.rectangle([x + 82, y - 18, x + 108, y], fill="#dfe6ee", outline=INK)
    d.line([x + 95, y - 18, x + 95, y], fill=INK)
    d.rectangle([x + 88, y - 38, x + 102, y - 24], fill="#f4f8ff", outline=INK)  # sign
    d.rectangle([x + 93, y - 36, x + 97, y - 26], fill="#c2452e")
    d.rectangle([x + 90, y - 33, x + 100, y - 29], fill="#c2452e")
    d.polygon([(x + 82, y), (x + 108, y), (x + 124, y + 38), (x + 62, y + 38)], fill="#c4ccd8")  # the path in
    for i, fy in enumerate(range(6, 36, 6)):
        d.line([x + 92 + (i % 2) * 5, y + fy, x + 94 + (i % 2) * 5, y + fy], fill="#8e98a8")
    lamp(d, x - 60, GROUND - 22, "#e8d8b0")
    lamp(d, x + 214, GROUND - 22, "#e8d8b0")
    bx, by = x + 138, y + 14  # an empty bench, a scarf left on it
    d.rectangle([bx, by - 8, bx + 28, by - 5], fill="#4a5060")
    d.rectangle([bx, by - 15, bx + 28, by - 12], fill="#4a5060")
    d.line([bx, by - 16, bx + 28, by - 16], fill="#eef0f4")
    for lx in (bx + 2, bx + 26):
        d.line([lx, by - 15, lx, by], fill="#2c3240")
    d.line([bx + 16, by - 9, bx + 24, by - 9], fill="#c2456a", width=2)
    d.line([bx + 23, by - 8, bx + 23, by - 2], fill="#c2456a")


layer(ward)
flakes(36, 0.009, "#f4f6fa")
big = np.random.default_rng(37).random((H, W)) < 0.0012  # slow, heavy flakes
img[big | np.roll(big, 1, 0) | np.roll(big, 1, 1)] = rgb("#ffffff")
save("themes/hospital", ["#3c444e", "#5a6672", "#84929e"])

# --- the snowball the shooters throw in these levels (shown at 2x): dark rim so it reads against snow and sky
ball = Image.new("RGBA", (15, 15), (0, 0, 0, 0))
d = ImageDraw.Draw(ball)
d.ellipse([0, 0, 14, 14], fill="#ffffff")
for x in range(15):  # lit from the upper left: a soft band, then a blue shadow on the underside
    for y in range(15):
        far = math.hypot(x - 4, y - 3)
        if ball.getpixel((x, y))[3] and far > 6:
            ball.putpixel((x, y), rgb("#8fb0e4" if far > 9 else "#cfe0f8") + (255,))
d.rectangle([4, 3, 5, 4], fill="#ffffff")
d.ellipse([0, 0, 14, 14], outline=INK)
ball.save("hazards/shots/snowball.png")

# --- and the cannon that throws it (shown at 2x). Drawn pointing right; it turns to face Otto, so no top or bottom.
gun = Image.new("RGBA", (25, 25), (0, 0, 0, 0))
d = ImageDraw.Draw(gun)
d.rectangle([12, 8, 23, 16], fill="#8fa6d4", outline=INK)  # barrel
d.line([13, 9, 22, 9], fill="#dcecfb")
d.line([13, 15, 22, 15], fill="#3f5080")
d.rectangle([21, 7, 24, 17], fill="#3f5080", outline=INK)  # muzzle ring, packed with snow
d.rectangle([23, 9, 24, 15], fill="#ffffff")
d.ellipse([0, 4, 16, 20], fill="#5f86d0", outline=INK)  # body, bright enough for the night level
d.arc([2, 6, 14, 18], 150, 300, fill="#cfe0f8")
d.arc([2, 6, 14, 18], 330, 120, fill="#3f5a96")
d.ellipse([4, 8, 12, 16], fill="#a9c2ea", outline=INK)  # hub, with a snowflake
for dx, dy in [(2, 0), (0, 2)]:
    d.line([8 - dx, 12 - dy, 8 + dx, 12 + dy], fill="#ffffff")
gun.save("hazards/shots/snow_cannon.png")
# --- each of these levels' own spikes (level 9 has its nail boards). They hang down, like the spikes texture they replace.
def spikes(path, fill, light, base, tip=None):
    strip = Image.new("RGBA", (49, 9), (0, 0, 0, 0))
    d = ImageDraw.Draw(strip)
    for i, x in enumerate(range(0, 48, 6)):
        length = (7, 5, 7, 6)[i % 4]
        d.polygon([(x, 1), (x + 5, 1), (x + 3, 1 + length), (x + 2, 1 + length)], fill=fill, outline=INK)
        d.line([x + 2, 2, x + 2, length - 1], fill=light)
        if tip:
            d.line([x + 2, length, x + 3, length], fill=tip)
    d.rectangle([0, 0, 48, 1], fill=base)
    strip.save(path)


spikes("themes/cabin/spikes.png", "#2f7a52", "#8fe0a4", "#5a3a22", SNOW)  # pine needles off a branch, snow on the tips
spikes("themes/birth/spikes.png", "#7ae0ff", "#ffffff", "#c8d4ff")  # blizzard ice
spikes("themes/anniversary/spikes.png", "#3f8a4a", "#a8e88a", "#2a5a34", "#e2405a")  # rose thorns
spikes("themes/hospital/spikes.png", "#c8d2e0", "#ffffff", "#5cc8d8", "#c2452e")  # needles

# --- the intro: Otto's hospital room at night (shown at 3x, fills the screen). The dialog box sits across the middle,
# so the window stays above it and the bed below.
room = Image.fromarray(ramp(["#2a2148", "#33295a", "#3d3168"], YY / H).astype(np.uint8))
d = ImageDraw.Draw(room)
d.rectangle([0, 168, W, H], fill="#1b1533")  # floor
for fx in range(-40, W + 40, 32):
    d.line([fx, 168, fx - 24, H], fill="#2a2148")
d.line([0, 168, W, 168], fill="#4a3d7c")
d.rectangle([0, 160, W, 167], fill="#241c40")  # skirting
d.rectangle([44, 16, 150, 92], fill="#0f1230", outline="#cfd4e8", width=3)  # window, snow falling outside
d.ellipse([112, 26, 130, 44], fill="#f4f0d8")
d.ellipse([118, 24, 134, 40], fill="#0f1230")
for _ in range(60):
    d.point((R.randrange(48, 147), R.randrange(20, 89)), fill="#dfe6f8")
d.polygon([(47, 89), (47, 70), (70, 76), (96, 66), (124, 78), (147, 70), (147, 89)], fill="#1a2046")  # far roofs
d.line([97, 16, 97, 92], fill="#cfd4e8", width=2)
d.line([44, 54, 150, 54], fill="#cfd4e8", width=2)
d.rectangle([38, 92, 156, 96], fill="#cfd4e8")
for cx0, cx1 in ((30, 50), (144, 164)):  # curtains
    d.rectangle([cx0, 10, cx1, 100], fill="#5a4a94")
    for fx in range(cx0 + 3, cx1, 5):
        d.line([fx, 12, fx, 100], fill="#463a78")
d.rectangle([26, 8, 168, 11], fill="#8a7ac0")
light = np.array(room).astype(int)  # moonlight through the window, across the floor
beam = (YY > 168) & (XX > 50 + (YY - 168)) & (XX < 150 + (YY - 168) * 2) & (BAYER < 0.5)
light[beam] = light[beam] + (26, 28, 48)
room = Image.fromarray(np.clip(light, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(room)
bx, by = 150, 176  # the bed, Otto asleep in it
d.rectangle([bx - 4, by - 58, bx + 2, by], fill="#8a92b0", outline=INK)  # headboard
d.rectangle([bx + 170, by - 40, bx + 176, by], fill="#8a92b0", outline=INK)
d.rectangle([bx + 2, by - 30, bx + 170, by - 12], fill="#dfe3f2", outline=INK)  # mattress
d.rectangle([bx + 2, by - 12, bx + 170, by - 6], fill="#6a7090", outline=INK)
for lx in (bx + 6, bx + 162):
    d.rectangle([lx, by - 6, lx + 4, by + 2], fill="#4a5070", outline=INK)
d.rounded_rectangle([bx + 6, by - 42, bx + 44, by - 28], 4, fill="#ffffff", outline=INK)  # pillow
d.ellipse([bx + 18, by - 50, bx + 36, by - 32], fill="#f0c8a8", outline=INK)  # his head, facing up
d.rectangle([bx + 30, by - 44, bx + 36, by - 36], fill="#ffffff")  # white beard
d.line([bx + 20, by - 48, bx + 26, by - 51], fill="#ffffff", width=2)  # the last of his hair
d.line([bx + 26, by - 43, bx + 29, by - 43], fill=INK)  # closed eye
d.polygon([(bx + 38, by - 34), (bx + 60, by - 46), (bx + 168, by - 40), (bx + 170, by - 22), (bx + 38, by - 22)],
          fill="#6f86c8", outline=INK)  # blanket
d.line([bx + 62, by - 40, bx + 164, by - 35], fill="#9fb2e6")
d.rectangle([bx + 38, by - 34, bx + 58, by - 30], fill="#ffffff", outline=INK)  # sheet folded over
mx, my = 344, 176  # heart monitor on its stand
d.line([mx, my - 76, mx, my], fill="#8a92b0", width=2)
d.line([mx - 10, my, mx + 10, my], fill="#8a92b0", width=2)
d.rectangle([mx - 22, my - 112, mx + 22, my - 76], fill="#141a2c", outline="#8a92b0", width=2)
d.line([(mx - 18, my - 94), (mx - 10, my - 94), (mx - 7, my - 104), (mx - 3, my - 84), (mx, my - 94), (mx + 8, my - 94),
        (mx + 11, my - 100), (mx + 14, my - 94), (mx + 19, my - 94)], fill="#5cf08a")
d.rectangle([mx - 18, my - 84, mx - 12, my - 80], fill="#f0c85c")
d.line([(mx - 22, my - 80), (mx - 40, my - 60), (bx + 150, by - 36)], fill="#3a4060")  # its lead to the bed
ix, iy = 138, 176  # drip stand
d.line([ix, iy - 108, ix, iy], fill="#8a92b0", width=2)
d.line([ix - 8, iy, ix + 8, iy], fill="#8a92b0", width=2)
d.line([ix - 8, iy - 108, ix + 8, iy - 108], fill="#8a92b0")
d.rounded_rectangle([ix + 2, iy - 106, ix + 12, iy - 88], 2, fill="#cfe6f4", outline=INK)
d.line([(ix + 7, iy - 88), (ix + 7, iy - 30), (bx + 2, by - 26)], fill="#cfe6f4")
tx, ty = 96, 176  # bedside table: a flower from Mary, and a photo frame he can't make out
d.rectangle([tx - 16, ty - 34, tx + 16, ty], fill="#6a4a3a", outline=INK)
d.rectangle([tx - 18, ty - 38, tx + 18, ty - 34], fill="#8a6248", outline=INK)
d.rectangle([tx - 12, ty - 28, tx + 12, ty - 18], fill="#553a2e", outline=INK)
d.point((tx, ty - 23), fill=GOLD)
d.rectangle([tx - 12, ty - 48, tx - 4, ty - 38], fill="#cfe6f4", outline=INK)  # vase
d.line([tx - 8, ty - 48, tx - 8, ty - 58], fill="#4a9a5a")
d.ellipse([tx - 11, ty - 63, tx - 5, ty - 57], fill="#f0825c", outline=INK)
d.rectangle([tx + 2, ty - 50, tx + 14, ty - 38], fill=GOLD, outline=INK)
d.rectangle([tx + 4, ty - 48, tx + 12, ty - 40], fill="#3a3158")
glow = np.array(room).astype(int)  # the monitor's green glow on the wall
near = np.hypot(XX - mx, YY - (my - 94))
g = (near < 60) & (near / 60 < 1 - BAYER * 0.9) & ~((abs(XX - mx) <= 22) & (YY >= my - 112) & (YY <= my - 76))
glow[g] = glow[g] + (0, 14, 6)
Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8)).save("themes/hospital/room.png")

print("wrote themes/hospital/room.png, BACKGROUND.png and tileset.png in themes/cabin/, themes/home/, themes/birth/, themes/anniversary/, themes/hospital/, hazards/shots/snowball.png and hazards/shots/snow_cannon.png, and themes/home/nailgun.png, nail.png, nails.png")
