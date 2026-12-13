"""Puts the terrain tilesets on the game's 2x pixel grid: every 16x16 tile becomes 8x8 art pixels, each shown
as a 2x2 block, so tiles keep their size and the levels their geometry. Each 2x2 block takes its most common
colour (ties go to the one nearest the block's average), so the palette stays the tileset's own.
Originals are kept once under tools/art/original/tiles2x/ and always read from there.
Run from the project root: python3 tools/art/chunk_tilesets.py [--sheet out.png]"""
import os, shutil, sys
import numpy as np
from PIL import Image

FILES = [f"themes/{d.lower()}/tileset.png" for d in "Beach Fair Hollow Station Windmill Cabin Home Birth Anniversary Hospital".split()] + [
    "assets/third_party/jungle/jungle tileset/jungle tileset.png", "assets/tilesets/snowy.png",
    # the breakable blocks in levels 9-11 and the tutorial come from these
    "assets/third_party/sunny_land/Sunny-land-assets-files/code/sunny-land/assets/environment/tileset.png",
    "assets/third_party/sunny_land/Sunny-land-assets-files/PNG/environment/layers/tileset.png"]


def chunk(im):
    a = np.array(im.convert("RGBA"))
    h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
    out = np.zeros_like(a)
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            px = a[y:y + 2, x:x + 2].reshape(4, 4)
            solid = px[px[:, 3] > 127]
            if len(solid) < 2:  # mostly empty: stays empty, so silhouettes do not grow
                continue
            cols, n = np.unique(solid[:, :3], axis=0, return_counts=True)
            best = cols[n == n.max()]
            c = best[((best - solid[:, :3].mean(0)) ** 2).sum(1).argmin()]
            out[y:y + 2, x:x + 2] = (*c, 255)
    return Image.fromarray(out)


if __name__ == "__main__":
    pairs = []
    for f in FILES:
        bak = f"tools/art/original/tiles2x/{f}"
        if not os.path.exists(bak):
            os.makedirs(os.path.dirname(bak), exist_ok=True)
            shutil.copy(f, bak)
        src = Image.open(bak)
        new = chunk(src)
        b = np.array(new)
        assert (b[0::2, 0::2] == b[1::2, 1::2]).all() and new.size == src.size  # every art pixel is a 2x2 block
        new.save(f)
        pairs.append((src.convert("RGBA"), new))
        print(f, src.size, "->", len(new.getcolors(99999)), "colours")
    if "--sheet" in sys.argv:  # before | after of each tileset's top-left corner, at 3x
        sheet = Image.new("RGB", (192 * 3 * 2, 96 * 3 * len(pairs)), (90, 90, 110))
        for i, pr in enumerate(pairs):
            for j, im in enumerate(pr):
                c = im.crop((0, 0, 192, 96)).resize((576, 288), Image.NEAREST)
                sheet.paste(c, (576 * j, 288 * i), c)
        sheet.save(sys.argv[sys.argv.index("--sheet") + 1])
