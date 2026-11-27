"""Дома и болото за проволокой в Paint-стиле: пять построек и пять болотных объектов, у каждого 4 кадра (окна, дым, пузыри, глаза). python tools/paint/buildings_paint.py [--export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from items_paint import BROWN, CREAM, DBROWN, DGOLD, DORANGE, GOLD, ICE, ORANGE, RUST, STEEL, DSTEEL
from sprites import BLACK, BLUE, CYAN, DGREEN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, WHITE, YELLOW, finish, new_img, paint, px, shade, union

SLIME = (150, 255, 60)
CONCRETE = (140, 140, 152)
DCONC = (84, 84, 100)
BRICK = (170, 40, 40)
DBRICK = (100, 20, 30)
LIGHTS = [YELLOW, CYAN, PINK, (255, 180, 90)]


def window(img, x, y, w, h, t, seed, lit_p=0.55, dark=BLACK):
    rng = random.Random(seed * 31 + t // 2 * (1 if seed % 3 == 0 else 0))
    lit = rng.random() < lit_p
    paint(img, R(img.width, img.height, x, y, x + w - 1, y + h - 1), rng.choice(LIGHTS) if lit else dark)
    if lit and rng.random() < 0.18:
        paint(img, B(img.width, img.height, x + w / 2, y + h * 0.65, w * 0.28, h * 0.3, seed, 0.1, 6), BLACK)
        paint(img, R(img.width, img.height, x + w // 2 - 1, y + h // 2 - 2, x + w // 2, y + h // 2 - 2), WHITE)
    if not lit and rng.random() < 0.2:
        px(img, x + 1, y + 1, RED)
        px(img, x + w - 2, y + 1, RED)


def smoke(img, x, y, t, n=4):
    for k in range(n):
        yy = y - k * 5 - (t * 2) % 5
        paint(img, B(img.width, img.height, x + math.sin(k + t) * 2, yy, 2.5 + k * 0.6, 2 + k * 0.4, k + 1, 0.3, 8), (150, 150, 160) if k % 2 == 0 else (110, 110, 125))


def panel_block(t):
    W, H = 216, 118
    img = new_img(W, H)
    body = R(W, H, 4, 12, W - 5, H - 2)
    roof = R(W, H, 2, 8, W - 3, 13)
    paint(img, body, CONCRETE)
    shade(img, body, DCONC, "checker", 0.8)
    paint(img, roof, DCONC)
    sil = union(body, roof)
    for fl in range(5):
        for c in range(9):
            x, y = 12 + c * 22, 18 + fl * 18
            window(img, x, y, 12, 11, t, fl * 9 + c)
            paint(img, R(W, H, x - 2, y + 11, x + 13, y + 12), DGREY)
            if (fl + c) % 4 == 0:
                paint(img, Ln(W, H, [(x - 1, y + 13), (x + 12, y + 13)], 1), WHITE)
    door = R(W, H, 96, 100, 118, H - 2)
    paint(img, door, BLACK)
    for dx in (100, 112):
        paint(img, R(W, H, dx, 106, dx + 2, 107), RED if t % 3 else WHITE)
    paint(img, R(W, H, 94, 98, 120, 100), DGREY)
    for (x, y, w, h) in ((30, 40, 16, 4), (150, 70, 22, 4)):
        paint(img, R(W, H, x, y, x + w, y + h), PINK)
    paint(img, B(W, H, 170, 100, 18, 10, 4, 0.8, 12), (70, 40, 90))
    for x in (60, 120, 180):
        paint(img, Ln(W, H, [(x, 12), (x, 20 + (x % 7))], 1), RUST)
    paint(img, Ln(W, H, [(30, 20), (27, 60)], 2), (60, 200, 60))
    out = finish(img, sil)
    for (x, y) in ((40, 0), (150, 2)):
        paint(out, Ln(W, H, [(x, 8), (x, y + 2)], 1), STEEL)
        paint(out, B(W, H, x, y + 3, 6, 4, x, 0.1, 8), WHITE)
        paint(out, B(W, H, x + 1, y + 3, 2, 2, x, 0.1, 6), RED if t % 2 else DGREY)
    smoke(out, 100, 8, t, 3)
    return out


def brick_house(t):
    W, H = 198, 110
    img = new_img(W, H)
    body = R(W, H, 8, 38, W - 9, H - 2)
    roof = Pl(W, H, [(2, 40), (24, 18), (W - 25, 18), (W - 3, 40)])
    sil = union(body, roof)
    paint(img, body, BRICK)
    shade(img, body, DBRICK, "checker", 0.8)
    for y in range(42, H - 4, 6):
        paint(img, Ln(W, H, [(9, y), (W - 10, y)], 1), DBRICK)
    paint(img, roof, ORANGE)
    shade(img, roof, DORANGE, "stripes", 0.9)
    for fl in range(2):
        for c in range(5):
            x, y = 22 + c * 34, 46 + fl * 30
            window(img, x, y, 14, 16, t, fl * 5 + c, 0.5, (30, 10, 20))
            paint(img, Ln(W, H, [(x + 7, y), (x + 7, y + 15)], 1), BLACK)
            paint(img, Ln(W, H, [(x, y + 8), (x + 13, y + 8)], 1), BLACK)
    paint(img, R(W, H, 84, 84, 106, H - 2), DBROWN)
    paint(img, R(W, H, 86, 86, 104, H - 2), BROWN)
    paint(img, B(W, H, 98, 98, 2, 2, 3, 0.1, 6), GOLD)
    paint(img, Ln(W, H, [(84, 84), (106, 84)], 1), BLACK)
    paint(img, B(W, H, 60, 74, 5, 6, 5, 0.5, 8), RED)
    paint(img, Ln(W, H, [(40, 66), (46, 80)], 1), RED)
    ch1 = R(W, H, 40, 6, 50, 22)
    ch2 = R(W, H, W - 52, 6, W - 42, 22)
    out = finish(img, union(sil, ch1, ch2))
    paint(out, ch1, DGREY)
    paint(out, ch2, DGREY)
    smoke(out, 45, 6, t)
    smoke(out, W - 47, 6, t + 2)
    return out


def shack(t):
    W, H = 178, 94
    img = new_img(W, H)
    body = R(W, H, 10, 40, W - 11, H - 2)
    roof = Pl(W, H, [(2, 42), (W // 2, 16), (W - 3, 42)])
    sil = union(body, roof)
    paint(img, body, BROWN)
    shade(img, body, DBROWN, "checker", 0.9)
    for x in range(14, W - 12, 8):
        paint(img, Ln(W, H, [(x, 42), (x, H - 3)], 1), DBROWN)
    paint(img, roof, (90, 90, 105))
    shade(img, roof, DGREY, "stripes", 0.9)
    for (x, y) in ((50, 30), (120, 28)):
        paint(img, R(W, H, x, y, x + 14, y + 3), RUST)
    door = R(W, H, 28, 58, 54, H - 2)
    paint(img, door, BLACK)
    for dx in (34, 46):
        paint(img, B(W, H, dx, 70, 3, 3, dx, 0.1, 8), YELLOW if t % 4 else WHITE)
        paint(img, R(W, H, dx, 70, dx + 1, 71), BLACK)
    window(img, 80, 56, 22, 18, t, 7, 0.9)
    window(img, 112, 56, 22, 18, t, 8, 0.9)
    paint(img, Ln(W, H, [(80, 56), (134, 56)], 1), BLACK)
    paint(img, B(W, H, 150, 86, 6, 3, 4, 0.3, 8), STEEL)
    paint(img, B(W, H, 66, 84, 4, 4, 5, 0.1, 8), GOLD)
    ch = R(W, H, 100, 8, 110, 30)
    out = finish(img, union(sil, ch))
    paint(out, ch, DGREY)
    smoke(out, 105, 8, t)
    return out


def khrush(t):
    W, H = 190, 104
    img = new_img(W, H)
    body = R(W, H, 4, 14, W - 5, H - 2)
    roof = Pl(W, H, [(0, 15), (14, 4), (W - 15, 4), (W, 15)])
    sil = union(body, roof)
    paint(img, body, (230, 220, 150))
    shade(img, body, (170, 160, 90), "checker", 0.8)
    paint(img, roof, RUST)
    for fl in range(3):
        for c in range(7):
            x, y = 12 + c * 25, 20 + fl * 26
            window(img, x, y, 14, 14, t, 50 + fl * 7 + c)
            paint(img, R(W, H, x - 2, y + 14, x + 15, y + 16), DGREY)
    line = Ln(W, H, [(20, 38), (80, 44 + (t % 2)), (140, 38)], 1)
    paint(img, line, WHITE)
    for x in (44, 86, 118):
        paint(img, Pl(W, H, [(x, 41), (x + 8, 41), (x + 7, 52 + t % 2), (x + 1, 52)]), [RED, CYAN, YELLOW][x % 3])
    paint(img, R(W, H, 80, 84, 110, H - 2), BLACK)
    paint(img, R(W, H, 78, 82, 112, 85), DGREY)
    paint(img, Ln(W, H, [(30, 70), (24, 100)], 2), (60, 200, 60))
    paint(img, B(W, H, 150, 96, 14, 5, 6, 0.8, 10), (70, 40, 90))
    return finish(img, union(sil, line))


def kiosk(t):
    W, H = 150, 82
    img = new_img(W, H)
    body = R(W, H, 10, 26, W - 11, H - 2)
    awn = Pl(W, H, [(4, 30), (W - 5, 30), (W - 12, 14), (12, 14)])
    sil = union(body, awn)
    paint(img, body, (60, 120, 190))
    shade(img, body, BLUE, "checker", 0.9)
    for k in range(7):
        paint(img, Pl(W, H, [(12 + k * 18, 14), (30 + k * 18, 14), (28 + k * 18, 30), (10 + k * 18, 30)]), RED if k % 2 == 0 else WHITE)
    paint(img, R(W, H, 20, 38, W - 21, 62), BLACK)
    hang = [Ln(W, H, [(30 + k * 20, 38), (30 + k * 20, 48 + (t + k) % 3)], 2) for k in range(5)]
    for k, hh in enumerate(hang):
        paint(img, hh, (200, 120, 60) if k % 2 else (170, 80, 40))
    paint(img, B(W, H, 76, 56, 14, 5, 3, 0.1, 10), (240, 220, 160))
    sign = R(W, H, 30, 4, W - 31, 13)
    paint(img, sign, BLACK)
    glow = [YELLOW, PINK, YELLOW, CYAN][t]
    for k in range(9):
        paint(img, R(W, H, 36 + k * 9, 6, 41 + k * 9, 11), glow if (k + t) % 3 else (60, 40, 60))
    paint(img, R(W, H, 20, 62, W - 21, 66), STEEL)
    paint(img, B(W, H, 118, 76, 6, 3, 5, 0.5, 8), (110, 70, 10))
    return finish(img, union(sil, sign))


HOUSES = [panel_block, brick_house, shack, khrush, kiosk]


def toxic_pond(t):
    W, H = 238, 66
    img = new_img(W, H)
    pond = B(W, H, 119, 40, 112, 22, 4, 4.0, 26)
    paint(img, pond, (70, 160, 40))
    shade(img, pond, DGREEN, "checker", 0.8)
    inner = B(W, H, 119, 40, 96, 16, 5, 3.0, 22)
    paint(img, inner, SLIME)
    shade(img, inner, (80, 200, 40), "checker", 1.0)
    hole = B(W, H, 90, 38, 16, 6, 6, 0.4, 12)
    paint(img, hole, BLACK)
    sil = union(pond)
    rng = random.Random(t)
    for k in range(6):
        x = 40 + k * 28 + (t * 5) % 11
        r = 2 + (k + t) % 3
        paint(img, B(W, H, x, 38 + (k % 3) * 5, r, r, k, 0.1, 8), (190, 255, 120))
        px(img, x - 1, 38 + (k % 3) * 5 - 1, WHITE)
    for (x, y) in ((150, 46), (182, 36)):
        paint(img, R(W, H, x, y, x + 3, y + 2), RED)
    paint(img, Ln(W, H, [(40, 42), (60, 46), (74, 42)], 1), WHITE)
    out = finish(img, sil)
    for x in (14, 222):
        paint(out, Ln(W, H, [(x, 44), (x + (2 if x < 100 else -2) + (t % 2), 6)], 2), BROWN)
        paint(out, R(W, H, x - 1 + (t % 2), 4, x + 2 + (t % 2), 14), DBROWN)
    paint(out, B(W, H, 160, 30 - (t % 2), 5, 4, 7, 0.2, 8), GREEN)
    paint(out, B(W, H, 158, 28 - (t % 2), 1, 1, 7, 0.1, 6), WHITE)
    paint(out, B(W, H, 162, 28 - (t % 2), 1, 1, 8, 0.1, 6), WHITE)
    return out


def dead_trees(t):
    W, H = 202, 114
    img = new_img(W, H)
    mud = B(W, H, 101, 104, 96, 8, 3, 1.0, 20)
    parts = [mud]
    paint(img, mud, (70, 40, 90))
    paint(img, B(W, H, 101, 105, 70, 4, 4, 0.8, 16), (200, 190, 20))
    for k, (x, hgt, lean) in enumerate(((26, 86, -8), (62, 70, 6), (104, 96, -4), (146, 74, 8), (178, 88, -6))):
        trunk = Ln(W, H, [(x, 106), (x + lean, 106 - hgt)], 5)
        b1 = Ln(W, H, [(x + lean * 0.5, 106 - hgt * 0.5), (x + lean * 0.5 - 18, 106 - hgt * 0.75)], 3)
        b2 = Ln(W, H, [(x + lean * 0.8, 106 - hgt * 0.8), (x + lean * 0.8 + 16, 106 - hgt * 0.95)], 3)
        parts += [trunk, b1, b2]
        for m in (trunk, b1, b2):
            paint(img, m, (110, 70, 40))
        paint(img, Ln(W, H, [(x - 1, 100), (x + lean * 0.9 - 1, 106 - hgt + 4)], 1), DBROWN)
        ex, ey = x + lean * 0.5 + (4 if k % 2 else -4), 106 - hgt * 0.45
        paint(img, B(W, H, ex, ey, 3, 3, k, 0.1, 8), WHITE)
        paint(img, R(W, H, int(ex), int(ey) + (t % 2) - 1, int(ex) + 1, int(ey) + (t % 2)), BLACK)
        for m_i in range(3):
            sway = (0, 1, 0, -1)[(t + m_i + k) % 4]
            paint(img, Ln(W, H, [(x + lean * 0.7 + m_i * 5 - 5, 106 - hgt * 0.8), (x + lean * 0.7 + m_i * 5 - 5 + sway, 106 - hgt * 0.8 + 14)], 1), GREEN)
    return finish(img, union(*parts))


def mushrooms(t):
    W, H = 190, 96
    img = new_img(W, H)
    base = B(W, H, 95, 88, 88, 7, 3, 0.9, 18)
    paint(img, base, (60, 40, 70))
    parts = [base]
    for k, (x, hgt, cap_r, col) in enumerate(((30, 40, 22, PINK), (80, 66, 30, RED), (136, 50, 24, CYAN), (170, 30, 14, YELLOW))):
        stem = R(W, H, x - 5, 88 - hgt, x + 5, 88)
        cap = B(W, H, x, 88 - hgt, cap_r, cap_r * 0.55, k + 3, 0.5, 14)
        parts += [stem, cap]
        paint(img, stem, CREAM)
        shade(img, stem, GREY, "checker", 0.9)
        paint(img, cap, col)
        shade(img, cap, DPURPLE if col != YELLOW else DORANGE, "checker", 0.9)
        for d in range(4):
            paint(img, B(W, H, x - cap_r * 0.6 + d * cap_r * 0.4, 88 - hgt - 2 + (d % 2) * 3, 2, 2, d, 0.1, 6), WHITE)
        paint(img, R(W, H, x - 2, 88 - hgt + 8, x - 1, 88 - hgt + 9), BLACK)
        paint(img, R(W, H, x + 2, 88 - hgt + 8, x + 3, 88 - hgt + 9), BLACK)
        paint(img, Ln(W, H, [(x - 2, 88 - hgt + 13), (x + 3, 88 - hgt + 13)], 1), BLACK)
    out = finish(img, union(*parts))
    for k in range(7):
        x = 24 + k * 24 + (t * 4) % 8
        y = 60 - ((t * 6 + k * 9) % 36)
        px(out, x, y, (190, 255, 120))
        px(out, x + 1, y, (190, 255, 120))
    return out


def tentacles(t):
    W, H = 220, 100
    img = new_img(W, H)
    muck = B(W, H, 110, 90, 100, 9, 3, 1.0, 20)
    parts = [muck]
    paint(img, muck, (70, 40, 90))
    paint(img, B(W, H, 110, 91, 72, 5, 4, 0.8, 16), (130, 220, 40))
    for k, (x, hgt) in enumerate(((30, 60), (70, 84), (112, 70), (156, 88), (192, 54))):
        pts = []
        for i in range(9):
            yy = 90 - i * hgt / 8
            pts.append((x + math.sin(i * 0.8 + k + t * 1.5) * (3 + i * 0.9), yy))
        ten = Ln(W, H, pts, 6)
        parts.append(ten)
        paint(img, ten, PURPLE if k % 2 else (190, 60, 120))
        shade(img, ten, DPURPLE, "checker", 0.9)
        tip = B(W, H, pts[-1][0], pts[-1][1], 5, 5, k, 0.2, 8)
        parts.append(tip)
        paint(img, tip, PINK)
        for i in range(2, 8, 2):
            paint(img, B(W, H, pts[i][0] + 2, pts[i][1], 1.5, 1.5, i, 0.1, 6), WHITE)
        paint(img, B(W, H, pts[-1][0], pts[-1][1], 3, 3, k, 0.1, 8), WHITE)
        paint(img, R(W, H, int(pts[-1][0]) + (t % 2) - 1, int(pts[-1][1]) - 1, int(pts[-1][0]) + (t % 2), int(pts[-1][1])), BLACK)
    return finish(img, union(*parts))


def sunk_bath(t):
    W, H = 200, 70
    img = new_img(W, H)
    pond = B(W, H, 100, 52, 94, 14, 3, 2.0, 22)
    paint(img, pond, (110, 80, 140))
    shade(img, pond, (60, 40, 90), "checker", 0.8)
    tub = union(R(W, H, 60, 24, 140, 50), B(W, H, 100, 24, 40, 6, 4, 0.1, 12), B(W, H, 100, 50, 40, 5, 5, 0.1, 12))
    paint(img, tub, WHITE)
    shade(img, tub, GREY, "checker", 0.8)
    inner = B(W, H, 100, 25, 36, 5, 6, 0.1, 12)
    paint(img, inner, SLIME)
    paint(img, Ln(W, H, [(150, 40), (166, 28)], 3), STEEL)
    paint(img, B(W, H, 168, 26, 4, 3, 5, 0.2, 8), STEEL)
    frog = B(W, H, 118, 20 - (t % 2) * 2, 7, 5, 7, 0.2, 10)
    paint(img, frog, GREEN)
    paint(img, B(W, H, 114, 15 - (t % 2) * 2, 3, 3, 8, 0.1, 8), WHITE)
    paint(img, B(W, H, 122, 15 - (t % 2) * 2, 3, 3, 9, 0.1, 8), WHITE)
    paint(img, R(W, H, 114, 15 - (t % 2) * 2, 114, 16 - (t % 2) * 2), BLACK)
    paint(img, R(W, H, 123, 15 - (t % 2) * 2, 123, 16 - (t % 2) * 2), BLACK)
    for k in range(4):
        x = 30 + k * 45 + (t * 3) % 6
        paint(img, B(W, H, x, 56, 3, 2, k, 0.1, 8), (190, 255, 120))
    return finish(img, union(pond, tub, frog, Ln(W, H, [(150, 40), (166, 28)], 3)))


SWAMPS = [toxic_pond, dead_trees, mushrooms, tentacles, sunk_bath]


def sheet(fn):
    frames = [fn(t) for t in range(4)]
    w, h = frames[0].size
    out = new_img(w * 4, h)
    for t, f in enumerate(frames):
        out.alpha_composite(f, (t * w, 0))
    return out


if __name__ == "__main__":
    items = [("border_house_%d" % i, sheet(f)) for i, f in enumerate(HOUSES)] + [("border_swamp_%d" % i, sheet(f)) for i, f in enumerate(SWAMPS)]
    prev = Image.new("RGBA", (2 * 230 + 20, sum(im.height for _, im in items[:5]) // 1 + 70), (46, 38, 58, 255))
    y = 4
    for n, im in items[:5]:
        w = im.width // 4
        prev.alpha_composite(im.crop((0, 0, w, im.height)), (4, y))
        prev.alpha_composite(im.crop((2 * w, 0, 3 * w, im.height)), (w + 12, y)) if w < 230 else None
        y += im.height + 6
    prev.crop((0, 0, prev.width, y)).save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "houses.png"))
    prev2 = Image.new("RGBA", (500, sum(im.height for _, im in items[5:]) + 40), (46, 38, 58, 255))
    y = 4
    for n, im in items[5:]:
        w = im.width // 4
        prev2.alpha_composite(im.crop((0, 0, w, im.height)), (4, y))
        y += im.height + 6
    prev2.crop((0, 0, 500, y)).save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "swamps.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "sprites")
        for n, im in items:
            im.save(os.path.join(d, n + ".png"))
        print("exported", len(items))
