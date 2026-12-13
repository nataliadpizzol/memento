"""Relights the game's sprites to sit with the backgrounds: light from the top-left, coloured
outlines that are lighter on the lit side and darker in shade, and no square corners. Designs and sizes are kept.
The first run copies each sprite to tools/art/original/sprites/; every run starts again from that copy.
Run from the project root: python3 tools/art/relight_sprites.py [--sheet out.png]"""
import os
import shutil
import sys
import numpy as np
from PIL import Image

PROPS = ["objects/prefab/platform.png"] + [f"themes/{d.lower()}/platform.png" for d in "Anniversary Beach Birth Cabin Chapel Fair Hollow Home Hospital Station Windmill".split()] + [
    "objects/checkpoint/lantern.png", "themes/home/nail.png", "themes/home/nailgun.png", "hazards/shots/snow_cannon.png", "hazards/shots/snowball.png",
    "themes/station/clock.png", "themes/station/hand.png", "themes/station/rack.png", "themes/windmill/mill.png", "themes/windmill/sail.png"]
STRIPS = ["themes/beach/urchins.png", "themes/chapel/icicles.png", "themes/home/nails.png", "themes/station/luggage.png", "themes/windmill/harrow.png", "themes/windmill/sacks.png"] + [
    f"themes/{d.lower()}/spikes.png" for d in "Anniversary Birth Cabin Hospital".split()]
FIGURES = [f"actors/mary/level_{n}.png" for n in list(range(3, 13)) + ["12_face"]] + ["themes/hollow/bat.png", "themes/hollow/ghost.png"]


def to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(c @ np.array([[0.4122214708, 0.2119034982, 0.0883024619], [0.5363325363, 0.6806995451, 0.2817188376], [0.0514459929, 0.1073969566, 0.6299787005]]))
    return lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371], [0.7936177850, -2.4285922050, 0.7827717662], [-0.0040720468, 0.4505937099, -0.8086757660]])


def to_rgb(lab):
    lms = (lab @ np.array([[1.0, 1.0, 1.0], [0.3963377774, -0.1055613458, -0.0894841775], [0.2158037573, -0.0638541728, -1.2914855480]])) ** 3
    c = lms @ np.array([[4.0767416621, -1.2684380046, -0.0041960863], [-3.3077115913, 2.6097574011, -0.7034186147], [0.2309699292, -0.3413193965, 1.7076147010]])
    c = np.clip(c, 0, 1)
    return np.round(255 * np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055))


WARM, COOL = np.array([0.0, 0.004, 0.022]), np.array([0.0, 0.008, -0.026])  # lights lean yellow, shadows blue-violet


def shift(lab, steps):
    """Lighter (steps > 0) or darker by ramp steps, with the hue shift a hand-made ramp has."""
    return lab + np.array([0.07 * steps, 0, 0]) + (WARM if steps > 0 else COOL) * abs(steps)


def relight(path, kind):
    im = np.asarray(Image.open(path).convert("RGBA")).copy()
    h, w = im.shape[:2]
    solid = im[..., 3] >= 128
    lab = to_lab(im[..., :3].astype(float))
    pad = np.pad(solid, 1)
    up, down, left, right = ~pad[:-2, 1:-1], ~pad[2:, 1:-1], ~pad[1:-1, :-2], ~pad[1:-1, 2:]  # is that neighbour empty
    edge = solid & (up | down | left | right)
    lit, shade = edge & (up | left) & ~(down | right), edge & (down | right) & ~(up | left)
    out = lab.copy()

    # the outline takes the colour of what it wraps: a dark line becomes a deep tone of the surface inside it
    for y, x in zip(*np.nonzero(edge)):
        inner = [(yy, xx) for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1), (y + 1, x + 1), (y - 1, x - 1), (y + 1, x - 1), (y - 1, x + 1))
                 if 0 <= yy < h and 0 <= xx < w and solid[yy, xx] and not edge[yy, xx]]
        line = lab[y, x, 0] < 0.36 and inner and max(lab[p][0] for p in inner) > lab[y, x, 0] + 0.12
        if line:
            base = lab[max(inner, key=lambda p: lab[p][0])]
            out[y, x] = shift(base, -1.6 if lit[y, x] else -3.2 if shade[y, x] else -2.4)
        elif lit[y, x]:
            out[y, x] = shift(lab[y, x], 0.7)
        elif shade[y, x]:
            out[y, x] = shift(lab[y, x], -1.0)

    if kind == "prop":  # one step of light inside the top-left edge, one of shade inside the bottom-right
        e = np.pad(edge, 1)
        inside = solid & ~edge
        rim_lit = inside & (e[:-2, 1:-1] & np.pad(lit, 1)[:-2, 1:-1] | e[1:-1, :-2] & np.pad(lit, 1)[1:-1, :-2])
        rim_shade = inside & (e[2:, 1:-1] & np.pad(shade, 1)[2:, 1:-1] | e[1:-1, 2:] & np.pad(shade, 1)[1:-1, 2:])
        out[rim_lit & ~rim_shade] = shift(lab[rim_lit & ~rim_shade], 0.5)
        out[rim_shade & ~rim_lit] = shift(lab[rim_shade & ~rim_lit], -0.7)
        if min(h, w) >= 12:  # a square corner is a ruled corner: take its one pixel off
            solid = solid & ~(edge & (up | down) & (left | right) & ((np.arange(h)[:, None] % (h - 1) == 0) & (np.arange(w)[None, :] % (w - 1) == 0)))

    res = im.copy()  # a sprite keeps its own colours: the play layer is meant to be the most saturated thing on screen
    changed = np.abs(out - lab).max(2) > 1e-6
    res[..., :3][changed] = to_rgb(out[changed])
    res[..., 3] = np.where(solid, 255, 0)
    res[~solid] = 0
    return Image.fromarray(res)


if __name__ == "__main__":
    pairs = []
    for kind, files in (("prop", PROPS), ("strip", STRIPS), ("figure", FIGURES)):
        for f in files:
            keep = os.path.join("tools/art/original/sprites", f)
            if not os.path.exists(keep):
                os.makedirs(os.path.dirname(keep), exist_ok=True)
                shutil.copy(f, keep)
            new = relight(keep, kind)
            new.save(f)
            pairs.append((Image.open(keep).convert("RGBA"), new))
    print("relit", len(pairs), "sprites")
    if "--sheet" in sys.argv:  # before above after, on a mid tone
        sh = Image.new("RGBA", (1560, 1400), (88, 94, 143, 255))
        x = y = 6
        row = 0
        for a, b in pairs:
            k = 4 if max(a.size) <= 60 else 2
            if x + a.width * k > 1554:
                x, y, row = 6, y + row + 10, 0
            for j, t in enumerate((a, b)):
                sh.alpha_composite(t.resize((t.width * k, t.height * k), Image.NEAREST), (x, y + j * (a.height * k + 3)))
            x += a.width * k + 10
            row = max(row, 2 * a.height * k + 3)
        sh.crop((0, 0, 1560, y + row + 6)).save(sys.argv[sys.argv.index("--sheet") + 1])
