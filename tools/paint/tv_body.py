import math
import os
import random

from PIL import Image, ImageChops, ImageDraw

W, H = 480, 270
SCALE = 4

BLACK = (14, 12, 14)
PLASTIC_L = (74, 72, 76)
PLASTIC_M = (46, 45, 50)
PLASTIC_D = (24, 23, 27)
WOOD_L = (150, 104, 60)
WOOD_M = (112, 76, 44)
WOOD_D = (66, 42, 26)
METAL_L = (170, 168, 160)
METAL_M = (122, 120, 116)
METAL_D = (72, 70, 68)
NICHE_L = (18, 18, 22)
NICHE_M = (10, 10, 14)
NICHE_D = (4, 4, 6)
DIRT = (30, 26, 20)
ACC_RED = (255, 60, 50)
ACC_YELLOW = (240, 220, 70)
ACC_PINK = (230, 70, 160)
ACC_CYAN = (70, 200, 230)
KNOB = (150, 148, 142)
GLINT = (120, 118, 124)
TAPE_M = (176, 168, 132)
TAPE_L = (206, 198, 164)

CUTOUTS = (
    (15, 15, 320, 180, 12),
    (355, 24, 94, 53, 6),
    (355, 110, 94, 53, 6),
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
UI_DIR = os.path.join(ROOT, "assets", "hd", "ui")
PREVIEW_DIR = os.path.join(ROOT, "tools", "_preview", "tv")


def mask_round(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    return m


def pick(c, x, y, col):
    if 0 <= x < W and 0 <= y < H:
        c.putpixel((x, y), col + (255,))


def panel(c, x, y, w, h, r, light, mid, dark, shadow=True):
    m = mask_round(w, h, r)
    mp = m.load()
    for j in range(h):
        for i in range(w):
            if not mp[i, j]:
                continue
            px = x + i
            py = y + j
            if px < 0 or py < 0 or px >= W or py >= H:
                continue
            edge = i == 0 or j == 0 or i == w - 1 or j == h - 1
            if not edge:
                edge = (
                    mp[i - 1, j] == 0
                    or mp[i + 1, j] == 0
                    or mp[i, j - 1] == 0
                    or mp[i, j + 1] == 0
                )
            if edge:
                col = BLACK
            elif i == 1 or j == 1:
                col = light
            elif i == w - 2 or j == h - 2:
                col = dark
            elif shadow and (i == w - 3 or j == h - 3) and (i + j) % 2 == 0:
                col = dark
            elif (
                shadow
                and w >= 40
                and h >= 30
                and (i == w - 4 or j == h - 4)
                and (i + j) % 2 == 1
            ):
                col = dark
            else:
                col = mid
            c.putpixel((px, py), col + (255,))


def erase(c, x, y, w, h, r):
    hole = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    c.paste(hole, (x, y), mask_round(w, h, r))


def disc(c, cx, cy, r, col):
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            if i * i + j * j <= r * r:
                pick(c, cx + i, cy + j, col)


def knob(c, cx, cy, r):
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            d = i * i + j * j
            if d > r * r:
                continue
            if d > (r - 1) * (r - 1):
                col = BLACK
            elif r >= 5 and d > (r - 2) * (r - 2):
                col = METAL_D
            else:
                s = i + j
                if s <= -(r // 2):
                    col = METAL_L
                elif s >= r // 2:
                    col = METAL_D
                else:
                    col = KNOB
            pick(c, cx + i, cy + j, col)
    width = 2 if r >= 6 else 1
    for j in range(-(r - 1), 0):
        for k in range(width):
            pick(c, cx - (width - 1) + k, cy + j, BLACK)


def button(c, x, y, w, h, accent):
    m = mask_round(w, h, 2)
    mp = m.load()
    for j in range(h):
        for i in range(w):
            if not mp[i, j]:
                continue
            edge = i == 0 or j == 0 or i == w - 1 or j == h - 1
            if not edge:
                edge = (
                    mp[i - 1, j] == 0
                    or mp[i + 1, j] == 0
                    or mp[i, j - 1] == 0
                    or mp[i, j + 1] == 0
                )
            if edge:
                col = BLACK
            elif accent is not None:
                col = accent
            elif j == 1:
                col = METAL_M
            elif j == h - 2:
                col = PLASTIC_D
            else:
                col = PLASTIC_L
            pick(c, x + i, y + j, col)


def overlay(c, layer):
    alpha = ImageChops.multiply(layer.getchannel("A"), c.getchannel("A"))
    layer.putalpha(alpha)
    c.alpha_composite(layer)


def build_body(rng):
    body = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    panel(body, 0, 0, W, H, 6, WOOD_L, WOOD_M, WOOD_D)

    tex = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tex)
    for _ in range(200):
        zone = rng.randint(0, 99)
        if zone < 30:
            x = rng.randint(2, W - 3)
            y = rng.randint(1, 4)
        elif zone < 40:
            x = rng.randint(1, 4)
            y = rng.randint(2, H - 4)
        elif zone < 65:
            x = rng.randint(2, W - 3)
            y = rng.randint(H - 6, H - 3)
        elif zone < 95:
            x = rng.randint(466, 478)
            y = rng.randint(2, H - 6)
        else:
            x = rng.randint(462, 464)
            y = rng.randint(2, H - 6)
        ln = rng.randint(5, 12)
        td.line([(x, y), (x, y + ln)], fill=WOOD_D + (255,))
    overlay(body, tex)

    panel(body, 6, 6, 456, 258, 4, PLASTIC_L, PLASTIC_M, PLASTIC_D)

    side = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(side)
    sd.line([(465, 2), (465, 267)], fill=WOOD_D + (255,))
    overlay(body, side)

    panel(body, 468, 110, 9, 34, 2, NICHE_L, NICHE_M, NICHE_D)

    panel(body, 10, 10, 330, 190, 3, NICHE_L, NICHE_M, NICHE_D)
    arc = ImageDraw.Draw(body)
    arc.line([(24, 12), (326, 12)], fill=GLINT + (255,))
    arc.line([(20, 13), (23, 13)], fill=GLINT + (255,))
    arc.line([(327, 13), (330, 13)], fill=GLINT + (255,))
    arc.line([(18, 14), (19, 14)], fill=GLINT + (255,))
    arc.line([(331, 14), (332, 14)], fill=GLINT + (255,))

    panel(body, 345, 10, 114, 190, 3, METAL_L, METAL_M, METAL_D)

    panel(body, 351, 16, 102, 70, 2, NICHE_L, NICHE_M, NICHE_D)
    panel(body, 351, 102, 102, 70, 2, NICHE_L, NICHE_M, NICHE_D)

    for py in (88, 174):
        panel(body, 351, py, 102, 8, 2, NICHE_L, NICHE_M, NICHE_D)
        for kx in (358, 368, 378):
            knob(body, kx, py + 4, 2)
        for dx in (392, 397, 402, 407, 412):
            for t in range(3):
                pick(body, dx + t, py + 3, METAL_M)
            pick(body, dx + 1, py + 5, METAL_D)

    panel(body, 12, 208, 86, 44, 2, METAL_L, METAL_M, METAL_D)
    for j in range(214, 224):
        for i in range(18, 58):
            if j >= 222:
                pick(body, i, j, ACC_PINK)
            else:
                pick(body, i, j, ACC_YELLOW)

    panel(body, 18, 230, 74, 10, 1, NICHE_L, NICHE_M, NICHE_D)
    for i in range(20, 90):
        pick(body, i, 231, NICHE_L)
        pick(body, i, 237, BLACK)

    panel(body, 108, 208, 110, 44, 2, NICHE_L, NICHE_M, NICHE_D)
    for y in range(211, 250, 2):
        for x in range(110, 216):
            pick(body, x, y, METAL_D)

    knob(body, 240, 222, 9)
    knob(body, 240, 242, 9)

    panel(body, 262, 208, 120, 30, 2, METAL_L, METAL_M, METAL_D)
    accents = (ACC_PINK, ACC_YELLOW, ACC_CYAN)
    for i in range(12):
        accent = accents[(i // 5) % 3] if i % 5 == 0 else None
        button(body, 266 + i * 9, 214, 8, 14, accent)

    disc(body, 402, 222, 3, BLACK)
    disc(body, 402, 222, 2, ACC_RED)
    pick(body, 401, 221, (255, 130, 110))

    panel(body, 412, 214, 32, 16, 3, METAL_L, METAL_M, METAL_D)
    for j in (227, 228):
        for i in range(415, 441):
            pick(body, i, j, ACC_RED)

    panel(body, 14, 262, 452, 8, 2, PLASTIC_M, PLASTIC_D, BLACK)

    traces = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(traces)

    for (sx, sy, sw, sh) in ((26, 238, 18, 12), (300, 232, 16, 10), (6, 250, 12, 8)):
        m = Image.new("L", (sw, sh), 0)
        md = ImageDraw.Draw(m)
        md.ellipse([0, 1, sw // 2 + 3, sh - 2], fill=255)
        md.ellipse([sw // 3, 0, sw - 1, sh - 3], fill=255)
        md.ellipse([sw // 4, 2, sw // 2 + 1, sh - 1], fill=255)
        spot = Image.new("RGBA", (sw, sh), DIRT + (255,))
        spot.putalpha(m.point(lambda v: 102 if v else 0))
        traces.alpha_composite(spot, (sx, sy))

    ang = math.radians(35)
    ca = math.cos(ang)
    sa = math.sin(ang)
    tcx, tcy = 15.0, 13.0
    hl, hw = 6.5, 2.0
    pts = []
    for sxx, syy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts.append((tcx + sxx * hl * ca - syy * hw * sa, tcy + sxx * hl * sa + syy * hw * ca))
    tdraw.polygon(pts, fill=TAPE_M + (255,))
    tdraw.line(
        [
            (tcx - hl * ca + hw * sa, tcy - hl * sa - hw * ca),
            (tcx + hl * ca + hw * sa, tcy + hl * sa - hw * ca),
        ],
        fill=TAPE_L + (255,),
    )

    for _ in range(25):
        x = rng.randint(10, 452)
        y = rng.randint(10, 256)
        ln = rng.randint(3, 8)
        dx, dy = rng.choice(((1, 0), (1, 1), (0, 1), (1, -1), (-1, 1)))
        tdraw.line([(x, y), (x + dx * ln, y + dy * ln)], fill=KNOB + (255,))

    for i in range(12):
        bx = 266 + i * 9
        tdraw.point((bx + rng.randint(2, 5), 214 + rng.randint(2, 4)), fill=METAL_L + (255,))

    overlay(body, traces)

    for (x, y, w, h, r) in CUTOUTS:
        erase(body, x, y, w, h, r)

    return body


def build_knob():
    im = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
    for j in range(20):
        for i in range(20):
            dx = i - 9.5
            dy = j - 9.5
            d = dx * dx + dy * dy
            if d > 9.5 * 9.5:
                continue
            if d > 8.0 * 8.0:
                col = BLACK
            elif d > 6.6 * 6.6:
                col = METAL_D
            else:
                s = dx + dy
                if s <= -4.0:
                    col = METAL_L
                elif s >= 4.0:
                    col = METAL_D
                else:
                    col = KNOB
            im.putpixel((i, j), col + (255,))
    for j in range(3, 10):
        im.putpixel((9, j), BLACK + (255,))
        im.putpixel((10, j), BLACK + (255,))
    return im


def build_led():
    im = Image.new("RGBA", (16, 8), (0, 0, 0, 0))
    for j in range(8):
        for i in range(8):
            dx = i - 3.5
            dy = j - 3.5
            d = dx * dx + dy * dy
            if d > 16.0:
                continue
            if d > 6.25:
                col = (70, 20, 20, 255)
            elif d > 2.25:
                col = (38, 12, 12, 255)
            else:
                col = (24, 8, 8, 255)
            im.putpixel((i, j), col)
    for j in range(8):
        for i in range(8, 16):
            dx = i - 11.5
            dy = j - 3.5
            d = dx * dx + dy * dy
            if d > 18.0:
                continue
            if d > 12.25:
                col = (255, 60, 50, 60)
            elif d > 6.25:
                col = ACC_RED + (255,)
            elif d > 2.25:
                col = (255, 120, 100, 255)
            else:
                col = (255, 190, 170, 255)
            im.putpixel((i, j), col)
    return im


def build_preview(body):
    prev = Image.new("RGBA", (W, H), (90, 90, 95, 255))
    plugs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (x, y, w, h, r) in CUTOUTS:
        plug = Image.new("RGBA", (w, h), (40, 90, 70, 150))
        plugs.paste(plug, (x, y), mask_round(w, h, r))
    prev.alpha_composite(plugs)
    prev.alpha_composite(body)
    return prev.resize((960, 540), Image.NEAREST).convert("RGB")


def main():
    rng = random.Random(7)
    body = build_body(rng)
    out = body.resize((W * SCALE, H * SCALE), Image.NEAREST)

    os.makedirs(UI_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    out.save(os.path.join(UI_DIR, "tv_body.png"))
    build_knob().resize((80, 80), Image.NEAREST).save(os.path.join(UI_DIR, "tv_knob.png"))
    build_led().resize((64, 32), Image.NEAREST).save(os.path.join(UI_DIR, "tv_led.png"))
    build_preview(body).save(os.path.join(PREVIEW_DIR, "tv_body_preview.png"))

    colors = len(out.getcolors(1 << 20))
    print("tv_body", out.size, out.mode, "colors", colors)
    print("alpha cut1", out.getpixel((175 * 4, 105 * 4))[3])
    print("alpha cut2", out.getpixel((402 * 4, 51 * 4))[3])
    print("alpha cut3", out.getpixel((402 * 4, 137 * 4))[3])
    print("alpha panel", out.getpixel((30 * 4, 230 * 4))[3])
    print("alpha corner", out.getpixel((2 * 4, 2 * 4))[3], out.getpixel((0, 0))[3])
    print("knob", Image.open(os.path.join(UI_DIR, "tv_knob.png")).size)
    print("led", Image.open(os.path.join(UI_DIR, "tv_led.png")).size)
    print("preview", Image.open(os.path.join(PREVIEW_DIR, "tv_body_preview.png")).size)


if __name__ == "__main__":
    main()
