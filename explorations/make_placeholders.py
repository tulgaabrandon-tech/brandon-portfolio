"""Abstract tonal placeholder images for art-direction samples only.

They stand in for real project photography so compositions can be judged.
They are not portfolio content and never enter the project library.
"""
from pathlib import Path
import random
from PIL import Image, ImageFilter

OUT = Path(__file__).parent / "placeholders"
SPECS = [  # name, w, h, two tones (top-left, bottom-right)
    ("land-a", 2400, 1600, (196, 188, 176), (92, 86, 80)),
    ("land-b", 2400, 1600, (58, 64, 70), (150, 156, 160)),
    ("wide", 2400, 1350, (226, 220, 210), (120, 112, 100)),
    ("port-a", 1600, 2000, (120, 104, 92), (212, 204, 194)),
    ("port-b", 1600, 2000, (36, 36, 38), (110, 108, 104)),
    ("sq-a", 1800, 1800, (170, 166, 158), (238, 234, 228)),
    ("sq-b", 1800, 1800, (80, 78, 74), (186, 180, 170)),
    ("tall", 1400, 2100, (204, 198, 190), (70, 68, 66)),
]


def make(name, w, h, a, b):
    small = Image.new("RGB", (64, int(64 * h / w)))
    px = small.load()
    sw, sh = small.size
    rnd = random.Random(name)
    cx, cy = rnd.uniform(0.2, 0.8), rnd.uniform(0.2, 0.8)
    for y in range(sh):
        for x in range(sw):
            t = min(1, ((x / sw - cx) ** 2 + (y / sh - cy) ** 2) ** 0.5 * 1.4)
            px[x, y] = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
    img = small.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(w / 60))
    noise = Image.effect_noise((w, h), 10).convert("RGB")
    img = Image.blend(img, noise, 0.04)
    img.save(OUT / f"{name}.jpg", quality=88)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for s in SPECS:
        make(*s)
    print("ok")
