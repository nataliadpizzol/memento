"""Stacks a scene's frames into out/<Scene>.png and reports how much moves. python3 stitch.py Scene N
The intro room also gets the wedding photo laid into its frame, in the room's own colours."""
import sys
import numpy as np
from PIL import Image

name, n = sys.argv[1], int(sys.argv[2])
frames = [Image.open(f"out/frames/{name}_{f}.png").convert("RGB") for f in range(n)]
if name == "Room":
    photo = Image.open("../../../../assets/photos/full/f12.png").convert("RGB").resize((32, 32), Image.NEAREST)
    colours = [c for _, c in frames[0].getcolors(99999)]
    night = lambda c: (c[0] * 0.6, c[1] * 0.64, c[2] * 0.86)  # the photo seen by moonlight
    near = lambda c: min(colours, key=lambda k: sum((a - b) ** 2 for a, b in zip(k, c)))
    lit = Image.new("RGB", (32, 32))
    lit.putdata([near(night(photo.getpixel((x, y)))) for y in range(32) for x in range(32)])
    for f in frames:
        f.paste(lit, (384, 56))
# the renderer is not exact to the last bit: a pixel within 2 levels of frame 0 is frame 0's pixel, so nothing shimmers
base = np.asarray(frames[0]).astype(int)
for i in range(1, n):
    px = np.asarray(frames[i]).copy()
    same = np.abs(px.astype(int) - base).max(2) <= 2
    px[same] = base[same]
    frames[i] = Image.fromarray(px)
W, H = frames[0].size
sheet = Image.new("RGB", (W, H * n))
for i, f in enumerate(frames):
    sheet.paste(f, (0, H * i))
sheet.save(f"out/{name}.png")
moved = [float((np.asarray(frames[i]) != np.asarray(frames[(i + 1) % n])).any(2).mean()) for i in range(n)]
print(f"{name}: {n} frames, {100 * sum(moved) / n:.1f} % of the picture changes per frame (most {100 * max(moved):.1f} %)")
