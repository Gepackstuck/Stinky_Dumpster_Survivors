#!/usr/bin/env python3
import math
import random

from PIL import Image, ImageDraw

W, H, K = 96, 64, 4
INK, BLOOD, ACID, HOT, WHITE, VEIN = (12, 0, 8, 255), (150, 0, 22, 255), (210, 255, 20, 255), (255, 240, 60, 255), (240, 240, 225, 255), (190, 16, 30, 255)
rng = random.Random(41)


def wobble(points, amount):
    out = []
    for i, (x, y) in enumerate(points):
        nx, ny = points[(i + 1) % len(points)]
        for step in range(4):
            t = step / 4.0
            out.append(((x + (nx - x) * t + rng.uniform(-amount, amount)) * K, (y + (ny - y) * t + rng.uniform(-amount, amount)) * K))
    return out


def arrow():
    image = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    shape = [(6, 21), (50, 18), (47, 3), (92, 31), (49, 61), (51, 45), (8, 47), (17, 34)]
    outer = wobble(shape, 1.4)
    draw.polygon(outer, fill=ACID)
    draw.line(outer + [outer[0]], fill=INK, width=4 * K, joint="curve")
    inner = wobble([(18, 27), (55, 25), (55, 15), (80, 31), (56, 49), (57, 39), (20, 40), (25, 34)], 1.0)
    draw.polygon(inner, fill=HOT)
    for x, y, long in ((14, 46, 11), (30, 46, 7), (52, 56, 6), (66, 50, 9)):
        draw.line([(x * K, y * K), ((x + 1) * K, (y + long) * K)], fill=INK, width=6 * K)
        draw.line([(x * K, y * K), ((x + 1) * K, (y + long) * K)], fill=BLOOD, width=3 * K)
        draw.ellipse([(x - 2) * K, (y + long - 2) * K, (x + 4) * K, (y + long + 3) * K], fill=BLOOD, outline=INK, width=K)
    for cx, cy, r in ((37, 32, 9), (62, 31, 6)):
        draw.ellipse([(cx - r) * K, (cy - r) * K, (cx + r) * K, (cy + r) * K], fill=WHITE, outline=INK, width=2 * K)
        for turn in range(5):
            a = turn * 1.3 + 0.4
            draw.line([((cx + math.cos(a) * r * 0.9) * K, (cy + math.sin(a) * r * 0.9) * K), ((cx + math.cos(a) * r * 0.45) * K, (cy + math.sin(a) * r * 0.45) * K)], fill=VEIN, width=K)
        draw.ellipse([(cx + 1) * K, (cy - r * 0.4) * K, (cx + r * 0.75 + 1) * K, (cy + r * 0.4) * K], fill=INK)
    small = image.resize((W * 2, H * 2), Image.NEAREST)
    small.save("assets/hd/ui/gate_arrow.png")


arrow()
