"""Компаньоны в Paint-стиле: листы кадров (все смотрят вправо). Пёс 6 кадров (4 бега + 2 стойки), крыса 6, голубь 4, духи 4."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from sprites import (BLACK, BLUE, BROWN, CYAN, DGREEN, DGREY, DPINK, GREEN, GREY, PINK, PURPLE, RED, SKIN, WHITE, YELLOW, finish, minus, new_img, paint, px, shade,
                     union)

ORANGE = (255, 122, 0)
DBROWN = (70, 38, 16)
TAN = (200, 120, 50)
CREAM = (240, 226, 190)
ICE = (190, 235, 255)


def sheet(frames):
    w, h = frames[0].size
    out = new_img(w * len(frames), h)
    for i, f in enumerate(frames):
        out.alpha_composite(f, (i * w, 0))
    return out


def dog(i, W=28, H=18):
    img = new_img(W, H)
    moving = i < 4
    ph = i * math.pi / 2
    bob = 1 if moving and i % 2 else 0
    ox = W - 28
    oy = H - 18
    body = B(W, H, 13 + ox, 9 + oy - bob, 9, 4.5, 4, 0.5, 14)
    head = B(W, H, 22 + ox, 7 + oy - bob, 4.5, 4, 5, 0.3, 12)
    snout = B(W, H, 26 + ox, 9 + oy - bob, 2.5, 2, 6, 0.2, 8)
    ear = Pl(W, H, [(19 + ox, 2 + oy - bob), (23 + ox, 3 + oy - bob), (22 + ox, 8 + oy - bob), (19 + ox, 7 + oy - bob)])
    wag = 0 if moving else (-2 if i == 4 else 2)
    tail = Ln(W, H, [(5 + ox, 7 + oy - bob), (2 + ox, 4 + oy + wag), (1 + ox, 2 + oy + wag)], 2)
    legs = []
    for k, x in enumerate((7, 10, 16, 19)):
        d = round(2 * math.sin(ph + (math.pi if k % 2 else 0))) if moving else 0
        legs.append(Ln(W, H, [(x + ox, 12 + oy), (x + d + ox, 17 + oy)], 2))
    sil = union(body, head, snout, ear, tail, *legs)
    paint(img, sil, TAN)
    for lg in legs[:2]:
        paint(img, lg, BROWN)
    shade(img, union(body, head), BROWN, "checker", 0.9)
    paint(img, body, TAN)
    shade(img, body, BROWN, "checker", 1.0)
    paint(img, snout, CREAM)
    paint(img, ear, DBROWN)
    paint(img, B(W, H, 11 + ox, 8 + oy - bob, 3, 2, 7, 0.5, 8), DBROWN)
    paint(img, B(W, H, 22 + ox, 6 + oy - bob, 2, 2, 8, 0.2, 8), WHITE)
    px(img, 23 + ox, 6 + oy - bob, BLACK)
    px(img, 28 + ox - 1, 8 + oy - bob, BLACK)
    paint(img, R(W, H, 25 + ox, 11 + oy - bob, 26 + ox, 13 + oy - bob + (1 if not moving and i == 5 else 0)), RED)
    return finish(img, sil)


def pet_dog():
    return sheet([dog(i) for i in range(6)])


def buddy_dog():
    return sheet([dog(i, 28, 22) for i in range(6)])


def rat(i):
    W, H = 20, 12
    img = new_img(W, H)
    moving = i < 4
    ph = i * math.pi / 2
    bob = 1 if moving and i % 2 else 0
    body = B(W, H, 9, 7 - bob, 6, 3.5, 4, 0.4, 12)
    head = Pl(W, H, [(13, 4 - bob), (19, 7 - bob), (13, 10 - bob)])
    ear = B(W, H, 13, 3 - bob, 2, 2, 5, 0.2, 8)
    tw = 0 if moving else (0 if i == 4 else 1)
    tail = Ln(W, H, [(4, 7), (1, 5 + tw), (0, 8)], 1)
    legs = [Ln(W, H, [(x, 9), (x + round(1.5 * math.sin(ph + k * math.pi)), 11)], 1) for k, x in enumerate((6, 8, 11, 13))]
    sil = union(body, head, ear, tail, *legs)
    paint(img, sil, GREY)
    shade(img, body, DGREY, "checker", 1.0)
    paint(img, ear, PINK)
    paint(img, tail, PINK)
    for lg in legs:
        paint(img, lg, PINK)
    paint(img, R(W, H, 18, 6 - bob, 19, 7 - bob), BLACK)
    paint(img, R(W, H, 14, 5 - bob, 15, 6 - bob), RED)
    px(img, 16, 8 - bob, WHITE)
    return finish(img, sil)


def pet_rat():
    return sheet([rat(i) for i in range(6)])


def pigeon(i):
    W, H = 22, 16
    img = new_img(W, H)
    up = (0, 1, 2, 1)[i]
    body = B(W, H, 10, 9, 7, 4.5, 4, 0.4, 12)
    head = B(W, H, 17, 6, 3.5, 3.5, 5, 0.2, 10)
    beak = Pl(W, H, [(20, 5), (22, 6), (20, 8)])
    tail = Pl(W, H, [(1, 7), (6, 7), (6, 12)])
    wing = Pl(W, H, [(7, 8), (13, 8), (12, 8 - up * 3 - 1), (6, 8 - up * 3)]) if up < 2 else Pl(W, H, [(6, 9), (13, 9), (12, 3), (4, 2)])
    feet = union(Ln(W, H, [(9, 13), (9, 15)], 1), Ln(W, H, [(12, 13), (12, 15)], 1))
    sil = union(body, head, beak, tail, wing, feet)
    paint(img, sil, GREY)
    shade(img, body, DGREY, "checker", 0.9)
    paint(img, wing, WHITE if up != 2 else GREY)
    shade(img, wing, GREY, "checker", 1.0)
    paint(img, beak, ORANGE)
    paint(img, feet, ORANGE)
    paint(img, B(W, H, 14, 8, 2, 1.5, 5, 0.2, 8), GREEN)
    paint(img, B(W, H, 18, 5, 1.5, 1.5, 6, 0.1, 8), RED)
    px(img, 18, 5, BLACK)
    paint(img, tail, DGREY)
    return finish(img, sil)


def pet_pigeon():
    return sheet([pigeon(i) for i in range(4)])


def ghost(i, kind):
    W, H = 24, 28
    img = new_img(W, H)
    dy = (0, -1, 0, 1)[i]
    head = B(W, H, 12, 10 + dy, 9, 8, 3, 0.4, 14)
    hem = [(3, 12 + dy)]
    pts = [(3, 12 + dy), (21, 12 + dy), (22, 25 + dy)]
    for k in range(6):
        x = 22 - k * 4
        pts.append((x, 25 + dy + (3 if (k + i) % 2 == 0 else 0)))
    pts.append((2, 25 + dy))
    robe = Pl(W, H, pts)
    sil = union(head, robe)
    col, dk = ((ICE, (110, 150, 230)) if kind == "granny" else ((170, 255, 190), (90, 200, 130)))
    paint(img, sil, col)
    shade(img, sil, dk, "checker", 0.9)
    if kind == "granny":
        scarf = union(B(W, H, 12, 7 + dy, 10, 6, 4, 0.3, 12), R(W, H, 3, 9 + dy, 21, 13 + dy))
        paint(img, scarf, BLUE)
        for (x, y) in ((6, 6), (11, 4), (17, 6), (8, 11), (15, 11), (20, 11)):
            paint(img, B(W, H, x, y + dy, 1.2, 1.2, x, 0.1, 6), WHITE)
        paint(img, B(W, H, 8, 16 + dy, 2.5, 2.5, 5, 0.2, 8), BLACK)
        paint(img, B(W, H, 16, 16 + dy, 2, 2, 6, 0.2, 8), BLACK)
        paint(img, Ln(W, H, [(7, 22 + dy), (12, 24 + dy), (17, 22 + dy)], 1), BLACK)
        for x in (10, 12, 14):
            px(img, x, 23 + dy, WHITE)
        sil = union(sil, scarf)
    else:
        paint(img, B(W, H, 8, 14 + dy, 2.5, 3, 5, 0.2, 8), BLACK)
        paint(img, B(W, H, 16, 13 + dy, 2, 2.5, 6, 0.2, 8), BLACK)
        paint(img, B(W, H, 12, 21 + dy, 3.5, 2, 7, 0.3, 8), BLACK)
        px(img, 10, 20 + dy, WHITE)
        px(img, 13, 20 + dy, WHITE)
        bottle = union(R(W, H, 19, 15 + dy, 23, 23 + dy), R(W, H, 20, 11 + dy, 22, 15 + dy))
        paint(img, bottle, GREEN)
        paint(img, R(W, H, 19, 18 + dy, 23, 20 + dy), WHITE)
        sil = union(sil, bottle)
    return finish(img, sil)


def ghost_granny():
    return sheet([ghost(i, "granny") for i in range(4)])


def ghost_drunk():
    return sheet([ghost(i, "drunk") for i in range(4)])


SHEETS = {"pet_dog": pet_dog, "buddy_dog": buddy_dog, "pet_rat": pet_rat, "pet_pigeon": pet_pigeon, "pet_ghost_granny": ghost_granny, "pet_ghost_drunk": ghost_drunk}


if __name__ == "__main__":
    k = 4
    rows = [fn() for fn in SHEETS.values()]
    out = Image.new("RGBA", (max(r.width for r in rows) * k, sum(r.height * k + 6 for r in rows)), (46, 38, 58, 255))
    y = 0
    for r in rows:
        out.alpha_composite(r.resize((r.width * k, r.height * k), Image.NEAREST), (0, y))
        y += r.height * k + 6
    p = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "companions.png")
    out.save(p)
    print(len(rows))
