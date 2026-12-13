"""Generates the checkpoint lantern and its chime: objects/checkpoint/lantern.png (two 14x30 frames side by side,
unlit then lit, base on the bottom row, shown at 2x) and audios/chime.wav (the sound of lighting one).
The lit frame uses the same gold as the platform frame, so it reads as one of Otto's own things.
Run from the project root: python3 tools/art/make_lantern.py"""
import math
import os
import struct
import wave
from PIL import Image, ImageDraw

W, H = 14, 30
INK, IRON, IRON_L = "#2a1a22", "#4a3a52", "#7a6a8a"
GOLD, GLOW, FLAME = "#ffd27a", "#fff1c4", "#ff9a3c"


def lantern(lit):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = W // 2
    d.rectangle([cx - 4, H - 2, cx + 3, H - 1], fill=IRON, outline=INK)  # foot
    d.rectangle([cx - 1, 14, cx, H - 3], fill=IRON)  # post
    d.line([cx, 14, cx, H - 3], fill=IRON_L)
    d.polygon([(cx - 5, 3), (cx - 1, 0), (cx, 0), (cx + 4, 3)], fill=IRON, outline=INK)  # roof
    d.rectangle([cx - 5, 3, cx + 4, 13], fill=INK)  # frame
    glass = GOLD if lit else "#6a6490"  # unlit still shows against the night levels
    d.rectangle([cx - 4, 4, cx + 3, 12], fill=glass)
    d.line([cx - 1, 4, cx - 1, 12], fill=INK)  # glazing bars
    d.line([cx - 4, 8, cx + 3, 8], fill=INK)
    if lit:
        d.rectangle([cx - 3, 5, cx - 2, 7], fill=GLOW)  # light on the panes
        d.rectangle([cx, 9, cx + 2, 11], fill=FLAME)
        d.point((cx + 1, 9), fill=GLOW)
    else:
        d.point((cx - 3, 5), fill="#a8a2cc")  # a cold glint
    d.rectangle([cx - 5, 13, cx + 4, 14], fill=IRON, outline=INK)  # base of the lamp
    return im


sheet = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0))
sheet.paste(lantern(False), (0, 0))
sheet.paste(lantern(True), (W, 0))
os.makedirs("objects/checkpoint", exist_ok=True)
sheet.save("objects/checkpoint/lantern.png")

# Two soft bell notes, a fifth apart, each fading out.
RATE = 44100
samples = []
for i in range(int(RATE * 0.7)):
    t = i / RATE
    v = 0.0
    for start, freq in ((0.0, 880.0), (0.12, 1318.5)):
        if t >= start:
            u = t - start
            v += math.exp(-u * 6) * (math.sin(2 * math.pi * freq * u) + 0.3 * math.sin(2 * math.pi * freq * 2 * u))
    samples.append(int(max(-1.0, min(1.0, v * 0.35)) * 32767))
with wave.open("assets/audio/chime.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", s) for s in samples))
print("wrote objects/checkpoint/lantern.png and audios/chime.wav")
