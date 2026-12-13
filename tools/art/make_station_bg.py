"""Generates level 4's art: the railway station at dusk, where Otto ran to stop Mary's train.
Writes themes/station/BACKGROUND.png (384x216, tiles seamlessly in x), themes/station/tileset.png
(the jungle tileset repainted as verdigris ironwork with brass tops), and the station
clocks that dress the rotating hazards: themes/station/clock.png (face) and themes/station/hand.png,
and the droppers: themes/station/luggage.png (what falls) and themes/station/rack.png (the shelf it falls from).
Run from the project root: python3 tools/art/make_station_bg.py, then tools/art/make_platforms.py (it repaints the log tiles)"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw

W, H, FLOOR = 384, 216, 186
BAY = 96  # one arched window bay; everything repeats on this grid or the full width
R = random.Random(4)
YY, XX = np.mgrid[0:H, 0:W]
BAYER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (H // 4, W // 4))
IRON, CREAM, BRASS = "#231c2c", "#fde6a8", "#d9a441"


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


# --- dusk sky and the city, seen through the station's glass wall ------------
img = ramp(["#3b2a4a", "#5e3a58", "#8f4c58", "#c96f52", "#ee9c58", "#f9c874", "#fde6a8"], YY / FLOOR)
SD = np.hypot(XX - 150, YY - 150)
halo = (SD < 60) & (BAYER < 1.1 - SD / 60)
img[halo] = np.minimum(img[halo].astype(int) + 26, 255)
roofs = np.repeat([R.randint(22, 52) for _ in range(W // 16)], 16)
img[(YY < FLOOR) & (YY >= FLOOR - roofs[XX])] = rgb("#7a4660")

# --- ironwork: glazing bars, pillars, arches, roof girders -------------------
dx = XX % BAY - BAY // 2
img[(XX % 24 == 0) | (YY % 20 == 6)] = rgb("#4a3348")  # thin glazing bars
img[(YY < 70) & (np.hypot(dx, YY - 70) > 44)] = rgb(IRON)  # wall above each arch
ring = np.abs(np.hypot(dx, YY - 70) - 44) < 1.5
img[ring & (YY < 70)] = rgb("#5d4660")
img[np.abs(dx) >= BAY // 2 - 3] = rgb(IRON)  # pillars
img[(np.abs(dx) == BAY // 2 - 3) & (YY > 24)] = rgb("#5d4660")  # their lit edge
img[YY < 16] = rgb("#17121c")
img[(YY < 16) & ((XX + YY) % 16 == 0) | (YY == 16)] = rgb("#4a3348")  # lattice girder

# --- platform ---------------------------------------------------------------
f = YY >= FLOOR
img[f] = ramp(["#8a6a5c", "#6a4d4c", "#4a3642", "#2e2430"], (YY - FLOOR) / (H - FLOOR))[f]
img[f & ((XX + (YY - FLOOR) * 2) % 32 == 0)] = rgb("#3a2a36")  # paving joints
img[(YY == FLOOR) | (YY == FLOOR + 1)] = rgb("#f6c06a")  # platform edge


def station(d):
    dark = "#1c1a24"
    # three carriages
    for k in range(3):
        x = W + k * BAY + 2
        d.rounded_rectangle([x - 1, 142, x + 91, 148], 2, fill=IRON)
        d.rectangle([x, 148, x + 90, 160], fill="#e8d3a6")
        d.rectangle([x, 160, x + 90, 172], fill="#7a2e36")
        d.line([x, 160, x + 90, 160], fill=BRASS)
        d.rectangle([x + 2, 172, x + 88, 175], fill=dark)
        d.line([x + 90, 173, x + 96, 173], fill=dark)  # coupling
        for i in range(5):
            wx = x + 5 + i * 17
            d.rectangle([wx, 150, wx + 11, 158], fill="#4a2a30")
            d.rectangle([wx + 1, 151, wx + 10, 157], fill=CREAM if (k + i) % 4 else "#f6c06a")
        for wx in (14, 26, 64, 76):
            d.ellipse([x + wx - 5, 174, x + wx + 5, 184], fill=dark, outline="#5d4660")

    # the locomotive at the head of the train
    x = W + 3 * BAY + 2
    for cx, cy, r in [(64, 126, 6), (56, 114, 8), (44, 102, 10), (27, 93, 12)]:  # steam
        d.ellipse([x + cx - r, cy - r, x + cx + r, cy + r], fill="#e9d6c6")
        d.ellipse([x + cx - r + 2, cy - r + 1, x + cx + r - 4, cy + r - 5], fill="#fff6e6")
    d.rectangle([x + 2, 140, x + 24, 172], fill="#7a2e36")  # cab
    d.rectangle([x, 137, x + 27, 140], fill=IRON)
    d.rectangle([x + 7, 145, x + 18, 155], fill=CREAM)
    d.rounded_rectangle([x + 22, 150, x + 78, 170], 4, fill=dark)  # boiler
    for bx in (40, 60):
        d.line([x + bx, 150, x + bx, 170], fill=BRASS)
    d.ellipse([x + 44, 143, x + 54, 153], fill=BRASS)  # dome
    d.rectangle([x + 63, 138, x + 69, 150], fill=dark)  # funnel
    d.rectangle([x + 61, 135, x + 71, 138], fill=dark)
    d.rectangle([x + 2, 170, x + 80, 175], fill=dark)
    d.polygon([(x + 78, 170), (x + 89, 184), (x + 78, 184)], fill=dark)  # cowcatcher
    d.rectangle([x + 78, 152, x + 80, 155], fill=CREAM)  # headlamp
    for wx in (14, 34, 54):
        d.ellipse([x + wx - 8, 168, x + wx + 8, 184], fill=dark, outline="#8f4c58")
        d.point((x + wx, 176), fill=BRASS)
    d.ellipse([x + 66, 176, x + 74, 184], fill=dark, outline="#8f4c58")
    d.line([x + 14, 178, x + 54, 178], fill=BRASS)  # coupling rod

    # on the platform: lamp posts, a bench, somebody's luggage
    for p in (48, 240):
        d.line([W + p, 118, W + p, FLOOR + 10], fill="#17121c", width=2)
        d.line([W + p - 11, 118, W + p + 11, 118], fill="#17121c")
        for lx in (p - 11, p + 11):
            d.ellipse([W + lx - 5, 119, W + lx + 5, 129], fill="#f6c06a")
            d.ellipse([W + lx - 3, 121, W + lx + 3, 127], fill="#fff6e6")
    d.rectangle([W + 112, FLOOR - 4, W + 150, FLOOR - 2], fill="#17121c")  # bench
    d.rectangle([W + 112, FLOOR - 12, W + 150, FLOOR - 10], fill="#17121c")
    for lx in (114, 147):
        d.line([W + lx, FLOOR - 12, W + lx, FLOOR + 6], fill="#17121c", width=2)
    d.rectangle([W + 158, FLOOR - 4, W + 174, FLOOR + 6], fill="#8a4f2e", outline="#3a2218")
    d.rectangle([W + 161, FLOOR - 10, W + 171, FLOOR - 5], fill="#3f6f6a", outline="#1f3b3a")
    d.line([W + 158, FLOOR + 1, W + 174, FLOOR + 1], fill=BRASS)


layer(station)
os.makedirs("themes/station", exist_ok=True)
Image.fromarray(img).save("themes/station/BACKGROUND.png")

# --- station clock: a face that sits behind each rotating hazard, and the hand that is the hazard ---
S = 104
face = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(face)
d.ellipse([0, 0, S - 1, S - 1], fill=IRON)
d.ellipse([3, 3, S - 4, S - 4], fill=BRASS)
d.ellipse([6, 6, S - 7, S - 7], fill="#fbeecb")
d.ellipse([14, 14, S - 15, S - 15], outline="#e3cfa0")
for k in range(60):
    a, r0 = k * math.tau / 60, (37 if k % 5 == 0 else 42)
    c = S / 2 - 0.5
    d.line([c + r0 * math.cos(a), c + r0 * math.sin(a), c + 44 * math.cos(a), c + 44 * math.sin(a)],
           fill=IRON, width=2 if k % 15 == 0 else 1)
face.save("themes/station/clock.png")

hand = Image.new("RGBA", (100, 10), (0, 0, 0, 0))  # same footprint as the spike bar it replaces
d = ImageDraw.Draw(hand)
ink = "#1a1420"
d.rectangle([4, 3, 88, 6], fill=ink)  # thick, so the hand looks as wide as it hits
d.polygon([(99, 4), (99, 5), (84, 9), (88, 5), (88, 4), (84, 0)], fill=ink)  # arrowhead
d.ellipse([0, 0, 9, 9], fill=ink)  # counterweight
d.ellipse([3, 3, 6, 6], fill="#fbeecb")
d.polygon([(22, 4), (27, 1), (32, 4), (32, 5), (27, 8), (22, 5)], fill=ink)
d.polygon([(66, 4), (71, 1), (76, 4), (76, 5), (71, 8), (66, 5)], fill=ink)
d.ellipse([45, 0, 54, 9], fill=ink)  # hub
d.ellipse([48, 3, 51, 6], fill=BRASS)
hand.save("themes/station/hand.png")

# --- luggage that slides off the overhead racks (the droppers), and the rack itself ---
lug = Image.new("RGBA", (49, 9), (0, 0, 0, 0))  # drawn at half size: the dropper is 98x18
d = ImageDraw.Draw(lug)
d.rectangle([0, 1, 19, 8], fill="#8a4f2e", outline="#3a2218")  # steamer trunk
for sx in (4, 15):
    d.line([sx, 1, sx, 8], fill="#3a2218")
d.line([1, 3, 18, 3], fill="#a86a3e")
d.rectangle([9, 4, 10, 5], fill=BRASS)
for cx, cy in [(0, 1), (19, 1), (0, 8), (19, 8)]:
    d.point((cx, cy), fill=BRASS)
d.rectangle([22, 2, 35, 8], fill="#3f6f6a", outline="#1f3b3a")  # suitcase
d.line([27, 1, 30, 1], fill="#1f3b3a")
d.line([23, 5, 34, 5], fill=BRASS)
d.rectangle([24, 3, 26, 4], fill="#fbeecb")  # travel label
d.rectangle([38, 3, 48, 8], fill="#7a2e36", outline="#4a1a22")  # hat box
d.line([41, 2, 45, 2], fill="#4a1a22")
d.line([39, 5, 47, 5], fill="#e8d3a6")
lug.save("themes/station/luggage.png")

rack = Image.new("RGBA", (54, 15), (0, 0, 0, 0))
d = ImageDraw.Draw(rack)
for hx in (1, 52):
    d.line([hx, 0, hx, 14], fill=IRON)
    d.line([hx - 1, 0, hx + 1, 0], fill=IRON)
d.line([0, 13, 53, 13], fill=BRASS)
d.line([0, 14, 53, 14], fill=IRON)
for sx in range(4, 52, 6):
    d.point((sx, 12), fill=BRASS)  # slats
rack.save("themes/station/rack.png")

# --- tileset: jungle greens -> verdigris ironwork with brass-lit tops --------
t = np.array(Image.open("assets/third_party/jungle/jungle tileset/jungle tileset.png").convert("RGBA"))
lum = t[..., :3] @ np.array([0.3, 0.59, 0.11])
lo, hi = lum[t[..., 3] > 0].min(), lum[t[..., 3] > 0].max()
stops = np.array([rgb(c) for c in ["#16201f", "#243634", "#3d5a52", "#6b8a6e", "#c9b77a", "#fff0c0"]], float)
k = (lum - lo) / (hi - lo) * (len(stops) - 1)
i = np.clip(k.astype(int), 0, len(stops) - 2)
new = stops[i] + (stops[i + 1] - stops[i]) * (k - i)[..., None]
wood = np.zeros(lum.shape, bool)
wood[320:336, 640:688] = True  # the log platform stays wooden
t[..., :3] = np.where(wood[..., None], t[..., :3], new.astype(np.uint8))
Image.fromarray(t).save("themes/station/tileset.png")
print("wrote themes/station/BACKGROUND.png, clock.png, hand.png, luggage.png, rack.png, tileset.png")
