#!/usr/bin/env python3
import random

from PIL import Image, ImageDraw

INK = (22, 10, 12, 255)
PAPER, STAIN = (216, 198, 154, 255), (168, 136, 92, 255)
WOOD, GRAIN, LIGHT = (128, 82, 42, 255), (84, 50, 26, 255), (164, 112, 62, 255)
GOLD, GOLD_GRAIN, GOLD_LIGHT = (232, 192, 58, 255), (170, 122, 30, 255), (255, 232, 120, 255)
TAPE, TAPE_DARK = (226, 212, 160, 255), (184, 166, 116, 255)
NAIL, SHINE, BLOOD = (60, 58, 62, 255), (190, 188, 180, 255), (140, 20, 28, 255)
rng = random.Random(29)
OUT = "assets/hd/ui/shelf/%s.png"


def rough(width, height, fill, bite):
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    points = []
    for x in range(0, width, 4):
        points.append((x, rng.randint(0, bite)))
    for y in range(0, height, 4):
        points.append((width - 1 - rng.randint(0, bite), y))
    for x in range(width - 1, -1, -4):
        points.append((x, height - 1 - rng.randint(0, bite)))
    for y in range(height - 1, -1, -4):
        points.append((rng.randint(0, bite), y))
    draw.polygon(points, fill=fill, outline=INK)
    return image, draw


def speckle(image, color, count, margin=2):
    for _ in range(count):
        x, y = rng.randint(margin, image.width - 1 - margin), rng.randint(margin, image.height - 1 - margin)
        if image.getpixel((x, y))[3]:
            image.putpixel((x, y), color)


def card():
    image, draw = rough(96, 96, PAPER, 1)
    speckle(image, STAIN, 170, 3)
    for cx, cy, r in ((83, 84, 7), (6, 70, 4)):
        draw.arc([cx - r, cy - r, cx + r, cy + r], 20, 320, fill=STAIN)
    for x, y in ((5, 5), (90, 5)):
        draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=BLOOD, outline=INK)
        image.putpixel((x - 1, y - 1), SHINE)
    image.save(OUT % "card")


def plank(name, body, grain, light):
    image, draw = rough(64, 20, body, 1)
    draw.line([(3, 3), (60, 3)], fill=light)
    for y in (7, 11, 15):
        x = rng.randint(3, 9)
        while x < 58:
            long = rng.randint(5, 16)
            draw.line([(x, y + rng.randint(-1, 1)), (min(x + long, 60), y)], fill=grain)
            x += long + rng.randint(3, 9)
    for x in (4, 59):
        draw.rectangle([x - 1, 9, x + 1, 11], fill=NAIL, outline=INK)
        image.putpixel((x - 1, 9), SHINE)
    image.save(OUT % name)


def tape():
    image, draw = rough(64, 14, TAPE, 2)
    speckle(image, TAPE_DARK, 60, 3)
    image.save(OUT % "tape")


card()
plank("plank", WOOD, GRAIN, LIGHT)
plank("plank_lit", GOLD, GOLD_GRAIN, GOLD_LIGHT)
tape()


def arrow(name, body, grain, light, flipped):
    image, draw = rough(20, 20, body, 1)
    draw.line([(3, 3), (16, 3)], fill=light)
    draw.line([(4, 15), (11, 15)], fill=grain)
    draw.polygon([(6, 4), (15, 10), (6, 16), (8, 10)], fill=PAPER, outline=INK)
    draw.line([(7, 6), (12, 9)], fill=SHINE)
    if flipped:
        image = image.transpose(Image.FLIP_LEFT_RIGHT)
    image.save(OUT % name)


arrow("arrow_r", WOOD, GRAIN, LIGHT, False)
arrow("arrow_l", WOOD, GRAIN, LIGHT, True)
arrow("arrow_r_lit", GOLD, GOLD_GRAIN, GOLD_LIGHT, False)
arrow("arrow_l_lit", GOLD, GOLD_GRAIN, GOLD_LIGHT, True)
