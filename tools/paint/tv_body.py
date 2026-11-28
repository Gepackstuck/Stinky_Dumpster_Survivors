import math
import os
import random

from PIL import Image, ImageChops, ImageDraw

W, H = 480, 232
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
    (12, 12, 340, 191, 10),
    (366, 14, 90, 51, 5),
    (366, 83, 90, 51, 5),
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
            y = rng.randint(1, 3)
        elif zone < 40:
            x = rng.randint(1, 3)
            y = rng.randint(2, H - 4)
        elif zone < 65:
            x = rng.randint(2, W - 3)
            y = rng.randint(H - 5, H - 3)
        elif zone < 95:
            x = rng.randint(468, 478)
            y = rng.randint(2, H - 6)
        else:
            x = rng.randint(465, 467)
            y = rng.randint(2, H - 6)
        ln = rng.randint(5, 12)
        td.line([(x, y), (x, y + ln)], fill=WOOD_D + (255,))
    overlay(body, tex)

    panel(body, 4, 4, 462, 224, 4, PLASTIC_L, PLASTIC_M, PLASTIC_D)

    panel(body, 8, 8, 348, 200, 3, NICHE_L, NICHE_M, NICHE_D)
    arc = ImageDraw.Draw(body)
    arc.line([(22, 10), (342, 10)], fill=GLINT + (255,))
    arc.line([(18, 11), (21, 11)], fill=GLINT + (255,))
    arc.line([(343, 11), (346, 11)], fill=GLINT + (255,))

    panel(body, 359, 8, 103, 200, 3, METAL_L, METAL_M, METAL_D)

    for ny in (11, 80):
        panel(body, 363, ny, 96, 56, 2, NICHE_L, NICHE_M, NICHE_D)
    for py in (69, 138):
        panel(body, 363, py, 96, 8, 2, NICHE_L, NICHE_M, NICHE_D)
        for kx in (370, 380, 390):
            knob(body, kx, py + 4, 2)
        for dx in (404, 409, 414, 419, 424, 429):
            for t in range(3):
                pick(body, dx + t, py + 3, METAL_M)
            pick(body, dx + 1, py + 5, METAL_D)

    panel(body, 363, 150, 96, 30, 2, NICHE_L, NICHE_M, NICHE_D)
    for y in range(153, 178, 2):
        for x in range(366, 457):
            pick(body, x, y, METAL_D)

    for kx in (376, 394, 412, 430):
        knob(body, kx, 192, 4)
    accents = (ACC_PINK, ACC_YELLOW, ACC_CYAN)
    for i in range(8):
        accent = accents[(i // 3) % 3] if i % 3 == 0 else None
        button(body, 367 + i * 11, 199, 9, 7, accent)

    panel(body, 10, 211, 56, 14, 2, PLASTIC_L, PLASTIC_M, PLASTIC_D)
    glyphs = {
        "Х": ("101", "101", "010", "101", "101"),
        "Л": ("011", "101", "101", "101", "101"),
        "А": ("010", "101", "111", "101", "101"),
        "М": ("101", "111", "111", "101", "101"),
        "-": ("000", "000", "111", "000", "000"),
        "0": ("111", "101", "101", "101", "111"),
        "7": ("111", "001", "010", "010", "010"),
    }
    gx = 15
    for ch in "ХЛАМ-07":
        for gj, row in enumerate(glyphs[ch]):
            for gi, bit in enumerate(row):
                if bit == "1":
                    pick(body, gx + gi, 214 + gj, ACC_YELLOW)
        gx += 4
    for i in range(14, 62):
        pick(body, i, 221, ACC_PINK)
        pick(body, i, 222, ACC_PINK if i % 2 == 0 else PLASTIC_D)

    panel(body, 72, 211, 82, 14, 2, NICHE_L, NICHE_M, NICHE_D)
    for j in range(213, 220):
        for i in range(76, 150):
            edge = j in (213, 219) or i in (76, 149)
            pick(body, i, j, BLACK if edge else (TAPE_M if j >= 216 else TAPE_L))
    for rx in (88, 138):
        disc(body, rx, 216, 2, BLACK)
        pick(body, rx, 216, TAPE_L)
    for i in range(96, 130):
        pick(body, i, 216, BLACK if i % 3 else TAPE_L)
    for i in range(78, 148):
        pick(body, i, 222, BLACK)

    panel(body, 160, 211, 150, 14, 2, NICHE_L, NICHE_M, NICHE_D)
    for tx in range(166, 304, 4):
        long_tick = (tx - 166) % 20 == 0
        for j in range(214, 219 if long_tick else 217):
            pick(body, tx, j, METAL_L if long_tick else METAL_M)
    for j in range(213, 223):
        pick(body, 226, j, ACC_RED)
        pick(body, 227, j, ACC_RED)
    for i in range(166, 304):
        pick(body, i, 221, METAL_D)

    for lx, lc in ((324, (70, 230, 90)), (334, (240, 190, 60)), (344, (80, 20, 20))):
        disc(body, lx, 218, 3, BLACK)
        disc(body, lx, 218, 2, lc)

    for vx in range(360, 384, 3):
        for j in range(213, 223):
            pick(body, vx, j, BLACK)
            pick(body, vx + 1, j, PLASTIC_L)

    for cx in (22, 452):
        pass

    disc(body, 396, 218, 3, BLACK)
    disc(body, 396, 218, 2, ACC_RED)
    pick(body, 395, 217, (255, 130, 110))

    panel(body, 412, 211, 42, 14, 3, METAL_L, METAL_M, METAL_D)
    for j in (222, 223):
        for i in range(415, 451):
            pick(body, i, j, ACC_RED)
    for i in range(418, 448, 3):
        pick(body, i, 215, METAL_D)
        pick(body, i, 218, METAL_D)

    for sx, sy in ((8, 8), (456, 8), (8, 224), (456, 224), (361, 10), (459, 10), (361, 205), (459, 205)):
        disc(body, sx, sy, 1, METAL_D)
        pick(body, sx, sy, BLACK)

    panel(body, 14, 227, 452, 5, 2, PLASTIC_M, PLASTIC_D, BLACK)
    panel(body, 40, 229, 44, 3, 1, BLACK, BLACK, BLACK)
    panel(body, 396, 229, 44, 3, 1, BLACK, BLACK, BLACK)

    traces = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(traces)

    for (sx, sy, sw, sh) in ((100, 219, 4, 8), (240, 220, 3, 7), (330, 221, 5, 6), (8, 195, 8, 14)):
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

    for _ in range(30):
        x = rng.randint(10, 452)
        y = rng.randint(10, 200)
        ln = rng.randint(3, 8)
        dx, dy = rng.choice(((1, 0), (1, 1), (0, 1), (1, -1), (-1, 1)))
        tdraw.line([(x, y), (x + dx * ln, y + dy * ln)], fill=KNOB + (255,))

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
    return prev.resize((W * 2, H * 2), Image.NEAREST).convert("RGB")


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
    for name, (x, y, w, h, r) in zip(("cut1", "cut2", "cut3"), CUTOUTS):
        print("alpha", name, out.getpixel(((x + w // 2) * 4, (y + h // 2) * 4))[3], (x * 4, y * 4, w * 4, h * 4))
    print("alpha panel", out.getpixel((30 * 4, 215 * 4))[3])
    print("knob", Image.open(os.path.join(UI_DIR, "tv_knob.png")).size)
    print("led", Image.open(os.path.join(UI_DIR, "tv_led.png")).size)
    print("preview", Image.open(os.path.join(PREVIEW_DIR, "tv_body_preview.png")).size)


if __name__ == "__main__":
    main()
