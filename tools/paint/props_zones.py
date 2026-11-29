import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter


def _blob_mask(size, rng, cx, cy, rx, ry, jitter, blur):
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    pts = []
    for j in range(18):
        a = math.tau * j / 18
        k = rng.uniform(1.0 - jitter, 1.0 + jitter)
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    d.polygon(pts, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur))


def _fill(size, color, mask, strength=255):
    layer = Image.new("RGBA", size, color + (0,))
    layer.putalpha(mask.point(lambda v: min(v, strength)))
    return layer


def _gravel(variant):
    rng = random.Random(500 + variant)
    w, h = 340 + variant * 40, 280 + variant * 30
    size = (w, h)
    zone = _blob_mask(size, rng, w / 2, h / 2, w * 0.38, h * 0.36, 0.28, 16)
    out = _fill(size, (112, 102, 94), zone, 170)
    d = ImageDraw.Draw(out)
    zp = zone.load()
    for _ in range(5200 + variant * 700):
        x, y = rng.randint(0, w - 1), rng.randint(0, h - 1)
        if zp[x, y] < rng.randint(60, 230):
            continue
        r = rng.choice((1, 1, 1, 2, 2, 3))
        tone = rng.randint(82, 170)
        warm = rng.randint(-8, 14)
        col = (tone + warm, tone + warm // 2, tone - warm // 2, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        d.point((x - 1, y - 1), fill=(min(255, col[0] + 38), min(255, col[1] + 38), min(255, col[2] + 38), 255))
        d.point((x + r, y + r), fill=(max(0, col[0] - 40), max(0, col[1] - 40), max(0, col[2] - 40), 255))
    return out


def _patch(variant, fresh):
    rng = random.Random(600 + variant + (0 if fresh else 50))
    w, h = rng.randint(240, 420), rng.randint(170, 300)
    pad = 6
    size = (w + pad * 2, h + pad * 2)
    pts = [(pad + rng.randint(0, 6), pad + rng.randint(0, 6)), (pad + w - rng.randint(0, 6), pad + rng.randint(0, 6)),
           (pad + w - rng.randint(0, 8), pad + h - rng.randint(0, 6)), (pad + rng.randint(0, 8), pad + h - rng.randint(0, 6))]
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    color = (60, 59, 68) if fresh else (92, 90, 100)
    out = _fill(size, color, m, 215 if fresh else 170)
    edge = m.filter(ImageFilter.FIND_EDGES)
    out.alpha_composite(_fill(size, (30, 29, 36), edge, 255))
    d = ImageDraw.Draw(out)
    for _ in range(rng.randint(2, 4)):
        x, y = rng.randint(pad + 10, pad + w - 10), rng.randint(pad + 10, pad + h - 10)
        for _ in range(rng.randint(30, 90)):
            d.point((x, y), fill=(22, 21, 27, 230))
            x += rng.choice((-1, 0, 1, 1))
            y += rng.choice((-1, 0, 1))
    for _ in range(int(w * h / 90)):
        x, y = rng.randint(0, size[0] - 1), rng.randint(0, size[1] - 1)
        if m.getpixel((x, y)) > 200:
            t = rng.choice((-14, 12, 18))
            c = out.getpixel((x, y))
            d.point((x, y), fill=(max(0, min(255, c[0] + t)), max(0, min(255, c[1] + t)), max(0, min(255, c[2] + t)), 255))
    return out


def _pothole(variant):
    rng = random.Random(700 + variant)
    s = 110 + variant * 24
    size = (s * 2, int(s * 1.7))
    cx, cy = size[0] / 2, size[1] / 2
    outer = _blob_mask(size, rng, cx, cy, s * 0.9, s * 0.65, 0.18, 2)
    inner = _blob_mask(size, rng, cx + 2, cy + 3, s * 0.72, s * 0.5, 0.2, 1)
    out = _fill(size, (126, 124, 132), outer, 190)
    out.alpha_composite(_fill(size, (28, 28, 36), inner, 245))
    water = _blob_mask(size, rng, cx + s * 0.2, cy + s * 0.2, s * 0.4, s * 0.22, 0.2, 2)
    out.alpha_composite(_fill(size, (74, 80, 98), water, 140))
    d = ImageDraw.Draw(out)
    for _ in range(14):
        a = rng.random() * math.tau
        rr = rng.uniform(0.55, 0.9) * s * 0.7
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.7
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(132, 126, 120, 255))
    return out


def _crack_net(variant):
    rng = random.Random(800 + variant)
    w, h = 420 + variant * 40, 320 + variant * 20
    size = (w, h)
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)

    def walk(x, y, dx, dy, steps, depth):
        for _ in range(steps):
            d.point((x, y), fill=255)
            if rng.random() < 0.7:
                x += rng.choice((-1, 0, 1))
            if rng.random() < 0.7:
                y += rng.choice((-1, 0, 1))
            x += dx
            y += dy
            if depth < 3 and rng.random() < 0.035:
                walk(x, y, rng.choice((-1, 0, 1)) or dx, rng.choice((-1, 0, 1)) or dy, rng.randint(20, 90), depth + 1)

    for _ in range(3):
        walk(w // 2 + rng.randint(-60, 60), h // 2 + rng.randint(-40, 40), rng.choice((1, -1)), rng.choice((0, 1, -1)), rng.randint(110, 200), 0)
    out = _fill(size, (112, 110, 120), ImageChops.offset(m, 1, 1), 130)
    out.alpha_composite(_fill(size, (22, 21, 27), m, 240))
    return out


def _tire_marks(variant):
    rng = random.Random(900 + variant)
    w, h = 520, 420
    size = (w, h)
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    r = rng.randint(180, 300)
    a0 = rng.randint(0, 360)
    span = rng.randint(50, 85)
    for off in (0, 24):
        d.arc([20 + off, 20, 20 + off + r * 2, 20 + r * 2], a0, a0 + span, fill=255, width=8)
    m = m.filter(ImageFilter.GaussianBlur(1.5))
    return _fill(size, (46, 45, 54), m, 150)


def _paint(variant):
    rng = random.Random(1000 + variant)
    w, h = 300, 150
    size = (w, h)
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    for k in range(rng.randint(2, 4)):
        x0 = 12 + k * 70
        d.rectangle([x0, 20, x0 + rng.randint(44, 62), 44], fill=255)
        d.rectangle([x0 + 4, 80, x0 + rng.randint(40, 60), 104], fill=255)
    chip = Image.new("L", size, 0)
    cd = ImageDraw.Draw(chip)
    for _ in range(260):
        x, y = rng.randint(0, w - 1), rng.randint(0, h - 1)
        cd.ellipse([x, y, x + rng.randint(2, 6), y + rng.randint(2, 5)], fill=255)
    m = ImageChops.subtract(m, chip.point(lambda v: 255 if v else 0))
    return _fill(size, (124, 120, 114), m, 150)


PROPS = {
    "zone_gravel": {"draw": _gravel, "variants": 4, "px_per_world": 2.0, "flat": True, "zone": True},
    "zone_patch_new": {"draw": lambda v: _patch(v, True), "variants": 3, "px_per_world": 2.0, "flat": True, "zone": True},
    "zone_patch_old": {"draw": lambda v: _patch(v, False), "variants": 3, "px_per_world": 2.0, "flat": True, "zone": True},
    "zone_pothole": {"draw": _pothole, "variants": 4, "px_per_world": 2.0, "flat": True, "zone": True},
    "zone_cracks": {"draw": _crack_net, "variants": 4, "px_per_world": 2.0, "flat": True, "zone": True},
    "zone_tires": {"draw": _tire_marks, "variants": 3, "px_per_world": 2.0, "flat": True, "zone": True},
    "zone_paint": {"draw": _paint, "variants": 3, "px_per_world": 2.0, "flat": True, "zone": True},
}
