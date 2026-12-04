#!/usr/bin/env python3
"""tools/_venv/py/bin/python3 tools/gen_crit_burst.py -> assets/hd/ui/crit_burst.png (комиксная клякса крита, 16 поворотов, сетка 4x4)."""
import math, random
from PIL import Image, ImageDraw

W, H, K, COLS, ROWS = 192, 192, 3, 4, 4
SW, SH = 192 * K, 128 * K
INK, BLOOD, GORE, DARK = (14, 0, 6, 255), (150, 0, 22, 255), (224, 34, 12, 255), (96, 0, 14, 255)
TILTS = (0, -24, 17, -11, 29, -31, 8, 22, -18, 33, -6, -27, 13, 26, -15, -35)
rng = random.Random(17)


def star(cx, cy, rx, ry, points, inner, jitter):
    out = []
    for i in range(points * 2):
        a = math.pi * i / points + rng.uniform(-0.09, 0.09)
        r = (1.0 if i % 2 == 0 else inner) * rng.uniform(1.0 - jitter, 1.0)
        out.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    return out


def comic():
    image = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    cx, cy = SW / 2, SH / 2
    outer = star(cx, cy, SW * 0.48, SH * 0.47, 11, 0.56, 0.3)
    draw.polygon(outer, fill=BLOOD)
    draw.line(outer + [outer[0]], fill=INK, width=5 * K, joint="curve")
    draw.polygon(star(cx, cy, SW * 0.35, SH * 0.33, 9, 0.62, 0.22), fill=GORE)
    draw.polygon(star(cx, cy, SW * 0.22, SH * 0.2, 8, 0.7, 0.18), fill=DARK)
    for _ in range(16):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.74, 0.94)
        x, y, r = cx + math.cos(a) * SW * 0.5 * d, cy + math.sin(a) * SH * 0.5 * d, rng.uniform(2.0, 5.0) * K
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(170, 0, 24, 255), outline=INK, width=2 * K)
    for x in (0.34, 0.58, 0.7):
        top, long, r = cy + SH * 0.18, rng.uniform(0.16, 0.27) * SH, 3.5 * K
        draw.line((SW * x, top, SW * x, top + long), fill=BLOOD, width=4 * K)
        draw.ellipse((SW * x - r, top + long - r, SW * x + r, top + long + r), fill=BLOOD)
    return image


base = comic()
sheet = Image.new("RGBA", (W * COLS, H * ROWS), (0, 0, 0, 0))
for index, tilt in enumerate(TILTS):
    turned = base.transpose(Image.FLIP_LEFT_RIGHT) if index % 2 else base
    turned = turned.rotate(tilt, resample=Image.BICUBIC, expand=True)
    turned = turned.resize((round(turned.width * 0.9 / K), round(turned.height * 0.9 / K)), Image.LANCZOS)
    cell = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cell.paste(turned, ((W - turned.width) // 2, (H - turned.height) // 2))
    px = cell.load()
    noise = random.Random(index)
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if a > 200 and r > 80 and (x // 2 + y // 2) % 2 == 0 and noise.random() < 0.35:
                px[x, y] = (int(r * 0.72), int(g * 0.72), int(b * 0.72), a)
    sheet.paste(cell, (index % COLS * W, index // COLS * H))
sheet.save("assets/hd/ui/crit_burst.png")
preview = Image.new("RGBA", sheet.size, (38, 34, 58, 255))
preview.alpha_composite(sheet)
preview.save("tools/_preview/crit_burst.png")
