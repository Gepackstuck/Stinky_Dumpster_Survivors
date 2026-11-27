"""Кладбище и свалка за проволокой в Paint-стиле: ячейки 72x48, у каждого вида 4 кадра (сквозняк, мухи, огонь, свет). python tools/paint/graveyard_paint.py [--export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from items_paint import BROWN, CREAM, DBROWN, DGOLD, DORANGE, GOLD, ICE, ORANGE, RUST, STEEL, DSTEEL
from sprites import BLACK, BLUE, CYAN, DGREEN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, WHITE, YELLOW, finish, new_img, paint, px, shade, union

W, H = 72, 48
DIRT = (58, 34, 20)
GRASS = (40, 120, 40)
STONE = (170, 170, 182)
DSTONE = (100, 100, 118)
SLIME = (150, 255, 60)


def patch(img, cx=36, rx=24, seed=1, col=GRASS):
    m = B(W, H, cx, 43, rx, 4, seed, 0.8, 16)
    paint(img, m, col)
    shade(img, m, DGREEN, "checker", 0.7)
    for k in range(5):
        x = cx - rx + 4 + k * (rx * 2 - 8) // 4
        paint(img, Ln(W, H, [(x, 43), (x + ((-1) ** k), 40)], 1), (90, 200, 60))
    return m


def sway(t, k=0):
    return (0, 1, 0, -1)[(t + k) % 4]


def flies(img, t, pts):
    for i, (x, y) in enumerate(pts):
        a = (t + i) % 4
        dx, dy = ((0, 0), (2, -1), (3, 1), (1, 2))[a]
        px(img, x + dx, y + dy, BLACK)
        px(img, x + dx + 1, y + dy, BLACK)
        px(img, x + dx, y + dy - 1, WHITE)


def cross(t):
    img = new_img(W, H)
    g = patch(img, 36, 24, 1)
    post = Pl(W, H, [(33, 10), (39, 9), (39, 42), (33, 42)])
    arm = Pl(W, H, [(22, 19), (50, 17), (51, 23), (23, 25)])
    sil = union(g, post, arm)
    paint(img, post, BROWN)
    paint(img, arm, BROWN)
    shade(img, union(post, arm), DBROWN, "checker", 0.9)
    paint(img, Ln(W, H, [(36, 12), (36, 40)], 1), (150, 90, 40))
    paint(img, B(W, H, 36, 21, 2, 2, 3, 0.1, 6), STEEL)
    rag = Pl(W, H, [(48, 23), (54 + sway(t), 28), (52 + sway(t), 33), (47, 26)])
    paint(img, rag, (200, 200, 190))
    sil = union(sil, rag)
    out = finish(img, sil)
    for k, x in enumerate((20, 28, 46, 52)):
        paint(out, Ln(W, H, [(x, 43), (x + sway(t, k) * 2, 37)], 1), (100, 220, 60))
    return out


def tombstone(t):
    img = new_img(W, H)
    g = patch(img, 36, 26, 2)
    body = union(R(W, H, 22, 18, 50, 42), B(W, H, 36, 18, 14, 10, 3, 0.4, 14))
    sil = union(g, body)
    paint(img, body, STONE)
    shade(img, body, DSTONE, "checker", 0.9)
    paint(img, R(W, H, 34, 12, 38, 28), BLACK)
    paint(img, R(W, H, 29, 17, 43, 21), BLACK)
    paint(img, Ln(W, H, [(26, 32), (46, 32)], 1), DSTONE)
    paint(img, Ln(W, H, [(26, 36), (42, 36)], 1), DSTONE)
    paint(img, Ln(W, H, [(44, 22), (40, 30), (45, 36)], 1), BLACK)
    paint(img, B(W, H, 24, 40, 4, 2, 5, 0.4, 8), (70, 150, 50))
    paint(img, B(W, H, 47, 26, 3, 3, 6, 0.4, 8), (70, 150, 50))
    out = finish(img, sil)
    if t == 3:
        paint(out, R(W, H, 29, 25, 31, 26), RED)
        paint(out, R(W, H, 41, 25, 43, 26), RED)
    flies(out, t, [(18, 14), (54, 20), (30, 5)])
    return out


def angel(t):
    img = new_img(W, H)
    g = patch(img, 36, 22, 3)
    base = R(W, H, 26, 36, 46, 42)
    body = Pl(W, H, [(30, 36), (42, 36), (40, 18), (32, 18)])
    head = B(W, H, 36, 13, 5, 5, 4, 0.2, 10)
    wl = Pl(W, H, [(31, 20), (16, 8 - (t % 2)), (14, 24), (20, 28), (31, 30)])
    wr = Pl(W, H, [(41, 20), (56, 8 - (t % 2)), (58, 24), (52, 28), (41, 30)])
    arms = Ln(W, H, [(31, 22), (24, 15 - (t % 2)), (25, 10)], 2)
    arms2 = Ln(W, H, [(41, 22), (48, 15 - (t % 2)), (47, 10)], 2)
    sil = union(g, base, body, head, wl, wr, arms, arms2)
    paint(img, sil, STONE)
    for m in (wl, wr):
        paint(img, m, (200, 200, 215))
        shade(img, m, DSTONE, "checker", 0.9)
    paint(img, union(body, head, base), STONE)
    shade(img, union(body, base), DSTONE, "checker", 0.9)
    paint(img, B(W, H, 34, 13, 1, 1, 4, 0.1, 6), BLACK)
    paint(img, B(W, H, 38, 13, 1.5, 1.5, 5, 0.1, 6), BLACK)
    paint(img, Ln(W, H, [(34, 17), (38, 17)], 1), BLACK)
    paint(img, Ln(W, H, [(22, 22), (21, 30)], 1), (150, 150, 100))
    out = finish(img, sil)
    halo = [YELLOW, GOLD, YELLOW, WHITE][t]
    paint(out, Ln(W, H, [(31, 5), (36, 3), (41, 5)], 1), halo)
    paint(out, Ln(W, H, [(31, 5), (36, 7), (41, 5)], 1), halo)
    return out


def mound(t):
    img = new_img(W, H)
    dirt = B(W, H, 36, 38, 26, 8, 4, 0.9, 16)
    bump = B(W, H, 36, 30, 18, 8, 5, 0.9, 14)
    sil = union(dirt, bump)
    paint(img, sil, DIRT)
    shade(img, sil, (30, 16, 8), "checker", 0.8)
    for (x, y) in ((22, 38), (48, 34), (30, 40)):
        paint(img, B(W, H, x, y, 3, 2, x, 0.4, 8), (90, 60, 30))
    c1 = R(W, H, 50, 14, 52, 32)
    c2 = R(W, H, 46, 19, 56, 21)
    sil = union(sil, c1, c2)
    paint(img, c1, WHITE)
    paint(img, c2, WHITE)
    rise = (0, 2, 4, 2)[t]
    hand = union(Ln(W, H, [(24, 36), (24, 24 - rise)], 3), B(W, H, 24, 22 - rise, 4, 3, 6, 0.3, 8))
    sil = union(sil, hand)
    paint(img, hand, (190, 220, 130))
    for dx in (-3, -1, 1, 3):
        paint(img, Ln(W, H, [(24 + dx, 21 - rise), (24 + dx, 17 - rise)], 1), (190, 220, 130))
    out = finish(img, sil)
    paint(out, Ln(W, H, [(22, 40), (28, 38), (30, 41)], 1), PINK)
    return out


def crypt(t):
    img = new_img(W, H)
    box = R(W, H, 14, 14, 58, 42)
    roof = Pl(W, H, [(10, 14), (62, 14), (54, 5), (18, 5)])
    steps = R(W, H, 28, 41, 44, 44)
    sil = union(box, roof, steps)
    paint(img, sil, STONE)
    shade(img, sil, DSTONE, "checker", 0.9)
    paint(img, roof, DSTONE)
    door = union(R(W, H, 28, 22, 44, 42), B(W, H, 36, 22, 8, 7, 3, 0.2, 10))
    paint(img, door, BLACK)
    glow = [GREEN, (90, 220, 40), GREEN, (170, 255, 90)][t]
    paint(img, B(W, H, 36, 35, 5, 4, 4, 0.3, 8), glow)
    paint(img, R(W, H, 32, 30, 33, 31), WHITE)
    paint(img, R(W, H, 39, 30, 40, 31), WHITE)
    skull = B(W, H, 36, 10, 4, 3, 5, 0.1, 8)
    paint(img, skull, WHITE)
    px(img, 34, 10, BLACK)
    px(img, 38, 10, BLACK)
    paint(img, Ln(W, H, [(16, 20), (16, 40)], 1), DSTONE)
    paint(img, Ln(W, H, [(56, 20), (56, 40)], 1), DSTONE)
    paint(img, B(W, H, 20, 40, 5, 2, 6, 0.4, 8), (70, 150, 50))
    return finish(img, sil)


def coffin(t):
    img = new_img(W, H)
    g = patch(img, 36, 24, 6, DIRT)
    body = Pl(W, H, [(12, 30), (24, 18), (50, 18), (62, 30), (52, 42), (22, 42)])
    sil = union(g, body)
    paint(img, body, BROWN)
    shade(img, body, DBROWN, "checker", 0.9)
    gap = (0, 3, 6, 3)[t]
    lid = Pl(W, H, [(22, 20), (48, 20 - gap), (52, 24 - gap), (24, 26)])
    paint(img, Pl(W, H, [(24, 24), (50, 22), (54, 30), (28, 34)]), BLACK)
    paint(img, lid, (140, 80, 40))
    sil = union(sil, lid)
    paint(img, Ln(W, H, [(18, 30), (54, 30)], 1), (190, 120, 60))
    paint(img, R(W, H, 34, 28, 38, 30), GOLD)
    out = finish(img, sil)
    if gap > 2:
        for x in (32, 36, 40, 44):
            paint(out, Ln(W, H, [(x, 24), (x, 19 - gap)], 1), (190, 220, 130))
    paint(out, B(W, H, 56, 42, 4, 2, 7, 0.3, 8), PURPLE)
    return out


def fire(t):
    img = new_img(W, H)
    logs = [Ln(W, H, [(16, 40), (56, 34)], 5), Ln(W, H, [(18, 34), (54, 41)], 5)]
    ring = [B(W, H, x, 42, 3, 3, x, 0.2, 8) for x in (14, 24, 36, 48, 58)]
    sil = union(*logs, *ring)
    paint(img, sil, BROWN)
    for r in ring:
        paint(img, r, GREY_)
    paint(img, logs[0], DBROWN)
    paint(img, Ln(W, H, [(20, 38), (52, 35)], 1), (150, 90, 40))
    out = finish(img, sil)
    rng = random.Random(t * 7 + 1)
    for k, x in enumerate((26, 36, 46)):
        h = 16 + rng.randint(-3, 6) + (2 if (k + t) % 2 else 0)
        outer = Pl(W, H, [(x - 7, 36), (x - 3, 36 - h // 2), (x, 36 - h), (x + 3, 36 - h // 2), (x + 7, 36)])
        paint(out, outer, ORANGE)
        paint(out, Pl(W, H, [(x - 4, 36), (x, 36 - h + 6), (x + 4, 36)]), YELLOW)
        paint(out, Pl(W, H, [(x - 2, 36), (x, 36 - h + 11), (x + 2, 36)]), WHITE)
    for k in range(4):
        px(out, 30 + k * 4 + (t * 3) % 5, 10 + (k * 5 + t * 4) % 8, ORANGE)
    return out


GREY_ = (110, 110, 120)


def ghost(t):
    img = new_img(W, H)
    dy = (0, -2, -3, -1)[t]
    head = B(W, H, 36, 18 + dy, 14, 12, 3, 0.4, 14)
    pts = [(22, 20 + dy), (50, 20 + dy), (52, 40 + dy)]
    for k in range(6):
        pts.append((52 - k * 6.5, 40 + dy + (4 if (k + t) % 2 == 0 else 0)))
    pts.append((20, 40 + dy))
    robe = Pl(W, H, pts)
    arm = Ln(W, H, [(48, 28 + dy), (58, 24 + dy - t % 2)], 3)
    arm2 = Ln(W, H, [(24, 28 + dy), (14, 26 + dy + t % 2)], 3)
    sil = union(head, robe, arm, arm2)
    paint(img, sil, (130, 240, 255))
    shade(img, sil, (60, 150, 220), "checker", 0.9)
    paint(img, B(W, H, 30, 18 + dy, 4, 5, 4, 0.2, 8), BLACK)
    paint(img, B(W, H, 42, 17 + dy, 3, 4, 5, 0.2, 8), BLACK)
    paint(img, B(W, H, 36, 29 + dy, 5, 4, 6, 0.3, 8), BLACK)
    paint(img, R(W, H, 31, 17 + dy, 32, 18 + dy), WHITE)
    paint(img, R(W, H, 34, 27 + dy, 35, 28 + dy), WHITE)
    paint(img, R(W, H, 38, 27 + dy, 39, 28 + dy), WHITE)
    out = finish(img, sil)
    shadow = B(W, H, 36, 45, 12, 2, 8, 0.3, 10)
    paint(out, shadow, (20, 20, 40))
    return out


TOMBS = [cross, tombstone, angel, mound, crypt, coffin, fire, ghost]


def garbage(t):
    img = new_img(W, H)
    pile = union(B(W, H, 36, 36, 26, 9, 4, 0.9, 18), B(W, H, 30, 28, 14, 8, 5, 0.9, 14), B(W, H, 46, 30, 10, 7, 6, 0.9, 12))
    paint(img, pile, (70, 60, 50))
    shade(img, pile, (35, 30, 25), "checker", 0.8)
    items = [(24, 30, 6, 4, CYAN), (42, 26, 5, 4, PINK), (50, 34, 6, 3, YELLOW), (32, 36, 5, 3, GREEN), (18, 38, 5, 3, RED), (38, 40, 6, 3, BLUE)]
    sil = pile
    for k, (x, y, rx, ry, c) in enumerate(items):
        m = B(W, H, x, y, rx, ry, k + 7, 0.4, 10)
        paint(img, m, c)
        sil = union(sil, m)
    bottle = union(R(W, H, 28, 20, 33, 30), R(W, H, 29, 16, 32, 20))
    paint(img, bottle, (140, 210, 150))
    sil = union(sil, bottle)
    paint(img, Ln(W, H, [(50, 28), (58, 20)], 1), STEEL)
    out = finish(img, sil)
    flies(out, t, [(20, 22), (50, 18), (36, 12), (58, 30)])
    return out


def tires(t):
    img = new_img(W, H)
    sil = None
    rings = []
    for (x, y, rx, ry) in ((22, 38, 13, 5), (46, 38, 13, 5), (34, 31, 13, 5), (34, 24, 11, 4)):
        outer = B(W, H, x, y, rx, ry, x * y, 0.2, 14)
        inner = B(W, H, x, y, rx * 0.45, ry * 0.4, x, 0.1, 10)
        rings.append((outer, inner))
        sil = outer if sil is None else union(sil, outer)
    for outer, inner in rings:
        paint(img, outer, (35, 35, 42))
        shade(img, outer, BLACK, "checker", 0.7)
        paint(img, inner, (80, 80, 95))
    out = finish(img, sil)
    fl = [0, 2, 1, 3][t]
    paint(out, Pl(W, H, [(30, 22), (34, 10 - fl), (38, 22)]), ORANGE)
    paint(out, Pl(W, H, [(32, 22), (34, 14 - fl), (36, 22)]), YELLOW)
    paint(out, Pl(W, H, [(26, 24), (28, 17 + fl), (30, 24)]), RED)
    return out


def barrel(t):
    img = new_img(W, H)
    body = R(W, H, 22, 12, 50, 42)
    ell = B(W, H, 36, 12, 14, 4, 3, 0.1, 12)
    leak = union(Pl(W, H, [(34, 22), (40, 22), (42, 40), (30, 44)]), B(W, H, 36, 44, 14, 3, 4, 0.4, 12))
    sil = union(body, ell, leak)
    paint(img, body, (200, 90, 20))
    shade(img, body, DORANGE, "checker", 0.9)
    paint(img, R(W, H, 22, 20, 50, 22), (110, 50, 10))
    paint(img, R(W, H, 22, 32, 50, 34), (110, 50, 10))
    paint(img, ell, STEEL)
    paint(img, B(W, H, 36, 12, 8, 2, 5, 0.1, 8), SLIME)
    paint(img, leak, SLIME)
    tri = Pl(W, H, [(36, 23), (42, 31), (30, 31)])
    paint(img, tri, YELLOW)
    paint(img, Ln(W, H, [(36, 26), (36, 29)], 1), BLACK)
    out = finish(img, sil)
    for k in range(3):
        y = 8 - ((t * 3 + k * 4) % 10)
        paint(out, B(W, H, 30 + k * 6, y + 4, 2, 2, k, 0.1, 6), SLIME)
    return out


DUMPS = [garbage, tires, barrel, lambda t: garbage_alt(t)]


def garbage_alt(t):
    img = new_img(W, H)
    tv = R(W, H, 14, 18, 40, 38)
    sofa = union(R(W, H, 36, 26, 62, 40), R(W, H, 36, 18, 62, 28))
    sil = union(tv, sofa)
    paint(img, sofa, (200, 40, 120))
    shade(img, sofa, DPINK, "checker", 0.9)
    paint(img, tv, DGREY)
    paint(img, R(W, H, 17, 21, 37, 35), BLACK)
    noise = random.Random(t)
    for _ in range(26):
        px(img, noise.randint(18, 36), noise.randint(22, 34), noise.choice([WHITE, CYAN, GREY]))
    paint(img, Ln(W, H, [(22, 18), (16, 8)], 1), STEEL)
    paint(img, Ln(W, H, [(32, 18), (38, 8)], 1), STEEL)
    paint(img, Ln(W, H, [(40, 30), (60, 30)], 1), (120, 20, 70))
    return finish(img, union(sil, Ln(W, H, [(22, 18), (16, 8)], 1), Ln(W, H, [(32, 18), (38, 8)], 1)))


def sheet(fns):
    out = new_img(W * 4 * len(fns), H)
    for k, fn in enumerate(fns):
        for t in range(4):
            out.alpha_composite(fn(t), ((k * 4 + t) * W, 0))
    return out


if __name__ == "__main__":
    tombs, dumps = sheet(TOMBS), sheet(DUMPS)
    k = 2
    pv = Image.new("RGBA", (W * 12 * k, H * 2 * k), (46, 38, 58, 255))
    for i in range(12):
        src = tombs if i < 8 else dumps
        j = i if i < 8 else i - 8
        pv.alpha_composite(src.crop((j * 4 * W, 0, j * 4 * W + W, H)).resize((W * k, H * k), Image.NEAREST), (i * W * k, 0))
        pv.alpha_composite(src.crop((j * 4 * W + 3 * W, 0, j * 4 * W + 4 * W, H)).resize((W * k, H * k), Image.NEAREST), (i * W * k, H * k))
    pv.save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "graveyard.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "sprites")
        tombs.save(os.path.join(d, "border_tombs.png"))
        dumps.save(os.path.join(d, "border_dumps.png"))
        print("exported", tombs.size, dumps.size)
