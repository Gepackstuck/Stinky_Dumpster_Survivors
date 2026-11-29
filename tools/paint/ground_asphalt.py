import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "hd", "sprites")
N = 256
BASE = (78, 76, 86)


def wrap_blur(img, radius):
    big = Image.new(img.mode, (N * 3, N * 3))
    for ty in range(3):
        for tx in range(3):
            big.paste(img, (tx * N, ty * N))
    big = big.filter(ImageFilter.GaussianBlur(radius))
    return big.crop((N, N, N * 2, N * 2))


def noise_layer(rng, cell, amp):
    small = Image.new("L", (N // cell, N // cell))
    px = small.load()
    for y in range(N // cell):
        for x in range(N // cell):
            px[x, y] = rng.randint(0, 255)
    return small.resize((N, N), Image.BICUBIC), amp


def build_height(rng):
    h = Image.new("L", (N, N), 128)
    for cell, amp in ((64, 0.35), (16, 0.25), (4, 0.2), (1, 0.2)):
        layer, a = noise_layer(rng, cell, amp)
        h = ImageChops.blend(h, layer, a)
    return wrap_blur(h, 0.6)


def crack(draw, rng, width):
    x = rng.randint(0, N - 1)
    y = rng.randint(0, N - 1)
    dx, dy = rng.choice(((1, 0), (0, 1), (1, 1), (1, -1)))
    for _ in range(rng.randint(40, 110)):
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                draw.point((x + ox, y + oy), fill=255)
        if rng.random() < 0.35:
            x += rng.choice((-1, 0, 1))
        if rng.random() < 0.35:
            y += rng.choice((-1, 0, 1))
        x += dx
        y += dy


def main():
    rng = random.Random(11)
    height = build_height(rng)
    tile = Image.new("RGB", (N, N), BASE)
    shade = height.point(lambda v: int((v - 128) * 0.4))
    tile = ImageChops.add(tile, Image.merge("RGB", (shade, shade, shade)), 1.0, 0)
    cracks = Image.new("L", (N, N), 0)
    cd = ImageDraw.Draw(cracks)
    for _ in range(11):
        crack(cd, rng, 1)
    cracks = cracks.filter(ImageFilter.MaxFilter(1))
    dark = Image.new("RGB", (N, N), (34, 33, 40))
    tile = Image.composite(dark, tile, cracks.point(lambda v: 150 if v > 0 else 0))
    stains = Image.new("L", (N, N), 0)
    sd = ImageDraw.Draw(stains)
    for _ in range(6):
        cx, cy, r = rng.randint(0, N), rng.randint(0, N), rng.randint(12, 30)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                sd.ellipse([cx - r + ox, cy - r * 0.7 + oy, cx + r + ox, cy + r * 0.7 + oy], fill=70)
    stains = wrap_blur(stains, 6)
    tile = Image.composite(Image.new("RGB", (N, N), (46, 45, 54)), tile, stains)
    px = tile.load()
    for _ in range(1500):
        x, y = rng.randint(0, N - 1), rng.randint(0, N - 1)
        r, g, b = px[x, y]
        d = rng.choice((-16, -11, 10, 15, 20))
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d + 1)))
    stones = Image.new("RGB", (N, N), (0, 0, 0))
    sdraw = ImageDraw.Draw(stones)
    mask = Image.new("L", (N, N), 0)
    mdraw = ImageDraw.Draw(mask)
    for _ in range(150):
        cx, cy = rng.randint(0, N - 1), rng.randint(0, N - 1)
        r = rng.choice((1, 1, 1, 2))
        tone = rng.randint(92, 116)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                sdraw.ellipse([cx - r + ox, cy - r + oy, cx + r + ox, cy + r + oy], fill=(tone, tone - 2, tone + 6))
                mdraw.ellipse([cx - r + ox, cy - r + oy, cx + r + ox, cy + r + oy], fill=255)
    tile = Image.composite(stones, tile, mask)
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
