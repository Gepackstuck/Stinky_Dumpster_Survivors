"""Иконки предметов в Paint-стиле (40x40, в игре x2 = 80 px). python tools/paint/items_paint.py -> tools/_preview/paint/items_<n>.png"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from sprites import (BLACK, BLUE, BROWN, CYAN, DGREEN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, SKIN, WHITE, YELLOW, dither, finish, minus, new_img,
                     new_mask, paint, px, shade, union)

ORANGE = (255, 122, 0)
DORANGE = (150, 60, 0)
DBROWN = (70, 38, 16)
TAN = (200, 120, 50)
STEEL = (140, 150, 175)
DSTEEL = (70, 78, 100)
CREAM = (240, 226, 190)
GOLD = (255, 200, 20)
DGOLD = (170, 110, 0)
RUST = (170, 70, 25)
ICE = (190, 235, 255)
S = 40


def inter_(a, b):
    from gen_art import inter
    return inter(a, b)


def fin(img, *masks):
    return finish(img, union(*masks))


def fumes(img, x, y, n=3, col=GREEN):
    for i in range(n):
        cx = x + i * 4 - n * 2
        for j in range(7):
            px(img, int(cx + 1.4 * math.sin(j * 0.9 + i)), y - j, col)


def flies(img, pts):
    for (x, y) in pts:
        px(img, x, y, BLACK)
        px(img, x + 1, y, BLACK)
        px(img, x, y - 1, WHITE)
        px(img, x + 1, y - 1, WHITE)


def aura(img, sil, col=PURPLE):
    from gen_art import dilate4
    ring = dilate4(dilate4(sil))
    under = new_img(S, S)
    paint(under, minus(ring, sil), col)
    under.alpha_composite(img)
    return under


def lottery_ticket():
    img = new_img(S, S)
    t = Pl(S, S, [(5, 10), (30, 5), (35, 17), (33, 29), (8, 33)])
    paint(img, t, CREAM)
    shade(img, t, GREY, "checker", 1.0)
    paint(img, Pl(S, S, [(5, 10), (30, 5), (31, 10), (6, 15)]), RED)
    for (x0, y0) in ((9, 18), (17, 17), (25, 16)):
        paint(img, R(S, S, x0, y0, x0 + 5, y0 + 5), GOLD)
    paint(img, R(S, S, 12, 27, 28, 28), GREY)
    paint(img, B(S, S, 13, 26, 6, 5, 4, 0.8, 10), BROWN)
    paint(img, B(S, S, 22, 29, 4, 3, 5, 0.6, 8), BROWN)
    return fin(img, t)


def cigarette():
    img = new_img(S, S)
    filt = Ln(S, S, [(5, 31), (16, 25)], 7)
    body = Ln(S, S, [(16, 25), (28, 18)], 7)
    ash = Ln(S, S, [(28, 18), (35, 14)], 7)
    paint(img, filt, TAN)
    paint(img, Ln(S, S, [(7, 30), (11, 28)], 7), PINK)
    paint(img, body, WHITE)
    shade(img, body, GREY, "checker", 1.0)
    paint(img, ash, DGREY)
    dither(img, ash, GREY, "checker")
    paint(img, Ln(S, S, [(34, 14), (36, 13)], 4), ORANGE)
    paint(img, B(S, S, 23, 24, 3, 2, 8, 0.5, 8), CREAM)
    px(img, 22, 24, BLACK)
    paint(img, B(S, S, 27, 27, 2, 1.5, 9, 0.4, 8), CREAM)
    px(img, 27, 27, BLACK)
    return fin(img, filt, body, ash)


def sandwich():
    img = new_img(S, S)
    low = B(S, S, 20, 28, 16, 4, 11, 0.6, 14)
    mid = Pl(S, S, [(5, 22), (35, 22), (33, 27), (7, 27)])
    leaf = Pl(S, S, [(4, 19), (9, 22), (13, 19), (18, 22), (23, 19), (28, 22), (33, 19), (36, 22), (34, 23), (6, 23)])
    top = B(S, S, 20, 14, 15, 7, 12, 0.7, 14)
    bite = B(S, S, 33, 9, 5, 5, 13, 0.5, 10)
    sil = minus(union(low, mid, leaf, top), bite)
    paint(img, sil, TAN)
    paint(img, low, TAN)
    paint(img, mid, PINK)
    paint(img, leaf, GREEN)
    paint(img, minus(top, bite), TAN)
    shade(img, sil, DORANGE, "checker", 1.0)
    for (x, y) in ((12, 12), (18, 10), (24, 14), (15, 16), (27, 26), (10, 27), (30, 12)):
        paint(img, B(S, S, x, y, 2, 1.5, x + y, 0.4, 8), DGREEN)
    flies(img, [(30, 7)])
    return fin(img, sil)


def holey_sock():
    img = new_img(S, S)
    leg = Pl(S, S, [(12, 4), (25, 4), (26, 22), (12, 22)])
    foot = B(S, S, 22, 27, 13, 7, 21, 0.6, 14)
    heel = B(S, S, 13, 24, 5, 5, 22, 0.5, 10)
    sil = union(leg, foot, heel)
    paint(img, sil, GREY)
    shade(img, sil, DGREY, "checker", 1.0)
    paint(img, R(S, S, 12, 4, 25, 8), WHITE)
    paint(img, R(S, S, 12, 9, 25, 10), DGREY)
    for (x, y, r) in ((17, 16, 2), (22, 24, 3), (30, 29, 2), (14, 25, 1.5)):
        paint(img, B(S, S, x, y, r, r, x * y, 0.3, 8), BLACK)
    paint(img, B(S, S, 22, 24, 1.5, 1.5, 3, 0.3, 8), SKIN)
    out = fin(img, sil)
    fumes(out, 20, 4, 3)
    return out


def pot():
    img = new_img(S, S)
    body = Pl(S, S, [(7, 12), (30, 12), (29, 31), (8, 31)])
    base = B(S, S, 18, 31, 11, 2, 31, 0.3, 10)
    handle = Ln(S, S, [(29, 15), (37, 13), (37, 19)], 3)
    rim = R(S, S, 6, 10, 31, 13)
    sil = union(body, base, handle, rim)
    paint(img, handle, DGREY)
    paint(img, body, RUST)
    shade(img, body, DBROWN, "checker", 0.9)
    paint(img, rim, GREY)
    paint(img, B(S, S, 18, 11, 12, 2, 7, 0.3, 12), BLACK)
    paint(img, Ln(S, S, [(10, 18), (11, 28)], 2), DORANGE)
    paint(img, B(S, S, 24, 22, 3, 3, 5, 0.6, 8), DBROWN)
    px(img, 12, 16, WHITE)
    px(img, 13, 16, WHITE)
    return fin(img, sil)


def energy_can():
    img = new_img(S, S)
    can = Pl(S, S, [(11, 6), (27, 8), (28, 33), (10, 31)])
    top = B(S, S, 19, 7, 8, 2, 15, 0.3, 10)
    sil = union(can, top)
    paint(img, can, (20, 20, 40))
    shade(img, can, BLACK, "checker", 0.9)
    paint(img, top, GREY)
    paint(img, Pl(S, S, [(14, 12), (23, 13), (17, 21), (24, 22), (14, 30), (17, 22), (12, 21)]), GREEN)
    paint(img, B(S, S, 19, 7, 3, 1, 9, 0.3, 8), BLACK)
    leak = union(Pl(S, S, [(26, 20), (30, 22), (31, 32), (28, 36), (27, 30)]), B(S, S, 29, 36, 5, 2, 4, 0.4, 10))
    paint(img, leak, GREEN)
    paint(img, B(S, S, 22, 30, 2, 2, 8, 0.3, 8), GREEN)
    paint(img, Ln(S, S, [(10, 14), (13, 13)], 1), WHITE)
    return fin(img, sil, leak)


def poop_wallet():
    img = new_img(S, S)
    w = Pl(S, S, [(4, 10), (36, 10), (37, 31), (3, 31)])
    ooze = union(B(S, S, 10, 31, 5, 5, 3, 0.6, 10), B(S, S, 26, 33, 6, 5, 4, 0.6, 10), R(S, S, 8, 28, 30, 33))
    pile = union(B(S, S, 20, 9, 9, 5, 8, 0.6, 10), B(S, S, 20, 4, 5, 3, 9, 0.5, 8))
    sil = union(w, ooze, pile)
    paint(img, w, BROWN)
    shade(img, w, DBROWN, "checker", 0.9)
    paint(img, R(S, S, 4, 14, 36, 15), DBROWN)
    paint(img, ooze, (130, 80, 20))
    paint(img, pile, (130, 80, 20))
    paint(img, Ln(S, S, [(17, 8), (23, 7)], 1), BROWN)
    paint(img, B(S, S, 31, 19, 3, 3, 6, 0.2, 8), GOLD)
    px(img, 30, 18, WHITE)
    return fin(img, sil)


def old_milk():
    img = new_img(S, S)
    can = R(S, S, 8, 12, 29, 33)
    top = B(S, S, 18, 12, 11, 2, 5, 0.3, 12)
    goo = union(B(S, S, 18, 12, 7, 2, 6, 0.4, 10), Pl(S, S, [(24, 14), (28, 14), (29, 30), (26, 36), (24, 28)]))
    spoon = Ln(S, S, [(16, 12), (30, 2)], 2)
    bowl = B(S, S, 31, 2, 3, 2, 8, 0.2, 8)
    sil = union(can, top, goo, spoon, bowl)
    paint(img, spoon, STEEL)
    paint(img, bowl, STEEL)
    paint(img, can, BLUE)
    shade(img, can, (10, 10, 140), "checker", 0.9)
    paint(img, R(S, S, 8, 18, 29, 26), WHITE)
    paint(img, B(S, S, 17, 22, 4, 2, 9, 0.3, 8), RED)
    paint(img, top, GREY)
    paint(img, goo, YELLOW)
    shade(img, goo, GREEN, "checker", 0.9)
    paint(img, Ln(S, S, [(10, 14), (13, 14)], 1), WHITE)
    return fin(img, sil)


def nail_knuckles():
    img = new_img(S, S)
    blk = Pl(S, S, [(5, 14), (35, 12), (36, 26), (6, 28)])
    nails = []
    for i, x in enumerate((9, 16, 23, 30)):
        n = Ln(S, S, [(x, 14), (x + (i % 2) * 2 - 1, 4)], 2)
        nails.append(n)
    holes = union(B(S, S, 12, 28, 3, 3, 3, 0.2, 8), B(S, S, 21, 28, 3, 3, 4, 0.2, 8), B(S, S, 30, 27, 3, 3, 5, 0.2, 8))
    sil = union(blk, *nails, holes)
    paint(img, blk, TAN)
    shade(img, blk, DBROWN, "checker", 0.9)
    for n in nails:
        paint(img, n, RUST)
    for x in (9, 16, 23, 30):
        px(img, x, 4, STEEL)
    paint(img, holes, BLACK)
    paint(img, Ln(S, S, [(7, 18), (33, 17)], 1), DBROWN)
    paint(img, B(S, S, 20, 21, 3, 2, 6, 0.4, 8), RED)
    return fin(img, sil)


def dirty_glasses():
    img = new_img(S, S)
    l = B(S, S, 11, 21, 8, 8, 5, 0.5, 14)
    r = B(S, S, 29, 21, 8, 8, 6, 0.5, 14)
    br = Ln(S, S, [(18, 19), (22, 19)], 2)
    arm = union(Ln(S, S, [(3, 21), (1, 14)], 2), Ln(S, S, [(37, 21), (39, 14)], 2))
    sil = union(l, r, br, arm)
    paint(img, sil, BLACK)
    paint(img, B(S, S, 11, 21, 6, 6, 5, 0.4, 14), CYAN)
    paint(img, B(S, S, 29, 21, 6, 6, 6, 0.4, 14), (60, 40, 20))
    shade(img, B(S, S, 11, 21, 6, 6, 5, 0.4, 14), WHITE, "dots", 0.7)
    paint(img, Ln(S, S, [(7, 17), (14, 25)], 1), BLACK)
    paint(img, Ln(S, S, [(11, 18), (9, 24)], 1), WHITE)
    paint(img, B(S, S, 31, 24, 3, 2, 7, 0.4, 8), DBROWN)
    paint(img, R(S, S, 18, 17, 22, 21), WHITE)
    paint(img, R(S, S, 19, 18, 21, 20), GREY)
    return fin(img, sil)


def junk_magnet():
    img = new_img(S, S)
    arc = Ln(S, S, [(7, 30), (7, 17), (13, 9), (20, 7), (27, 9), (33, 17), (33, 30)], 8)
    tipl = R(S, S, 3, 28, 11, 35)
    tipr = R(S, S, 29, 28, 37, 35)
    bits = [R(S, S, 2, 36, 5, 39), Ln(S, S, [(10, 35), (13, 39)], 2), R(S, S, 28, 36, 31, 39), B(S, S, 35, 38, 2, 1.5, 3, 0.3, 8)]
    sil = union(arc, tipl, tipr, *bits)
    paint(img, arc, RED)
    shade(img, arc, DPINK, "checker", 0.8)
    paint(img, tipl, WHITE)
    paint(img, tipr, WHITE)
    paint(img, bits[0], RUST)
    paint(img, bits[1], STEEL)
    paint(img, bits[2], GOLD)
    paint(img, bits[3], GREY)
    paint(img, Ln(S, S, [(8, 20), (12, 13)], 1), WHITE)
    return fin(img, sil)


def stinky_pants():
    img = new_img(S, S)
    p = Pl(S, S, [(9, 7), (31, 7), (34, 36), (22, 36), (20, 19), (18, 36), (6, 36)])
    sil = p
    paint(img, p, BROWN)
    shade(img, p, DBROWN, "checker", 0.9)
    paint(img, R(S, S, 9, 7, 31, 11), DBROWN)
    paint(img, R(S, S, 20, 7, 21, 11), YELLOW)
    paint(img, B(S, S, 20, 24, 6, 5, 5, 0.7, 10), (110, 70, 10))
    paint(img, B(S, S, 13, 30, 3, 3, 6, 0.5, 8), (110, 70, 10))
    paint(img, B(S, S, 28, 30, 2, 3, 7, 0.5, 8), (110, 70, 10))
    out = fin(img, sil)
    fumes(out, 20, 6, 3)
    flies(out, [(8, 14), (33, 12)])
    return out


def foil_hat():
    img = new_img(S, S)
    cone = Pl(S, S, [(20, 5), (33, 31), (28, 34), (20, 31), (12, 34), (7, 31)])
    brim = B(S, S, 20, 32, 15, 3, 4, 0.5, 14)
    ant = Ln(S, S, [(20, 5), (22, 1), (27, 2)], 1)
    sil = union(cone, brim, ant)
    paint(img, sil, STEEL)
    paint(img, cone, (205, 215, 235))
    shade(img, sil, DSTEEL, "checker", 0.9)
    paint(img, Pl(S, S, [(19, 8), (14, 28), (17, 28), (21, 9)]), WHITE)
    paint(img, Ln(S, S, [(22, 15), (26, 28)], 1), DSTEEL)
    paint(img, Ln(S, S, [(17, 20), (22, 24)], 1), DSTEEL)
    paint(img, ant, GREY)
    paint(img, B(S, S, 27, 2, 2, 2, 5, 0.2, 8), RED)
    return fin(img, sil)


def shawarma():
    img = new_img(S, S)
    wrap = Pl(S, S, [(10, 13), (25, 6), (35, 19), (22, 35), (7, 30)])
    tail = Ln(S, S, [(8, 31), (3, 36), (6, 39)], 2)
    sauce = union(Pl(S, S, [(24, 27), (30, 24), (31, 34), (28, 38), (25, 33)]), B(S, S, 28, 38, 3, 2, 3, 0.3, 8))
    sil = union(wrap, tail, sauce)
    paint(img, wrap, CREAM)
    shade(img, wrap, TAN, "checker", 0.9)
    paint(img, B(S, S, 21, 10, 7, 4, 7, 0.4, 10), GREEN)
    paint(img, B(S, S, 19, 11, 4, 2, 8, 0.4, 8), PINK)
    paint(img, B(S, S, 24, 9, 3, 2, 9, 0.4, 8), DBROWN)
    paint(img, Ln(S, S, [(12, 18), (30, 26)], 1), TAN)
    paint(img, tail, PINK)
    paint(img, sauce, BROWN)
    paint(img, Ln(S, S, [(17, 8), (19, 3), (22, 6)], 1), BLACK)
    return fin(img, sil)


def coupon():
    img = new_img(S, S)
    t = Pl(S, S, [(4, 9), (35, 8), (36, 30), (5, 32)])
    paint(img, t, CREAM)
    shade(img, t, TAN, "checker", 0.9)
    paint(img, R(S, S, 4, 9, 35, 14), GREEN)
    paint(img, Ln(S, S, [(8, 20), (30, 20)], 1), GREY)
    paint(img, Ln(S, S, [(8, 24), (24, 24)], 1), GREY)
    paint(img, Ln(S, S, [(8, 28), (28, 28)], 1), GREY)
    paint(img, B(S, S, 27, 25, 5, 5, 3, 0.4, 10), RED)
    paint(img, B(S, S, 27, 25, 3, 3, 3, 0.4, 8), CREAM)
    paint(img, B(S, S, 12, 29, 4, 3, 6, 0.6, 8), BROWN)
    paint(img, R(S, S, 7, 11, 14, 12), YELLOW)
    return fin(img, t)


def barbed_wire():
    img = new_img(S, S)
    pts = []
    for i in range(36):
        a = i * 0.55
        pts.append((20 + (6 + i * 0.28) * math.cos(a), 20 + (5 + i * 0.22) * math.sin(a)))
    coil = Ln(S, S, pts, 2)
    spikes = []
    for i in range(0, 36, 4):
        x, y = pts[i]
        spikes.append(Ln(S, S, [(x - 3, y - 3), (x + 3, y + 3)], 1))
        spikes.append(Ln(S, S, [(x + 3, y - 3), (x - 3, y + 3)], 1))
    sil = union(coil, *spikes)
    paint(img, sil, STEEL)
    paint(img, coil, RUST)
    for sp in spikes:
        paint(img, sp, GREY)
    paint(img, B(S, S, 14, 22, 2, 2, 5, 0.3, 8), RED)
    paint(img, B(S, S, 28, 14, 2, 3, 6, 0.3, 8), RED)
    paint(img, Pl(S, S, [(25, 27), (31, 29), (28, 33)]), PINK)
    return fin(img, sil)


def diarrhea():
    img = new_img(S, S)
    roll = B(S, S, 17, 24, 11, 11, 4, 0.4, 14)
    core = B(S, S, 17, 24, 4, 4, 5, 0.2, 8)
    splat = union(B(S, S, 31, 12, 6, 5, 6, 0.8, 10), B(S, S, 8, 9, 4, 3, 7, 0.6, 8), B(S, S, 33, 29, 4, 4, 8, 0.7, 8))
    fuse = Ln(S, S, [(17, 13), (20, 6), (26, 4)], 1)
    sil = union(roll, splat, fuse)
    paint(img, roll, WHITE)
    shade(img, roll, GREY, "checker", 1.0)
    paint(img, core, BLACK)
    paint(img, B(S, S, 17, 24, 2, 2, 5, 0.2, 8), CREAM)
    paint(img, splat, BROWN)
    paint(img, Pl(S, S, [(8, 18), (22, 17), (24, 28), (10, 30)]), BROWN)
    shade(img, roll, DBROWN, "dots", 0.6)
    paint(img, fuse, TAN)
    paint(img, Pl(S, S, [(25, 1), (31, 4), (26, 6)]), ORANGE)
    paint(img, Pl(S, S, [(27, 2), (29, 4), (27, 5)]), YELLOW)
    return fin(img, sil)


def bloody_rag():
    img = new_img(S, S)
    r = Ln(S, S, [(4, 30), (12, 14), (21, 25), (30, 9), (36, 20)], 8)
    t1 = Pl(S, S, [(4, 30), (1, 36), (7, 34)])
    t2 = Pl(S, S, [(36, 20), (39, 26), (33, 24)])
    drip = union(Pl(S, S, [(14, 22), (17, 22), (16, 33), (14, 33)]), B(S, S, 15, 34, 2, 3, 3, 0.3, 8))
    sil = union(r, t1, t2, drip)
    paint(img, sil, GREY)
    paint(img, r, (190, 180, 160))
    shade(img, r, GREY, "checker", 1.0)
    paint(img, B(S, S, 14, 20, 6, 4, 4, 0.7, 10), RED)
    paint(img, B(S, S, 28, 12, 4, 4, 5, 0.7, 10), RED)
    paint(img, drip, RED)
    paint(img, Ln(S, S, [(9, 18), (13, 22)], 1), DGREY)
    return fin(img, sil)


def dead_rat():
    img = new_img(S, S)
    body = B(S, S, 19, 24, 14, 8, 9, 0.5, 14)
    head = B(S, S, 31, 20, 6, 5, 10, 0.4, 10)
    ear = B(S, S, 29, 14, 3, 3, 11, 0.3, 8)
    tail = Ln(S, S, [(6, 26), (2, 30), (4, 35)], 1)
    feet = union(Ln(S, S, [(14, 30), (11, 36)], 2), Ln(S, S, [(24, 31), (24, 37)], 2))
    hat = Pl(S, S, [(32, 14), (36, 4), (38, 15)])
    sil = union(body, head, ear, tail, feet, hat)
    paint(img, sil, GREY)
    paint(img, body, GREY)
    shade(img, body, DGREY, "checker", 0.9)
    paint(img, ear, PINK)
    paint(img, tail, PINK)
    paint(img, feet, PINK)
    paint(img, hat, YELLOW)
    paint(img, R(S, S, 33, 11, 35, 12), RED)
    paint(img, Ln(S, S, [(31, 18), (35, 19)], 1), BLACK)
    paint(img, Ln(S, S, [(29, 18), (31, 20)], 1), BLACK)
    paint(img, Ln(S, S, [(31, 18), (29, 20)], 1), BLACK)
    paint(img, Ln(S, S, [(33, 21), (37, 22)], 1), WHITE)
    paint(img, Ln(S, S, [(16, 30), (24, 31)], 1), PINK)
    return fin(img, sil)


def bucket_turret():
    img = new_img(S, S)
    bucket = Pl(S, S, [(7, 14), (31, 14), (28, 36), (10, 36)])
    rim = R(S, S, 5, 12, 33, 15)
    barrel = R(S, S, 28, 20, 39, 25)
    handle = Ln(S, S, [(7, 15), (3, 8), (14, 5)], 1)
    sil = union(bucket, rim, barrel, handle)
    paint(img, handle, GREY)
    paint(img, barrel, DSTEEL)
    paint(img, bucket, RUST)
    shade(img, bucket, DBROWN, "checker", 0.9)
    paint(img, rim, GREY)
    paint(img, R(S, S, 37, 21, 39, 24), BLACK)
    paint(img, B(S, S, 18, 8, 3, 3, 4, 0.2, 8), RED)
    paint(img, R(S, S, 17, 10, 19, 12), DSTEEL)
    paint(img, B(S, S, 17, 7, 1, 1, 4, 0.2, 8), WHITE)
    paint(img, Ln(S, S, [(10, 20), (12, 33)], 2), DORANGE)
    paint(img, B(S, S, 22, 28, 2, 2, 7, 0.4, 8), BLACK)
    return fin(img, sil)


def ghost_drunk():
    img = new_img(S, S)
    g = union(B(S, S, 19, 14, 11, 10, 3, 0.5, 14), Pl(S, S, [(8, 14), (30, 14), (33, 34), (27, 30), (23, 36), (18, 30), (13, 36), (9, 31), (6, 34)]))
    bottle = union(R(S, S, 28, 20, 33, 30), R(S, S, 29, 14, 32, 20))
    sil = union(g, bottle)
    paint(img, g, (170, 255, 190))
    shade(img, g, (90, 200, 130), "checker", 0.9)
    paint(img, B(S, S, 14, 13, 3, 4, 4, 0.2, 8), BLACK)
    paint(img, B(S, S, 23, 12, 2, 3, 5, 0.2, 8), BLACK)
    paint(img, B(S, S, 18, 22, 4, 2, 6, 0.3, 8), BLACK)
    paint(img, R(S, S, 16, 21, 17, 22), WHITE)
    paint(img, R(S, S, 20, 21, 21, 22), WHITE)
    paint(img, bottle, GREEN)
    paint(img, R(S, S, 28, 23, 33, 26), WHITE)
    paint(img, R(S, S, 29, 14, 32, 15), YELLOW)
    paint(img, B(S, S, 9, 9, 2, 2, 7, 0.2, 8), RED)
    return fin(img, sil)


def ghost_granny():
    img = new_img(S, S)
    g = union(B(S, S, 20, 17, 10, 10, 3, 0.5, 14), Pl(S, S, [(9, 17), (31, 17), (34, 36), (28, 31), (24, 37), (19, 31), (14, 37), (10, 32), (6, 35)]))
    scarf = union(B(S, S, 20, 11, 11, 7, 4, 0.4, 14), Pl(S, S, [(10, 14), (30, 14), (31, 20), (9, 20)]))
    sil = union(g, scarf)
    paint(img, g, (190, 220, 255))
    shade(img, g, (110, 150, 230), "checker", 0.9)
    paint(img, scarf, BLUE)
    for (x, y) in ((13, 9), (19, 7), (26, 9), (16, 14), (23, 13), (29, 15)):
        paint(img, B(S, S, x, y, 1.5, 1.5, x, 0.1, 6), WHITE)
    paint(img, B(S, S, 15, 22, 3, 3, 4, 0.2, 8), BLACK)
    paint(img, B(S, S, 25, 22, 2, 2, 5, 0.2, 8), BLACK)
    paint(img, Ln(S, S, [(14, 29), (18, 31), (23, 31), (27, 28)], 2), BLACK)
    for x in (17, 20, 23):
        paint(img, R(S, S, x, 30, x, 31), WHITE)
    paint(img, Ln(S, S, [(11, 19), (17, 20)], 1), BLACK)
    return fin(img, sil)


def golden_toilet():
    img = new_img(S, S)
    tank = R(S, S, 10, 3, 30, 14)
    bowl = B(S, S, 20, 22, 14, 6, 5, 0.4, 14)
    base = Pl(S, S, [(14, 24), (26, 24), (28, 36), (12, 36)])
    seat = B(S, S, 20, 19, 15, 4, 6, 0.3, 14)
    sil = union(tank, bowl, base, seat)
    paint(img, sil, GOLD)
    shade(img, sil, DGOLD, "checker", 0.9)
    paint(img, B(S, S, 20, 20, 10, 2, 7, 0.3, 12), DGOLD)
    paint(img, B(S, S, 20, 19, 6, 2, 8, 0.5, 10), BROWN)
    paint(img, B(S, S, 20, 17, 3, 2, 9, 0.4, 8), BROWN)
    paint(img, R(S, S, 25, 5, 28, 6), YELLOW)
    paint(img, R(S, S, 12, 5, 14, 6), WHITE)
    paint(img, Ln(S, S, [(12, 20), (14, 22)], 1), WHITE)
    px(img, 33, 4, WHITE)
    px(img, 34, 5, WHITE)
    px(img, 33, 6, WHITE)
    px(img, 32, 5, WHITE)
    return fin(img, sil)


def bottle_cap():
    img = new_img(S, S)
    pts = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        r = 17 if i % 2 == 0 else 14
        pts.append((20 + r * math.cos(a), 20 + r * math.sin(a)))
    cap = Pl(S, S, pts)
    paint(img, cap, RUST)
    shade(img, cap, DBROWN, "checker", 0.9)
    paint(img, B(S, S, 20, 20, 11, 11, 4, 0.4, 14), GOLD)
    shade(img, B(S, S, 20, 20, 11, 11, 4, 0.4, 14), DGOLD, "checker", 1.0)
    paint(img, B(S, S, 20, 20, 7, 7, 5, 0.4, 12), RED)
    paint(img, Ln(S, S, [(14, 12), (19, 10)], 1), WHITE)
    paint(img, Pl(S, S, [(28, 26), (33, 32), (26, 30)]), BLACK)
    return fin(img, cap)


def gum():
    img = new_img(S, S)
    rock = Pl(S, S, [(3, 26), (8, 18), (20, 14), (33, 19), (37, 28), (33, 36), (8, 36)])
    blob_ = B(S, S, 20, 17, 12, 9, 4, 0.9, 12)
    bubble = B(S, S, 29, 7, 6, 6, 5, 0.3, 12)
    sil = union(rock, blob_, bubble)
    paint(img, rock, GREY)
    shade(img, rock, DGREY, "checker", 0.9)
    paint(img, blob_, PINK)
    shade(img, blob_, DPINK, "checker", 0.9)
    paint(img, bubble, PINK)
    paint(img, B(S, S, 27, 5, 2, 2, 4, 0.2, 8), WHITE)
    paint(img, Ln(S, S, [(10, 22), (6, 29)], 1), BLACK)
    paint(img, Ln(S, S, [(17, 14), (15, 6), (19, 4)], 1), BLACK)
    paint(img, Ln(S, S, [(24, 24), (27, 31), (31, 31)], 1), BLACK)
    paint(img, R(S, S, 14, 28, 16, 30), WHITE)
    paint(img, R(S, S, 25, 31, 27, 32), WHITE)
    return fin(img, sil)


def ushanka():
    img = new_img(S, S)
    cap = B(S, S, 20, 16, 13, 10, 4, 0.6, 14)
    fl = B(S, S, 8, 27, 5, 9, 5, 0.6, 10)
    fr = B(S, S, 32, 27, 5, 9, 6, 0.6, 10)
    band = B(S, S, 20, 24, 13, 5, 7, 0.5, 14)
    sil = union(cap, fl, fr, band)
    paint(img, sil, BROWN)
    shade(img, sil, DBROWN, "checker", 0.8)
    paint(img, B(S, S, 20, 24, 11, 4, 7, 0.5, 14), TAN)
    paint(img, Ln(S, S, [(13, 11), (17, 8)], 1), TAN)
    paint(img, Ln(S, S, [(8, 33), (8, 38)], 1), WHITE)
    paint(img, Ln(S, S, [(32, 33), (32, 38)], 1), WHITE)
    paint(img, Pl(S, S, [(20, 11), (22, 15), (26, 15), (23, 18), (24, 22), (20, 20), (16, 22), (17, 18), (14, 15), (18, 15)]), YELLOW)
    paint(img, Ln(S, S, [(5, 26), (3, 31)], 1), TAN)
    return fin(img, cap, fl, fr, band)


def lighter():
    img = new_img(S, S)
    body = R(S, S, 11, 14, 28, 37)
    head = R(S, S, 11, 9, 28, 14)
    wheel = B(S, S, 15, 9, 3, 3, 4, 0.2, 8)
    flame = Pl(S, S, [(21, 9), (16, 2), (20, 0), (22, 4), (26, 1), (27, 7), (24, 9)])
    sil = union(body, head, flame)
    paint(img, body, RED)
    shade(img, body, (150, 0, 30), "checker", 0.9)
    paint(img, head, STEEL)
    paint(img, wheel, YELLOW)
    paint(img, flame, ORANGE)
    paint(img, Pl(S, S, [(21, 8), (19, 4), (22, 5), (24, 8)]), YELLOW)
    paint(img, B(S, S, 20, 25, 5, 5, 5, 0.6, 10), DBROWN)
    paint(img, Ln(S, S, [(13, 17), (13, 33)], 1), WHITE)
    paint(img, R(S, S, 16, 20, 24, 22), GREY)
    return fin(img, sil)


def plastic_bag():
    img = new_img(S, S)
    bag = B(S, S, 20, 24, 14, 12, 4, 0.9, 16)
    knot = Pl(S, S, [(15, 12), (25, 12), (22, 5), (18, 5)])
    h1 = Ln(S, S, [(15, 6), (10, 1), (12, 8)], 1)
    h2 = Ln(S, S, [(25, 6), (30, 1), (28, 8)], 1)
    drip = union(Pl(S, S, [(18, 34), (22, 34), (21, 39), (19, 39)]))
    sil = union(bag, knot, h1, h2, drip)
    paint(img, sil, WHITE)
    shade(img, bag, GREY, "checker", 0.8)
    paint(img, B(S, S, 13, 24, 3, 3, 5, 0.3, 8), RED)
    paint(img, R(S, S, 22, 22, 28, 27), BROWN)
    paint(img, Ln(S, S, [(16, 30), (22, 30)], 2), GREEN)
    paint(img, Pl(S, S, [(24, 31), (26, 28), (28, 32)]), YELLOW)
    paint(img, drip, GREEN)
    paint(img, knot, GREY)
    return fin(img, sil)


def rubber_boot():
    img = new_img(S, S)
    leg = Pl(S, S, [(10, 3), (23, 3), (24, 22), (10, 22)])
    foot = Pl(S, S, [(10, 21), (24, 21), (36, 27), (37, 35), (6, 35), (6, 26)])
    sole = R(S, S, 5, 34, 37, 37)
    sil = union(leg, foot, sole)
    paint(img, sil, GREEN)
    shade(img, sil, DGREEN, "checker", 0.8)
    paint(img, sole, DBROWN)
    paint(img, R(S, S, 10, 3, 23, 6), DGREEN)
    paint(img, Ln(S, S, [(12, 8), (12, 20)], 1), WHITE)
    paint(img, B(S, S, 33, 29, 3, 3, 5, 0.2, 8), BLACK)
    paint(img, B(S, S, 34, 28, 2, 2, 5, 0.2, 8), SKIN)
    paint(img, Ln(S, S, [(33, 31), (36, 38)], 2), (120, 190, 40))
    paint(img, B(S, S, 20, 4, 6, 2, 5, 0.4, 8), (120, 190, 40))
    return fin(img, sil, Ln(S, S, [(33, 31), (36, 38)], 2))


def vodka():
    img = new_img(S, S)
    neck = R(S, S, 16, 7, 23, 14)
    body = Pl(S, S, [(16, 13), (23, 13), (28, 18), (28, 37), (11, 37), (11, 18)])
    cork = R(S, S, 16, 2, 23, 7)
    sil = union(neck, body, cork)
    paint(img, body, (200, 230, 190))
    shade(img, body, (130, 180, 120), "checker", 0.9)
    paint(img, neck, (200, 230, 190))
    paint(img, cork, TAN)
    paint(img, R(S, S, 12, 21, 27, 31), WHITE)
    paint(img, Ln(S, S, [(14, 24), (22, 24)], 1), BLACK)
    paint(img, Ln(S, S, [(14, 27), (25, 27)], 1), BLACK)
    paint(img, R(S, S, 16, 29, 19, 30), RED)
    paint(img, Ln(S, S, [(13, 17), (13, 35)], 1), WHITE)
    paint(img, B(S, S, 20, 34, 5, 2, 4, 0.6, 8), (160, 150, 60))
    return fin(img, sil)


def hot_dog():
    img = new_img(S, S)
    bun = B(S, S, 20, 22, 17, 8, 4, 0.5, 16)
    dog = Ln(S, S, [(5, 18), (35, 18)], 8)
    dogs = union(dog, B(S, S, 5, 18, 4, 4, 5, 0.3, 8), B(S, S, 35, 18, 4, 4, 6, 0.3, 8))
    sil = union(bun, dogs)
    paint(img, bun, TAN)
    shade(img, bun, DORANGE, "checker", 0.9)
    paint(img, dogs, RED)
    shade(img, dogs, (140, 0, 30), "checker", 1.0)
    paint(img, Ln(S, S, [(6, 17), (10, 14), (14, 18), (18, 14), (22, 18), (26, 14), (30, 18), (34, 15)], 2), YELLOW)
    paint(img, B(S, S, 13, 24, 3, 2, 4, 0.4, 8), DGREEN)
    paint(img, B(S, S, 27, 23, 3, 2, 5, 0.4, 8), DGREEN)
    paint(img, B(S, S, 22, 11, 2, 1.5, 6, 0.3, 8), DGREEN)
    paint(img, Ln(S, S, [(31, 22), (34, 28), (37, 26)], 2), CREAM)
    px(img, 37, 26, BLACK)
    return fin(img, sil, Ln(S, S, [(31, 22), (34, 28), (37, 26)], 2))


def binoculars():
    img = new_img(S, S)
    a = R(S, S, 5, 8, 15, 31)
    b = R(S, S, 25, 8, 35, 31)
    bridge = R(S, S, 14, 15, 26, 21)
    la = B(S, S, 10, 8, 6, 3, 4, 0.2, 10)
    lb = B(S, S, 30, 8, 6, 3, 5, 0.2, 10)
    sil = union(a, b, bridge, la, lb)
    paint(img, sil, RUST)
    shade(img, sil, DBROWN, "checker", 0.9)
    paint(img, la, CYAN)
    paint(img, lb, CYAN)
    paint(img, bridge, GREY)
    paint(img, R(S, S, 15, 16, 25, 17), WHITE)
    paint(img, R(S, S, 5, 21, 15, 24), YELLOW)
    paint(img, R(S, S, 25, 25, 35, 28), YELLOW)
    paint(img, Ln(S, S, [(7, 12), (7, 29)], 1), ORANGE)
    paint(img, B(S, S, 31, 17, 2, 3, 4, 0.3, 8), BLACK)
    paint(img, B(S, S, 10, 30, 3, 1, 4, 0.2, 8), BLACK)
    return fin(img, sil)


def scarf():
    img = new_img(S, S)
    loop = B(S, S, 20, 14, 15, 8, 4, 0.5, 14)
    hole = B(S, S, 20, 14, 7, 3, 5, 0.3, 10)
    t1 = Pl(S, S, [(12, 18), (21, 21), (18, 38), (9, 36)])
    t2 = Pl(S, S, [(24, 20), (32, 18), (35, 36), (27, 37)])
    sil = minus(union(loop, t1, t2), hole)
    paint(img, sil, PURPLE)
    paint(img, minus(loop, hole), PURPLE)
    paint(img, t1, PINK)
    paint(img, t2, GREEN)
    paint(img, Ln(S, S, [(11, 26), (20, 28)], 2), YELLOW)
    paint(img, Ln(S, S, [(10, 32), (19, 34)], 2), PURPLE)
    paint(img, Ln(S, S, [(26, 26), (34, 25)], 2), YELLOW)
    paint(img, Ln(S, S, [(27, 31), (34, 30)], 2), PINK)
    shade(img, sil, DPURPLE, "checker", 1.0)
    for x in (10, 13, 16, 19):
        paint(img, Ln(S, S, [(x, 37), (x, 39)], 1), PINK)
    for x in (28, 31, 34):
        paint(img, Ln(S, S, [(x, 37), (x, 39)], 1), GREEN)
    return fin(img, sil)


def skateboard():
    img = new_img(S, S)
    deck = Pl(S, S, [(2, 15), (8, 20), (32, 20), (38, 15), (38, 19), (33, 25), (7, 25), (2, 19)])
    w1 = B(S, S, 10, 30, 4, 4, 4, 0.3, 10)
    w2 = B(S, S, 30, 30, 4, 4, 5, 0.3, 10)
    tr = union(R(S, S, 8, 25, 12, 28), R(S, S, 28, 25, 32, 28))
    sil = union(deck, w1, w2, tr)
    paint(img, deck, YELLOW)
    shade(img, deck, ORANGE, "checker", 1.0)
    paint(img, tr, DSTEEL)
    paint(img, w1, PINK)
    paint(img, w2, CYAN)
    paint(img, B(S, S, 10, 30, 1.5, 1.5, 4, 0.1, 6), BLACK)
    paint(img, B(S, S, 30, 30, 1.5, 1.5, 5, 0.1, 6), BLACK)
    paint(img, B(S, S, 20, 22, 5, 2, 6, 0.3, 10), BLACK)
    paint(img, R(S, S, 18, 21, 19, 21), WHITE)
    paint(img, R(S, S, 21, 21, 22, 21), WHITE)
    paint(img, Ln(S, S, [(5, 17), (9, 21)], 1), BLACK)
    return fin(img, sil)


def dried_fish():
    img = new_img(S, S)
    body = B(S, S, 20, 22, 15, 7, 4, 0.5, 16)
    tail = Pl(S, S, [(31, 22), (39, 14), (39, 31)])
    string = Ln(S, S, [(14, 2), (14, 16)], 1)
    fin_ = Pl(S, S, [(16, 15), (22, 8), (26, 15)])
    sil = union(body, tail, string, fin_)
    paint(img, tail, DORANGE)
    paint(img, fin_, DORANGE)
    paint(img, body, (200, 170, 100))
    shade(img, body, (150, 110, 50), "checker", 0.9)
    paint(img, Ln(S, S, [(24, 16), (24, 28)], 1), DORANGE)
    paint(img, Ln(S, S, [(28, 18), (28, 26)], 1), DORANGE)
    paint(img, string, WHITE)
    paint(img, B(S, S, 9, 20, 3, 3, 5, 0.2, 8), WHITE)
    paint(img, B(S, S, 9, 20, 1.5, 1.5, 5, 0.2, 8), BLACK)
    paint(img, Ln(S, S, [(5, 24), (13, 26)], 1), BLACK)
    for x in (6, 8, 10, 12):
        paint(img, R(S, S, x, 24, x, 26), WHITE)
    return fin(img, sil)


def helmet():
    img = new_img(S, S)
    dome = B(S, S, 20, 22, 15, 14, 4, 0.5, 16)
    brim = B(S, S, 20, 31, 18, 3, 5, 0.3, 14)
    rib = R(S, S, 18, 8, 22, 22)
    sil = union(dome, brim, rib)
    paint(img, sil, YELLOW)
    shade(img, sil, ORANGE, "checker", 0.9)
    paint(img, R(S, S, 18, 8, 22, 22), ORANGE)
    paint(img, Ln(S, S, [(10, 18), (14, 12)], 1), WHITE)
    paint(img, Ln(S, S, [(27, 14), (31, 26), (28, 22), (33, 30)], 1), BLACK)
    paint(img, B(S, S, 12, 25, 3, 3, 4, 0.6, 8), RED)
    paint(img, B(S, S, 29, 28, 2, 2, 5, 0.6, 8), RED)
    paint(img, R(S, S, 4, 31, 36, 32), DORANGE)
    return fin(img, sil)


def bandage():
    img = new_img(S, S)
    roll = B(S, S, 20, 20, 15, 13, 4, 0.4, 14)
    hole = B(S, S, 20, 20, 4, 4, 5, 0.2, 8)
    tail = Pl(S, S, [(30, 28), (36, 30), (38, 38), (28, 36)])
    sil = minus(union(roll, tail), hole)
    paint(img, sil, CREAM)
    shade(img, sil, TAN, "checker", 0.9)
    paint(img, Ln(S, S, [(8, 14), (17, 8), (28, 9), (33, 15)], 1), TAN)
    paint(img, Ln(S, S, [(12, 20), (19, 14), (28, 15)], 1), TAN)
    paint(img, B(S, S, 12, 27, 4, 3, 6, 0.6, 8), YELLOW)
    paint(img, B(S, S, 29, 13, 4, 3, 7, 0.6, 8), RED)
    paint(img, Ln(S, S, [(32, 31), (36, 36)], 1), RED)
    paint(img, B(S, S, 20, 20, 3, 3, 5, 0.2, 8), DBROWN)
    return fin(img, roll, tail)


def crowbar():
    img = new_img(S, S)
    shaft = Ln(S, S, [(6, 34), (30, 10)], 5)
    hook = Ln(S, S, [(30, 10), (33, 5), (38, 8)], 5)
    claw = Pl(S, S, [(34, 4), (39, 8), (36, 11), (35, 9)])
    sil = union(shaft, hook, claw)
    paint(img, sil, STEEL)
    paint(img, shaft, RUST)
    paint(img, hook, RUST)
    shade(img, sil, DBROWN, "checker", 0.8)
    paint(img, Ln(S, S, [(8, 31), (28, 11)], 1), STEEL)
    paint(img, B(S, S, 35, 6, 3, 3, 4, 0.5, 8), RED)
    paint(img, Ln(S, S, [(35, 9), (35, 15)], 1), RED)
    paint(img, Pl(S, S, [(5, 32), (9, 36), (4, 38)]), DSTEEL)
    return fin(img, sil)


def gold_tooth():
    img = new_img(S, S)
    crown = Pl(S, S, [(9, 5), (31, 5), (33, 16), (28, 24), (24, 14), (16, 14), (12, 24), (7, 16)])
    crown = union(crown, B(S, S, 20, 10, 12, 6, 4, 0.5, 14))
    r1 = Pl(S, S, [(11, 20), (17, 20), (14, 36), (10, 36)])
    r2 = Pl(S, S, [(23, 20), (29, 20), (30, 36), (26, 36)])
    sil = union(crown, r1, r2)
    paint(img, sil, GOLD)
    shade(img, sil, DGOLD, "checker", 0.9)
    paint(img, Ln(S, S, [(10, 8), (14, 7)], 2), WHITE)
    paint(img, Ln(S, S, [(10, 11), (10, 14)], 1), WHITE)
    paint(img, Pl(S, S, [(10, 30), (14, 28), (14, 36), (10, 36)]), RED)
    paint(img, Pl(S, S, [(26, 28), (30, 30), (30, 36), (26, 36)]), RED)
    paint(img, B(S, S, 20, 22, 2, 3, 5, 0.3, 8), RED)
    px(img, 33, 4, WHITE)
    px(img, 34, 5, WHITE)
    px(img, 33, 6, WHITE)
    return fin(img, sil)


def battery():
    img = new_img(S, S)
    body = R(S, S, 12, 9, 27, 36)
    cap = R(S, S, 16, 4, 23, 9)
    leak = union(Pl(S, S, [(22, 34), (28, 34), (30, 38), (20, 38)]), B(S, S, 22, 6, 5, 3, 4, 0.5, 8))
    sil = union(body, cap, leak)
    paint(img, body, (30, 30, 50))
    shade(img, body, BLACK, "checker", 0.9)
    paint(img, cap, STEEL)
    paint(img, R(S, S, 12, 9, 27, 15), ORANGE)
    paint(img, R(S, S, 12, 29, 27, 36), ORANGE)
    paint(img, R(S, S, 16, 19, 23, 21), WHITE)
    paint(img, R(S, S, 19, 17, 20, 23), WHITE)
    paint(img, Ln(S, S, [(11, 25), (28, 22)], 3), CYAN)
    paint(img, leak, GREEN)
    paint(img, Ln(S, S, [(18, 6), (21, 9)], 1), DGREEN)
    return fin(img, sil)


def crown():
    img = new_img(S, S)
    base = R(S, S, 5, 24, 35, 33)
    pts = [(5, 24), (5, 8), (13, 18), (20, 4), (27, 18), (35, 8), (35, 24)]
    top = Pl(S, S, pts)
    sil = union(base, top)
    paint(img, sil, STEEL)
    shade(img, sil, DSTEEL, "checker", 0.9)
    paint(img, R(S, S, 5, 24, 35, 25), DSTEEL)
    for (x, c) in ((10, RED), (20, YELLOW), (30, CYAN)):
        paint(img, B(S, S, x, 29, 3, 3, x, 0.2, 8), c)
    for (x, y) in ((5, 8), (20, 4), (35, 8)):
        paint(img, B(S, S, x, y, 2.5, 2.5, x, 0.2, 8), RUST)
    paint(img, Ln(S, S, [(8, 18), (12, 22)], 1), WHITE)
    paint(img, Ln(S, S, [(18, 12), (20, 18)], 1), WHITE)
    return fin(img, sil)


def junk_backpack():
    img = new_img(S, S)
    bag = B(S, S, 20, 25, 14, 12, 4, 0.7, 16)
    flap = B(S, S, 20, 16, 13, 6, 5, 0.5, 14)
    neck = union(R(S, S, 9, 5, 12, 14), B(S, S, 10, 5, 3, 2, 5, 0.2, 8))
    boot = Pl(S, S, [(24, 14), (30, 5), (35, 7), (31, 15)])
    bone = Ln(S, S, [(18, 14), (16, 2)], 3)
    sil = union(bag, flap, neck, boot, bone)
    paint(img, neck, GREEN)
    paint(img, boot, DBROWN)
    paint(img, bone, CREAM)
    paint(img, bag, RED)
    shade(img, bag, (140, 0, 30), "checker", 0.9)
    paint(img, flap, (190, 20, 50))
    paint(img, R(S, S, 18, 14, 22, 20), YELLOW)
    paint(img, Ln(S, S, [(8, 20), (6, 36)], 2), DBROWN)
    paint(img, Ln(S, S, [(32, 20), (34, 36)], 2), DBROWN)
    paint(img, B(S, S, 20, 30, 6, 4, 6, 0.4, 10), BROWN)
    paint(img, Ln(S, S, [(12, 25), (17, 33)], 1), BLACK)
    return fin(img, sil)


def bone_club():
    img = new_img(S, S)
    shaft = Ln(S, S, [(8, 31), (28, 11)], 7)
    k1 = union(B(S, S, 5, 31, 4, 4, 3, 0.4, 8), B(S, S, 8, 35, 4, 4, 4, 0.4, 8))
    k2 = union(B(S, S, 31, 8, 5, 5, 5, 0.4, 8), B(S, S, 35, 12, 5, 5, 6, 0.4, 8))
    nails = [Ln(S, S, [(15, 20), (10, 15)], 1), Ln(S, S, [(21, 18), (26, 24)], 1), Ln(S, S, [(24, 13), (22, 8)], 1)]
    sil = union(shaft, k1, k2, *nails)
    paint(img, sil, CREAM)
    shade(img, sil, TAN, "checker", 0.9)
    for n in nails:
        paint(img, n, RUST)
    paint(img, B(S, S, 20, 20, 3, 2, 6, 0.4, 8), RED)
    paint(img, B(S, S, 33, 11, 2, 2, 7, 0.4, 8), RED)
    paint(img, Ln(S, S, [(10, 29), (26, 13)], 1), WHITE)
    return fin(img, sil)


def stray_dog():
    img = new_img(S, S)
    body = B(S, S, 22, 26, 13, 9, 4, 0.6, 14)
    head = B(S, S, 12, 15, 8, 7, 5, 0.5, 12)
    ear = Pl(S, S, [(14, 7), (20, 10), (17, 17)])
    snout = B(S, S, 5, 19, 5, 3, 6, 0.3, 8)
    tail = Ln(S, S, [(34, 22), (38, 14)], 3)
    legs = union(R(S, S, 14, 31, 18, 38), R(S, S, 28, 31, 32, 38))
    bone = Ln(S, S, [(1, 22), (9, 22)], 2)
    sil = union(body, head, ear, snout, tail, legs, bone)
    paint(img, sil, TAN)
    shade(img, sil, BROWN, "checker", 0.9)
    paint(img, ear, DBROWN)
    paint(img, snout, CREAM)
    paint(img, bone, WHITE)
    paint(img, B(S, S, 1, 21, 2, 2, 7, 0.2, 8), WHITE)
    paint(img, B(S, S, 1, 24, 2, 2, 8, 0.2, 8), WHITE)
    paint(img, B(S, S, 12, 14, 3, 3, 9, 0.2, 8), WHITE)
    paint(img, B(S, S, 12, 15, 1.5, 1.5, 9, 0.2, 8), BLACK)
    paint(img, R(S, S, 3, 16, 5, 17), BLACK)
    paint(img, B(S, S, 24, 24, 4, 3, 5, 0.6, 8), DBROWN)
    paint(img, Ln(S, S, [(16, 20), (18, 25)], 1), DBROWN)
    return fin(img, sil)


def bomber_pigeon():
    img = new_img(S, S)
    body = B(S, S, 20, 17, 13, 9, 4, 0.5, 14)
    head = B(S, S, 32, 10, 5, 5, 5, 0.3, 10)
    beak = Pl(S, S, [(36, 9), (39, 11), (36, 13)])
    wing = Pl(S, S, [(10, 14), (18, 4), (24, 14), (16, 20)])
    bomb = B(S, S, 18, 31, 7, 7, 6, 0.3, 12)
    legs = union(Ln(S, S, [(17, 24), (17, 28)], 1), Ln(S, S, [(23, 24), (23, 28)], 1))
    fuse = Ln(S, S, [(18, 24), (20, 22)], 1)
    sil = union(body, head, beak, wing, bomb, legs)
    paint(img, sil, GREY)
    paint(img, body, GREY)
    shade(img, body, DGREY, "checker", 0.9)
    paint(img, wing, DGREY)
    paint(img, beak, ORANGE)
    paint(img, bomb, BLACK)
    paint(img, B(S, S, 16, 29, 2, 2, 6, 0.2, 8), WHITE)
    paint(img, Ln(S, S, [(24, 25), (30, 20)], 1), TAN)
    paint(img, Ln(S, S, [(24, 25), (28, 21)], 1), ORANGE)
    paint(img, Pl(S, S, [(27, 4), (37, 4), (37, 9), (27, 9)]), STEEL)
    paint(img, R(S, S, 28, 6, 36, 7), BLUE)
    paint(img, B(S, S, 34, 10, 2, 2, 7, 0.2, 8), RED)
    px(img, 34, 10, BLACK)
    paint(img, Ln(S, S, [(21, 24), (22, 22)], 1), ORANGE)
    paint(img, Pl(S, S, [(22, 20), (26, 22), (22, 24)]), ORANGE)
    paint(img, Pl(S, S, [(22, 21), (24, 22), (22, 23)]), YELLOW)
    return fin(img, sil)


def bottle_mine():
    img = new_img(S, S)
    tin = Pl(S, S, [(5, 20), (35, 20), (37, 34), (3, 34)])
    top = B(S, S, 20, 20, 15, 4, 4, 0.3, 14)
    caps = [B(S, S, 8 + i * 6, 17, 3, 2, i, 0.3, 8) for i in range(5)]
    sil = union(tin, top, *caps)
    paint(img, tin, STEEL)
    shade(img, tin, DSTEEL, "checker", 0.9)
    paint(img, top, GREY)
    for i, c in enumerate(caps):
        paint(img, c, (RED, YELLOW, CYAN, GOLD, PINK)[i])
    paint(img, B(S, S, 20, 26, 4, 3, 5, 0.2, 10), RED)
    paint(img, B(S, S, 19, 25, 1.5, 1, 5, 0.2, 8), WHITE)
    paint(img, Ln(S, S, [(6, 30), (34, 30)], 1), BLACK)
    return fin(img, sil)


def stink_lamp():
    img = new_img(S, S)
    post = R(S, S, 18, 14, 22, 38)
    base = R(S, S, 12, 35, 28, 38)
    head = Pl(S, S, [(10, 14), (30, 14), (28, 4), (12, 4)])
    cap = Pl(S, S, [(8, 4), (32, 4), (20, 0)])
    sil = union(post, base, head, cap)
    paint(img, sil, RUST)
    shade(img, sil, DBROWN, "checker", 0.9)
    paint(img, Pl(S, S, [(13, 12), (27, 12), (25, 6), (15, 6)]), (150, 220, 20))
    paint(img, B(S, S, 20, 9, 3, 3, 5, 0.3, 8), YELLOW)
    paint(img, Ln(S, S, [(14, 7), (14, 11)], 1), GREY)
    paint(img, Ln(S, S, [(26, 7), (26, 11)], 1), GREY)
    out = fin(img, sil)
    fumes(out, 20, 38, 4)
    for (x, y) in ((6, 12), (33, 15), (8, 22), (32, 26)):
        paint(out, B(S, S, x, y, 3, 2.5, x, 0.3, 8), GREEN)
    return out


def cart_mortar():
    img = new_img(S, S)
    basket = Pl(S, S, [(5, 16), (34, 16), (30, 30), (9, 30)])
    handle = Ln(S, S, [(5, 16), (2, 8), (9, 8)], 1)
    tube = Pl(S, S, [(16, 20), (21, 20), (31, 2), (36, 4)])
    w1 = B(S, S, 12, 35, 3, 3, 4, 0.2, 8)
    w2 = B(S, S, 29, 35, 3, 3, 5, 0.2, 8)
    sil = union(basket, handle, tube, w1, w2)
    paint(img, tube, DSTEEL)
    paint(img, basket, STEEL)
    for x in range(8, 33, 5):
        paint(img, Ln(S, S, [(x, 17), (x - 1, 30)], 1), DSTEEL)
    paint(img, Ln(S, S, [(7, 23), (32, 23)], 1), DSTEEL)
    paint(img, Ln(S, S, [(9, 30), (30, 30)], 2), RUST)
    paint(img, w1, BLACK)
    paint(img, w2, BLACK)
    paint(img, B(S, S, 12, 35, 1, 1, 4, 0.1, 6), GREY)
    paint(img, B(S, S, 29, 35, 1, 1, 5, 0.1, 6), GREY)
    paint(img, handle, RED)
    paint(img, Pl(S, S, [(33, 0), (38, 2), (35, 4)]), ORANGE)
    paint(img, Ln(S, S, [(12, 31), (12, 33)], 1), DSTEEL)
    return fin(img, sil)


def chef_apron():
    img = new_img(S, S)
    body = Pl(S, S, [(10, 14), (30, 14), (34, 37), (6, 37)])
    bib = Pl(S, S, [(14, 3), (26, 3), (30, 15), (10, 15)])
    sl = union(Ln(S, S, [(14, 4), (8, 1)], 1), Ln(S, S, [(26, 4), (32, 1)], 1))
    sil = union(body, bib, sl)
    paint(img, sil, WHITE)
    shade(img, sil, GREY, "checker", 0.9)
    paint(img, R(S, S, 14, 20, 26, 28), WHITE)
    paint(img, Ln(S, S, [(14, 20), (26, 20)], 1), GREY)
    paint(img, B(S, S, 17, 9, 4, 3, 4, 0.6, 8), RED)
    paint(img, B(S, S, 25, 30, 5, 4, 5, 0.7, 10), BROWN)
    paint(img, B(S, S, 12, 33, 3, 2, 6, 0.5, 8), YELLOW)
    paint(img, Ln(S, S, [(19, 12), (21, 22)], 1), RED)
    paint(img, B(S, S, 20, 22, 2, 3, 7, 0.4, 8), RED)
    paint(img, Ln(S, S, [(28, 8), (31, 12)], 1), GREEN)
    return fin(img, sil)


def work_gloves():
    img = new_img(S, S)
    sil_parts = []
    for ox, col in ((0, TAN), (14, TAN)):
        palm = B(S, S, 11 + ox, 26, 7, 8, 4 + ox, 0.4, 12)
        fingers = [R(S, S, 5 + ox + i * 3, 8 + (i % 2) * 2, 7 + ox + i * 3, 22) for i in range(4)]
        thumb = Pl(S, S, [(4 + ox, 28), (0 + ox, 22), (3 + ox, 20), (7 + ox, 26)])
        cuff = R(S, S, 5 + ox, 32, 17 + ox, 38)
        sil_parts += [palm, thumb, cuff] + fingers
        if ox == 0:
            left = (palm, thumb, cuff, fingers)
        else:
            right = (palm, thumb, cuff, fingers)
    sil = union(*sil_parts)
    paint(img, sil, TAN)
    shade(img, sil, BROWN, "checker", 0.8)
    for (palm, thumb, cuff, fingers) in (left, right):
        paint(img, cuff, DBROWN)
    for x in (5, 8, 11, 14):
        paint(img, Ln(S, S, [(x + 1, 12), (x + 1, 22)], 1), BROWN)
    paint(img, B(S, S, 12, 22, 3, 3, 4, 0.6, 8), RED)
    paint(img, B(S, S, 27, 26, 4, 3, 5, 0.6, 8), RED)
    paint(img, Ln(S, S, [(18, 10), (22, 12)], 1), BLACK)
    return fin(img, sil)


def bottle_silencer():
    img = new_img(S, S)
    neck = R(S, S, 2, 15, 12, 22)
    body = Pl(S, S, [(10, 14), (36, 12), (37, 25), (10, 23)])
    gun = R(S, S, 0, 17, 10, 21)
    tape = R(S, S, 8, 13, 13, 24)
    sil = union(neck, body, gun, tape)
    paint(img, body, (140, 210, 150))
    shade(img, body, (80, 150, 90), "checker", 0.9)
    paint(img, neck, (140, 210, 150))
    paint(img, gun, BLACK)
    paint(img, tape, CYAN)
    paint(img, Ln(S, S, [(15, 16), (33, 15)], 1), WHITE)
    paint(img, B(S, S, 33, 18, 3, 4, 4, 0.2, 8), BLACK)
    paint(img, R(S, S, 18, 18, 28, 21), WHITE)
    paint(img, R(S, S, 20, 19, 26, 20), BLACK)
    return fin(img, sil)


def gas_can():
    img = new_img(S, S)
    can = Pl(S, S, [(6, 12), (31, 12), (33, 36), (4, 36)])
    spout = Ln(S, S, [(28, 12), (34, 4), (38, 6)], 3)
    handle = Ln(S, S, [(10, 12), (12, 4), (22, 4), (23, 12)], 2)
    drip = union(Pl(S, S, [(36, 6), (38, 6), (38, 12), (36, 12)]), B(S, S, 37, 13, 2, 2, 3, 0.2, 8))
    sil = union(can, spout, handle, drip)
    paint(img, handle, RED)
    paint(img, can, RED)
    shade(img, can, (140, 0, 30), "checker", 0.9)
    paint(img, spout, YELLOW)
    paint(img, drip, YELLOW)
    paint(img, R(S, S, 9, 19, 28, 29), YELLOW)
    paint(img, Pl(S, S, [(18, 21), (23, 28), (13, 28)]), BLACK)
    paint(img, R(S, S, 18, 24, 18, 25), YELLOW)
    paint(img, Ln(S, S, [(8, 14), (8, 34)], 1), WHITE)
    paint(img, Ln(S, S, [(28, 32), (32, 33)], 1), DBROWN)
    paint(img, B(S, S, 24, 33, 3, 2, 4, 0.5, 8), DBROWN)
    return fin(img, sil)


def week_socks():
    img = new_img(S, S)
    cols = (RED, YELLOW, GREEN, CYAN, PINK, ORANGE, PURPLE)
    parts = []
    for i, c in enumerate(cols):
        x = 5 + i * 5
        sk = union(R(S, S, x, 7 + (i % 2) * 2, x + 4, 25), B(S, S, x + 3, 28, 4, 4, i, 0.4, 8))
        parts.append(sk)
    sil = union(*parts, Ln(S, S, [(3, 14), (37, 14)], 3))
    for i, c in enumerate(cols):
        paint(img, parts[i], c)
        shade(img, parts[i], DGREY, "checker", 1.0)
    paint(img, Ln(S, S, [(3, 14), (37, 14)], 3), BROWN)
    paint(img, R(S, S, 16, 12, 24, 17), WHITE)
    paint(img, Ln(S, S, [(17, 14), (23, 14)], 1), BLACK)
    paint(img, B(S, S, 18, 29, 2, 2, 5, 0.4, 8), BLACK)
    paint(img, B(S, S, 33, 24, 2, 2, 6, 0.4, 8), BROWN)
    out = fin(img, sil)
    fumes(out, 20, 6, 3)
    return out


def prison_tattoo():
    img = new_img(S, S)
    skin = Pl(S, S, [(3, 6), (36, 4), (38, 30), (5, 34)])
    paint(img, skin, SKIN)
    shade(img, skin, (200, 130, 100), "checker", 0.9)
    heart = union(B(S, S, 14, 15, 6, 5, 3, 0.2, 10), B(S, S, 25, 15, 6, 5, 4, 0.2, 10), Pl(S, S, [(8, 17), (31, 17), (20, 30)]))
    paint(img, heart, BLUE)
    shade(img, heart, DPURPLE, "checker", 1.0)
    paint(img, Ln(S, S, [(7, 28), (33, 7)], 2), STEEL)
    paint(img, Ln(S, S, [(5, 31), (11, 26)], 2), BLACK)
    paint(img, Ln(S, S, [(8, 24), (13, 29)], 2), BLACK)
    paint(img, Ln(S, S, [(27, 12), (24, 20)], 1), RED)
    paint(img, B(S, S, 24, 21, 1.5, 2, 5, 0.2, 8), RED)
    paint(img, Ln(S, S, [(9, 5), (30, 4)], 1), (200, 130, 100))
    paint(img, Ln(S, S, [(10, 33), (30, 31)], 2), BLUE)
    return fin(img, skin)


def pigeon_loft():
    img = new_img(S, S)
    box = Pl(S, S, [(5, 16), (35, 16), (35, 38), (5, 38)])
    roof = Pl(S, S, [(2, 17), (20, 4), (38, 17)])
    pole = R(S, S, 18, 38, 22, 39)
    perch = Ln(S, S, [(14, 30), (26, 30)], 1)
    sil = union(box, roof, pole, perch)
    paint(img, box, TAN)
    shade(img, box, DBROWN, "checker", 0.9)
    paint(img, roof, RED)
    shade(img, roof, DPINK, "checker", 0.9)
    paint(img, B(S, S, 20, 26, 5, 5, 4, 0.2, 10), BLACK)
    for x in (7, 13, 27, 32):
        paint(img, Ln(S, S, [(x, 18), (x, 37)], 1), BROWN)
    pig = union(B(S, S, 31, 12, 4, 3, 5, 0.3, 8), B(S, S, 34, 10, 2, 2, 6, 0.2, 8))
    paint(img, pig, GREY)
    paint(img, B(S, S, 8, 13, 3, 2, 7, 0.3, 8), GREY)
    px(img, 36, 10, ORANGE)
    paint(img, Ln(S, S, [(4, 36), (10, 36)], 1), DBROWN)
    paint(img, B(S, S, 30, 34, 2, 1.5, 8, 0.3, 8), WHITE)
    return fin(img, sil, pig, B(S, S, 8, 13, 3, 2, 7, 0.3, 8))


def dog_house():
    img = new_img(S, S)
    box = Pl(S, S, [(5, 16), (35, 16), (35, 36), (5, 36)])
    roof = Pl(S, S, [(1, 17), (20, 3), (39, 17)])
    bone = union(Ln(S, S, [(2, 36), (9, 36)], 2), B(S, S, 2, 35, 2, 2, 3, 0.1, 6), B(S, S, 2, 38, 2, 2, 4, 0.1, 6))
    bowl = B(S, S, 33, 36, 5, 3, 5, 0.3, 10)
    sil = union(box, roof, bone, bowl)
    paint(img, box, BROWN)
    shade(img, box, DBROWN, "checker", 0.9)
    paint(img, roof, BLUE)
    shade(img, roof, (10, 10, 140), "checker", 0.9)
    paint(img, B(S, S, 20, 28, 6, 8, 4, 0.2, 10), BLACK)
    paint(img, R(S, S, 14, 28, 26, 36), BLACK)
    paint(img, B(S, S, 18, 28, 1.5, 1.5, 4, 0.2, 6), WHITE)
    paint(img, B(S, S, 23, 28, 1.5, 1.5, 5, 0.2, 6), WHITE)
    paint(img, bone, WHITE)
    paint(img, bowl, STEEL)
    paint(img, B(S, S, 33, 35, 3, 1, 5, 0.1, 8), BROWN)
    paint(img, Ln(S, S, [(8, 20), (8, 34)], 1), DBROWN)
    return fin(img, sil)


def cursed_cigcase():
    img = new_img(S, S)
    box = R(S, S, 5, 10, 35, 31)
    paint(img, box, STEEL)
    shade(img, box, DSTEEL, "checker", 0.9)
    paint(img, R(S, S, 5, 19, 35, 21), DSTEEL)
    skull = B(S, S, 20, 15, 5, 5, 4, 0.2, 10)
    paint(img, skull, WHITE)
    paint(img, R(S, S, 17, 12, 18, 14), BLACK)
    paint(img, R(S, S, 22, 12, 23, 14), BLACK)
    paint(img, R(S, S, 19, 17, 21, 19), BLACK)
    paint(img, R(S, S, 13, 24, 27, 27), PURPLE)
    paint(img, Ln(S, S, [(8, 12), (8, 29)], 1), WHITE)
    paint(img, B(S, S, 31, 25, 2, 2, 5, 0.3, 8), RED)
    return aura(fin(img, box), box)


def cursed_teeth():
    img = new_img(S, S)
    up = Pl(S, S, [(4, 9), (36, 9), (34, 20), (20, 24), (6, 20)])
    low = Pl(S, S, [(7, 24), (33, 24), (30, 33), (20, 36), (10, 33)])
    sil = union(up, low)
    paint(img, low, PINK)
    paint(img, up, PINK)
    for i in range(7):
        x = 6 + i * 4
        paint(img, R(S, S, x, 10, x + 3, 19), WHITE)
        paint(img, R(S, S, x + 1, 25, x + 3, 32 - abs(i - 3)), WHITE)
    paint(img, R(S, S, 14, 10, 17, 19), GOLD)
    paint(img, R(S, S, 26, 25, 28, 31), GOLD)
    paint(img, Ln(S, S, [(5, 20), (35, 20)], 1), DPINK)
    paint(img, Ln(S, S, [(8, 24), (32, 24)], 1), DPINK)
    return aura(fin(img, sil), sil)


def cursed_chain():
    img = new_img(S, S)
    links = []
    for i in range(5):
        x, y = 6 + i * 6, 8 + i * 5
        links.append(B(S, S, x + 3, y + 3, 5, 3.5, i, 0.2, 10) if i % 2 == 0 else B(S, S, x + 3, y + 3, 3.5, 5, i, 0.2, 10))
    lock = R(S, S, 26, 24, 38, 36)
    shackle = Ln(S, S, [(28, 24), (28, 18), (36, 18), (36, 24)], 2)
    sil = union(*links, lock, shackle)
    for l in links:
        paint(img, l, RUST)
    paint(img, shackle, STEEL)
    paint(img, lock, GOLD)
    shade(img, lock, DGOLD, "checker", 0.9)
    paint(img, R(S, S, 31, 28, 33, 32), BLACK)
    paint(img, Ln(S, S, [(8, 11), (12, 9)], 1), WHITE)
    return aura(fin(img, sil), sil)


def cursed_wallet():
    img = new_img(S, S)
    w = Pl(S, S, [(4, 10), (36, 10), (37, 31), (3, 31)])
    soil = union(B(S, S, 12, 10, 8, 4, 3, 0.8, 10), B(S, S, 28, 31, 7, 4, 4, 0.8, 10))
    worm = Ln(S, S, [(20, 31), (22, 36), (26, 37), (28, 34)], 2)
    sil = union(w, soil, worm)
    paint(img, w, (60, 70, 50))
    shade(img, w, (30, 40, 25), "checker", 0.9)
    paint(img, R(S, S, 4, 14, 36, 15), BLACK)
    paint(img, soil, DBROWN)
    paint(img, worm, PINK)
    paint(img, B(S, S, 26, 22, 6, 5, 5, 0.8, 10), DGREEN)
    paint(img, B(S, S, 13, 24, 4, 3, 6, 0.7, 8), DGREEN)
    paint(img, B(S, S, 31, 19, 2, 2, 7, 0.2, 8), GOLD)
    px(img, 12, 8, GREEN)
    return aura(fin(img, sil), sil)


def cursed_voodoo():
    img = new_img(S, S)
    head = B(S, S, 20, 9, 6, 6, 4, 0.3, 10)
    torso = B(S, S, 20, 22, 6, 8, 5, 0.3, 10)
    arms = Ln(S, S, [(6, 20), (34, 20)], 4)
    legs = union(Ln(S, S, [(16, 28), (13, 38)], 4), Ln(S, S, [(24, 28), (27, 38)], 4))
    sil = union(head, torso, arms, legs)
    paint(img, sil, (190, 150, 90))
    shade(img, sil, BROWN, "checker", 0.9)
    paint(img, B(S, S, 17, 8, 2, 2, 4, 0.1, 8), BLACK)
    paint(img, B(S, S, 23, 8, 2, 2, 5, 0.1, 8), BLACK)
    paint(img, Ln(S, S, [(16, 12), (24, 12)], 1), BLACK)
    for x in (17, 19, 21, 23):
        paint(img, Ln(S, S, [(x, 11), (x, 13)], 1), BLACK)
    paint(img, Ln(S, S, [(14, 22), (26, 25)], 1), BLACK)
    paint(img, Ln(S, S, [(26, 22), (14, 25)], 1), BLACK)
    for (x, y, dx, dy) in ((10, 20, -6, -4), (30, 20, 6, -4), (20, 25, -2, 8)):
        paint(img, Ln(S, S, [(x, y), (x + dx, y + dy)], 1), STEEL)
        paint(img, B(S, S, x + dx, y + dy, 2, 2, x, 0.1, 8), RED)
    return aura(fin(img, sil), sil)


def cursed_shawarma():
    out = shawarma()
    mask = out.getchannel("A")
    paint(out, B(S, S, 29, 12, 4, 4, 4, 0.2, 10), BLACK)
    paint(out, B(S, S, 28, 11, 1.5, 1.5, 4, 0.1, 8), PURPLE)
    paint(out, Ln(S, S, [(26, 15), (32, 15)], 1), WHITE)
    return aura(out, mask)


def cursed_mirror():
    img = new_img(S, S)
    sh = Pl(S, S, [(8, 3), (30, 6), (36, 22), (26, 37), (10, 33), (4, 16)])
    paint(img, sh, ICE)
    shade(img, sh, (120, 170, 230), "checker", 0.9)
    paint(img, B(S, S, 20, 18, 8, 9, 4, 0.3, 10), (60, 20, 90))
    paint(img, B(S, S, 17, 15, 2, 3, 5, 0.1, 8), WHITE)
    paint(img, B(S, S, 24, 15, 2, 3, 6, 0.1, 8), WHITE)
    paint(img, B(S, S, 20, 23, 3, 4, 7, 0.2, 8), BLACK)
    paint(img, Ln(S, S, [(8, 3), (20, 18)], 1), WHITE)
    paint(img, Ln(S, S, [(20, 18), (26, 37)], 1), WHITE)
    paint(img, Ln(S, S, [(20, 18), (36, 22)], 1), WHITE)
    return aura(fin(img, sh), sh)


def cursed_rat_crown():
    img = new_img(S, S)
    base = R(S, S, 5, 24, 35, 31)
    spikes = [Pl(S, S, [(5 + i * 6, 24), (8 + i * 6, 8 + (i % 2) * 4), (11 + i * 6, 24)]) for i in range(5)]
    tails = [Ln(S, S, [(8 + i * 11, 31), (6 + i * 11, 36), (9 + i * 11, 39)], 1) for i in range(3)]
    sil = union(base, *spikes, *tails)
    paint(img, sil, GOLD)
    shade(img, sil, DGOLD, "checker", 0.9)
    for t in tails:
        paint(img, t, PINK)
    for i in range(3):
        c = B(S, S, 10 + i * 10, 27, 3, 3, i, 0.2, 8)
        paint(img, c, WHITE)
        px(img, 9 + i * 10, 26, BLACK)
        px(img, 11 + i * 10, 26, BLACK)
    for i in range(5):
        px(img, 8 + i * 6, 8 + (i % 2) * 4, RED)
    return aura(fin(img, base, *spikes, *tails), union(base, *spikes))


def combo_smoke():
    img = new_img(S, S)
    li = union(R(S, S, 5, 18, 17, 36), R(S, S, 5, 14, 17, 18))
    cig = Ln(S, S, [(14, 16), (30, 8)], 5)
    paint(img, cig, WHITE)
    paint(img, Ln(S, S, [(26, 10), (31, 8)], 5), ORANGE)
    paint(img, Ln(S, S, [(14, 16), (20, 13)], 5), TAN)
    paint(img, li, RED)
    shade(img, li, (140, 0, 30), "checker", 0.9)
    paint(img, R(S, S, 5, 14, 17, 18), STEEL)
    paint(img, Pl(S, S, [(10, 14), (7, 9), (10, 7), (12, 10), (14, 8), (15, 14)]), ORANGE)
    paint(img, Pl(S, S, [(10, 13), (9, 10), (11, 10), (13, 13)]), YELLOW)
    sil = union(li, cig, Pl(S, S, [(10, 14), (7, 9), (10, 7), (12, 10), (14, 8), (15, 14)]))
    out = fin(img, sil)
    for (cx, cy, r) in ((27, 3, 3), (33, 6, 3), (22, 2, 2)):
        paint(out, B(S, S, cx, cy, r, r, cx, 0.3, 8), GREY)
    paint(out, B(S, S, 30, 1, 2, 2, 5, 0.2, 8), DGREY)
    return out


def combo_rotten_lunch():
    img = new_img(S, S)
    box = R(S, S, 4, 18, 36, 36)
    lid = Pl(S, S, [(4, 18), (36, 18), (34, 6), (6, 6)])
    handle = Ln(S, S, [(14, 6), (14, 2), (26, 2), (26, 6)], 1)
    sil = union(box, lid, handle)
    paint(img, box, BLUE)
    shade(img, box, (10, 10, 140), "checker", 0.9)
    paint(img, lid, CYAN)
    shade(img, lid, BLUE, "checker", 0.9)
    paint(img, R(S, S, 4, 18, 36, 20), STEEL)
    paint(img, B(S, S, 13, 15, 6, 3, 4, 0.4, 8), GREEN)
    paint(img, B(S, S, 25, 15, 5, 3, 5, 0.4, 8), TAN)
    paint(img, B(S, S, 22, 28, 8, 4, 6, 0.6, 10), (170, 140, 90))
    paint(img, B(S, S, 22, 28, 3, 2, 7, 0.4, 8), DGREEN)
    paint(img, B(S, S, 11, 28, 4, 3, 8, 0.6, 8), PINK)
    paint(img, handle, GREY)
    out = fin(img, sil)
    flies(out, [(8, 12), (33, 12), (20, 3)])
    return out


def combo_stink_set():
    img = new_img(S, S)
    box = R(S, S, 4, 20, 36, 38)
    lid = R(S, S, 2, 14, 38, 21)
    ribbon = R(S, S, 18, 14, 22, 38)
    bow = union(B(S, S, 14, 10, 5, 4, 3, 0.2, 8), B(S, S, 26, 10, 5, 4, 4, 0.2, 8))
    sil = union(box, lid, bow)
    paint(img, box, PINK)
    shade(img, box, DPINK, "checker", 0.9)
    paint(img, lid, PINK)
    paint(img, R(S, S, 2, 20, 38, 21), DPINK)
    paint(img, ribbon, YELLOW)
    paint(img, bow, YELLOW)
    paint(img, Pl(S, S, [(8, 24), (16, 24), (14, 36), (9, 36)]), BROWN)
    paint(img, B(S, S, 29, 30, 4, 5, 5, 0.4, 8), GREY)
    out = fin(img, sil)
    fumes(out, 14, 8, 3)
    return out


def combo_double_head():
    img = new_img(S, S)
    pot_ = Pl(S, S, [(3, 14), (21, 14), (20, 34), (4, 34)])
    hat = B(S, S, 29, 24, 10, 10, 4, 0.4, 14)
    brim = B(S, S, 29, 33, 11, 2, 5, 0.3, 12)
    h = Ln(S, S, [(3, 17), (0, 14), (0, 22)], 1)
    sil = union(pot_, hat, brim, h)
    paint(img, pot_, RUST)
    shade(img, pot_, DBROWN, "checker", 0.9)
    paint(img, R(S, S, 3, 12, 21, 15), GREY)
    paint(img, hat, YELLOW)
    shade(img, hat, ORANGE, "checker", 0.9)
    paint(img, brim, ORANGE)
    paint(img, R(S, S, 27, 14, 31, 24), ORANGE)
    paint(img, B(S, S, 12, 23, 3, 3, 4, 0.5, 8), BLACK)
    paint(img, Ln(S, S, [(20, 18), (24, 28)], 2), RED)
    paint(img, h, GREY)
    return fin(img, sil)


def combo_golden_poop():
    img = new_img(S, S)
    plate = B(S, S, 20, 33, 18, 4, 4, 0.3, 16)
    tiers = [B(S, S, 20, 27, 12, 5, 5, 0.4, 12), B(S, S, 20, 20, 9, 5, 6, 0.4, 12), B(S, S, 20, 13, 6, 4, 7, 0.4, 10)]
    tip = Pl(S, S, [(17, 11), (22, 2), (24, 11)])
    sil = union(plate, tip, *tiers)
    paint(img, plate, WHITE)
    paint(img, tip, GOLD)
    for t in tiers:
        paint(img, t, GOLD)
        shade(img, t, DGOLD, "checker", 1.0)
    paint(img, tip, GOLD)
    paint(img, Ln(S, S, [(12, 26), (16, 28)], 1), YELLOW)
    paint(img, Ln(S, S, [(15, 19), (18, 20)], 1), YELLOW)
    paint(img, Ln(S, S, [(10, 33), (30, 33)], 1), GREY)
    for (x, y) in ((8, 8), (33, 14), (6, 20)):
        px(img, x, y, WHITE)
        px(img, x - 1, y, WHITE)
        px(img, x + 1, y, WHITE)
        px(img, x, y - 1, WHITE)
        px(img, x, y + 1, WHITE)
    return fin(img, sil)


def combo_russian_winter():
    img = new_img(S, S)
    cap = B(S, S, 13, 14, 11, 9, 4, 0.6, 14)
    fl = B(S, S, 4, 22, 3, 7, 5, 0.5, 8)
    fr = B(S, S, 22, 22, 3, 7, 6, 0.5, 8)
    bottle = union(Pl(S, S, [(28, 14), (36, 14), (37, 20), (37, 37), (27, 37), (27, 20)]), R(S, S, 30, 7, 34, 14))
    sil = union(cap, fl, fr, bottle)
    paint(img, cap, BROWN)
    shade(img, cap, DBROWN, "checker", 0.8)
    paint(img, fl, BROWN)
    paint(img, fr, BROWN)
    paint(img, bottle, ICE)
    shade(img, bottle, (120, 170, 230), "checker", 0.9)
    paint(img, R(S, S, 28, 22, 36, 29), WHITE)
    paint(img, R(S, S, 30, 7, 34, 9), CYAN)
    paint(img, B(S, S, 13, 8, 8, 4, 7, 0.4, 10), WHITE)
    paint(img, B(S, S, 8, 10, 3, 2, 8, 0.3, 8), WHITE)
    for x in (6, 11, 16, 21):
        paint(img, Pl(S, S, [(x, 22), (x + 2, 22), (x + 1, 30)]), ICE)
    paint(img, Ln(S, S, [(31, 16), (31, 34)], 1), WHITE)
    return fin(img, sil, Pl(S, S, [(6, 22), (8, 22), (7, 30)]))


def combo_dacha_defense():
    img = new_img(S, S)
    shaft = R(S, S, 19, 14, 21, 38)
    cross = R(S, S, 9, 28, 31, 30)
    tines = union(R(S, S, 9, 20, 11, 30), R(S, S, 19, 20, 21, 30), R(S, S, 29, 20, 31, 30))
    tips = [Pl(S, S, [(x - 1, 20), (x + 1, 20), (x, 15)]) for x in (10, 20, 30)]
    bucket = Pl(S, S, [(8, 6), (32, 6), (29, 18), (11, 18)])
    rim = R(S, S, 6, 4, 34, 7)
    sil = union(shaft, cross, tines, bucket, rim, *tips)
    paint(img, sil, STEEL)
    paint(img, shaft, BROWN)
    paint(img, cross, DSTEEL)
    paint(img, bucket, RUST)
    shade(img, bucket, DBROWN, "checker", 0.9)
    paint(img, rim, GREY)
    paint(img, B(S, S, 15, 12, 2, 2, 4, 0.1, 6), WHITE)
    paint(img, B(S, S, 25, 12, 2, 2, 5, 0.1, 6), WHITE)
    paint(img, R(S, S, 15, 12, 16, 13), BLACK)
    paint(img, R(S, S, 25, 12, 26, 13), BLACK)
    paint(img, Ln(S, S, [(16, 16), (24, 16)], 1), BLACK)
    paint(img, Ln(S, S, [(10, 9), (10, 16)], 1), DORANGE)
    return fin(img, sil)


def combo_friendship():
    img = new_img(S, S)
    parts = []
    for sgn, c, dk in ((1, GREEN, DGREEN), (-1, CYAN, BLUE)):
        x = 20 - sgn * 7
        body = Ln(S, S, [(x - sgn * 1, 37), (x + sgn * 2, 24)], 9)
        neck = Ln(S, S, [(x + sgn * 2, 24), (20 - sgn * 0, 8)], 4)
        label = Ln(S, S, [(x - sgn * 0.5, 32), (x + sgn * 0.5, 28)], 9)
        parts.append((body, neck, label, c, dk))
    sil = union(*[m for body, neck, label, c, dk in parts for m in (body, neck)])
    for body, neck, label, c, dk in parts:
        paint(img, neck, c)
        paint(img, body, c)
        shade(img, body, dk, "checker", 0.9)
        paint(img, inter_(label, body), WHITE)
    out = fin(img, sil)
    for (x, y) in ((20, 5), (15, 4), (25, 4), (20, 1), (20, 9)):
        paint(out, B(S, S, x, y, 1.5, 1.5, x, 0.1, 6), YELLOW)
    paint(out, B(S, S, 20, 5, 2, 2, 5, 0.1, 6), WHITE)
    return out


ITEMS0 = {
    "lottery_ticket": lottery_ticket, "cigarette": cigarette, "sandwich": sandwich, "holey_sock": holey_sock, "pot": pot, "energy_can": energy_can,
    "poop_wallet": poop_wallet, "old_milk": old_milk, "nail_knuckles": nail_knuckles, "dirty_glasses": dirty_glasses, "junk_magnet": junk_magnet,
    "stinky_pants": stinky_pants, "foil_hat": foil_hat, "shawarma": shawarma, "coupon": coupon, "barbed_wire": barbed_wire, "diarrhea": diarrhea,
    "bloody_rag": bloody_rag, "dead_rat": dead_rat, "bucket_turret": bucket_turret, "ghost_drunk": ghost_drunk, "ghost_granny": ghost_granny,
    "golden_toilet": golden_toilet, "bottle_cap": bottle_cap, "gum": gum, "ushanka": ushanka, "lighter": lighter, "plastic_bag": plastic_bag,
    "rubber_boot": rubber_boot, "vodka": vodka, "hot_dog": hot_dog, "binoculars": binoculars, "scarf": scarf, "skateboard": skateboard,
    "dried_fish": dried_fish, "helmet": helmet, "bandage": bandage, "crowbar": crowbar, "gold_tooth": gold_tooth, "battery": battery, "crown": crown,
    "junk_backpack": junk_backpack, "bone_club": bone_club, "stray_dog": stray_dog, "bomber_pigeon": bomber_pigeon, "bottle_mine": bottle_mine,
    "stink_lamp": stink_lamp, "cart_mortar": cart_mortar, "chef_apron": chef_apron, "work_gloves": work_gloves, "bottle_silencer": bottle_silencer,
    "gas_can": gas_can, "week_socks": week_socks, "prison_tattoo": prison_tattoo, "pigeon_loft": pigeon_loft, "dog_house": dog_house,
    "cursed_cigcase": cursed_cigcase, "cursed_teeth": cursed_teeth, "cursed_chain": cursed_chain, "cursed_wallet": cursed_wallet,
    "cursed_voodoo": cursed_voodoo, "cursed_shawarma": cursed_shawarma, "cursed_mirror": cursed_mirror, "cursed_rat_crown": cursed_rat_crown,
    "combo_smoke": combo_smoke, "combo_rotten_lunch": combo_rotten_lunch, "combo_stink_set": combo_stink_set, "combo_double_head": combo_double_head,
    "combo_golden_poop": combo_golden_poop, "combo_russian_winter": combo_russian_winter, "combo_dacha_defense": combo_dacha_defense,
    "combo_friendship": combo_friendship,
}


def centered(fn):
    def wrap():
        im = fn()
        bb = im.getchannel("A").getbbox()
        out = new_img(S, S)
        if bb:
            c = im.crop(bb)
            out.alpha_composite(c, ((S - c.width) // 2, (S - c.height) // 2))
        return out
    return wrap


ITEMS = {k: centered(v) for k, v in ITEMS0.items()}


def preview(names, path, cols=6, k=3):
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * S * k, rows * S * k), (46, 38, 58, 255))
    for i, n in enumerate(names):
        im = ITEMS[n]().resize((S * k, S * k), Image.NEAREST)
        sheet.alpha_composite(im, ((i % cols) * S * k, (i // cols) * S * k))
    sheet.save(path)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
    os.makedirs(out, exist_ok=True)
    names = list(ITEMS)
    for b in range(0, len(names), 12):
        preview(names[b:b + 12], os.path.join(out, "items_%d.png" % (b // 12)))
    if "--export" in sys.argv:
        icons = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "icons")
        for n, fn in ITEMS.items():
            im = fn()
            im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(os.path.join(icons, "item_%s.png" % n))
        print("exported", len(ITEMS))
    print(len(names), "items")
