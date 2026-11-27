"""Остальные враги Paint-стиля: крыса-ворюга, лекарь-подлиза, глючный бомж, щипач, гопник с крышкой, трюмо-мутант, яйцо-личинка, мамка, жрун, мусорный бак."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from chars import B, Ln, Pl, R
from enemies2 import DBROWN, DORANGE, DSTEEL, ORANGE, STEEL, TAN, cycles
from sprites import (BLACK, BLUE, BROWN, CYAN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, SKIN, WHITE, YELLOW, eye, finish, new_img, paint, px, shade, union)

CREAM = (240, 226, 190)
MAUVE = (200, 90, 160)


def _eyes(img, w, h, cx, cy, gap, r1, r2, squint, seed, dy=0):
    if squint:
        paint(img, Ln(w, h, [(cx - gap - 3, cy - 1), (cx - gap + 2, cy + 1)], 1), BLACK)
        paint(img, Ln(w, h, [(cx + gap - 2, cy + 1), (cx + gap + 3, cy - 1)], 1), BLACK)
    else:
        eye(img, cx - gap, cy, r1, max(1, r1 - 1), 1, 1 + dy, random.Random(seed))
        eye(img, cx + gap, cy - 1, r2, max(1, r2 - 1), -1, 1 + dy, random.Random(seed + 1))


def looter(legs=0, mouth=0, squint=False):
    w, h = 48, 52
    cx, cy = 24, 30
    img = new_img(w, h)
    sack = B(w, h, cx - 12, cy - 2, 9, 11, 201, 0.8, 12)
    tail = Ln(w, h, [(cx - 14, cy + 12), (cx - 22, cy + 14), (cx - 24, cy + 8)], 2)
    lg = union(R(w, h, cx - 6, cy + 12, cx - 2, cy + 20 - legs), R(w, h, cx + 2, cy + 12, cx + 6, cy + 20 - (1 - legs)))
    body = B(w, h, cx, cy + 3, 9, 11, 202, 0.6, 14)
    head = B(w, h, cx + 3, cy - 11, 8, 7, 203, 0.5, 12)
    ear1 = B(w, h, cx - 3, cy - 19, 4, 5, 204, 0.3, 10)
    ear2 = B(w, h, cx + 9, cy - 19, 4, 5, 205, 0.3, 10)
    snout = Pl(w, h, [(cx + 8, cy - 12), (cx + 16, cy - 9), (cx + 8, cy - 7)])
    sil = union(sack, tail, lg, body, head, ear1, ear2, snout)
    paint(img, tail, PINK)
    paint(img, lg, DGREY)
    paint(img, sack, BROWN)
    shade(img, sack, DBROWN, "checker", 1.0)
    paint(img, B(w, h, cx - 14, cy - 4, 3, 3, 206, 0.2, 8), YELLOW)
    paint(img, body, GREY)
    shade(img, body, DGREY, "checker", 1.0)
    paint(img, union(ear1, ear2), PINK)
    paint(img, head, GREY)
    shade(img, head, DGREY, "checker", 1.0)
    paint(img, snout, PINK)
    px(img, cx + 16, cy - 9, BLACK)
    _eyes(img, w, h, cx + 3, cy - 12, 4, 3, 2, squint, 207)
    paint(img, R(w, h, cx + 8, cy - 7, cx + 11, cy - 5 + mouth * 2), WHITE)
    paint(img, Ln(w, h, [(cx + 7, cy - 6), (cx + 13, cy - 6)], 1), BLACK)
    return finish(img, sil)


def healer(legs=0, mouth=0, squint=False):
    w, h = 48, 60
    cx, cy = 24, 34
    img = new_img(w, h)
    lg = union(R(w, h, cx - 6, cy + 12, cx - 2, cy + 22 - legs), R(w, h, cx + 2, cy + 12, cx + 6, cy + 22 - (1 - legs)))
    coat = Pl(w, h, [(cx - 10, cy - 8), (cx + 10, cy - 8), (cx + 12, cy + 14), (cx - 12, cy + 14)])
    arm = Ln(w, h, [(cx + 10, cy - 6), (cx + 19, cy + 4)], 4)
    syr = Ln(w, h, [(cx + 17, cy + 1), (cx + 24, cy - 8)], 2)
    head = B(w, h, cx, cy - 15, 8, 8, 211, 0.4, 12)
    cap = Pl(w, h, [(cx - 9, cy - 19), (cx + 9, cy - 19), (cx + 7, cy - 26), (cx - 7, cy - 26)])
    sil = union(lg, coat, arm, syr, head, cap)
    paint(img, lg, WHITE)
    paint(img, coat, WHITE)
    shade(img, coat, CYAN, "checker", 1.0)
    paint(img, R(w, h, cx - 1, cy - 4, cx + 1, cy + 6), RED)
    paint(img, R(w, h, cx - 4, cy - 1, cx + 4, cy + 1), RED)
    paint(img, arm, WHITE)
    paint(img, syr, CYAN)
    px(img, cx + 24, cy - 9, YELLOW)
    paint(img, B(w, h, cx + 19, cy + 4, 3, 3, 212, 0.3, 8), SKIN)
    paint(img, head, SKIN)
    shade(img, head, (200, 120, 90), "checker", 1.0)
    paint(img, cap, WHITE)
    paint(img, R(w, h, cx - 1, cy - 25, cx + 1, cy - 21), RED)
    paint(img, R(w, h, cx - 3, cy - 23, cx + 3, cy - 22), RED)
    _eyes(img, w, h, cx, cy - 15, 4, 2, 3, squint, 213)
    paint(img, Pl(w, h, [(cx - 6, cy - 10), (cx + 6, cy - 10), (cx + 4, cy - 7 + mouth * 2), (cx - 4, cy - 7 + mouth * 2)]), BLACK)
    for x in (cx - 4, cx, cx + 3):
        px(img, x, cy - 10, WHITE)
    return finish(img, sil)


def blinker(legs=0, mouth=0, squint=False):
    w, h = 44, 60
    cx, cy = 22, 34
    img = new_img(w, h)
    lg = union(R(w, h, cx - 6, cy + 12, cx - 2, cy + 22 - legs), R(w, h, cx + 2, cy + 12, cx + 6, cy + 22 - (1 - legs)))
    coat = Pl(w, h, [(cx - 10, cy - 8), (cx + 10, cy - 8), (cx + 12, cy + 14), (cx - 12, cy + 14)])
    arms = union(Ln(w, h, [(cx - 10, cy - 6), (cx - 16, cy + 8)], 4), Ln(w, h, [(cx + 10, cy - 6), (cx + 16, cy + 8)], 4))
    head = B(w, h, cx, cy - 15, 7, 8, 221, 0.5, 12)
    hat = B(w, h, cx, cy - 22, 8, 4, 222, 0.5, 10)
    sil = union(lg, coat, arms, head, hat)
    paint(img, lg, DPURPLE)
    paint(img, coat, PURPLE)
    shade(img, coat, DPURPLE, "checker", 1.0)
    for k in range(4):
        y = cy - 6 + k * 5
        paint(img, R(w, h, cx - 12 + (k % 2) * 4, y, cx + 12 - (k % 3) * 3, y + 1), CYAN)
    paint(img, arms, PURPLE)
    paint(img, head, SKIN)
    paint(img, R(w, h, cx - 8, cy - 17, cx + 8, cy - 16), PINK)
    paint(img, hat, GREY)
    if squint:
        paint(img, Ln(w, h, [(cx - 6, cy - 17), (cx - 2, cy - 13)], 1), BLACK)
        paint(img, Ln(w, h, [(cx - 6, cy - 13), (cx - 2, cy - 17)], 1), BLACK)
        paint(img, Ln(w, h, [(cx + 2, cy - 17), (cx + 6, cy - 13)], 1), BLACK)
        paint(img, Ln(w, h, [(cx + 2, cy - 13), (cx + 6, cy - 17)], 1), BLACK)
    else:
        eye(img, cx - 3, cy - 15, 3, 2, 0, 1, random.Random(223))
        eye(img, cx + 4, cy - 15, 2, 1, 0, 1, random.Random(224))
    paint(img, Ln(w, h, [(cx - 3, cy - 9), (cx, cy - 8 + mouth), (cx + 3, cy - 9)], 1), BLACK)
    return finish(img, sil)


def thief(legs=0, mouth=0, squint=False):
    w, h = 44, 52
    cx, cy = 22, 30
    img = new_img(w, h)
    sack = B(w, h, cx - 11, cy - 4, 8, 10, 231, 0.8, 12)
    lg = union(R(w, h, cx - 5, cy + 10, cx - 1, cy + 19 - legs), R(w, h, cx + 2, cy + 10, cx + 6, cy + 19 - (1 - legs)))
    coat = Pl(w, h, [(cx - 8, cy - 6), (cx + 9, cy - 6), (cx + 11, cy + 12), (cx - 9, cy + 12)])
    arm = Ln(w, h, [(cx + 8, cy - 4), (cx + 17, cy + 5)], 3)
    fing = Ln(w, h, [(cx + 17, cy + 5), (cx + 22, cy + 10)], 1)
    head = B(w, h, cx + 2, cy - 12, 7, 7, 232, 0.5, 12)
    cap = Pl(w, h, [(cx - 6, cy - 14), (cx + 11, cy - 14), (cx + 9, cy - 20), (cx - 3, cy - 20)])
    brim = Pl(w, h, [(cx + 8, cy - 14), (cx + 16, cy - 13), (cx + 8, cy - 11)])
    sil = union(sack, lg, coat, arm, fing, head, cap, brim)
    paint(img, lg, DGREY)
    paint(img, sack, BROWN)
    shade(img, sack, DBROWN, "checker", 1.0)
    paint(img, B(w, h, cx - 12, cy - 7, 2, 2, 233, 0.2, 8), YELLOW)
    paint(img, B(w, h, cx - 9, cy - 1, 2, 2, 234, 0.2, 8), YELLOW)
    paint(img, coat, BLUE)
    shade(img, coat, (12, 12, 150), "checker", 1.0)
    paint(img, Ln(w, h, [(cx - 8, cy - 1), (cx - 4, cy + 6)], 1), YELLOW)
    paint(img, arm, BLUE)
    paint(img, fing, SKIN)
    paint(img, head, SKIN)
    shade(img, head, (200, 120, 90), "checker", 1.0)
    paint(img, cap, GREY)
    paint(img, brim, DGREY)
    _eyes(img, w, h, cx + 3, cy - 11, 3, 2, 2, squint, 235)
    paint(img, Ln(w, h, [(cx, cy - 6), (cx + 6, cy - 6 + mouth)], 1), BLACK)
    for x in (cx + 1, cx + 3, cx + 5):
        px(img, x, cy - 6, WHITE)
    return finish(img, sil)


def shield(legs=0, mouth=0, squint=False):
    w, h = 52, 60
    cx, cy = 26, 34
    img = new_img(w, h)
    lg = union(R(w, h, cx - 7, cy + 12, cx - 2, cy + 22 - legs), R(w, h, cx + 2, cy + 12, cx + 7, cy + 22 - (1 - legs)))
    shoes = union(R(w, h, cx - 9, cy + 21 - legs, cx - 1, cy + 24 - legs), R(w, h, cx + 1, cy + 21 - (1 - legs), cx + 9, cy + 24 - (1 - legs)))
    body = Pl(w, h, [(cx - 10, cy - 7), (cx + 10, cy - 7), (cx + 12, cy + 14), (cx - 12, cy + 14)])
    head = B(w, h, cx - 2, cy - 15, 6, 7, 241, 0.5, 12)
    cap = Pl(w, h, [(cx - 9, cy - 19), (cx + 5, cy - 19), (cx + 3, cy - 24), (cx - 7, cy - 24)])
    lid = B(w, h, cx + 12, cy + 2, 11, 12, 242, 0.5, 14)
    sil = union(lg, shoes, body, head, cap, lid)
    paint(img, lg, DGREY)
    paint(img, shoes, WHITE)
    paint(img, body, RED)
    shade(img, body, (130, 0, 30), "checker", 1.0)
    paint(img, Ln(w, h, [(cx - 8, cy - 6), (cx - 10, cy + 13)], 1), WHITE)
    paint(img, lid, GREY)
    shade(img, lid, DGREY, "checker", 1.0)
    paint(img, B(w, h, cx + 12, cy + 2, 4, 4, 243, 0.2, 8), DGREY)
    paint(img, Ln(w, h, [(cx + 5, cy - 6), (cx + 19, cy - 6)], 1), WHITE)
    paint(img, head, SKIN)
    shade(img, head, (200, 120, 90), "checker", 1.0)
    paint(img, cap, YELLOW)
    _eyes(img, w, h, cx - 2, cy - 15, 3, 2, 2, squint, 244)
    paint(img, R(w, h, cx - 5, cy - 10, cx + 1, cy - 9 + mouth), BLACK)
    px(img, cx - 4, cy - 9, WHITE)
    for k in range(3):
        px(img, cx + 4 + k * 3, cy - 12 + k, BLACK)
    return finish(img, sil)


def mirror(legs=0, mouth=0, squint=False):
    w, h = 52, 64
    cx, cy = 26, 34
    img = new_img(w, h)
    frame = Pl(w, h, [(cx - 14, cy - 22), (cx + 14, cy - 22), (cx + 16, cy + 18), (cx - 16, cy + 18)])
    glass = Pl(w, h, [(cx - 10, cy - 18), (cx + 10, cy - 18), (cx + 12, cy + 14), (cx - 12, cy + 14)])
    t1 = Ln(w, h, [(cx - 14, cy + 4), (cx - 22, cy + 10 + legs), (cx - 24, cy + 18)], 3)
    t2 = Ln(w, h, [(cx + 14, cy + 4), (cx + 22, cy + 10 - legs), (cx + 24, cy + 18)], 3)
    feet = union(R(w, h, cx - 12, cy + 18, cx - 6, cy + 23 - legs), R(w, h, cx + 6, cy + 18, cx + 12, cy + 23 - (1 - legs)))
    sil = union(frame, t1, t2, feet)
    paint(img, union(t1, t2), PINK)
    paint(img, feet, DBROWN)
    paint(img, frame, BROWN)
    shade(img, frame, DBROWN, "checker", 1.0)
    paint(img, glass, CYAN)
    shade(img, glass, BLUE, "checker", 1.0)
    paint(img, Ln(w, h, [(cx - 6, cy - 16), (cx + 2, cy - 4)], 2), WHITE)
    paint(img, Ln(w, h, [(cx + 5, cy - 14), (cx + 8, cy - 10)], 1), WHITE)
    if squint:
        paint(img, Ln(w, h, [(cx - 6, cy - 2), (cx + 6, cy)], 2), BLACK)
    else:
        eye(img, cx, cy - 1, 5, 3, 0, 1, random.Random(251))
        paint(img, Ln(w, h, [(cx - 5, cy - 6), (cx + 5, cy - 7)], 1), RED)
    paint(img, Pl(w, h, [(cx - 7, cy + 6), (cx + 7, cy + 6), (cx + 5, cy + 10 + mouth * 3), (cx - 5, cy + 10 + mouth * 3)]), BLACK)
    for x in (cx - 5, cx - 1, cx + 3):
        paint(img, Pl(w, h, [(x, cy + 6), (x + 3, cy + 6), (x + 1.5, cy + 9)]), WHITE)
    return finish(img, sil)


def egg(legs=0, mouth=0, squint=False):
    w, h = 44, 52
    cx, cy = 22, 30
    img = new_img(w, h)
    body = B(w, h, cx, cy, 13, 17, 261, 0.6, 16)
    sil = body
    paint(img, body, CREAM)
    shade(img, body, (200, 180, 140), "checker", 1.0)
    for (x, y) in ((-6, -8), (5, -3), (-3, 6), (7, 9), (-8, 2)):
        paint(img, B(w, h, cx + x, cy + y, 2, 2, 262 + x, 0.3, 8), MAUVE)
    paint(img, Ln(w, h, [(cx - 6, cy - 14), (cx - 2, cy - 9), (cx - 6, cy - 5), (cx, cy - 1)], 1), BLACK)
    hole = B(w, h, cx + 3, cy - 4, 6 + mouth * 2, 6 + mouth * 2, 263, 0.3, 10)
    paint(img, hole, PINK)
    shade(img, hole, DPINK, "checker", 1.0)
    if squint:
        paint(img, Ln(w, h, [(cx, cy - 6), (cx + 6, cy - 3)], 2), BLACK)
    else:
        eye(img, cx + 3, cy - 4, 4, 3, 0, 1, random.Random(264))
    paint(img, R(w, h, cx - 1, cy + 14, cx + 1, cy + 16 + legs), PINK)
    px(img, cx - 8, cy + 16 - legs, PINK)
    return finish(img, sil)


def mamka(legs=0, mouth=0, squint=False):
    w, h = 60, 64
    cx, cy = 30, 36
    img = new_img(w, h)
    lg = union(R(w, h, cx - 9, cy + 18, cx - 3, cy + 26 - legs), R(w, h, cx + 3, cy + 18, cx + 9, cy + 26 - (1 - legs)))
    belly = B(w, h, cx, cy + 6, 19, 18, 271, 0.8, 18)
    arms = union(Ln(w, h, [(cx - 16, cy - 2), (cx - 24, cy + 10)], 7), Ln(w, h, [(cx + 16, cy - 2), (cx + 24, cy + 10)], 7))
    head = B(w, h, cx, cy - 18, 9, 9, 272, 0.5, 14)
    scarf = Pl(w, h, [(cx - 10, cy - 20), (cx + 10, cy - 20), (cx + 9, cy - 28), (cx - 9, cy - 28)])
    kid1 = B(w, h, cx - 24, cy + 12, 5, 5, 273, 0.3, 10)
    kid2 = B(w, h, cx + 24, cy + 12, 5, 5, 274, 0.3, 10)
    sil = union(lg, belly, arms, head, scarf, kid1, kid2)
    paint(img, lg, DPINK)
    paint(img, belly, PINK)
    shade(img, belly, DPINK, "checker", 1.0)
    paint(img, B(w, h, cx, cy + 10, 11, 9, 275, 0.4, 12), WHITE)
    paint(img, Ln(w, h, [(cx - 8, cy + 2), (cx + 8, cy + 2)], 1), YELLOW)
    paint(img, arms, SKIN)
    paint(img, union(kid1, kid2), YELLOW)
    for kx in (cx - 24, cx + 24):
        px(img, kx - 1, cy + 11, BLACK)
        px(img, kx + 2, cy + 11, BLACK)
    paint(img, head, SKIN)
    shade(img, head, (200, 120, 90), "checker", 1.0)
    paint(img, scarf, YELLOW)
    paint(img, R(w, h, cx - 8, cy - 26, cx + 8, cy - 25), RED)
    _eyes(img, w, h, cx, cy - 18, 4, 3, 2, squint, 276)
    paint(img, Pl(w, h, [(cx - 6, cy - 12), (cx + 6, cy - 12), (cx + 4, cy - 8 + mouth * 2), (cx - 4, cy - 8 + mouth * 2)]), BLACK)
    for x in (cx - 4, cx, cx + 3):
        px(img, x, cy - 12, WHITE)
    return finish(img, sil)


def glutton(legs=0, mouth=0, squint=False):
    w, h = 60, 56
    cx, cy = 30, 30
    img = new_img(w, h)
    body = B(w, h, cx, cy, 22, 19, 281, 0.9, 20)
    lg = union(R(w, h, cx - 12, cy + 16, cx - 6, cy + 23 - legs), R(w, h, cx + 6, cy + 16, cx + 12, cy + 23 - (1 - legs)))
    arms = union(Ln(w, h, [(cx - 20, cy), (cx - 27, cy + 10)], 4), Ln(w, h, [(cx + 20, cy), (cx + 27, cy + 10)], 4))
    sil = union(body, lg, arms)
    paint(img, lg, DPURPLE)
    paint(img, arms, PURPLE)
    paint(img, body, PURPLE)
    shade(img, body, DPURPLE, "checker", 1.0)
    gape = 8 + mouth * 5
    mouth_m = B(w, h, cx, cy + 6, 15, gape, 282, 0.4, 16)
    paint(img, mouth_m, BLACK)
    for k in range(6):
        x = cx - 12 + k * 5
        paint(img, Pl(w, h, [(x, cy + 6 - gape + 2), (x + 4, cy + 6 - gape + 2), (x + 2, cy + 6 - gape + 7)]), WHITE)
    for k in range(5):
        x = cx - 10 + k * 5
        paint(img, Pl(w, h, [(x, cy + 6 + gape - 2), (x + 4, cy + 6 + gape - 2), (x + 2, cy + 6 + gape - 7)]), WHITE)
    paint(img, B(w, h, cx, cy + 10, 8, 3, 283, 0.4, 10), PINK)
    if squint:
        paint(img, Ln(w, h, [(cx - 12, cy - 12), (cx - 6, cy - 9)], 2), BLACK)
        paint(img, Ln(w, h, [(cx + 5, cy - 11), (cx + 11, cy - 13)], 2), BLACK)
    else:
        eye(img, cx - 9, cy - 11, 4, 3, 1, 1, random.Random(284))
        eye(img, cx + 8, cy - 12, 3, 2, -1, 1, random.Random(285))
    return finish(img, sil)


def trash_bin(legs=0, mouth=0, squint=False):
    w, h = 44, 56
    cx, cy = 22, 32
    img = new_img(w, h)
    body = Pl(w, h, [(cx - 13, cy - 8), (cx + 13, cy - 8), (cx + 11, cy + 20), (cx - 11, cy + 20)])
    lid = Pl(w, h, [(cx - 15, cy - 14 - mouth * 2), (cx + 15, cy - 14 - mouth * 2), (cx + 14, cy - 8), (cx - 14, cy - 8)])
    junk = union(B(w, h, cx - 6, cy - 12, 5, 4, 291, 0.6, 10), B(w, h, cx + 6, cy - 13, 5, 5, 292, 0.6, 10))
    sil = union(body, lid, junk)
    if mouth:
        paint(img, B(w, h, cx, cy - 10, 10, 4, 293, 0.4, 10), BLACK)
    paint(img, junk, BROWN)
    paint(img, body, STEEL)
    shade(img, body, DSTEEL, "checker", 1.0)
    for x in (cx - 6, cx, cx + 6):
        paint(img, Ln(w, h, [(x, cy - 5), (x, cy + 17)], 1), DSTEEL)
    paint(img, lid, GREY)
    shade(img, lid, DGREY, "checker", 1.0)
    paint(img, R(w, h, cx - 3, cy - 13 - mouth * 2, cx + 3, cy - 12 - mouth * 2), BLACK)
    if squint:
        paint(img, Ln(w, h, [(cx - 9, cy), (cx - 3, cy + 2)], 2), BLACK)
        paint(img, Ln(w, h, [(cx + 3, cy + 2), (cx + 9, cy)], 2), BLACK)
    else:
        eye(img, cx - 6, cy + 1, 4, 3, 1, 1, random.Random(294))
        eye(img, cx + 7, cy, 3, 2, -1, 1, random.Random(295))
    paint(img, Pl(w, h, [(cx - 7, cy + 9), (cx + 7, cy + 9), (cx + 5, cy + 13), (cx - 5, cy + 13)]), BLACK)
    for x in (cx - 5, cx - 1, cx + 3):
        px(img, x, cy + 10, WHITE)
    paint(img, union(R(w, h, cx - 12, cy + 20, cx - 8, cy + 23 - legs), R(w, h, cx + 8, cy + 20, cx + 12, cy + 23 - (1 - legs))), DGREY)
    return finish(img, sil)


ENEMIES = {
    "looter": (looter, "waddle", GREY, DGREY, 14, 40),
    "healer": (healer, "waddle", WHITE, CYAN, 13, 46),
    "blinker": (blinker, "waddle", PURPLE, DPURPLE, 13, 46),
    "thief": (thief, "waddle", BLUE, (12, 12, 150), 13, 40),
    "shield_bearer": (shield, "waddle", RED, (130, 0, 30), 16, 46),
    "mirror": (mirror, "waddle", CYAN, BLUE, 16, 51),
    "egg": (egg, "hop", CREAM, (200, 180, 140), 14, 46),
    "mamka": (mamka, "waddle", PINK, DPINK, 19, 52),
    "glutton": (glutton, "waddle", PURPLE, DPURPLE, 20, 46),
    "trash_bin": (trash_bin, "waddle", STEEL, DSTEEL, 15, 44),
}
