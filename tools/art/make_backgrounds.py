"""Draws every level background in one style: one shared palette, flat shapes in layers that get paler
with distance, light from the top-left, no noise. Each is 384x216, tiles seamlessly in x, and is
shown at exactly 3x. Writes <Level>/BACKGROUND.png, plus the tutorial forest
(Jungle Asset Pack/BACKGROUND.png) and the intro's hospital room (Hospital/room.png, not tiled).
Run from the project root: python3 tools/art/make_backgrounds.py [Level ...]"""
import math
import random
import sys
import numpy as np
from PIL import Image, ImageDraw

W, H = 384, 216
YY, XX = np.mgrid[0:H, 0:W]

# One palette for all scenes. Ramps run dark -> light and shift hue (shadows cool, lights warm).
P = dict(
    n0="#1b1b2f", n1="#2a2a4a", n2="#3d3f6b", n3="#585e8f", n4="#7f89b3", n5="#a9b6d3", n6="#d3deea", n7="#f4f6f5",
    w0="#4a2c4a", w1="#7a3f5c", w2="#b0586a", w3="#d98572", w4="#efb083", w5="#f8d9a0", w6="#fff1cf",
    g0="#1f3a3a", g1="#2f5a4a", g2="#4d7f58", g3="#7fa66a", g4="#b4c98a",
    e0="#3a2a2e", e1="#5e4038", e2="#8a5f48", e3="#b88a62", e4="#d9b98a",
    red="#e0555a", gold="#ffd27a", teal="#6cc0c8",
)
P = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in P.items()}


class Scene:
    def __init__(self, seed=1):
        self.img = np.zeros((H, W, 3), np.uint8)
        self.r = random.Random(seed)

    def fill(self, mask, c):
        self.img[mask] = P[c]

    def bands(self, stops, y0=0):
        """Flat horizontal bands: [(colour, height), ...] from y0 down. Each step is softened by six rows
        of hand-style dither (sparse, checker, dense), the only dithering used."""
        y = y0
        for i, (c, h) in enumerate(stops):
            self.fill((YY >= y) & (YY < y + h), c)
            if i:
                prev, chk = stops[i - 1][0], (XX + YY) % 2 == 0
                sparse = (XX % 4 == (YY % 2) * 2) & (YY % 2 == 0) | (XX % 4 == 2) & (YY % 2 == 1)
                self.fill((YY >= y - 3) & (YY < y - 1) & sparse, c)       # a few of the new colour above the line
                self.fill((YY == y - 1) & ~chk, c)                        # checker rows either side of the line
                self.fill((YY == y) & chk, prev)
                self.fill((YY >= y + 1) & (YY < y + 3) & sparse, prev)    # a few of the old colour below it
            y += h
        self.fill(YY >= y, stops[-1][0])

    def wave(self, amps):
        """A smooth line that repeats over the image width, so layers tile."""
        ph = [self.r.uniform(0, 6.28) for _ in amps]
        return sum(a * np.sin((k + 1) * 2 * math.pi * XX / W + p) for k, (a, p) in enumerate(zip(amps, ph)))

    def ridge(self, y, amps, c, step=1):
        """A hill/treeline silhouette filling everything below a wavy line (stepped for a pixel look)."""
        top = np.round((y + self.wave(amps)) / step) * step
        m = YY >= top
        self.fill(m, c)
        self.top = top  # kept so callers can cap or edge the ridge
        return m

    def mask(self, draw):
        """Draw white shapes with ImageDraw on a 3x wide canvas, folded so they wrap around x."""
        im = Image.new("L", (W * 3, H), 0)
        draw(ImageDraw.Draw(im), W)
        a = np.array(im) > 0
        return a[:, :W] | a[:, W:2 * W] | a[:, 2 * W:]

    def shape(self, draw, c, lit=None, shade=None):
        """Flat shape; optional 1px lit edge on the top-left and shaded edge on the bottom-right."""
        m = self.mask(draw)
        self.fill(m, c)
        if lit:
            self.fill(m & (~np.roll(m, 1, 0) | ~np.roll(m, 1, 1)), lit)
        if shade:
            self.fill(m & (~np.roll(m, -1, 0) | ~np.roll(m, -1, 1)), shade)
        return m

    def disc(self, x, y, rings, clip=H):
        """Sun, moon or lamp: flat rings from the outside in, [(radius, colour), ...]."""
        dx = np.minimum(np.abs(XX - x), W - np.abs(XX - x))
        for rad, c in rings:
            self.fill((np.hypot(dx, YY - y) <= rad) & (YY < clip), c)

    def dots(self, n, y0, y1, c, big=0):
        """Sparse stars / snow on a loose grid so they never clump."""
        cols = max(1, int(math.sqrt(n * W / max(1, y1 - y0))))
        rows = max(1, n // cols)
        for i in range(cols):
            for j in range(rows):
                x = int((i + self.r.random()) * W / cols) % W
                y = int(y0 + (j + self.r.random()) * (y1 - y0) / rows)
                self.img[y, x] = P[c]
                if self.r.random() < big:
                    self.img[y, (x + 1) % W] = self.img[(y + 1) % H, x] = self.img[y, x - 1] = self.img[y - 1, x] = P[c]

    def pines(self, y, n, h, c, lit=None):
        """A row of pine silhouettes standing on line y."""
        def draw(d, o):
            for i in range(n):
                x = o + (i + 0.5 + self.r.uniform(-0.25, 0.25)) * W / n
                hh = h * self.r.uniform(0.75, 1.1)
                for k in range(3):  # three stacked tiers
                    ty, half = y - hh + k * hh / 4, 3 + k * hh / 9
                    d.polygon([(x, ty), (x - half, ty + hh / 2.4), (x + half, ty + hh / 2.4)], fill=255)
                d.rectangle([x - 1, y - 3, x, y], fill=255)
        return self.shape(draw, c, lit=lit)

    def cloud(self, x, y, w, c, under=None):
        def draw(d, o):
            d.rounded_rectangle([o + x - w, y, o + x + w, y + 5], 3, fill=255)
            d.rounded_rectangle([o + x - w * 0.55, y - 4, o + x + w * 0.35, y + 3], 3, fill=255)
        m = self.shape(draw, c)
        if under:
            self.fill(m & ~np.roll(m, -1, 0), under)

    def trees(self, spots, c, lit=None):
        """Bare winter trees: [(x, ground y, height), ...]."""
        def branch(d, x, y, a, n, w):
            x2, y2 = x + math.cos(a) * n, y + math.sin(a) * n
            d.line([x, y, x2, y2], fill=255, width=w)
            if n > 5:
                for da in (-0.55, 0.5):
                    branch(d, x2, y2, a + da, n * 0.62, 1)
        return self.shape(lambda d, o: [branch(d, o + x, y, -math.pi / 2 + 0.05, h * 0.45, 2) for x, y, h in spots], c, lit=lit)

    def lamps(self, xs, y, h, post="n1", glow=("w3", "w5", "w6")):
        """Street lamps: a post and a light drawn as flat rings, never a soft glow."""
        for x in xs:
            self.disc(x, y - h, [(7, glow[0]), (4, glow[1]), (2, glow[2])])
            self.img[y - h + 3:y, x] = P[post]
            self.img[y - 1, x - 2:x + 3] = P[post]

    def windows(self, cells, c="gold"):
        for x, y, w, h in cells:
            self.img[y:y + h, x:x + w] = P[c]

    def save(self, name):
        Image.fromarray(self.img).save(name if name.endswith(".png") else f"{name}/BACKGROUND.png")


def house(d, x, y, w, h, roof):
    """A simple gabled house standing on line y; returns nothing, draws white."""
    d.rectangle([x, y - h, x + w, y], fill=255)
    d.polygon([(x - 3, y - h), (x + w / 2, y - h - roof), (x + w + 3, y - h)], fill=255)


# --- level 2: the beach at sunset --------------------------------------------------------------
def beach():
    s = Scene(2)
    HOR = 132
    s.bands([("n2", 22), ("w1", 22), ("w2", 24), ("w3", 26), ("w4", 22), ("w5", 16)])
    s.disc(250, HOR - 6, [(30, "w5"), (21, "w6"), (13, "n7")], clip=HOR)
    s.cloud(70, 38, 34, "w2", under="w3")
    s.cloud(190, 62, 26, "w3", under="w4")
    s.cloud(330, 30, 22, "w2", under="w3")
    s.bands([("w3", 8), ("w2", 12), ("w1", 14), ("w0", 30)], y0=HOR)  # sea
    for i in range(9):  # the sun's path: short flat dashes, wider toward the shore
        y = HOR + 2 + i * 4
        for k in range(-1, 2):
            x = 250 + k * (6 + i * 2) + (3 if i % 2 else 0)
            s.img[y, x - 2 - i // 3:x + 3 + i // 3] = P["w5" if i < 5 else "w4"]
    s.shape(lambda d, o: d.polygon([(o + 40, HOR), (o + 78, HOR - 14), (o + 120, HOR - 9), (o + 168, HOR)], fill=255), "w1", lit="w2")
    s.shape(lambda d, o: (d.polygon([(o + 150, HOR - 2), (o + 150, HOR - 16), (o + 160, HOR - 2)], fill=255),
                          d.polygon([(o + 148, HOR - 2), (o + 148, HOR - 11), (o + 142, HOR - 2)], fill=255),
                          d.rectangle([o + 141, HOR - 1, o + 161, HOR], fill=255)), "w0")
    shore = s.ridge(176, (3, 2), "e4")
    s.fill(shore & ~np.roll(shore, 1, 0), "w6")  # foam line
    s.ridge(196, (2, 1), "e3")

    def palms(d, o):
        for x, lean, h in [(40, -14, 96), (62, 16, 78)]:
            top = (o + x + lean, 188 - h)
            d.line([(o + x, 190), (o + x + lean * 0.4, 190 - h * 0.5), top], fill=255, width=4)
            for a in (-2.7, -2.2, -1.2, -0.6, 0.0, -3.3):  # drooping fronds
                pts = [(top[0] + math.cos(a) * t * 28, top[1] + math.sin(a) * t * 28 + t * t * 14) for t in (0, .35, .7, 1)]
                d.line(pts, fill=255, width=3)
    s.shape(palms, "n1", lit="w1")
    s.save("themes/beach")


# --- level 3: the summer night fair ------------------------------------------------------------
def fair():
    s = Scene(3)
    s.bands([("n0", 40), ("n1", 50), ("n2", 44), ("w0", 30), ("w1", 20)])
    s.dots(40, 4, 110, "n5", big=0.12)
    s.disc(330, 34, [(13, "n2"), (9, "w6")])
    s.disc(326, 31, [(7, "n2")])  # crescent
    s.ridge(168, (4, 3, 2), "n2", step=2)  # far town
    s.windows([(x, 170 + (x * 7) % 9, 2, 2) for x in range(6, W, 23)], "w4")

    cx, cy, rad = 250, 108, 54
    def wheel(d, o):
        d.ellipse([o + cx - rad, cy - rad, o + cx + rad, cy + rad], outline=255, width=2)
        d.ellipse([o + cx - rad + 8, cy - rad + 8, o + cx + rad - 8, cy + rad - 8], outline=255)
        for i in range(12):
            a = i * math.pi / 6
            d.line([o + cx, cy, o + cx + math.cos(a) * rad, cy + math.sin(a) * rad], fill=255)
        d.polygon([(o + cx, cy), (o + cx - 20, 184), (o + cx - 16, 184)], fill=255)
        d.polygon([(o + cx, cy), (o + cx + 20, 184), (o + cx + 16, 184)], fill=255)
    s.shape(wheel, "n3")
    for i in range(12):  # gondolas, alternating two warm colours
        a = i * math.pi / 6 + 0.26
        x, y = int(cx + math.cos(a) * rad), int(cy + math.sin(a) * rad)
        s.img[y:y + 5, x - 3:x + 3] = P["red" if i % 2 else "gold"]
        s.img[y + 4, x - 3:x + 3] = P["w1" if i % 2 else "w3"]
    s.disc(cx, cy, [(4, "gold")])

    def tent(d, o):
        d.polygon([(o + 96, 150), (o + 126, 122), (o + 156, 150)], fill=255)
        d.rectangle([o + 100, 150, o + 152, 184], fill=255)
        d.line([o + 126, 122, o + 126, 112], fill=255)
    m = s.shape(tent, "w6")
    s.fill(m & (((XX - 96) // 6) % 2 == 0), "red")
    s.fill(m & (YY >= 150) & (YY < 152), "w1")
    s.windows([(121, 164, 10, 20)], "n1")
    s.windows([(127, 112, 6, 4)], "gold")
    for x0, x1 in [(0, 96), (156, 196), (300, 384)]:  # strings of bulbs sagging between poles
        for x in range(x0 + 6, x1, 9):
            t = (x - x0) / (x1 - x0)
            y = int(140 + 22 * 4 * t * (1 - t) * 0.5)
            s.img[y, x % W] = P["gold"]
            s.img[y + 1, x % W] = P["w3"]
    s.ridge(186, (1,), "n1")
    s.ridge(200, (1,), "n0")
    s.save("themes/fair")


# --- level 8: the honeymoon cabin --------------------------------------------------------------
def cabin():
    s = Scene(8)
    s.bands([("n4", 40), ("n5", 44), ("n6", 46), ("n7", 30)])
    s.disc(60, 40, [(22, "n6"), (15, "n7"), (9, "w6")])
    s.cloud(170, 30, 30, "n7", under="n6")
    s.cloud(320, 56, 24, "n7", under="n6")
    far = s.ridge(118, (12, 9, 6, 4), "n5", step=2)  # far mountains with snow caps
    s.fill(far & (YY < s.top + 2), "n7")  # snow line along the crest
    s.ridge(140, (6, 4, 3), "n4", step=2)
    s.pines(158, 22, 22, "g1", lit="n6")
    s.pines(168, 13, 32, "g0", lit="n7")
    s.ridge(168, (2, 1), "n7")

    def logs(d, o):
        house(d, o + 262, 172, 62, 26, 22)
        d.rectangle([o + 306, 172 - 56, o + 313, 172 - 30], fill=255)
    m = s.shape(logs, "e2", shade="e1")
    s.fill(m & (YY % 5 == 0) & (YY > 146), "e1")  # log courses

    def roof(d, o):
        d.polygon([(o + 256, 147), (o + 293, 122), (o + 330, 147), (o + 326, 149), (o + 293, 127), (o + 260, 149)], fill=255)
        d.rectangle([o + 305, 114, o + 314, 116], fill=255)
    s.shape(roof, "n7", shade="n5")
    s.windows([(270, 153, 10, 9), (306, 153, 10, 9)])
    s.windows([(274, 153, 1, 9), (310, 153, 1, 9), (270, 157, 10, 1), (306, 157, 10, 1)], "e1")
    s.windows([(288, 154, 9, 18)], "e0")
    for i, (x, y, rad) in enumerate([(311, 106, 3), (315, 97, 4), (312, 86, 5)]):  # chimney smoke
        s.disc(x, y, [(rad, "n7")])
    s.ridge(184, (3, 2), "n6")
    s.ridge(200, (2,), "n5")
    s.save("themes/cabin")


# --- level 4: Halloween night at the Hollow house -----------------------------------------------
def hollow():
    s = Scene(4)
    s.bands([("n0", 36), ("n1", 44), ("n2", 44), ("n3", 30), ("w1", 20)])
    s.dots(30, 4, 100, "n4", big=0.1)
    s.disc(292, 58, [(34, "n2"), (26, "w5"), (24, "w6")])
    for x, y, rad in [(284, 50, 4), (300, 66, 5), (296, 46, 2)]:
        s.disc(x, y, [(rad, "w5")])
    s.shape(lambda d, o: [d.line([o + x - 4, y - 2, o + x, y, o + x + 4, y - 2], fill=255) for x, y in [(270, 44), (310, 70), (200, 60), (90, 40)]], "n0")
    s.ridge(160, (5, 3, 2), "n2", step=2)
    hill = s.ridge(176, (8, 3), "n1")

    def manor(d, o):
        house(d, o + 110, 170, 40, 34, 18)
        d.rectangle([o + 138, 170 - 62, o + 150, 170], fill=255)
        d.polygon([(o + 135, 170 - 62), (o + 144, 170 - 82), (o + 153, 170 - 62)], fill=255)
    s.shape(manor, "n0", lit="n2")
    s.windows([(116, 146, 5, 7), (128, 146, 5, 7), (142, 120, 4, 6), (141, 150, 5, 8)], "w4")
    s.trees([(48, 178, 60), (214, 176, 46), (352, 180, 54)], "n0")
    for x in range(8, W, 12):  # graveyard fence
        s.img[170 + int(4 * math.sin(x / 61 * math.pi)) + 8:186, x] = P["n0"]
    for x in (30, 176, 250, 330):  # pumpkins
        s.shape(lambda d, o: d.ellipse([o + x - 8, 181, o + x + 8, 193], fill=255), "w3", lit="w4", shade="w2")
        s.windows([(x - 3, 182, 1, 10), (x + 3, 182, 1, 10)], "w2")  # ribs
        s.windows([(x - 5, 185, 2, 2), (x + 4, 185, 2, 2), (x - 4, 189, 9, 1), (x - 2, 190, 5, 1)], "gold")  # lit face
        s.windows([(x, 177, 2, 4)], "g1")
    s.ridge(196, (2, 1), "n0")
    s.save("themes/hollow")


# --- level 5: the railway station at dusk ------------------------------------------------------
def station():
    s = Scene(5)
    s.bands([("w1", 50), ("w2", 30), ("w3", 30), ("w4", 26), ("w5", 20)])
    s.disc(200, 128, [(26, "w5"), (16, "w6")], clip=132)
    s.fill((YY >= 132) & (YY < 166), "n2")  # the wall below the glass

    def train(d, o):
        for k in range(3):
            d.rounded_rectangle([o + 6 + k * 84, 138, o + 86 + k * 84, 162], 2, fill=255)
        d.rectangle([o + 262, 144, o + 320, 162], fill=255)  # engine
        d.rectangle([o + 262, 132, o + 284, 144], fill=255)
        d.rectangle([o + 304, 134, o + 310, 144], fill=255)
        d.polygon([(o + 320, 162), (o + 330, 162), (o + 320, 152)], fill=255)
        for x in list(range(16, 250, 18)) + [272, 292, 312]:
            d.ellipse([o + x - 4, 158, o + x + 4, 166], fill=255)
    m = s.shape(train, "w0", lit="w2")
    s.fill(m & (YY >= 154) & (YY < 156) & (XX < 256), "red")
    s.windows([(12 + k * 84 + i * 12, 143, 8, 7) for k in range(3) for i in range(6)])
    s.windows([(266, 135, 8, 6)])
    for x, y, rad in [(309, 124, 4), (315, 112, 6), (324, 98, 8)]:
        s.disc(x, y, [(rad, "w6")])

    wall = s.mask(lambda d, o: d.rectangle([o, 0, o + W, 132], fill=255))  # iron and glass hall
    hole = s.mask(lambda d, o: [(d.rectangle([o + x + 6, 52, o + x + 90, 132], fill=255),
                                 d.ellipse([o + x + 6, 14, o + x + 90, 92], fill=255)) for x in range(0, W, 96)])
    bars = ((XX % 96 - 6) % 21 == 0) | ((YY - 52) % 26 == 0)
    s.fill(wall & (~hole | bars), "n1")
    s.fill(wall & ~hole & np.roll(hole, -1, 1), "n2")  # lit edge of each arch
    s.fill(YY < 6, "n0")
    s.bands([("e1", 6), ("e0", 60)], y0=166)
    s.fill((YY == 166), "e2")
    s.lamps([48, 240], 166, 44, post="n0")
    s.save("themes/station")


# --- level 6: windmill hill in late autumn -----------------------------------------------------
def windmill():
    s = Scene(6)
    s.bands([("n4", 34), ("n5", 40), ("n6", 40), ("w6", 30)])
    s.disc(52, 44, [(20, "n6"), (13, "w6")])
    s.cloud(150, 28, 30, "n7", under="n6")
    s.cloud(300, 50, 26, "n7", under="n6")
    s.ridge(126, (8, 5, 3), "n5", step=2)
    s.ridge(138, (5, 4), "g3", step=2)
    for i in range(16):  # a line of autumn trees
        x = int((i + 0.5) * W / 16 + s.r.uniform(-5, 5))
        s.disc(x, 140, [(5, ("w3", "e3", "red", "w4")[i % 4])])
        s.img[144:148, x] = P["e1"]
    s.ridge(146, (2, 1), "g2")

    def mill(x, base, h):
        t = s.shape(lambda d, o: d.polygon([(o + x - 9, base), (o + x - 6, base - h), (o + x + 6, base - h), (o + x + 9, base)], fill=255), "w6", shade="e4")
        s.fill(t & (XX > x + 1), "e4")
        s.shape(lambda d, o: d.polygon([(o + x - 8, base - h), (o + x, base - h - 9), (o + x + 8, base - h)], fill=255), "e1", lit="e2")
        s.shape(lambda d, o: [(d.line([o + x, base - h - 2, o + x + math.cos(a) * h * 0.8, base - h - 2 + math.sin(a) * h * 0.8], fill=255, width=1),
                               d.line([o + x + math.cos(a) * h * 0.3 + math.cos(a + 1.57) * 3, base - h - 2 + math.sin(a) * h * 0.3 + math.sin(a + 1.57) * 3,
                                       o + x + math.cos(a) * h * 0.8 + math.cos(a + 1.57) * 3, base - h - 2 + math.sin(a) * h * 0.8 + math.sin(a + 1.57) * 3], fill=255, width=3))
                              for a in (0.5, 2.07, 3.64, 5.21)], "e1")
        s.windows([(x - 2, base - 8, 4, 8)], "e1")
        s.windows([(x - 1, base - h + 8, 3, 4)], "n3")
    mill(292, 150, 44)
    mill(92, 146, 26)
    s.bands([("gold", 10), ("e4", 14), ("e3", 16), ("e2", 40)], y0=150)  # wheat
    s.fill((YY > 152) & (YY < 190) & ((XX + (YY - 150) * (XX - 192) // 40) % 24 == 0), "e3")  # furrows fan out
    for x in range(10, W, 32):  # fence
        s.img[176:190, x] = P["e1"]
    s.fill((YY == 179) | (YY == 184), "e1")
    for x, rad in [(150, 7), (340, 9)]:
        s.disc(x, 192 - rad, [(rad, "e3"), (rad - 2, "gold"), (2, "e3")])
    s.save("themes/windmill")


# --- level 7: the chapel on Christmas Eve ------------------------------------------------------
def chapel():
    s = Scene(7)
    s.bands([("n1", 46), ("n2", 50), ("n3", 50)])
    s.dots(36, 4, 110, "n6", big=0.12)
    far = s.ridge(124, (12, 8, 5), "n4", step=2)
    s.fill(far & (YY < s.top + 2), "n6")
    s.pines(160, 22, 22, "g1", lit="n5")
    s.pines(170, 12, 30, "g0", lit="n6")
    s.ridge(170, (2, 1), "n6")

    def church(d, o):
        house(d, o + 250, 176, 46, 30, 18)
        d.rectangle([o + 266, 176 - 74, o + 280, 176 - 30], fill=255)
        d.polygon([(o + 263, 176 - 74), (o + 273, 176 - 100), (o + 283, 176 - 74)], fill=255)
    m = s.shape(church, "n6", shade="n4")
    s.fill(m & (XX > 282), "n5")
    s.shape(lambda d, o: (d.polygon([(o + 246, 147), (o + 273, 127), (o + 300, 147), (o + 296, 149), (o + 273, 132), (o + 250, 149)], fill=255),
                          d.polygon([(o + 262, 103), (o + 273, 76), (o + 284, 103), (o + 280, 103), (o + 273, 84), (o + 266, 103)], fill=255)), "n7", shade="n5")
    s.windows([(272, 68, 2, 8), (270, 71, 6, 2)], "gold")  # cross
    s.windows([(256, 154, 5, 12), (286, 154, 5, 12), (271, 112, 4, 8)])
    s.windows([(269, 160, 8, 16)], "w1")
    s.disc(273, 142, [(3, "gold")])

    def tree(d, o):
        for k in range(4):
            d.polygon([(o + 150, 112 + k * 14), (o + 138 - k * 5, 138 + k * 14), (o + 162 + k * 5, 138 + k * 14)], fill=255)
    s.shape(tree, "g1", lit="g2", shade="g0")
    for i, (x, y) in enumerate([(147, 132), (155, 144), (140, 156), (158, 162), (148, 170), (134, 176), (165, 176)]):
        s.windows([(x, y, 2, 2)], ("red", "gold")[i % 2])
    s.windows([(149, 106, 3, 7), (147, 108, 7, 3)], "gold")
    s.lamps([210, 340], 180, 26, post="n1")
    s.ridge(184, (3, 2), "n5")
    s.ridge(200, (2,), "n4")
    s.dots(60, 0, 180, "n7")
    s.save("themes/chapel")


# --- level 9: their first house ----------------------------------------------------------------
def home():
    s = Scene(9)
    s.bands([("w2", 22), ("w3", 30), ("w4", 36), ("w5", 34)])
    s.disc(70, 118, [(26, "w5"), (18, "w6"), (11, "n7")])
    s.cloud(230, 30, 28, "w4", under="w5")
    far = s.ridge(140, (3, 2), "w2", step=2)

    def street(d, o):  # neighbours' roofs on the horizon
        for x in range(4, W, 44):
            house(d, o + x, 150, 26, 12, 12)
    m = s.shape(street, "w1", lit="w6")
    s.windows([(x + 6 + 12 * (x // 44 % 2), 142, 4, 4) for x in range(4, W, 44)], "w5")
    s.ridge(150, (2, 1), "n7")
    s.trees([(30, 172, 50), (150, 168, 44), (344, 172, 54)], "e0")

    walls = s.shape(lambda d, o: (d.rectangle([o + 212, 138, o + 290, 174], fill=255), d.rectangle([o + 268, 104, o + 276, 124], fill=255)), "w6", shade="e4")
    s.shape(lambda d, o: d.polygon([(o + 206, 140), (o + 226, 112), (o + 276, 112), (o + 296, 140)], fill=255), "red", shade="w1")
    s.shape(lambda d, o: (d.polygon([(o + 222, 116), (o + 226, 110), (o + 276, 110), (o + 280, 116)], fill=255),
                          d.rectangle([o + 267, 101, o + 277, 104], fill=255)), "n7")
    s.windows([(220, 148, 12, 11), (270, 148, 12, 11)])
    s.windows([(225, 148, 1, 11), (275, 148, 1, 11), (220, 153, 12, 1), (270, 153, 12, 1)], "e3")
    s.windows([(246, 152, 10, 22)], "g1")
    s.windows([(253, 163, 1, 2)], "gold")
    for x, y, rad in [(273, 94, 3), (277, 85, 4), (274, 74, 5)]:
        s.disc(x, y, [(rad, "n6")])
    s.shape(lambda d, o: (d.line([o + 298, 174, o + 290, 124], fill=255), d.line([o + 306, 174, o + 298, 124], fill=255),
                          [d.line([o + 299 - k * 1.6, 168 - k * 10, o + 306 - k * 1.6, 168 - k * 10], fill=255) for k in range(5)]), "e2")
    for x in range(0, W, 6):  # picket fence, left open at the path
        if not 236 < x < 266:
            s.img[170:179, x:x + 2] = P["n7"]
    s.ridge(178, (2, 1), "n7")
    s.shape(lambda d, o: d.polygon([(o + 246, 174), (o + 256, 174), (o + 270, 216), (o + 232, 216)], fill=255), "e4")
    s.ridge(200, (2,), "n6")
    s.save("themes/home")


# --- level 10: the night their daughter was born -----------------------------------------------
def birth():
    s = Scene(10)
    s.bands([("n0", 44), ("n1", 50), ("n2", 50)])
    s.dots(34, 4, 100, "n5", big=0.1)
    s.disc(64, 44, [(22, "n2"), (15, "n7")])

    def town(d, o):
        for i, x in enumerate(range(0, W, 32)):
            house(d, o + x, 172, 24, 18 + (i * 7) % 12, 10)
    s.shape(town, "n1", lit="n3")
    s.windows([(x + 5 + (i % 2) * 9, 158, 4, 5) for i, x in enumerate(range(0, W, 32))], "w4")

    def tower(d, o):
        d.rectangle([o + 176, 96, o + 196, 172], fill=255)
        d.polygon([(o + 172, 96), (o + 186, 68), (o + 200, 96)], fill=255)
    s.shape(tower, "n1", lit="n3")
    s.disc(186, 108, [(8, "n3"), (7, "w6")])
    s.windows([(186, 103, 1, 6), (186, 108, 4, 1)], "n0")

    ward = s.shape(lambda d, o: (d.rectangle([o + 250, 120, o + 350, 172], fill=255), d.rectangle([o + 246, 116, o + 354, 120], fill=255)), "n3", lit="n5")
    cells = [(256 + i * 16, 126 + j * 15, 8, 8) for i in range(6) for j in range(3)]
    s.windows(cells, "n1")
    s.windows([c for k, c in enumerate(cells) if k % 4 in (0, 3)])
    s.windows([(290, 100, 20, 16)], "n7")
    s.windows([(298, 102, 4, 12), (294, 106, 12, 4)], "red")
    s.windows([(294, 156, 12, 16)], "w5")
    s.ridge(172, (2, 1), "n5")
    s.lamps([30, 130, 226, 370], 176, 30, post="n0")
    s.ridge(186, (3, 2), "n4")
    s.ridge(200, (2,), "n3")
    s.dots(70, 0, 180, "n7")
    s.save("themes/birth")


# --- level 11: forty winters on ----------------------------------------------------------------
def anniversary():
    s = Scene(11)
    s.bands([("n3", 32), ("w1", 30), ("w2", 30), ("w3", 28), ("w4", 26)])
    s.disc(120, 142, [(24, "w5"), (15, "w6")], clip=146)
    s.cloud(60, 34, 26, "w2", under="w3")
    s.cloud(290, 58, 30, "w3", under="w4")
    s.ridge(140, (9, 6, 3), "w1", step=2)
    s.ridge(152, (5, 3), "n3", step=2)
    s.ridge(164, (2, 1), "n6")
    s.trees([(24, 180, 62), (96, 174, 50), (176, 176, 44), (356, 180, 60)], "w0")

    def gazebo(d, o):
        for x in (240, 262, 284):
            d.rectangle([o + x, 138, o + x + 1, 178], fill=255)
        d.rectangle([o + 236, 174, o + 290, 180], fill=255)
        for x in range(238, 290, 4):
            d.line([o + x, 166, o + x, 174], fill=255)
        d.line([o + 238, 166, o + 288, 166], fill=255)
    s.shape(gazebo, "n7", shade="n5")
    s.shape(lambda d, o: (d.polygon([(o + 230, 140), (o + 263, 116), (o + 296, 140)], fill=255),
                          d.rectangle([o + 262, 108, o + 263, 116], fill=255)), "red", lit="w3", shade="w1")
    s.disc(263, 107, [(2, "gold")])
    s.lamps([210, 316], 182, 28, post="w0")
    s.ridge(184, (3, 2), "n6")
    s.shape(lambda d, o: d.ellipse([o + 30, 190, o + 150, 200], fill=255), "n5", lit="n4")  # frozen pond
    s.ridge(204, (2,), "n5")
    s.save("themes/anniversary")


# --- level 12: the goodbye ---------------------------------------------------------------------
def hospital():
    s = Scene(12)
    s.bands([("n3", 44), ("n4", 50), ("n5", 50)])
    s.ridge(150, (6, 4, 2), "n4", step=2)
    s.trees([(40, 178, 56), (350, 178, 60), (120, 174, 40)], "n2")
    s.shape(lambda d, o: (d.rectangle([o + 176, 92, o + 300, 176], fill=255), d.rectangle([o + 150, 136, o + 176, 176], fill=255)), "n6", shade="n4")
    s.shape(lambda d, o: (d.rectangle([o + 172, 88, o + 304, 92], fill=255), d.rectangle([o + 147, 132, o + 176, 136], fill=255)), "n7", shade="n5")
    cells = [(184 + i * 15, 100 + j * 13, 8, 8) for i in range(8) for j in range(4)]
    s.windows(cells, "n3")
    s.windows([cells[21]])  # one room still lit
    s.windows([(156, 144, 6, 7), (166, 144, 6, 7), (156, 158, 6, 7), (166, 158, 6, 7)], "n3")
    s.windows([(226, 152, 24, 4)], "n7")
    s.windows([(230, 156, 16, 20)], "n4")
    s.windows([(234, 136, 8, 14)], "n7")
    s.windows([(237, 138, 2, 10), (235, 142, 6, 2)], "red")
    s.ridge(176, (2, 1), "n7")
    s.lamps([126, 320], 180, 28, post="n2", glow=("n6", "w6", "n7"))
    s.shape(lambda d, o: d.polygon([(o + 232, 176), (o + 244, 176), (o + 258, 216), (o + 218, 216)], fill=255), "n5")
    s.ridge(190, (3, 2), "n6")
    s.ridge(204, (2,), "n5")
    s.dots(70, 0, 180, "n7")
    s.save("themes/hospital")


# --- tutorial: the forest ---------------------------------------------------------------------
def forest():
    s = Scene(1)
    s.bands([("g3", 30), ("g4", 40), ("w6", 70), ("g4", 40), ("g3", 36)])

    def trunks(n, w, c, lit=None):
        def draw(d, o):
            for i in range(n):
                x = o + (i + 0.5 + s.r.uniform(-0.2, 0.2)) * W / n
                lean, ww = s.r.uniform(-10, 10), w * s.r.uniform(0.8, 1.2)
                d.polygon([(x - ww * 1.6, H), (x - ww * 0.6, 150), (x - ww * 0.5 + lean, 0), (x + ww * 0.5 + lean, 0),
                           (x + ww * 0.6, 150), (x + ww * 1.6, H)], fill=255)
                for side in (-1, 1):  # one bough each side, reaching up into the canopy
                    y = s.r.uniform(60, 110)
                    d.line([x + lean * (1 - y / 150), y, x + side * ww * 2.2 + lean, y - 34, x + side * ww * 3 + lean, 0], fill=255, width=max(2, int(ww / 3)))
        return s.shape(draw, c, lit=lit)
    trunks(9, 7, "g4")           # far trunks, almost the colour of the light
    trunks(6, 11, "g3")
    trunks(4, 17, "g1", lit="g2")
    top = 26 + s.wave((3, 2, 2))  # canopy: two scalloped bands of leaves
    s.fill(YY < np.round(top + 6 * np.abs(np.sin(XX * math.pi / 12))), "g2")
    s.fill(YY < np.round(top - 10 + 5 * np.abs(np.sin((XX + 5) * math.pi / 16))), "g1")
    s.shape(lambda d, o: [d.line([o + x, 20, o + x, 20 + h], fill=255) for x, h in [(40, 30), (150, 44), (236, 26), (330, 38)]], "g1")  # vines
    floor = s.ridge(198, (3, 2), "g1")
    s.fill(floor & (YY < s.top + 2), "g2")
    s.shape(lambda d, o: [[d.line([o + x, 200, o + x + k * 3, 192 - abs(k)], fill=255) for k in (-2, -1, 0, 1, 2)] for x in range(14, W, 38)], "g2")  # ferns
    s.ridge(208, (2,), "g0")
    s.save("assets/third_party/jungle/BACKGROUND.png")


# --- intro: the hospital room at night (not tiled) ----------------------------------------------
def room():
    s = Scene(13)
    R = lambda x0, y0, x1, y1, c: s.windows([(x0, y0, x1 - x0, y1 - y0)], c)
    s.fill(YY >= 0, "n2")
    R(0, 150, W, 168, "n1")   # skirting
    R(0, 150, W, 151, "n3")
    R(0, 168, W, H, "n0")     # floor
    s.shape(lambda d, o: d.polygon([(o + 60, 168), (o + 130, 168), (o + 250, H), (o + 110, H)], fill=255), "n1")  # moonlight on the floor
    # window: night sky, hills, crescent moon
    R(48, 10, 150, 98, "n6")
    R(52, 14, 146, 94, "n0")
    s.windows([(x, y, 1, 1) for x, y in [(60, 22), (74, 40), (88, 26), (66, 58), (108, 20), (114, 62), (136, 50), (140, 24), (104, 44)]], "n5")  # stars
    s.fill((XX >= 52) & (XX < 146) & (YY < 94) & (YY > 76 + 5 * np.sin(XX / 14)), "n1")
    s.disc(124, 34, [(8, "w6")])
    s.disc(121, 32, [(7, "n0")])
    R(98, 14, 100, 94, "n6")
    R(52, 53, 146, 55, "n6")
    R(44, 98, 154, 102, "n7")  # sill
    for x0 in (30, 146):       # curtains with folds
        R(x0, 8, x0 + 22, 104, "n3")
        s.windows([(x0 + k, 8, 1, 96) for k in (5, 11, 17)], "n1")
        s.windows([(x0 + k, 8, 1, 96) for k in (2, 8, 14)], "n4")
    R(26, 4, 172, 8, "n4")
    # nightstand, flower, photo
    R(86, 140, 118, 172, "e1")
    R(84, 138, 120, 141, "e2")
    R(90, 150, 114, 160, "e0")
    R(101, 154, 103, 156, "gold")
    R(92, 128, 97, 138, "n6")
    R(94, 116, 95, 128, "g2")
    s.disc(94, 115, [(2, "red")])
    R(103, 127, 113, 138, "gold")
    R(105, 129, 111, 136, "n1")
    # bed, Mary asleep
    R(196, 118, 200, 176, "n4")   # headboard
    R(346, 136, 350, 176, "n4")   # footboard
    R(200, 150, 346, 164, "n6")   # mattress
    R(200, 162, 346, 164, "n4")
    R(204, 164, 207, 174, "n3")
    R(340, 164, 343, 174, "n3")
    R(204, 138, 234, 150, "n7")   # pillow
    R(204, 148, 234, 150, "n5")
    s.disc(227, 141, [(7, "n7"), (6, "e4")])            # head, white hair
    s.fill((np.hypot(XX - 227, YY - 141) <= 7) & (XX < 224), "n7")
    R(228, 141, 231, 142, "e1")                          # closed eye
    s.shape(lambda d, o: d.polygon([(o + 236, 150), (o + 240, 136), (o + 320, 132), (o + 346, 140), (o + 346, 152), (o + 236, 152)], fill=255), "n4", lit="n5", shade="n3")
    R(236, 147, 258, 151, "n7")   # folded sheet
    # drip stand and heart monitor
    R(186, 60, 187, 176, "n5")
    R(180, 174, 194, 176, "n5")
    R(182, 60, 192, 61, "n5")
    R(189, 62, 197, 78, "n6")
    R(191, 66, 195, 76, "n5")
    R(366, 100, 367, 176, "n4")
    R(358, 174, 376, 176, "n4")
    R(334, 60, 380, 100, "n5")
    R(337, 63, 377, 97, "n0")
    trace = [(338, 82), (348, 82), (351, 76), (354, 90), (357, 70), (360, 84), (363, 82), (376, 82)]
    s.shape(lambda d, o: d.line([(o + x, y) for x, y in trace], fill=255), "teal")
    R(340, 90, 346, 94, "gold")
    s.save("themes/hospital/room.png")


SCENES = dict(Beach=beach, Fair=fair, Hollow=hollow, Station=station, Windmill=windmill, Chapel=chapel,
              Cabin=cabin, Home=home, Birth=birth, Anniversary=anniversary, Hospital=hospital, Forest=forest, Room=room)

if __name__ == "__main__":
    for name in sys.argv[1:] or SCENES:
        SCENES[name]()
        print("wrote", name)
