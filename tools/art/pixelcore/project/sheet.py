"""Contact sheet for looking: python3 sheet.py out.png Scene [Scene ...] — each scene at 2x, wrapped so its
seam runs down the centre of its cell."""
import sys
from PIL import Image

names = sys.argv[2:]
sheet = Image.new("RGB", (1152 * 2, 648 * ((len(names) + 1) // 2)))
for i, n in enumerate(names):
    im = Image.open(f"out/{n}.png").convert("RGB").crop((0, 0, 576, 324))
    two = Image.new("RGB", (1152, 324))
    two.paste(im, (0, 0)); two.paste(im, (576, 0))
    sheet.paste(two.crop((288, 0, 864, 324)).resize((1152, 648), Image.NEAREST), (1152 * (i % 2), 648 * (i // 2)))
    px = im.load()
    d = lambda a, b: sum(sum(abs(p - q) for p, q in zip(px[a, y], px[b, y])) for y in range(324))
    inner = sorted(d(x, x + 1) for x in range(575))[287]
    print(n, len(im.getcolors(99999)), "colours; seam", d(575, 0), "vs typical column step", inner)
sheet.save(sys.argv[1])
