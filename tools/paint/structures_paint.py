"""Постройки-компаньоны, схрон и ящик с неба в Paint-стиле: лампа (4 кадра), мина (4), миномёт (4), турель (8 направлений x 2 ряда), схрон (2), ящик."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from sprites import (BLACK, BLUE, BROWN, CYAN, DGREEN, DGREY, DPINK, GREEN, GREY, PINK, PURPLE, RED, WHITE, YELLOW, finish, new_img, paint, px, shade, union)

ORANGE = (255, 122, 0)
DBROWN = (70, 38, 16)
STEEL = (140, 150, 175)
DSTEEL = (70, 78, 100)
RUST = (170, 70, 25)
CREAM = (240, 226, 190)
DORANGE = (150, 60, 0)


def sheet(frames):
    w, h = frames[0].size
    out = new_img(w * len(frames), h)
    for i, f in enumerate(frames):
        out.alpha_composite(f, (i * w, 0))
    return out


def lamp(i):
    W, H = 20, 28
    img = new_img(W, H)
    post = R(W, H, 9, 11, 11, 26)
    base = R(W, H, 5, 24, 14, 27)
    head = Pl(W, H, [(4, 11), (15, 11), (14, 4), (5, 4)])
    cap = Pl(W, H, [(3, 4), (16, 4), (10, 1)])
    sil = union(post, base, head, cap)
    paint(img, sil, RUST)
    shade(img, sil, DBROWN, "checker", 0.9)
    paint(img, Pl(W, H, [(6, 9), (13, 9), (12, 5), (7, 5)]), (150, 220, 20) if i % 2 == 0 else YELLOW)
    paint(img, B(W, H, 9.5, 7, 1.5, 1.5, 3, 0.1, 6), WHITE)
    out = finish(img, sil)
    for k in range(3):
        for j in range(5):
            px(out, int(3 + k * 6 + 1.2 * math.sin(j * 0.9 + k + i)), 3 - j + (i % 2), GREEN)
    return out


def mine(i):
    W, H = 16, 10
    img = new_img(W, H)
    disc = B(W, H, 8, 6, 7, 3, 4, 0.3, 12)
    dome = R(W, H, 5, 2, 10, 4)
    caps = [B(W, H, 3 + k * 3, 6, 1, 1, k, 0.1, 6) for k in range(4)]
    sil = union(disc, dome)
    paint(img, disc, STEEL)
    shade(img, disc, DSTEEL, "checker", 1.0)
    for k, c in enumerate(caps):
        paint(img, c, (RED, YELLOW, CYAN, GREEN)[k])
    paint(img, dome, RED if i % 2 == 0 else YELLOW)
    px(img, 7, 2, WHITE)
    return finish(img, sil)


def mortar(i):
    W, H = 28, 24
    img = new_img(W, H)
    basket = Pl(W, H, [(3, 11), (22, 11), (20, 19), (5, 19)])
    tube = Pl(W, H, [(11, 12), (15, 12), (23, 2), (19, 0)])
    w1 = B(W, H, 7, 21, 2.5, 2.5, 4, 0.2, 8)
    w2 = B(W, H, 18, 21, 2.5, 2.5, 5, 0.2, 8)
    sil = union(basket, tube, w1, w2)
    paint(img, tube, DSTEEL)
    paint(img, basket, STEEL)
    for x in (7, 11, 15, 19):
        paint(img, Ln(W, H, [(x, 12), (x - 1, 19)], 1), DSTEEL)
    paint(img, Ln(W, H, [(5, 15), (21, 15)], 1), DSTEEL)
    paint(img, Ln(W, H, [(5, 19), (20, 19)], 1), RUST)
    paint(img, w1, BLACK)
    paint(img, w2, BLACK)
    px(img, 7, 21, GREY)
    px(img, 18, 21, GREY)
    out = finish(img, sil)
    if i == 2:
        paint(out, Pl(W, H, [(17, 0), (22, 0), (27, 3), (22, 4)]), ORANGE)
        paint(out, Pl(W, H, [(20, 1), (24, 2), (21, 3)]), YELLOW)
    elif i == 3:
        paint(out, B(W, H, 23, 1, 3, 2, 4, 0.5, 8), GREY)
    else:
        px(out, 22, 1, YELLOW if i else GREY)
    return out


def turret(aim, charging):
    W = H = 34
    img = new_img(W, H)
    ang = aim * math.pi / 4
    body = Pl(W, H, [(8, 14), (26, 14), (24, 31), (10, 31)])
    rim = R(W, H, 7, 12, 27, 15)
    dome = B(W, H, 17, 15, 6, 4, 4, 0.3, 10)
    tip = (17 + 11 * math.cos(ang), 16 + 11 * math.sin(ang))
    barrel = Ln(W, H, [(17, 16), tip], 5 if charging else 4)
    sil = union(body, rim, dome, barrel)
    paint(img, body, RUST)
    shade(img, body, DBROWN, "checker", 0.9)
    paint(img, rim, GREY)
    paint(img, Ln(W, H, [(11, 18), (12, 29)], 2), DORANGE)
    paint(img, dome, DSTEEL)
    paint(img, B(W, H, 16, 14, 2, 1.5, 5, 0.1, 6), STEEL)
    paint(img, barrel, DSTEEL if not charging else (200, 40, 60))
    paint(img, Ln(W, H, [(17, 16), tip], 2 if charging else 1), STEEL if not charging else ORANGE)
    paint(img, B(W, H, round(tip[0]), round(tip[1]), 1.5, 1.5, 6, 0.1, 6), RED if charging else BLACK)
    if charging:
        paint(img, B(W, H, round(tip[0] + 2 * math.cos(ang)), round(tip[1] + 2 * math.sin(ang)), 2, 2, 7, 0.1, 6), YELLOW)
    paint(img, B(W, H, 22, 24, 2, 2, 6, 0.4, 8), BLACK)
    return finish(img, sil)


def turret_sheet():
    out = new_img(34 * 8, 34 * 2)
    for ch in (0, 1):
        for a in range(8):
            out.alpha_composite(turret(a, bool(ch)), (a * 34, ch * 34))
    return out


def stash(opened):
    W, H = 32, 26
    img = new_img(W, H)
    box = Pl(W, H, [(2, 10), (30, 10), (29, 25), (3, 25)])
    paint(img, box, (40, 130, 70))
    shade(img, box, DGREEN, "checker", 0.9)
    paint(img, R(W, H, 2, 10, 30, 12), DGREY)
    paint(img, Ln(W, H, [(7, 14), (7, 23)], 1), DGREEN)
    paint(img, Ln(W, H, [(16, 14), (16, 23)], 1), DGREEN)
    paint(img, Ln(W, H, [(25, 14), (25, 23)], 1), DGREEN)
    paint(img, B(W, H, 20, 20, 3, 2, 4, 0.5, 8), (110, 70, 10))
    paint(img, B(W, H, 9, 17, 2, 1.5, 5, 0.4, 8), RED)
    paint(img, R(W, H, 14, 12, 18, 14), YELLOW)
    if not opened:
        lid = Pl(W, H, [(1, 11), (31, 11), (30, 6), (2, 6)])
        paint(img, lid, DGREY)
        paint(img, R(W, H, 3, 7, 29, 8), GREY)
        sil = union(box, lid)
    else:
        lid = Pl(W, H, [(2, 10), (30, 10), (32, 3), (4, 0)])
        bits = [B(W, H, 9, 9, 3, 2, 6, 0.4, 8), B(W, H, 17, 8, 3, 2.5, 7, 0.4, 8), B(W, H, 24, 9, 3, 2, 8, 0.4, 8)]
        paint(img, lid, DGREY)
        paint(img, bits[0], YELLOW)
        paint(img, bits[1], PINK)
        paint(img, bits[2], CYAN)
        sil = union(box, lid, *bits)
    return finish(img, sil)


def crate():
    W, H = 22, 20
    img = new_img(W, H)
    box = R(W, H, 1, 3, 20, 18)
    paint(img, box, TAN_)
    shade(img, box, BROWN, "checker", 0.9)
    paint(img, R(W, H, 1, 3, 20, 5), DBROWN)
    paint(img, R(W, H, 1, 16, 20, 18), DBROWN)
    paint(img, R(W, H, 8, 6, 13, 15), RED)
    paint(img, R(W, H, 5, 9, 16, 12), RED)
    paint(img, Ln(W, H, [(6, 0), (10, 3), (15, 0)], 1), YELLOW)
    return finish(img, union(box, Ln(W, H, [(6, 0), (10, 3), (15, 0)], 1)))


TAN_ = (200, 120, 50)

SHEETS = {
    "structure_lamp": lambda: sheet([lamp(i) for i in range(4)]),
    "structure_mine": lambda: sheet([mine(i) for i in range(4)]),
    "structure_mortar": lambda: sheet([mortar(i) for i in range(4)]),
    "structure_turret": turret_sheet,
    "stash_dumpster": lambda: sheet([stash(False), stash(True)]),
    "airdrop_crate": crate,
}


if __name__ == "__main__":
    k = 4
    rows = [fn() for fn in SHEETS.values()]
    out = Image.new("RGBA", (max(r.width for r in rows) * k, sum(r.height * k + 6 for r in rows)), (46, 38, 58, 255))
    y = 0
    for r in rows:
        out.alpha_composite(r.resize((r.width * k, r.height * k), Image.NEAREST), (0, y))
        y += r.height * k + 6
    out.save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "structures.png"))
    print(len(rows))
