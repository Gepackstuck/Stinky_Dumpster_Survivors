import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "hd", "sprites")
N = 512
BASE = (82, 80, 90)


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


def main():
    rng = random.Random(23)
    height = wrap_blur(fractal(rng, ((16, 0.3), (64, 0.25), (128, 0.25), (256, 0.2))), 0.8)
    tile = Image.new("RGB", (N, N), BASE)
    shade = height.point(lambda v: int((v - 128) * 0.45))
    tile = ImageChops.add(tile, Image.merge("RGB", (shade, shade, shade)), 1.0, 0)
    px = tile.load()
    for _ in range(9000):
        x, y = rng.randint(0, N - 1), rng.randint(0, N - 1)
        r, g, b = px[x, y]
        d = rng.choice((-16, -10, 9, 14, 20))
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d + 1)))
    draw = ImageDraw.Draw(tile)
    for _ in range(240):
        x, y = rng.randint(0, N - 4), rng.randint(0, N - 4)
        tone = rng.randint(100, 150)
        draw.ellipse([x, y, x + rng.choice((1, 1, 2)), y + rng.choice((1, 2))], fill=(tone, tone - 2, tone + 4))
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
