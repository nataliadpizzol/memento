"""Redraws the station clock face and the windmill tower 1.25x larger, so the game can show them at a
whole 2x instead of 2.5x with the same on-screen size (their rotating hazards fix that size).
Same drawing as make_station_bg.py / make_windmill_bg.py. Writes the unlit originals, then relights.
Run from the project root: python3 tools/art/redraw_clock_mill.py"""
import math, subprocess, sys
from PIL import Image, ImageDraw

K = 1.25
IRON, BRASS, WOOD, DARK = "#231c2c", "#d9a441", "#8a5a34", "#5e3a22"


class Scaled:
    """ImageDraw with every coordinate multiplied by K; line widths stay whole pixels."""
    def __init__(self, im):
        self.d = ImageDraw.Draw(im)

    def __getattr__(self, name):
        def call(xy, *a, **kw):
            flat = [v for p in xy for v in (p if isinstance(p, tuple) else (p,))]
            if name == "rounded_rectangle":
                a = (round(a[0] * K),) + a[1:]
            return getattr(self.d, name)([round(v * K) for v in flat], *a, **kw)
        return call


S = 104
face = Image.new("RGBA", (round(S * K),) * 2, (0, 0, 0, 0))
d = Scaled(face)
d.ellipse([0, 0, S - 1, S - 1], fill=IRON)
d.ellipse([3, 3, S - 4, S - 4], fill=BRASS)
d.ellipse([6, 6, S - 7, S - 7], fill="#fbeecb")
d.ellipse([14, 14, S - 15, S - 15], outline="#e3cfa0")
for k in range(60):
    a, r0 = k * math.tau / 60, (37 if k % 5 == 0 else 42)
    c = S / 2 - 0.5
    d.line([c + r0 * math.cos(a), c + r0 * math.sin(a), c + 44 * math.cos(a), c + 44 * math.sin(a)],
           fill=IRON, width=2 if k % 15 == 0 else 1)
face.save("tools/art/original/sprites/themes/station/clock.png")

tower = Image.new("RGBA", (round(56 * K), round(124 * K)), (0, 0, 0, 0))
d = Scaled(tower)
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
tower.save("tools/art/original/sprites/themes/windmill/mill.png")

assert face.size == (130, 130) and tower.size == (70, 155)
subprocess.run([sys.executable, "tools/art/relight_sprites.py"], check=True)
