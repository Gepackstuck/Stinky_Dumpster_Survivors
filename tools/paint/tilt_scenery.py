import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
OUT = os.path.join(ROOT, "assets", "hd", "tilt")
SIZE = 512
CELL = (64, 96)
BODY = (0, 0, 0, 255)
RIM = (255, 0, 0, 255)
EYE = (0, 255, 0, 255)


def height_map(rng):
    height = Image.new("L", (SIZE, SIZE), 128)
    pen = ImageDraw.Draw(height)

    def wrap(draw):
        for dx in (-SIZE, 0, SIZE):
            for dy in (-SIZE, 0, SIZE):
                draw(dx, dy)

    for _ in range(70):
        x, y, w, h = rng.randrange(SIZE), rng.randrange(SIZE), rng.randrange(30, 90), rng.randrange(24, 70)
        level = rng.randrange(112, 160)
        points = [(x + rng.randrange(-8, 8), y + rng.randrange(-8, 8)), (x + w, y + rng.randrange(-8, 8)), (x + w + rng.randrange(-8, 8), y + h), (x + rng.randrange(-8, 8), y + h + rng.randrange(-8, 8))]
        wrap(lambda dx, dy: pen.polygon([(px + dx, py + dy) for px, py in points], fill=level, outline=70))
    for _ in range(46):
        points = [(rng.randrange(SIZE), rng.randrange(SIZE))]
        for _ in range(rng.randrange(3, 9)):
            points.append((points[-1][0] + rng.randrange(-34, 35), points[-1][1] + rng.randrange(-34, 35)))
        wrap(lambda dx, dy: pen.line([(px + dx, py + dy) for px, py in points], fill=52, width=rng.choice([2, 2, 3])))
    for _ in range(900):
        x, y, r = rng.randrange(SIZE), rng.randrange(SIZE), rng.choice([1, 1, 2, 2, 3, 4])
        level = rng.randrange(150, 218)
        wrap(lambda dx, dy: pen.ellipse([x - r + dx, y - r + dy, x + r + dx, y + r + dy], fill=level))
    wet = Image.new("L", (SIZE, SIZE), 0)
    water = ImageDraw.Draw(wet)
    for _ in range(11):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        for _ in range(7):
            ox, oy, r = rng.randrange(-30, 30), rng.randrange(-20, 20), rng.randrange(8, 26)
            for dx in (-SIZE, 0, SIZE):
                for dy in (-SIZE, 0, SIZE):
                    water.ellipse([x + ox - r + dx, y + oy - r * 0.7 + dy, x + ox + r + dx, y + oy + r * 0.7 + dy], fill=255)
                    pen.ellipse([x + ox - r + dx, y + oy - r * 0.7 + dy, x + ox + r + dx, y + oy + r * 0.7 + dy], fill=96)
    return height.filter(ImageFilter.GaussianBlur(0.7)), wet.filter(ImageFilter.GaussianBlur(2.5))


def relief(rng):
    height, wet = height_map(rng)
    h = height.load()
    normal = Image.new("RGBA", (SIZE, SIZE))
    n = normal.load()
    w = wet.load()
    for y in range(SIZE):
        for x in range(SIZE):
            dx = (h[(x + 1) % SIZE, y] - h[(x - 1) % SIZE, y]) / 255.0
            dy = (h[x, (y + 1) % SIZE] - h[x, (y - 1) % SIZE]) / 255.0
            vx, vy, vz = -dx * 3.2, dy * 3.2, 1.0
            length = math.sqrt(vx * vx + vy * vy + vz * vz)
            n[x, y] = (int((vx / length * 0.5 + 0.5) * 255), int((vy / length * 0.5 + 0.5) * 255), h[x, y], w[x, y])
    normal.save(os.path.join(OUT, "floor_relief.png"))


def dapple(rng):
    image = Image.new("L", (SIZE, SIZE), 0)
    pen = ImageDraw.Draw(image)
    for _ in range(90):
        x, y, r = rng.randrange(SIZE), rng.randrange(SIZE), rng.randrange(8, 44)
        for dx in (-SIZE, 0, SIZE):
            for dy in (-SIZE, 0, SIZE):
                pen.ellipse([x - r + dx, y - r * 0.6 + dy, x + r + dx, y + r * 0.6 + dy], fill=rng.randrange(120, 255))
    image.filter(ImageFilter.GaussianBlur(5)).save(os.path.join(OUT, "floor_dapple.png"))


def jagged(rng, points, spread):
    out = []
    for i in range(len(points)):
        a, b = points[i], points[(i + 1) % len(points)]
        out.append(a)
        for t in (0.33, 0.66):
            out.append((a[0] + (b[0] - a[0]) * t + rng.uniform(-spread, spread), a[1] + (b[1] - a[1]) * t + rng.uniform(-spread, spread)))
    return out


def dead_tree(pen, rng):
    def branch(x, y, angle, length, width):
        ex, ey = x + math.cos(angle) * length, y - math.sin(angle) * length
        pen.line([(x, y), (ex, ey)], fill=BODY, width=max(int(width), 1))
        if length > 9:
            for turn in (rng.uniform(0.35, 0.9), -rng.uniform(0.35, 0.9)):
                branch(ex, ey, angle + turn, length * rng.uniform(0.6, 0.76), width * 0.62)
    branch(32, 95, math.pi / 2 + rng.uniform(-0.15, 0.15), 34, 9)


def trash_heap(pen, rng):
    pen.polygon(jagged(rng, [(2, 95), (10, 66), (22, 70), (30, 44), (42, 58), (52, 52), (62, 95)], 5), fill=BODY)
    for _ in range(7):
        x, y = rng.randrange(8, 52), rng.randrange(40, 80)
        pen.rectangle([x, y, x + rng.randrange(4, 12), y + rng.randrange(4, 12)], fill=BODY)
    pen.line([(30, 46), (24, 24)], fill=BODY, width=3)
    pen.ellipse([19, 16, 29, 26], outline=BODY, width=3)


def spikes(pen, rng):
    for i in range(9):
        x = 4 + i * 7 + rng.randrange(-3, 3)
        tip = rng.randrange(28, 70)
        pen.polygon([(x - 3, 95), (x + rng.randrange(-6, 7), tip), (x + 4, 95)], fill=BODY)


def pipes(pen, rng):
    for x in (14, 34, 50):
        top = rng.randrange(8, 52)
        pen.rectangle([x - 3, top, x + 3, 95], fill=BODY)
        side = rng.choice([-1, 1])
        pen.rectangle([min(x, x + side * 14), top, max(x, x + side * 14), top + 7], fill=BODY)
        pen.rectangle([x - 5, top + 20, x + 5, top + 24], fill=BODY)


def totem(pen, rng):
    pen.rectangle([29, 28, 35, 95], fill=BODY)
    pen.rectangle([16, 44, 48, 49], fill=BODY)
    pen.rounded_rectangle([18, 8, 46, 32], 5, fill=BODY)
    pen.line([(24, 9), (14, 0)], fill=BODY, width=3)
    pen.line([(40, 9), (50, 1)], fill=BODY, width=3)
    for x in (19, 45):
        pen.line([(x, 49), (x, 64)], fill=BODY, width=1)
        pen.ellipse([x - 4, 62, x + 4, 72], fill=BODY)
    pen.ellipse([23, 16, 29, 22], fill=EYE)
    pen.ellipse([36, 15, 40, 19], fill=EYE)


def mushrooms(pen, rng):
    for x, top, wide in ((18, 40, 17), (42, 22, 21), (52, 62, 11)):
        pen.polygon([(x - 4, 95), (x - 2, top + 8), (x + 3, top + 8), (x + 6, 95)], fill=BODY)
        pen.chord([x - wide, top - 10, x + wide, top + 22], 180, 360, fill=BODY)
        for i in range(x - wide + 3, x + wide - 2, 6):
            pen.line([(i, top + 6), (i, top + 10 + rng.randrange(8))], fill=BODY, width=2)
    pen.ellipse([36, 24, 40, 28], fill=EYE)
    pen.ellipse([45, 23, 48, 26], fill=EYE)


def hanging(pen, rng):
    pen.line([(6, 95), (10, 6), (56, 12)], fill=BODY, width=5)
    for x in (24, 40, 53):
        drop = rng.randrange(22, 56)
        pen.line([(x, 10), (x, drop)], fill=BODY, width=1)
        pen.ellipse([x - 6, drop, x + 6, drop + rng.randrange(14, 22)], fill=BODY)
        pen.line([(x - 3, drop + 4), (x + 3, drop + 4)], fill=BODY, width=1)


def grass(pen, rng):
    for _ in range(26):
        x = rng.randrange(4, 60)
        pen.polygon([(x - 2, 95), (x + rng.randrange(-9, 10), rng.randrange(56, 84)), (x + 3, 95)], fill=BODY)


def claw(pen, rng):
    pen.polygon(jagged(rng, [(14, 95), (22, 60), (34, 56), (46, 66), (52, 95)], 4), fill=BODY)
    for x, tx, ty in ((22, 6, 18), (30, 24, 6), (40, 44, 10), (46, 60, 28)):
        pen.line([(x, 62), ((x + tx) / 2 + rng.randrange(-6, 6), 36), (tx, ty)], fill=BODY, width=5)


SHAPES = [dead_tree, trash_heap, spikes, pipes, totem, mushrooms, hanging, grass, claw, dead_tree, trash_heap, spikes]


def rimmed(image):
    out = image.copy()
    src = image.load()
    dst = out.load()
    for y in range(image.height):
        for x in range(image.width):
            if src[x, y] != BODY:
                continue
            for dx, dy in ((-1, 0), (0, -1), (-2, 0), (0, -2)):
                nx, ny = x + dx, y + dy
                if nx < 0 or ny < 0 or src[nx, ny][3] == 0:
                    dst[x, y] = RIM
                    break
    return out


def thicket(rng):
    sheet = Image.new("RGBA", (CELL[0] * len(SHAPES), CELL[1]), (0, 0, 0, 0))
    for index, shape in enumerate(SHAPES):
        cell = Image.new("RGBA", CELL, (0, 0, 0, 0))
        shape(ImageDraw.Draw(cell), rng)
        sheet.paste(rimmed(cell), (index * CELL[0], 0))
    sheet.save(os.path.join(OUT, "thicket.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = random.Random(77)
    relief(rng)
    dapple(rng)
    thicket(rng)
    print("scenery ok")


if __name__ == "__main__":
    main()
