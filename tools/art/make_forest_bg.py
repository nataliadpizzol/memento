"""Generates the pixel-art forest background (384x216, tiles seamlessly in x).
Run: python3 tools/art/make_forest_bg.py [out.png]"""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw

W, H = 384, 216
R = random.Random(11)
# light -> dark ramp, built around the Jungle Asset Pack background colours
# golden-hour ramp: sunlit gold -> olive -> the deep greens of the jungle tileset
PAL = ["#fff3cc", "#fbdfa3", "#ecc481", "#bdb46b", "#88a05d", "#5c8756", "#3e6b53", "#2b5249"]
MOTE, PINK = 8, 9  # firefly and blossom colours, appended below
RGB = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in PAL] + [(255, 250, 214), (246, 160, 170)]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
BAYER = np.tile(BAYER, (H // 4, W // 4))
YY, XX = np.mgrid[0:H, 0:W]

img = np.full((H, W), 1, np.uint8)


class Mask:
    """Draw on a 3x wide canvas, then fold it so shapes wrap around the x edges."""
    def __init__(self):
        self.im = Image.new("L", (W * 3, H), 0)
        self.d = ImageDraw.Draw(self.im)

    def fold(self):
        a = np.array(self.im) > 0
        return a[:, :W] | a[:, W:2 * W] | a[:, 2 * W:]

    def disc(self, x, y, r):
        self.d.ellipse([W + x - r, y - r, W + x + r, y + r], fill=255)

    def line(self, x1, y1, x2, y2, w=1):
        self.d.line([W + x1, y1, W + x2, y2], fill=255, width=w)

    def poly(self, pts):
        self.d.polygon([(W + x, y) for x, y in pts], fill=255)

    def stroke(self, x, y, ang, n, th, curve=0.0, taper=0.7):
        """Tapering curved stroke (branches, fronds). Returns the tip."""
        for i in range(n):
            r = th * (1 - taper * i / n)
            self.disc(x, y, r) if r >= 0.75 else self.d.point((W + round(x), round(y)), 255)
            x += math.cos(ang); y += math.sin(ang); ang += curve
        return x, y, ang


def wave(seed, amps):
    """Smooth noise that is periodic over the image width."""
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in amps]
    return lambda x: sum(a * math.sin((k + 1) * 2 * math.pi * x / W + p) for k, (a, p) in enumerate(zip(amps, ph)))


def dither(mask, strength, step=-1, lo=0, hi=7):
    """Shift palette index by `step` where the ordered-dither threshold passes."""
    m = mask & (BAYER < strength) & (img >= lo) & (img <= hi)
    img[m] = np.clip(img[m].astype(int) + step, 0, 7)


def canopy(m, base, seed, amps, blob=(3, 7)):
    f = wave(seed, amps)
    for x in range(0, W, 2):
        y = base + f(x)
        m.d.rectangle([W + x, -2, W + x + 2, y], fill=255)
        if R.random() < 0.6:
            m.disc(x + R.uniform(-2, 2), y + R.uniform(-2, 2), R.uniform(*blob))
        if R.random() < 0.35:  # little hanging leaf
            lx, ly = x + R.uniform(-2, 2), y + blob[1] * 0.6
            m.poly([(lx - 2, ly - 2), (lx + 2, ly - 2), (lx + R.uniform(-2, 2), ly + R.uniform(3, 7))])


def ground(m, base, seed, amps, grass=0.5, blade=(2, 6)):
    f = wave(seed, amps)
    for x in range(W):
        y = base + f(x)
        m.d.line([W + x, y, W + x, H], fill=255)
        if R.random() < grass:
            m.line(x, y, x + R.randint(-2, 2), y - R.randint(*blade))
    return f


def frond_plant(m, x, y, n, length, th):
    """Palm-like plant: arching leaves from one base."""
    for i in range(n):
        side = -1 if i % 2 else 1
        ang = -math.pi / 2 + side * R.uniform(0.15, 1.0)
        m.stroke(x, y, ang, int(length * R.uniform(0.7, 1.1)), th, curve=side * R.uniform(0.03, 0.06), taper=0.9)


def fern(m, x, y, h, lean):
    ang = -math.pi / 2 + lean * 0.3
    for i in range(h):
        px, py = x, y
        x += math.cos(ang); y += math.sin(ang); ang += lean * 0.035
        m.line(px, py, x, y)
        if i % 3 == 1 and i > 2:
            l = max(1, (h - i) * 0.35)
            m.line(x, y, x - l, y + l * 0.5)
            m.line(x, y, x + l, y + l * 0.5)


def tuft(m, x, y, r):
    for a in range(-170, -5, 22):
        a = math.radians(a + R.uniform(-8, 8))
        m.line(x, y, x + math.cos(a) * r * R.uniform(0.6, 1), y + math.sin(a) * r * R.uniform(0.6, 1))


def vine(m, x1, y1, x2, y2, sag, w=1):
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((W + x1 + (x2 - x1) * t, y1 + (y2 - y1) * t + sag * 4 * t * (1 - t)))
    m.d.line(pts, fill=255, width=w)


def tree(x0, w, idx, seed, bottom, detail=0, branches=2):
    """One twisting trunk with root flare and forks. detail: 0 flat, 1 rim light, 2 rim+shadow+bark."""
    r = random.Random(seed)
    m = Mask()
    sway, f, ph, lean = r.uniform(2, 7) * w / 14, r.uniform(2.5, 5), r.uniform(0, 6.28), r.uniform(-14, 14)
    top = -4
    def cx(y):
        t = (y - top) / (bottom - top)
        return x0 + sway * math.sin(t * f + ph) + lean * (1 - t) ** 2
    def half(y):
        t = (y - top) / (bottom - top)
        return w / 2 * (0.8 + 0.25 * t + 1.6 * t ** 7 + 0.5 * (1 - t) ** 4)
    for y in range(top, bottom + 8):
        m.d.line([W + round(cx(y) - half(y)), y, W + round(cx(y) + half(y)), y], fill=255)
    for i in range(branches):  # forks reaching up into the canopy
        y = r.randint(52, 100)
        side = -1 if (i + seed) % 2 else 1
        a = r.uniform(0.5, 0.9)  # long enough to always disappear into the canopy
        bx, by, ba = m.stroke(cx(y) + side * half(y) * 0.5, y, -math.pi / 2 + side * a,
                              int(y / math.cos(a)) + 10, w * 0.3, curve=-side * r.uniform(0.002, 0.006), taper=0.6)
        if r.random() < 0.6:
            m.stroke(bx - math.cos(ba) * 45, by - math.sin(ba) * 45, ba + side * 0.6, 60, w * 0.14, taper=0.6)
    for _ in range(detail * 2):  # leafy tufts growing on the trunk
        y = r.randint(60, bottom - 25)
        side = r.choice((-1, 1))
        tuft(m, cx(y) + side * half(y), y + 2, w * 0.35 + 3)
    body = m.fold()
    img[body] = idx
    if detail:
        k = max(1, round(w / 9))
        lit = body & ~np.roll(body, -k, 1)  # right edge faces the light
        img[lit] = idx - 1
        dither(body & ~np.roll(body, -2 * k, 1) & ~lit, 0.5, -1, idx, idx)
    if detail > 1:
        sh = body & ~np.roll(body, 2 * k, 1)
        img[sh] = idx + 1
        dither(body & ~np.roll(body, 3 * k, 1) & ~sh, 0.5, 1, idx, idx)
        bark = Mask()
        for off in (-0.45, -0.1, 0.25):
            y, o = r.randint(30, 70), off + r.uniform(-0.1, 0.1)
            while y < bottom - 6:
                n = r.randint(8, 26)
                pts = [(W + cx(yy) + o * half(yy) * 2 + 1.5 * math.sin(yy / 7 + seed), yy) for yy in range(y, min(y + n, bottom))]
                bark.d.line(pts, fill=255)
                y += n + r.randint(4, 12)
        img[bark.fold() & (img == idx)] = idx + 1


# --- sky / mist: darker under the canopy, a soft glow in the middle ---------
dither(YY < 80, (80 - YY) / 80, 1)
dither(np.abs(YY - 125) < 45, 0.55 * (1 - np.abs(YY - 125) / 45), -1, 1, 1)
SUN = np.hypot(XX - 205, (YY - 118) * 1.2)  # low sun glowing between the trunks
dither(SUN < 70, 1.15 - SUN / 70, -1, 1, 2)

# sun disc with a dithered halo, hidden behind the trunks that are drawn later
SD = np.hypot(XX - 205, (YY - 96) * 1.1)
img[SD < 9] = 0
dither((SD >= 9) & (SD < 26), 1.0 - (SD - 9) / 17, -1, 1, 3)

# --- depth layers, far to near ---------------------------------------------
# (colour index, tree count, trunk width range, canopy base, ground base)
for li, (idx, n, wr, cb, gb) in enumerate([(2, 9, (5, 9), 60, 168), (3, 7, (8, 13), 50, 176), (4, 5, (12, 18), 40, 184)]):
    for i in range(n):
        x = (i + R.uniform(0.15, 0.85)) * W / n
        tree(x, R.uniform(*wr), idx, 100 * li + i, gb + 4, detail=1 if li == 2 else 0, branches=1 + (li > 0))
    m = Mask()
    canopy(m, cb, 20 + li, (7, 5, 3, 2), blob=(3, 6 + li))
    g = ground(m, gb, 30 + li, (4, 2, 1.5), grass=0.3, blade=(1, 3 + li))
    for _ in range(5 + li * 2):
        x = R.uniform(0, W)
        (frond_plant(m, x, gb + g(x), R.randint(4, 6), 8 + li * 3, 1 + li * 0.3) if R.random() < 0.6
         else fern(m, x, gb + g(x), 12 + li * 5, R.choice((-1, 1))))
    for _ in range(3):
        x = R.uniform(0, W)
        vine(m, x, cb - 12, x + R.uniform(25, 60), cb - 12, R.uniform(14, 30))
    img[m.fold()] = idx
    # atmospheric mist pooling near the forest floor
    dither((YY > 120) & (YY < gb), 0.7 * (YY - 120) / (gb - 120), -1, idx, idx)

# warm haze between the mid and near layers: trunks fade into light at the base
dither((YY > 140) & (YY < 190), 0.6 * (YY - 140) / 50, -1, 2, 4)

# --- god rays slanting down from the top right ------------------------------
for x0, wd in [(70, 16), (112, 7), (205, 24), (262, 9), (340, 14)]:
    band = ((XX + 0.55 * YY - x0) % W) < wd
    dither(band, 0.8 * (1 - YY / 185), -1, 0, 4)
    dither(((XX + 0.55 * YY - x0 - 2) % W) < wd - 4, 0.45 * (1 - YY / 150), -1, 0, 4)

# --- near trees --------------------------------------------------------------
for i, (x, w) in enumerate([(38, 26), (150, 32), (243, 22), (318, 28)]):
    tree(x + R.uniform(-6, 6), w, 6, 900 + i, 196, detail=2, branches=2)

m = Mask()
canopy(m, 27, 41, (6, 5, 4, 2), blob=(4, 9))
g = ground(m, 199, 42, (3, 2, 1.5), grass=0.55, blade=(2, 6))
for x in (12, 84, 118, 196, 282, 356):
    frond_plant(m, x, 199 + g(x), R.randint(5, 7), R.randint(14, 22), 1.6)
for x in (62, 100, 176, 222, 300, 372):
    fern(m, x, 199 + g(x), R.randint(18, 30), R.choice((-1, 1)))
for x1, x2, sag in [(60, 128, 34), (180, 226, 22), (268, 300, 40), (330, 396, 26)]:
    vine(m, x1, 22, x2, 22, sag, 2)
for x in (20, 96, 170, 290, 352):  # dangling vines with a leaf at the tip
    n = R.randint(25, 55)
    ex, ey, _ = m.stroke(x, 25, math.pi / 2, n, 0.5, curve=0, taper=0)
    m.disc(ex, ey + 1, 1.5)
front = m.fold()
img[front] = 6
# leafy texture: lit fringe on the silhouette, scalloped leaf marks inside
def marks(n, y0, y1):
    k = Mask()
    for _ in range(n):
        x, y, r = R.uniform(0, W), R.uniform(y0, y1), R.randint(2, 4)
        k.d.arc([W + x - r, y - r, W + x + r, y + r], 200, 340, fill=255)
    return k.fold()

top, low = front & (YY < 100), front & (YY > 100)
inner = np.roll(front, -4, 0) & np.roll(front, 4, 0)
img[low & ~np.roll(front, 2, 0)] = 5                       # grass tips catch the light
dither(top & ~np.roll(front, -3, 0), 0.5, -1, 6, 6)         # underside of the canopy
img[marks(260, 0, 60) & top & inner] = 7
img[marks(60, 12, 60) & top & ~np.roll(front, -9, 0) & np.roll(front, -2, 0)] = 5
img[marks(120, 196, H) & low & inner] = 7
dither(top, 1 - YY / 22, 1, 6, 6)
dither(low, (YY - 203) / 12, 1, 6, 6)

# --- blossoms in the undergrowth and canopy, petals drifting down -----------
rnd = np.random.default_rng(5).random((H, W))
img[low & ~np.roll(front, 1, 0) & (rnd < 0.16)] = PINK
img[top & ~np.roll(front, -1, 0) & (rnd < 0.06)] = PINK
img[(rnd < 0.0012) & (YY > 50) & (YY < 185) & (img < 5)] = PINK

# --- fireflies ---------------------------------------------------------------
for _ in range(16):
    x, y = R.randrange(W), R.randint(70, 180)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p = (y + dy, (x + dx) % W)
        if 0 < img[p] < MOTE:
            img[p] -= 1
    img[y, x] = MOTE

out = sys.argv[1] if len(sys.argv) > 1 else "assets/third_party/jungle/BACKGROUND.png"
Image.fromarray(np.array(RGB, np.uint8)[img]).save(out)
print("wrote", out)
