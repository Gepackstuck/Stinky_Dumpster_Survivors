import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "hd", "sprites")
N = 1024
BASE = (82, 80, 90)
OFFS = (-N, 0, N)


def tile3(img):
    big = Image.new(img.mode, (img.width * 3, img.height * 3))
    for ty in range(3):
        for tx in range(3):
            big.paste(img, (tx * img.width, ty * img.height))
    return big


def wrap_blur(img, radius):
    return tile3(img).filter(ImageFilter.GaussianBlur(radius)).crop((N, N, N * 2, N * 2))


def smooth_noise(rng, cells):
    small = Image.new("L", (cells, cells))
    px = small.load()
    for y in range(cells):
        for x in range(cells):
            px[x, y] = rng.randint(0, 255)
    return tile3(small).resize((cells * 3 * (N // cells), cells * 3 * (N // cells)), Image.BICUBIC).crop((N, N, N * 2, N * 2))


def fractal(rng, weights):
    out = Image.new("L", (N, N), 128)
    for cells, w in weights:
        out = ImageChops.blend(out, smooth_noise(rng, cells), w)
    return out


def wdraw(draw, fn):
    for ox in OFFS:
        for oy in OFFS:
            fn(draw, ox, oy)


def crack_mask(rng, count, branch):
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)

    def walk(x, y, dx, dy, steps, depth):
        for _ in range(steps):
            wdraw(d, lambda dr, ox, oy: dr.point((x + ox, y + oy), fill=255))
            if rng.random() < 0.7:
                x += rng.choice((-1, 0, 1))
            if rng.random() < 0.7:
                y += rng.choice((-1, 0, 1))
            x += dx
            y += dy
            if depth < 2 and rng.random() < branch:
                walk(x, y, rng.choice((-1, 0, 1)) or dx, rng.choice((-1, 0, 1)) or dy, rng.randint(15, 60), depth + 1)

    for _ in range(count):
        dx, dy = rng.choice(((1, 0), (0, 1), (1, 1), (1, -1), (-1, 1)))
        walk(rng.randint(0, N - 1), rng.randint(0, N - 1), dx, dy, rng.randint(80, 260), 0)
    return m


def blobs(rng, count, rmin, rmax, squash=0.7):
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    for _ in range(count):
        cx, cy, r = rng.randint(0, N), rng.randint(0, N), rng.randint(rmin, rmax)
        ang = rng.random() * math.tau
        pts = []
        for j in range(14):
            a = math.tau * j / 14
            rr = r * rng.uniform(0.65, 1.15)
            x0, y0 = math.cos(a) * rr, math.sin(a) * rr * squash
            pts.append((cx + x0 * math.cos(ang) - y0 * math.sin(ang), cy + x0 * math.sin(ang) + y0 * math.cos(ang)))
        wdraw(d, lambda dr, ox, oy: dr.polygon([(px + ox, py + oy) for px, py in pts], fill=255))
    return m


def patches(rng, count):
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    for _ in range(count):
        x0, y0 = rng.randint(0, N), rng.randint(0, N)
        w, h = rng.randint(70, 220), rng.randint(50, 170)
        jag = [(x0, y0), (x0 + w, y0 + rng.randint(-5, 5)), (x0 + w + rng.randint(-6, 6), y0 + h), (x0 + rng.randint(-8, 8), y0 + h + rng.randint(-6, 6))]
        wdraw(d, lambda dr, ox, oy: dr.polygon([(px + ox, py + oy) for px, py in jag], fill=255))
    return m


def paste_color(tile, color, mask, strength=255):
    return Image.composite(Image.new("RGB", (N, N), color), tile, mask.point(lambda v: min(v, strength)))


def main():
    rng = random.Random(23)
    height = wrap_blur(fractal(rng, ((32, 0.3), (128, 0.25), (256, 0.25), (512, 0.2))), 0.8)
    tile = Image.new("RGB", (N, N), BASE)
    shade = height.point(lambda v: int((v - 128) * 0.45))
    tile = ImageChops.add(tile, Image.merge("RGB", (shade, shade, shade)), 1.0, 0)

    zone = fractal(rng, ((4, 0.5), (8, 0.3), (16, 0.2)))
    gravel_zone = wrap_blur(zone.point(lambda v: 255 if v > 150 else 0), 24)
    tile = paste_color(tile, (112, 102, 94), gravel_zone, 200)
    gravel = Image.new("RGB", (N, N), (0, 0, 0))
    gdraw = ImageDraw.Draw(gravel)
    gmask = Image.new("L", (N, N), 0)
    gmd = ImageDraw.Draw(gmask)
    gz = gravel_zone.load()
    for _ in range(26000):
        x, y = rng.randint(0, N - 1), rng.randint(0, N - 1)
        if gz[x, y] < rng.randint(90, 230):
            continue
        r = rng.choice((1, 1, 1, 2, 2, 3))
        tone = rng.randint(80, 168)
        warm = rng.randint(-8, 14)
        col = (tone + warm, tone + warm // 2, tone - warm // 2)
        for ox in OFFS:
            for oy in OFFS:
                gdraw.ellipse([x - r + ox, y - r + oy, x + r + ox, y + r + oy], fill=col)
                gdraw.point((x - 1 + ox, y - 1 + oy), fill=(min(255, col[0] + 38), min(255, col[1] + 38), min(255, col[2] + 38)))
                gdraw.point((x + r + ox, y + r + oy), fill=(max(0, col[0] - 40), max(0, col[1] - 40), max(0, col[2] - 40)))
                gmd.ellipse([x - r + ox, y - r + oy, x + r + ox + 1, y + r + oy + 1], fill=255)
    tile = Image.composite(gravel, tile, gmask)

    fresh = patches(rng, 3)
    fresh_edge = fresh.filter(ImageFilter.FIND_EDGES)
    tile = paste_color(tile, (68, 67, 76), fresh, 200)
    tile = paste_color(tile, (36, 35, 42), fresh_edge, 255)
    old = patches(rng, 2)
    old_edge = old.filter(ImageFilter.FIND_EDGES)
    tile = paste_color(tile, (104, 102, 112), old, 170)
    tile = paste_color(tile, (58, 57, 66), old_edge, 255)

    stains = wrap_blur(blobs(rng, 10, 25, 70), 9)
    tile = paste_color(tile, (44, 43, 52), stains, 150)
    oil = wrap_blur(blobs(rng, 7, 14, 40, 0.8), 3)
    tile = paste_color(tile, (28, 28, 38), oil, 200)

    cracks = crack_mask(rng, 26, 0.03)
    crack_light = ImageChops.offset(cracks, 1, 1)
    tile = paste_color(tile, (104, 102, 112), crack_light, 120)
    tile = paste_color(tile, (22, 21, 27), cracks, 235)

    holes = blobs(rng, 9, 14, 30, 0.75)
    hole_rim = wrap_blur(holes, 1.5)
    tile = paste_color(tile, (118, 116, 124), holes.filter(ImageFilter.MaxFilter(5)), 90)
    tile = paste_color(tile, (30, 30, 38), holes, 240)
    tile = paste_color(tile, (70, 76, 90), ImageChops.offset(holes, 2, 3).point(lambda v: 90 if v else 0), 90)

    marks = Image.new("L", (N, N), 0)
    md = ImageDraw.Draw(marks)
    for _ in range(7):
        cx, cy, r = rng.randint(0, N), rng.randint(0, N), rng.randint(120, 380)
        a0 = rng.randint(0, 360)
        for off in (0, 22):
            wdraw(md, lambda dr, ox, oy: dr.arc([cx - r + ox + off, cy - r + oy, cx + r + ox + off, cy + r + oy], a0, a0 + rng.randint(30, 70), fill=255, width=7))
    tile = paste_color(tile, (50, 49, 58), wrap_blur(marks, 1.5), 130)

    paint_m = Image.new("L", (N, N), 0)
    pd = ImageDraw.Draw(paint_m)
    for _ in range(3):
        x0, y0 = rng.randint(0, N), rng.randint(0, N)
        ang = rng.choice((0, 90))
        for k in range(rng.randint(1, 3)):
            ln, th = rng.randint(70, 130), 12
            xa, ya = (x0 + k * 160, y0) if ang == 0 else (x0, y0 + k * 160)
            box = [xa, ya, xa + ln, ya + th] if ang == 0 else [xa, ya, xa + th, ya + ln]
            wdraw(pd, lambda dr, ox, oy: dr.rectangle([box[0] + ox, box[1] + oy, box[2] + ox, box[3] + oy], fill=255))
    chip = fractal(rng, ((128, 0.5), (256, 0.5))).point(lambda v: 255 if v > 118 else 0)
    paint_m = ImageChops.multiply(paint_m, chip)
    tile = paste_color(tile, (150, 146, 138), paint_m, 150)

    px = tile.load()
    for _ in range(26000):
        x, y = rng.randint(0, N - 1), rng.randint(0, N - 1)
        r, g, b = px[x, y]
        d = rng.choice((-16, -10, 9, 14, 20))
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d + 1)))
    litter = ImageDraw.Draw(tile)
    for _ in range(260):
        x, y = rng.randint(0, N - 1), rng.randint(0, N - 1)
        kind = rng.randint(0, 4)
        if kind == 0:
            litter.rectangle([x, y, x + 3, y + 1], fill=(188, 182, 166))
            litter.point((x + 3, y), fill=(190, 110, 50))
        elif kind == 1:
            litter.ellipse([x, y, x + 3, y + 3], fill=(120, 116, 112))
            litter.point((x + 1, y), fill=(210, 206, 196))
        elif kind == 2:
            litter.line([(x, y), (x + 4, y + 2)], fill=(196, 206, 214))
            litter.point((x + 5, y + 2), fill=(236, 240, 246))
        elif kind == 3:
            litter.ellipse([x, y, x + 5, y + 2], fill=(52, 46, 40))
        else:
            litter.line([(x, y), (x + rng.randint(-5, 5), y - rng.randint(3, 9))], fill=(116, 100, 74))
    tile.save(os.path.join(OUT, "ground_tile.png"))
    normal = Image.new("RGB", (N, N), (128, 128, 255))
    hp = height.load()
    npx = normal.load()
    for y in range(N):
        for x in range(N):
            gx = hp[(x + 1) % N, y] - hp[(x - 1) % N, y]
            gy = hp[x, (y + 1) % N] - hp[x, (y - 1) % N]
            npx[x, y] = (max(0, min(255, 128 - gx // 3)), max(0, min(255, 128 - gy // 3)), 255)
    normal.save(os.path.join(OUT, "ground_tile_n.png"))
    print("ok", tile.size)


if __name__ == "__main__":
    main()
