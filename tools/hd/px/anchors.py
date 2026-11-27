import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw

import fx_heroes as fh


def grid(hero, view, out, crop=None):
    paths, _ = fh.cells(hero)
    r, _ = fh.build(paths[view])
    im = Image.fromarray((r.img * 255).astype(np.uint8), "RGBA")
    bg = Image.new("RGBA", im.size, (70, 70, 70, 255))
    bg.alpha_composite(im)
    d = ImageDraw.Draw(bg)
    for g in range(0, 768, 64):
        d.line([(g, 0), (g, 768)], fill=(255, 255, 0, 90))
        d.line([(0, g), (768, g)], fill=(255, 255, 0, 90))
        d.text((g + 2, 2), str(g), fill=(255, 255, 0, 255))
        d.text((2, g + 2), str(g), fill=(255, 255, 0, 255))
    if crop:
        bg = bg.crop(crop)
    bg.save(out)


if __name__ == "__main__":
    grid(sys.argv[1], sys.argv[2], sys.argv[3])
