import os
import random

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
SOURCE = os.path.join(ROOT, "assets", "hd", "sprites", "arena_wire.png")
TARGET = os.path.join(ROOT, "assets", "hd", "sprites", "arena_fence.png")
CELL_W = 48
STRIP_H = 16
FENCE_H = 40
ELECTRIC_FIRST = 6
FIRE_FIRST = 8
OUTLINE = (18, 10, 14, 255)
WOOD = [(112, 70, 42, 255), (96, 66, 58, 255), (130, 84, 40, 255)]
RUST = (190, 96, 36, 255)
SHINE = (178, 128, 84, 255)


def post(draw, rng, burnt):
    base = (52, 34, 30, 255) if burnt else rng.choice(WOOD)
    lean = rng.choice([-1, 0, 1])
    top = rng.randint(1, 4)
    shape = [(1 + lean, top + 2), (4 + lean, top), (7 + lean, top + 3), (7, FENCE_H - 1), (1, FENCE_H - 1)]
    draw.polygon(shape, fill=base, outline=OUTLINE)
    draw.line([(3 + lean, top + 4), (3, FENCE_H - 4)], fill=SHINE)
    for _ in range(4):
        y = rng.randint(top + 5, FENCE_H - 4)
        draw.line([(4, y), (6, y + rng.randint(0, 2))], fill=OUTLINE if rng.random() < 0.6 else RUST)
    for y in (13, 28):
        draw.rectangle([0, y, 8, y + 2], fill=(86, 82, 96, 255), outline=OUTLINE)


def main():
    wire = Image.open(SOURCE).convert("RGBA")
    cells = wire.width // CELL_W
    sheet = Image.new("RGBA", (wire.width, FENCE_H), (0, 0, 0, 0))
    for index in range(cells):
        strip = wire.crop((index * CELL_W, 0, (index + 1) * CELL_W, STRIP_H))
        rng = random.Random(100 + (index // 2 if index >= ELECTRIC_FIRST else index))
        cell = Image.new("RGBA", (CELL_W, FENCE_H), (0, 0, 0, 0))
        if index >= FIRE_FIRST:
            upper = strip.crop((0, 4, CELL_W, 12)).resize((CELL_W, 6), Image.NEAREST)
            cell.alpha_composite(upper, (0, 8))
            cell.alpha_composite(strip, (0, FENCE_H - STRIP_H))
        else:
            cell.alpha_composite(strip, (0, 6))
            cell.alpha_composite(strip.transpose(Image.FLIP_LEFT_RIGHT), (0, 21))
        post(ImageDraw.Draw(cell), rng, index >= FIRE_FIRST)
        sheet.alpha_composite(cell, (index * CELL_W, 0))
    sheet.save(TARGET)


if __name__ == "__main__":
    main()
