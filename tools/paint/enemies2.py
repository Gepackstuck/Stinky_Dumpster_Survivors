"""Ещё враги Paint-стиля: таракан, плевака, тележка-убийца, грузчик, НПС-бот, вайфай-призрак.
Каждый рисуется одной функцией (статичный кадр с параметрами глаз/рта/ног), а анимации (ходьба, удар, урон, смерть) собирает общий аниматор: сжатие, наклон, прыжок, лужа."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from sprites import (BLACK, BLUE, BROWN, CYAN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, SKIN, WHITE, YELLOW, blob, eye, finish, inter, line, new_img, new_mask, paint, px, rect,
                     shade, union)

ORANGE = (255, 122, 0)
DORANGE = (150, 60, 0)
TAN = (200, 120, 50)
DBROWN = (70, 38, 16)
STEEL = (110, 130, 170)
DSTEEL = (56, 66, 96)


def xform(im, sx=1.0, sy=1.0, rot=0.0, dx=0, dy=0, pivot=None):
    """Сжатие/наклон кадра вокруг опорной точки (по умолчанию - низ середины), NEAREST."""
    w, h = im.size
    px0, py0 = pivot if pivot else (w / 2.0, h - 4)
    t = math.radians(rot)
    c, s = math.cos(t), math.sin(t)
    a = c / sx
    b = s / sx
    d = -s / sy
    e = c / sy
    cx = px0 - dx
    cy = py0 - dy
    x0 = px0 - (a * px0 + b * py0) + (a * dx + b * dy) * 0
    inv = (a, b, px0 - a * cx - b * cy, d, e, py0 - d * cx - e * cy)
    return im.transform((w, h), Image.AFFINE, inv, resample=Image.NEAREST)


def puddle(w, h, color, dark, rx, seed=1):
    out = new_img(w, h)
    m = B(w, h, w // 2, h - 8, rx, 5, seed, 1.8, 14)
    paint(out, m, color)
    shade(out, m, dark, "checker", 1.0)
    paint(out, B(w, h, w // 2 - 2, h - 8, rx * 0.5, 2.4, seed + 1, 0.9, 10), PINK)
    for dx in (-rx * 0.5, rx * 0.4):
        paint(out, B(w, h, w // 2 + dx, h - 9, 2.5, 2, seed + 2, 0.3, 8), WHITE)
    return finish(out, m)


# ---------------------------------------------------------------- рисунки
def cockroach(legs=0, mouth=0, squint=False):
    w, h = 44, 32
    cx, cy = 20, 18
    img = new_img(w, h)
    shell = B(w, h, cx, cy, 13, 8, 61, 0.8, 16)
    head = B(w, h, cx + 12, cy - 1, 6, 6, 62, 0.6, 12)
    ant = new_mask(w, h)
    line(ant, [(cx + 15, cy - 6), (cx + 22, cy - 13), (cx + 26, cy - 12)], 1)
    line(ant, [(cx + 17, cy - 5), (cx + 24, cy - 9), (cx + 29, cy - 7)], 1)
    lg = new_mask(w, h)
    for k in range(3):
        x = cx - 6 + k * 6
        up = 1 if (legs + k) % 2 else 0
        line(lg, [(x, cy + 6), (x - 4, cy + 12 - up), (x - 6, cy + 13)], 1)
        line(lg, [(x, cy - 6), (x - 4, cy - 12 + up), (x - 6, cy - 13)], 1)
    sil = union(shell, head, ant, lg)
    paint(img, lg, BLACK)
    paint(img, ant, BLACK)
    paint(img, shell, ORANGE)
    shade(img, shell, DORANGE, "checker", 1.0)
    paint(img, Ln(w, h, [(cx - 12, cy), (cx + 10, cy)], 1), DBROWN)
    paint(img, Ln(w, h, [(cx - 3, cy - 7), (cx - 3, cy + 7)], 1), DBROWN)
    paint(img, head, TAN)
    shade(img, head, DBROWN, "checker", 1.0)
    if squint:
        paint(img, Ln(w, h, [(cx + 10, cy - 4), (cx + 14, cy - 2)], 1), BLACK)
        paint(img, Ln(w, h, [(cx + 14, cy - 4), (cx + 17, cy - 3)], 1), BLACK)
    else:
        eye(img, cx + 11, cy - 3, 3, 2, 1, 1, random.Random(63))
        eye(img, cx + 16, cy - 4, 2, 1, 1, 0, random.Random(64))
    paint(img, R(w, h, cx + 15, cy + 1, cx + 18, cy + 2 + mouth), BLACK)
    px(img, cx + 16, cy + 2, WHITE)
    paint(img, Ln(w, h, [(cx + 12, cy + 2), (cx + 14, cy + 3)], 1), RED)
    return finish(img, sil)


def spitter(legs=0, mouth=0.0, squint=False):
    w, h = 48, 44
    cx, cy = 24, 24
    img = new_img(w, h)
    body = B(w, h, cx, cy, 14, 12, 71, 0.9, 16)
    cheek = B(w, h, cx + 8, cy + 2, 7 + mouth * 2, 6 + mouth * 2, 72, 0.5, 12)
    lgs = union(R(w, h, cx - 12, cy + 10, cx - 8, cy + 18 - legs), R(w, h, cx + 5, cy + 10, cx + 9, cy + 18 - (1 - legs)))
    feet = union(R(w, h, cx - 14, cy + 17 - legs, cx - 7, cy + 19 - legs), R(w, h, cx + 4, cy + 17 - (1 - legs), cx + 11, cy + 19 - (1 - legs)))
    sil = union(body, cheek, lgs, feet)
    paint(img, union(lgs, feet), DORANGE)
    paint(img, body, YELLOW)
    shade(img, body, ORANGE, "checker", 1.0)
    for (x, y) in ((-6, -2), (-2, 5), (4, -7), (-9, 5), (2, 8)):
        paint(img, B(w, h, cx + x, cy + y, 2, 2, 73 + x, 0.3, 8), RED)
    paint(img, cheek, PINK)
    shade(img, cheek, DPINK, "checker", 1.0)
    paint(img, B(w, h, cx + 8 + mouth, cy + 2, 2.5 + mouth, 2.5, 74, 0.3, 8), WHITE)
    if squint:
        paint(img, Ln(w, h, [(cx - 8, cy - 8), (cx - 3, cy - 6)], 2), BLACK)
        paint(img, Ln(w, h, [(cx + 1, cy - 9), (cx + 6, cy - 7)], 2), BLACK)
    else:
        eye(img, cx - 5, cy - 8, 4, 3, 1, 1, random.Random(75))
        eye(img, cx + 4, cy - 9, 3, 2, 1, 1, random.Random(76))
    paint(img, Ln(w, h, [(cx + 1, cy + 3), (cx + 14, cy + 4 + mouth * 2)], 1), BLACK)
    return finish(img, sil)


def cart(legs=0, mouth=0, squint=False):
    wheel = legs * 1.2
    w, h = 60, 48
    cx, cy = 30, 24
    img = new_img(w, h)
    basket = Pl(w, h, [(cx - 20, cy - 8), (cx + 22, cy - 11), (cx + 18, cy + 9), (cx - 16, cy + 9)])
    handle = Ln(w, h, [(cx - 20, cy - 8), (cx - 27, cy - 16), (cx - 20, cy - 17)], 3)
    wh = union(B(w, h, cx - 12, cy + 14, 4, 4, 81, 0.2, 8), B(w, h, cx + 13, cy + 14, 4, 4, 82, 0.2, 8))
    sil = union(basket, handle, wh)
    paint(img, wh, BLACK)
    for (x, ang) in ((cx - 12, wheel), (cx + 13, wheel)):
        line(sp := new_mask(w, h), [(x, cy + 14), (x + 3 * math.cos(ang), cy + 14 + 3 * math.sin(ang))], 1)
        paint(img, sp, GREY)
    paint(img, handle, DSTEEL)
    paint(img, basket, STEEL)
    shade(img, basket, DSTEEL, "checker", 1.0)
    for x in range(cx - 14, cx + 20, 6):
        paint(img, Ln(w, h, [(x, cy - 8), (x - 1, cy + 7)], 1), DSTEEL)
    gape = 3 + mouth * 4
    jaw = Pl(w, h, [(cx - 8, cy + 1), (cx + 18, cy), (cx + 16, cy + 1 + gape), (cx - 6, cy + 2 + gape)])
    paint(img, jaw, BLACK)
    for x in range(cx - 6, cx + 16, 4):
        paint(img, Pl(w, h, [(x, cy + 1), (x + 3, cy + 1), (x + 1.5, cy + 4)]), WHITE)
        paint(img, Pl(w, h, [(x + 2, cy + 1 + gape), (x + 5, cy + 1 + gape), (x + 3.5, cy - 2 + gape)]), WHITE)
    paint(img, B(w, h, cx + 8, cy + 2 + gape / 2, 3, 2, 83, 0.4, 8), PINK)
    if squint:
        paint(img, Ln(w, h, [(cx - 12, cy - 6), (cx - 6, cy - 4)], 2), BLACK)
        paint(img, Ln(w, h, [(cx + 2, cy - 7), (cx + 8, cy - 5)], 2), BLACK)
    else:
        eye(img, cx - 9, cy - 5, 4, 3, 1, 1, random.Random(84))
        eye(img, cx + 3, cy - 6, 3, 2, 1, 1, random.Random(85))
    return finish(img, sil)


def bruiser(legs=0, arm=0, squint=False, mouth=0):
    w, h = 52, 60
    cx, cy = 26, 30
    img = new_img(w, h)
    lg = union(R(w, h, cx - 9, cy + 16, cx - 3, cy + 26 - legs), R(w, h, cx + 3, cy + 16, cx + 9, cy + 26 - (1 - legs) * 2))
    boots = union(R(w, h, cx - 11, cy + 25 - legs, cx - 2, cy + 28 - legs), R(w, h, cx + 2, cy + 25 - (1 - legs) * 2, cx + 11, cy + 28 - (1 - legs) * 2))
    belly = B(w, h, cx, cy + 6, 16, 14, 91, 0.8, 16)
    arm_l = Ln(w, h, [(cx - 14, cy - 2), (cx - 20, cy + 10)], 7)
    arm_r = Ln(w, h, [(cx + 14, cy - 2), (cx + 20 + arm, cy + 6 - arm)], 7)
    head = B(w, h, cx, cy - 12, 7, 7, 92, 0.6, 12)
    hat = Pl(w, h, [(cx - 8, cy - 17), (cx + 8, cy - 17), (cx + 6, cy - 22), (cx - 6, cy - 22)])
    sil = union(lg, boots, belly, arm_l, arm_r, head, hat)
    paint(img, lg, DGREY)
    paint(img, boots, DBROWN)
    paint(img, belly, ORANGE)
    shade(img, belly, DORANGE, "checker", 1.0)
    paint(img, Ln(w, h, [(cx - 11, cy - 4), (cx - 11, cy + 4)], 2), YELLOW)
    paint(img, Ln(w, h, [(cx + 11, cy - 4), (cx + 11, cy + 4)], 2), YELLOW)
    for (x, y) in ((cx - 20, cy + 10), (cx + 20 + arm, cy + 6 - arm)):
        paint(img, B(w, h, x, y, 4, 4, 93 + x, 0.3, 8), SKIN)
    paint(img, arm_l, SKIN)
    paint(img, arm_r, SKIN)
    paint(img, B(w, h, cx - 20, cy + 10, 4, 4, 94, 0.3, 8), SKIN)
    paint(img, B(w, h, cx + 20 + arm, cy + 6 - arm, 4, 4, 95, 0.3, 8), SKIN)
    paint(img, head, SKIN)
    shade(img, head, (200, 120, 90), "checker", 1.0)
    paint(img, hat, PINK)
    if squint:
        paint(img, Ln(w, h, [(cx - 5, cy - 14), (cx - 1, cy - 12)], 1), BLACK)
        paint(img, Ln(w, h, [(cx + 1, cy - 12), (cx + 5, cy - 14)], 1), BLACK)
    else:
        eye(img, cx - 3, cy - 13, 2, 1, 0, 1, random.Random(96))
        eye(img, cx + 3, cy - 13, 1, 1, 0, 1, random.Random(97))
    paint(img, R(w, h, cx - 3, cy - 9, cx + 3, cy - 8 + mouth), BLACK)
    px(img, cx - 2, cy - 8, WHITE)
    paint(img, R(w, h, cx - 8, cy + 14, cx + 8, cy + 15), BLACK)
    return finish(img, sil)


def npc_bot(legs=0, squint=False, mark=0, mouth=0):
    w, h = 40, 60
    cx, cy = 20, 34
    img = new_img(w, h)
    lg = union(R(w, h, cx - 6, cy + 10, cx - 2, cy + 20 - legs), R(w, h, cx + 2, cy + 10, cx + 6, cy + 20 - (1 - legs)))
    shoes = union(R(w, h, cx - 8, cy + 19 - legs, cx - 1, cy + 22 - legs), R(w, h, cx + 1, cy + 19 - (1 - legs), cx + 8, cy + 22 - (1 - legs)))
    torso = Pl(w, h, [(cx - 9, cy - 6), (cx + 9, cy - 6), (cx + 8, cy + 11), (cx - 8, cy + 11)])
    arms = union(Ln(w, h, [(cx - 9, cy - 4), (cx - 5, cy + 6), (cx + 6, cy + 6)], 3), Ln(w, h, [(cx + 9, cy - 4), (cx + 14, cy + 4)], 3))
    head = B(w, h, cx, cy - 13, 7, 8, 101, 0.4, 12)
    tie = Pl(w, h, [(cx - 1, cy - 5), (cx + 2, cy - 5), (cx + 2, cy + 5), (cx, cy + 7), (cx - 1, cy + 5)])
    key = Ln(w, h, [(cx - 10, cy), (cx - 15, cy - 2)], 1)
    sil = union(lg, shoes, torso, arms, head, key)
    paint(img, lg, DGREY)
    paint(img, shoes, BLACK)
    paint(img, torso, GREY)
    shade(img, torso, DGREY, "checker", 1.0)
    paint(img, arms, GREY)
    paint(img, B(w, h, cx + 14, cy + 4, 3, 3, 102, 0.3, 8), WHITE)
    paint(img, tie, RED)
    paint(img, key, YELLOW)
    paint(img, head, WHITE)
    shade(img, head, GREY, "checker", 1.0)
    if squint:
        paint(img, Ln(w, h, [(cx - 5, cy - 14), (cx - 1, cy - 12)], 1), BLACK)
        paint(img, Ln(w, h, [(cx + 1, cy - 12), (cx + 5, cy - 14)], 1), BLACK)
    else:
        eye(img, cx - 3, cy - 14, 2, 1, 0, 0, random.Random(103))
        eye(img, cx + 3, cy - 14, 2, 1, 0, 0, random.Random(104))
    paint(img, Ln(w, h, [(cx - 3, cy - 8), (cx, cy - 7), (cx + 3, cy - 8)], 1), BLACK)
    paint(img, R(w, h, cx - 1, cy - 25 - mark, cx + 1, cy - 20 - mark), YELLOW)
    paint(img, R(w, h, cx - 1, cy - 18 - mark, cx + 1, cy - 17 - mark), YELLOW)
    return finish(img, union(sil, R(w, h, cx - 1, cy - 25 - mark, cx + 1, cy - 17 - mark)))


def wifi_ghost(wob=0, mouth=0, squint=False, bars=2, legs=0):
    w, h = 48, 52
    cx, cy = 24, 28
    img = new_img(w, h)
    body = Pl(w, h, [(cx - 14, cy - 4 + wob), (cx + 14, cy - 4 - wob), (cx + 16, cy + 10), (cx + 8, cy + 16 + wob), (cx, cy + 10), (cx - 8, cy + 17 - wob), (cx - 16, cy + 10)])
    ant1 = Ln(w, h, [(cx - 9, cy - 4 + wob), (cx - 15, cy - 18)], 2)
    ant2 = Ln(w, h, [(cx + 9, cy - 4 - wob), (cx + 14, cy - 16)], 2)
    cable = Ln(w, h, [(cx, cy + 14), (cx + 3, cy + 20), (cx - 2, cy + 25)], 2)
    sil = union(body, ant1, ant2, cable)
    paint(img, union(ant1, ant2), BLACK)
    paint(img, cable, DPURPLE)
    paint(img, body, CYAN)
    shade(img, body, BLUE, "checker", 1.0)
    for k in range(bars):
        paint(img, R(w, h, cx - 4 + k * 3, cy - 2 - k * 2, cx - 3 + k * 3, cy), YELLOW)
    for (x, y) in ((cx - 15, cy - 18), (cx + 14, cy - 16)):
        paint(img, B(w, h, x, y, 2, 2, 111 + x, 0.2, 8), RED)
    if squint:
        paint(img, Ln(w, h, [(cx - 9, cy + 1), (cx - 4, cy + 3)], 2), BLACK)
        paint(img, Ln(w, h, [(cx + 3, cy + 3), (cx + 8, cy + 1)], 2), BLACK)
    else:
        e1 = B(w, h, cx - 6, cy + 3, 5, 5, 112, 0.2, 10)
        e2 = B(w, h, cx + 6, cy + 3, 4, 4, 113, 0.2, 10)
        paint(img, union(e1, e2), BLACK)
        for (x, y, r) in ((cx - 6, cy + 3, 3), (cx + 6, cy + 3, 2.4)):
            paint(img, B(w, h, x, y, r, r, 114, 0.2, 10), WHITE)
            paint(img, Ln(w, h, [(x, y - r + 1), (x, y + r - 1)], 1), BLACK)
    paint(img, Pl(w, h, [(cx - 6, cy + 9), (cx + 6, cy + 9), (cx + 4, cy + 12 + mouth * 3), (cx - 4, cy + 12 + mouth * 3)]), BLACK)
    return finish(img, sil)


# ---------------------------------------------------------------- аниматор
def cycles(draw, kind, color, dark, rx=14, foot=None):
    """draw(**pose) -> кадр. kind: hop (прыжками), waddle (вразвалку), float (парит). Возвращает словарь рядов."""
    fr_w = lambda i, n=8: i / n * math.tau
    walk = []
    for i in range(8):
        p = fr_w(i)
        s = math.sin(p)
        if kind == "float":
            walk.append(xform(draw(wob=round(s * 2), bars=1 + i % 3), 1.0 + 0.03 * math.sin(p * 2), 1.0 - 0.03 * math.sin(p * 2), s * 3, 0, -round(abs(s) * 3) - 2))
        elif kind == "hop":
            hop = abs(s)
            walk.append(xform(draw(legs=i % 2), 1.0 + 0.1 * (1 - hop), 1.0 - 0.1 * (1 - hop) + 0.06 * hop, 0, 0, -round(hop * 4)))
        else:
            walk.append(xform(draw(legs=i % 2), 1.0, 1.0, s * 3, 0, -round(abs(s) * 2)))
    attack = []
    for i, (sx, sy, dx, rot) in enumerate([(0.92, 1.08, -2, -4), (0.88, 1.12, -3, -7), (1.16, 0.88, 4, 6), (1.2, 0.86, 7, 8), (1.1, 0.94, 4, 3), (1.0, 1.0, 0, 0)]):
        attack.append(xform(draw(mouth=1 if i in (2, 3) else 0), sx, sy, rot, dx, 0))
    hurt = []
    for i, (sx, sy, dx, rot) in enumerate([(1.18, 0.82, -3, -8), (1.1, 0.9, -2, -4), (1.04, 0.96, 0, -1)]):
        hurt.append(xform(draw(squint=i < 2), sx, sy, rot, dx, 0))
    death = []
    for i in range(8):
        if i < 3:
            death.append(xform(draw(squint=True, mouth=1), 1.0 + 0.08 * i, 1.0 + 0.08 * i, [-4, -9, -16][i], 0, -i))
        elif i == 3:
            death.append(xform(draw(squint=True, mouth=1), 1.2, 0.5, -26, 0, 4))
        else:
            im = puddle(*draw().size, color, dark, [rx * 0.7, rx * 0.95, rx, rx, rx][i - 3], 7)
            death.append(im)
    return {"walk": walk, "attack": attack, "hurt": hurt, "death": death}


ENEMIES = {
    "cockroach": (cockroach, "hop", (150, 80, 30), (90, 40, 10), 14, 28),
    "spitter": (spitter, "waddle", YELLOW, ORANGE, 15, 32),
    "charger": (cart, "waddle", STEEL, DSTEEL, 18, 36),
    "bruiser": (bruiser, "waddle", ORANGE, DORANGE, 16, 50),
    "npc_bot": (npc_bot, "waddle", GREY, DGREY, 11, 54),
    "wifi_ghost": (wifi_ghost, "float", CYAN, BLUE, 15, 46),
}
