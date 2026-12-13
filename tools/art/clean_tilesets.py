"""Cleans the fuzzy terrain tilesets (pixel-art rules: clustered same-colour pixels, a small fixed palette,
hard silhouettes, light from the top-left). Works per 16x16 cell so tiles still join up.
Originals are kept once as tools/art/original/<Level>_tileset_original.png.
Run from the project root: python3 tools/art/clean_tilesets.py"""
import os
import shutil
import numpy as np
from PIL import Image

LEVELS = ["themes/beach", "themes/fair", "themes/hollow", "themes/station", "themes/windmill"]
T, K = 16, 4  # tile size, colours kept per tileset


def neighbours(p):  # p is padded by 1; yields the 8 shifted views
    h, w = p.shape[0] - 2, p.shape[1] - 2
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            if (dy, dx) != (1, 1):
                yield p[dy:dy + h, dx:dx + w]


def clean_mask(m):
    for _ in range(3):  # shave spiky fuzz, fill pin-holes
        n = sum(v.astype(int) for v in neighbours(np.pad(m, 1, mode="edge")))
        m = np.where(m, n >= 5, n >= 5)
    return m


def kmeans(px, k, iters=12):
    c = px[np.linspace(0, len(px) - 1, k).astype(int)].astype(float)
    for _ in range(iters):
        lab = ((px[:, None, :] - c[None]) ** 2).sum(2).argmin(1)
        for i in range(k):
            if (lab == i).any():
                c[i] = px[lab == i].mean(0)
    return c[np.argsort(c.sum(1))]  # dark -> light


def mode_filter(idx, m, k):
    """Each pixel takes the most common palette index in its 3x3 (itself counts double)."""
    h, w = idx.shape
    p, pm = np.pad(idx, 1, mode="edge"), np.pad(m, 1, mode="edge")
    votes = np.zeros((h, w, k), int)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            wt = 2 if (dy, dx) == (1, 1) else 1
            v, ok = p[dy:dy + h, dx:dx + w], pm[dy:dy + h, dx:dx + w]
            for i in range(k):
                votes[..., i] += wt * ((v == i) & ok)
    return votes.argmax(2)


def clean(path):
    im = np.array(Image.open(path).convert("RGBA"))
    solid = im[..., 3] > 0
    pal = kmeans(im[solid][:, :3], K)
    out = np.zeros_like(im)
    for y in range(0, im.shape[0], T):
        for x in range(0, im.shape[1], T):
            cell, m = im[y:y + T, x:x + T], solid[y:y + T, x:x + T]
            if not m.any():
                continue
            m = clean_mask(m)
            idx = ((cell[..., None, :3] - pal[None, None]) ** 2).sum(3).argmin(2)
            for _ in range(3):
                idx = mode_filter(idx, m, K)
            # selective outline: edges facing down/right take the darkest colour (light is top-left)
            p = np.pad(m, 1, mode="edge")
            edge = m & (~p[2:, 1:-1] | ~p[1:-1, 2:])
            idx = np.where(edge, 0, idx)
            rgb = pal[idx].round().astype(np.uint8)
            o = out[y:y + T, x:x + T]
            o[..., :3] = np.where(m[..., None], rgb, 0)
            o[..., 3] = np.where(m, 255, 0)
    return Image.fromarray(out)


if __name__ == "__main__":
    for lvl in LEVELS:
        src = f"{lvl}/tileset.png"
        bak = f"tools/art/original/{os.path.basename(lvl).title()}_tileset_original.png"
        if not os.path.exists(bak):
            shutil.copy(src, bak)
        clean(bak).save(src)
        print(lvl, "cleaned")
