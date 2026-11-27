"""Билет «ГОВНОЛОТО» (130x66) и стираемый слой (92x32) в духе первой версии: неон, кривые края, штриховка, кляксы. python tools/paint/scratch_paint.py [--export]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import gross_paint as gp

INK = (10, 8, 14)
rng = np.random.default_rng(77)


def ticket():
    W, H = 130, 66
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=5, fill=INK)
    d.rounded_rectangle([2, 2, W - 3, H - 3], radius=4, fill=(255, 40, 160))
    for y in range(3, H - 3, 2):
        d.line([(3, y), (W - 4, y)], fill=(170, 20, 105))
    d.rounded_rectangle([5, 5, W - 6, H - 6], radius=3, fill=(238, 224, 176))
    for y in range(6, H - 6, 2):
        d.line([(6, y), (W - 7, y)], fill=(224, 208, 156))
    for x in range(8, W - 8, 9):
        for yy in (1, H - 3):
            d.ellipse([x, yy, x + 3, yy + 2], fill=INK)
    d.rectangle([17, 21, 17 + 96, 21 + 36], fill=INK)
    d.rectangle([18, 22, 18 + 94, 22 + 34], fill=(18, 12, 26))
    for i in range(14):
        x = 8 + i * 9
        d.polygon([(x, 6), (x + 2, 11), (x + 4, 6)], fill=(60, 200, 40))
    for (x, y, r) in ((10, 58, 6), (118, 12, 5)):
        gp.splat  # noqa
        d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=INK)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(176, 196, 38))
        d.ellipse([x - r * 0.5, y - r * 0.5, x, y], fill=(255, 140, 20))
    d.polygon([(100, 54), (108, 54), (104, 61)], fill=(110, 64, 28))
    for (x, y) in ((22, 14), (110, 58), (60, 61)):
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 235, 20), outline=INK)
    return im


def foil():
    W, H = 92, 32
    im = Image.new("RGBA", (W, H), (150, 154, 166, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 2):
        d.line([(0, y), (W, y)], fill=(188, 192, 206))
    for i in range(70):
        x, y = int(rng.integers(0, W)), int(rng.integers(0, H))
        d.point((x, y), fill=(110, 114, 128))
    for i, (x, y) in enumerate(((10, 6), (30, 20), (52, 9), (72, 22), (84, 7))):
        d.ellipse([x - 3, y - 3, x + 3, y + 3], outline=(240, 240, 250))
        d.point((x, y), fill=(255, 255, 255))
    d.line([(4, 26), (88, 4)], fill=(120, 124, 140), width=1)
    d.rectangle([0, 0, W - 1, H - 1], outline=(70, 72, 86))
    return im


if __name__ == "__main__":
    t, f = ticket(), foil()
    t.resize((t.width * 4, t.height * 4), Image.NEAREST).save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "scratch.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "ui")
        t.save(os.path.join(d, "ticket_big.png"))
        f.save(os.path.join(d, "ticket_foil.png"))
        print("ok")
