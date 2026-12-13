"""Generates Mary as Otto remembers her in each level from the fair on: always from behind, because her face
is the one thing he can't recall. One picture per level, actors/mary/level_3.png .. level_12.png (24x27, feet on the
bottom row, shown at 2x: the same pixel size as Otto, and a little shorter than him), dressed for that memory
and ageing with the story. actors/mary/level_12_face.png is the one time she turns round: when Otto finally reaches
her at the end of the last level.
Run from the project root: python3 tools/art/make_mary.py"""
import os
from PIL import Image, ImageDraw

W, H, CX = 24, 27, 12
INK, SKIN, SKIN_D = "#2a1a22", "#f0c090", "#d89a70"
GINGER, WHITE = ("#d08850", "#a8643c"), ("#eef0f4", "#b8c0cc")


def mary(hair, dress, shade, skirt=21, wide=6, loose=False, shoes="#5a3420", sleeves=None, extra=None, under=None):
    """Back view. hair: (light, dark). dress/shade: colours. skirt: y of the hem. wide: half-width of the hem.
    loose: hair worn down instead of in her bun. under/extra: draw(d) before/after the figure."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if under:
        under(d)
    for x in (CX - 3, CX + 1):  # legs and shoes
        d.rectangle([x, min(skirt, H - 3), x + 1, H - 3], fill=SKIN_D)
        d.rectangle([x - 1, H - 2, x + 2, H - 2], fill=shoes)
        d.line([x - 1, H - 1, x + 2, H - 1], fill=INK)
    d.polygon([(CX - 4, 16), (CX + 3, 16), (CX + wide - 1, skirt), (CX - wide, skirt)], fill=dress, outline=INK)  # skirt
    d.line([CX + 1, 17, CX + wide - 3, skirt - 1], fill=shade)
    d.rectangle([CX - 4, 11, CX + 3, 16], fill=dress, outline=INK)  # back
    d.line([CX + 2, 12, CX + 2, 15], fill=shade)
    for x, out in ((CX - 5, CX - 6), (CX + 4, CX + 5)):  # arms at her sides
        d.line([x, 12, x, 17], fill=sleeves or SKIN)
        d.point((x, 18), fill=SKIN)
        d.line([out, 12, out, 18], fill=INK)
    d.rectangle([CX - 1, 10, CX, 11], fill=SKIN_D)  # neck
    d.rounded_rectangle([CX - 5, 2, CX + 4, 10], 2, fill=hair[0], outline=INK)  # the back of her head
    d.line([CX + 3, 4, CX + 3, 8], fill=hair[1])
    d.line([CX - 3, 7, CX + 1, 7], fill=hair[1])
    d.line([CX - 2, 4, CX - 1, 4], fill="#ffffff" if hair is WHITE else "#f0b070")
    if loose:  # down over her shoulders
        d.rectangle([CX - 5, 9, CX + 4, 14], fill=hair[0], outline=INK)
        d.line([CX - 4, 9, CX + 3, 9], fill=hair[0])
        for x in (CX - 2, CX + 1):
            d.line([x, 9, x, 13], fill=hair[1])
    else:  # her bun
        d.ellipse([CX - 2, -1, CX + 1, 3], fill=hair[0], outline=INK)
        d.point((CX, 1), fill=hair[1])
    if extra:
        extra(d)
    return im


def balloon(d):  # level 3, the fair
    d.line([CX + 5, 17, CX + 8, 8], fill=INK)
    d.ellipse([CX + 5, 0, CX + 11, 7], fill="#ff6a8a", outline=INK)
    d.point((CX + 7, 2), fill="#ffd0dc")
    d.line([CX - 2, 1, CX + 1, 1], fill="#ffd27a")  # ribbon in her bun


def witch(d):  # level 4, Halloween
    d.polygon([(CX - 1, -1), (CX, -1), (CX + 3, 4), (CX - 4, 4)], fill="#35205f", outline=INK)
    d.rectangle([CX - 7, 3, CX + 6, 5], fill="#35205f", outline=INK)
    d.line([CX - 4, 3, CX + 3, 3], fill="#e0701e")
    d.polygon([(CX - 5, 11), (CX + 4, 11), (CX + 6, 20), (CX - 7, 20)], fill="#4a2e6a", outline=INK)  # cape
    d.line([CX + 3, 12, CX + 4, 19], fill="#35205f")


def traveller(d):  # level 5, the station
    d.rectangle([CX - 5, 1, CX + 4, 3], fill="#7a2c3a", outline=INK)  # cloche hat
    d.rectangle([CX - 6, 3, CX + 5, 4], fill="#7a2c3a", outline=INK)
    d.rectangle([CX + 6, 19, CX + 11, 24], fill="#8a4f2e", outline=INK)  # her suitcase
    d.line([CX + 7, 17, CX + 10, 17], fill=INK)
    d.line([CX + 7, 17, CX + 7, 19], fill=INK)
    d.line([CX + 10, 17, CX + 10, 19], fill=INK)
    d.line([CX + 7, 21, CX + 10, 21], fill="#d9a441")


def sunhat(d):  # level 6, windmill hill
    d.ellipse([CX - 8, 2, CX + 7, 6], fill="#e8c878", outline=INK)
    d.rounded_rectangle([CX - 4, -1, CX + 3, 4], 2, fill="#e8c878", outline=INK)
    d.line([CX - 3, 3, CX + 2, 3], fill="#c2452e")
    for i, x in enumerate((CX + 6, CX + 8, CX + 7)):  # wildflowers in her hand
        d.line([CX + 5, 18, x, 14 + i % 2], fill="#3f6a34")
        d.point((x, 13 + i % 2), fill=("#ffd27a", "#ff6a8a", "#f4f8ff")[i])


def bride(d):  # level 7, the chapel
    d.polygon([(CX - 5, 3), (CX + 4, 3), (CX + 6, 21), (CX - 7, 21)], fill="#f4f8ffcc", outline="#b8c0cc")  # veil
    d.line([CX - 4, 3, CX + 3, 3], fill="#ffd27a")
    d.ellipse([CX - 10, 15, CX - 7, 18], fill="#ff8ab0", outline=INK)  # bouquet
    d.point((CX - 9, 16), fill="#f4f8ff")


def winter(d):  # level 8, the cabin
    d.rounded_rectangle([CX - 5, 1, CX + 4, 6], 2, fill="#f4f8ff", outline=INK)  # bobble hat
    d.line([CX - 4, 5, CX + 3, 5], fill="#c2452e")
    d.ellipse([CX - 2, -2, CX + 1, 1], fill="#c2452e", outline=INK)
    d.rectangle([CX - 5, 9, CX + 4, 11], fill="#3f7a6a", outline=INK)  # scarf
    d.rectangle([CX + 1, 11, CX + 3, 15], fill="#3f7a6a", outline=INK)
    d.ellipse([CX + 5, 16, CX + 8, 19], fill="#ffffff", outline=INK)  # a snowball, ready


def builder(d):  # level 9, the first house
    d.rectangle([CX - 5, 2, CX + 4, 4], fill="#c2452e", outline=INK)  # headscarf
    d.point([(CX - 3, 3), (CX, 3), (CX + 2, 3)], fill="#f4f8ff")
    d.line([CX - 2, 12, CX - 2, 15], fill="#3a5a9a")  # dungaree straps
    d.line([CX + 1, 12, CX + 1, 15], fill="#3a5a9a")
    d.line([CX + 5, 18, CX + 7, 8], fill="#8a5a34")  # paint roller
    d.rectangle([CX + 5, 5, CX + 10, 8], fill="#f4e2c0", outline=INK)


def mother(d):  # level 10, the night their daughter was born
    d.ellipse([CX - 10, 11, CX - 5, 16], fill="#f4b8cc", outline=INK)  # the bundle in her arms
    d.point((CX - 8, 13), fill="#fff6e6")
    d.point((CX - 7, 12), fill=SKIN)


def shawl(d):  # level 11, forty winters on
    d.polygon([(CX - 5, 10), (CX + 4, 10), (CX + 5, 14), (CX, 17), (CX - 6, 14)], fill="#6e4a78", outline=INK)
    for x in range(CX - 4, CX + 5, 3):
        d.point((x, 14 if abs(x - CX) > 2 else 15), fill="#ffd27a")


def patient(d):  # level 12, the hospital
    d.line([CX + 8, 3, CX + 8, H - 1], fill="#8a94a6")  # drip stand
    d.line([CX + 6, H - 1, CX + 10, H - 1], fill="#8a94a6")
    d.line([CX + 7, 3, CX + 10, 3], fill="#8a94a6")
    d.rectangle([CX + 9, 4, CX + 11, 8], fill="#dff4ff", outline=INK)
    d.line([CX + 9, 9, CX + 5, 16], fill="#b8c0cc")
    d.rectangle([CX - 4, 11, CX + 3, 13], fill="#b88aa8", outline=INK)  # the scarf from the bench, round her shoulders


def face(d):  # the very end: she turns round, and Otto remembers
    patient(d)
    d.rectangle([CX - 3, 11, CX + 2, 15], fill="#cfe6e0")  # the front of her gown, her hair now falling either side
    d.rectangle([CX - 1, 10, CX, 11], fill=SKIN)
    d.rectangle([CX - 4, 11, CX + 3, 12], fill="#b88aa8")  # scarf
    d.rectangle([CX - 4, 4, CX + 3, 9], fill=SKIN)  # her face
    d.line([CX - 4, 4, CX - 3, 4], fill=WHITE[0])  # fringe
    d.line([CX + 2, 4, CX + 3, 4], fill=WHITE[0])
    for x in (CX - 2, CX + 1):
        d.line([x, 5, x, 6], fill=INK)  # eyes
    d.point([(CX - 4, 7), (CX + 3, 7)], fill="#e88a8a")  # blush
    d.line([CX - 1, 8, CX, 8], fill="#a8483e")  # smile
    d.point([(CX - 2, 7), (CX + 1, 7)], fill="#a8483e")


LOOKS = {
    3: dict(hair=GINGER, dress="#3fa8a0", shade="#2a7a78", extra=balloon),
    4: dict(hair=GINGER, dress="#2a1a3a", shade="#1a1026", skirt=23, wide=7, shoes="#1a1026", extra=witch),
    5: dict(hair=GINGER, dress="#b88a5a", shade="#8a6238", skirt=23, wide=5, sleeves="#b88a5a", extra=traveller),
    6: dict(hair=GINGER, dress="#c2562e", shade="#8a3a1e", extra=sunhat),
    7: dict(hair=GINGER, dress="#ffffff", shade="#cfd6ea", skirt=25, wide=9, shoes="#ffffff", sleeves="#ffffff", extra=bride),
    8: dict(hair=GINGER, dress="#c2452e", shade="#8a2e22", skirt=22, wide=6, shoes="#3a2a2e", sleeves="#c2452e", extra=winter),
    9: dict(hair=GINGER, dress="#4a72b8", shade="#3a5a9a", skirt=25, wide=5, sleeves="#f4f8ff", extra=builder),
    10: dict(hair=GINGER, dress="#b8d8f4", shade="#8ab0d8", skirt=24, wide=7, loose=True, shoes="#f4b8cc", sleeves="#b8d8f4", extra=mother),
    11: dict(hair=WHITE, dress="#c2456a", shade="#8a2e4a", skirt=23, wide=7, sleeves="#c2456a", extra=shawl),
    12: dict(hair=WHITE, dress="#cfe6e0", shade="#9cc0b8", skirt=24, wide=6, loose=True, shoes="#eef0f4", extra=patient),
}
os.makedirs("actors/mary", exist_ok=True)
for level, look in LOOKS.items():
    mary(**look).save("actors/mary/level_%d.png" % level)
mary(**{**LOOKS[12], "extra": face}).save("actors/mary/level_12_face.png")
print("wrote actors/mary/level_3.png .. level_12.png and level_12_face.png")
