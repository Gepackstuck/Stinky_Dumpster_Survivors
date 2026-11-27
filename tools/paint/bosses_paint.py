"""10 боссов в Paint-стиле. Большие кадры, один рисунок на босса (рот, глаза, рука, ноги параметрами) + общий аниматор с рядами действий в порядке мозгов:
ходьба 12, действия по 8 (attack, act2, ...), урон 4, смерть 14. Мозги боссов выбирают ряд по номеру, поэтому порядок действий тот же, что в tools/hd/px/bosses.py."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from enemies2 import ORANGE, DORANGE, DSTEEL, STEEL, TAN, DBROWN, xform, puddle
from enemies3 import CREAM, MAUVE
from sprites import (BLACK, BLUE, BROWN, CYAN, DGREEN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, SKIN, WHITE, YELLOW, eye, finish, new_img, paint, px, shade, union)

CW = CH = 112


def _eye(img, w, h, x, y, r, p, seed, squint=False, color=None):
    if squint:
        paint(img, Ln(w, h, [(x - r, y - 1), (x + r, y + 1)], 2), BLACK)
    else:
        eye(img, x, y, r, p, 1, 1, random.Random(seed))
        if color:
            paint(img, B(w, h, x + 1, y + 1, max(1, p - 1), max(1, p - 1), seed, 0.1, 8), color)


def _mouth(img, w, h, cx, y, half, gape, teeth=6):
    m = Pl(w, h, [(cx - half, y), (cx + half, y - 1), (cx + half - 2, y + 3 + gape), (cx - half + 2, y + 4 + gape)])
    paint(img, m, BLACK)
    for k in range(teeth):
        x = cx - half + 2 + k * (2 * half - 4) / max(teeth - 1, 1)
        paint(img, Pl(w, h, [(x - 1, y), (x + 2, y), (x + 0.5, y + 4)]), WHITE)
    paint(img, B(w, h, cx, y + 4 + gape * 0.6, half * 0.5, 2 + gape * 0.3, 7, 0.4, 8), PINK)
    return m


def hamster(legs=0, mouth=0, squint=False, arm=0):
    w, h = CW, 104
    cx, cy = 56, 58
    img = new_img(w, h)
    body = B(w, h, cx, cy, 30, 30, 401, 1.4, 20)
    cheeks = union(B(w, h, cx - 24, cy + 2, 14, 14, 402, 0.8, 14), B(w, h, cx + 24, cy + 2, 14, 14, 403, 0.8, 14))
    ears = union(B(w, h, cx - 22, cy - 28, 8, 9, 404, 0.4, 12), B(w, h, cx + 22, cy - 28, 8, 9, 405, 0.4, 12))
    feet = union(B(w, h, cx - 16, cy + 33, 11, 6, 406, 0.4, 12), B(w, h, cx + 16, cy + 33 - legs, 11, 6, 407, 0.4, 12))
    skewer = Ln(w, h, [(cx + 14, cy - 40), (cx + 34, cy - 24)], 2)
    sil = union(body, cheeks, ears, feet, skewer)
    paint(img, feet, TAN)
    paint(img, body, ORANGE)
    shade(img, body, DORANGE, "checker", 1.0)
    paint(img, cheeks, TAN)
    shade(img, cheeks, DORANGE, "checker", 1.0)
    for (x, y) in ((-22, 4), (-26, -3), (22, 4), (26, 0)):
        paint(img, B(w, h, cx + x, cy + y, 3, 3, 408 + x, 0.3, 8), GREY)
    paint(img, ears, PINK)
    paint(img, skewer, STEEL)
    paint(img, B(w, h, cx + 30, cy - 28, 4, 3, 409, 0.3, 8), BROWN)
    belly = B(w, h, cx, cy + 14, 15, 14, 410, 0.7, 14)
    paint(img, belly, CREAM)
    paint(img, Ln(w, h, [(cx - 8, cy + 6), (cx - 4, cy + 14), (cx - 9, cy + 20)], 1), BLACK)
    paint(img, Ln(w, h, [(cx + 6, cy + 8), (cx + 9, cy + 16)], 1), BLACK)
    for (x, y) in ((cx - 5, cy + 18), (cx + 6, cy + 20)):
        paint(img, B(w, h, x, y, 2.5, 2.5, 411 + x, 0.3, 8), PURPLE)
    _eye(img, w, h, cx - 11, cy - 10, 6, 4, 412, squint, RED)
    _eye(img, w, h, cx + 11, cy - 11, 5, 3, 413, squint, RED)
    paint(img, Pl(w, h, [(cx - 3, cy - 2), (cx + 3, cy - 2), (cx, cy + 2)]), PINK)
    _mouth(img, w, h, cx, cy + 3, 10, mouth * 6, 6)
    return finish(img, sil)


def zakhar(legs=0, mouth=0, squint=False, arm=0):
    w, h = CW, 120
    cx, cy = 56, 64
    img = new_img(w, h)
    cloud = union(B(w, h, 16, 72, 12, 9, 421, 1.0, 12), B(w, h, 26, 66, 9, 7, 422, 1.0, 12))
    lg = union(R(w, h, cx - 14, cy + 22, cx - 5, cy + 42 - legs * 2), R(w, h, cx + 5, cy + 22, cx + 14, cy + 42 - (1 - legs) * 2))
    boots = union(R(w, h, cx - 17, cy + 40 - legs * 2, cx - 3, cy + 48 - legs * 2), R(w, h, cx + 3, cy + 40 - (1 - legs) * 2, cx + 17, cy + 48 - (1 - legs) * 2))
    torso = Pl(w, h, [(cx - 24, cy - 12), (cx + 24, cy - 12), (cx + 28, cy + 26), (cx - 28, cy + 26)])
    arms = union(Ln(w, h, [(cx - 24, cy - 8), (cx - 34, cy + 16)], 10), Ln(w, h, [(cx + 24, cy - 8), (cx + 36 + arm, cy + 14 - arm * 2)], 10))
    head = Pl(w, h, [(cx - 15, cy - 38), (cx + 15, cy - 38), (cx + 6, cy - 12), (cx - 6, cy - 12)])
    leaves = union(*[Pl(w, h, [(cx - 10 + k * 5, cy - 38), (cx - 8 + k * 5, cy - 52 + (k % 2) * 6), (cx - 4 + k * 5, cy - 38)]) for k in range(5)])
    sil = union(cloud, lg, boots, torso, arms, head, leaves)
    paint(img, cloud, GREEN)
    shade(img, cloud, DGREEN, "checker", 1.0)
    paint(img, lg, DGREY)
    paint(img, boots, DBROWN)
    paint(img, torso, BLUE)
    shade(img, torso, (12, 12, 150), "checker", 1.0)
    for y in (cy - 6, cy + 4, cy + 14):
        paint(img, Ln(w, h, [(cx - 24, y), (cx + 26, y)], 1), (12, 12, 150))
    paint(img, Ln(w, h, [(cx - 22, cy - 10), (cx + 20, cy + 24)], 3), BROWN)
    for k in range(5):
        x = cx - 16 + k * 8
        paint(img, Pl(w, h, [(x, cy - 4 + k * 5 - 4), (x + 5, cy - 4 + k * 5 - 4), (x + 2.5, cy - 4 + k * 5 + 5)]), ORANGE)
    paint(img, arms, BLUE)
    paint(img, union(B(w, h, cx - 34, cy + 17, 5, 5, 423, 0.3, 8), B(w, h, cx + 36 + arm, cy + 15 - arm * 2, 5, 5, 424, 0.3, 8)), SKIN)
    paint(img, leaves, GREEN)
    paint(img, head, ORANGE)
    shade(img, head, DORANGE, "checker", 1.0)
    for k in range(3):
        paint(img, Ln(w, h, [(cx - 10 + k * 4, cy - 30 + k * 5), (cx - 4 + k * 4, cy - 30 + k * 5)], 1), DORANGE)
    _eye(img, w, h, cx - 6, cy - 30, 4, 3, 425, squint)
    _eye(img, w, h, cx + 6, cy - 31, 3, 2, 426, squint)
    paint(img, Pl(w, h, [(cx - 8, cy - 20), (cx + 8, cy - 20), (cx + 12, cy - 4 + mouth * 3), (cx - 12, cy - 4 + mouth * 3)]), BROWN)
    _mouth(img, w, h, cx, cy - 20, 6, mouth * 3, 4)
    return finish(img, sil)


def rat_queen(legs=0, mouth=0, squint=False, arm=0):
    w, h = CW, 104
    cx, cy = 56, 58
    img = new_img(w, h)
    throne = Pl(w, h, [(cx - 36, cy - 6), (cx + 36, cy - 6), (cx + 40, cy + 40), (cx - 40, cy + 40)])
    cape = Pl(w, h, [(cx - 30, cy - 12), (cx + 30, cy - 12), (cx + 36, cy + 36), (cx - 36, cy + 36)])
    body = B(w, h, cx, cy + 6, 22, 26, 431, 1.0, 18)
    head = B(w, h, cx + 2, cy - 22, 14, 12, 432, 0.6, 14)
    ears = union(B(w, h, cx - 12, cy - 34, 8, 8, 433, 0.3, 10), B(w, h, cx + 16, cy - 34, 8, 8, 434, 0.3, 10))
    snout = Pl(w, h, [(cx + 10, cy - 24), (cx + 26, cy - 18), (cx + 10, cy - 14)])
    crown = union(*[Pl(w, h, [(cx - 12 + k * 6, cy - 34), (cx - 10 + k * 6, cy - 44), (cx - 6 + k * 6, cy - 34)]) for k in range(5)])
    scepter = Ln(w, h, [(cx + 30, cy - 10 - arm), (cx + 36, cy + 34)], 3)
    tail = Ln(w, h, [(cx - 36, cy + 36), (cx - 48, cy + 30), (cx - 50, cy + 18)], 3)
    sil = union(throne, cape, body, head, ears, snout, crown, scepter, tail)
    paint(img, tail, PINK)
    paint(img, throne, BROWN)
    shade(img, throne, DBROWN, "checker", 1.0)
    for (x, y) in ((-28, 10), (26, 18), (-20, 30), (12, 34), (30, 4)):
        paint(img, B(w, h, cx + x, cy + y, 3, 3, 435 + x, 0.4, 8), (150, 150, 158))
    paint(img, cape, BLACK)
    shade(img, cape, DGREY, "checker", 1.0)
    paint(img, body, GREY)
    shade(img, body, DGREY, "checker", 1.0)
    paint(img, scepter, CREAM)
    paint(img, B(w, h, cx + 31, cy - 12 - arm, 5, 5, 436, 0.3, 8), STEEL)
    paint(img, ears, PINK)
    paint(img, head, GREY)
    shade(img, head, DGREY, "checker", 1.0)
    paint(img, snout, PINK)
    paint(img, crown, YELLOW)
    for k in range(5):
        px(img, cx - 9 + k * 6, cy - 38, RED)
    _eye(img, w, h, cx - 4, cy - 24, 4, 3, 437, squint, RED)
    _eye(img, w, h, cx + 8, cy - 25, 3, 2, 438, squint, RED)
    paint(img, R(w, h, cx + 14, cy - 15, cx + 22, cy - 14 + mouth * 3), YELLOW)
    return finish(img, sil)


def roach_king(legs=0, mouth=0, squint=False, arm=0):
    w, h = CW, 120
    cx, cy = 56, 62
    img = new_img(w, h)
    lg = union(R(w, h, cx - 14, cy + 22, cx - 6, cy + 44 - legs * 2), R(w, h, cx + 6, cy + 22, cx + 14, cy + 44 - (1 - legs) * 2))
    torso = B(w, h, cx, cy, 26, 28, 441, 0.8, 18)
    arms = union(Ln(w, h, [(cx - 26, cy - 14), (cx - 38, cy - 24 - arm), (cx - 34, cy - 40 - arm)], 9), Ln(w, h, [(cx + 26, cy - 14), (cx + 38, cy - 24 - arm), (cx + 34, cy - 40 - arm)], 9))
    head = B(w, h, cx, cy - 36, 12, 10, 442, 0.5, 12)
    ant = union(Ln(w, h, [(cx - 6, cy - 44), (cx - 16, cy - 62), (cx - 22, cy - 60)], 1), Ln(w, h, [(cx + 6, cy - 44), (cx + 16, cy - 62), (cx + 22, cy - 60)], 1))
    crown = union(*[Pl(w, h, [(cx - 8 + k * 5, cy - 44), (cx - 6 + k * 5, cy - 52), (cx - 3 + k * 5, cy - 44)]) for k in range(4)])
    belt = R(w, h, cx - 26, cy + 12, cx + 26, cy + 20)
    sil = union(lg, torso, arms, head, ant, crown, belt)
    paint(img, ant, BLACK)
    paint(img, lg, DBROWN)
    paint(img, torso, ORANGE)
    shade(img, torso, DORANGE, "checker", 1.0)
    for k in range(4):
        paint(img, Ln(w, h, [(cx - 20, cy - 12 + k * 8), (cx + 20, cy - 12 + k * 8)], 1), DORANGE)
    paint(img, arms, TAN)
    shade(img, arms, DBROWN, "checker", 1.0)
    paint(img, union(B(w, h, cx - 34, cy - 41 - arm, 6, 6, 443, 0.3, 8), B(w, h, cx + 34, cy - 41 - arm, 6, 6, 444, 0.3, 8)), TAN)
    paint(img, belt, YELLOW)
    paint(img, B(w, h, cx, cy + 16, 5, 4, 445, 0.3, 8), RED)
    paint(img, head, TAN)
    shade(img, head, DBROWN, "checker", 1.0)
    paint(img, crown, YELLOW)
    _eye(img, w, h, cx - 5, cy - 37, 4, 3, 446, squint)
    _eye(img, w, h, cx + 5, cy - 38, 3, 2, 447, squint)
    _mouth(img, w, h, cx, cy - 30, 6, mouth * 3, 4)
    return finish(img, sil)


def trash_golem(legs=0, mouth=0, squint=False, arm=0):
    w, h = CW, 128
    cx, cy = 56, 72
    img = new_img(w, h)
    lg = union(R(w, h, cx - 18, cy + 28, cx - 6, cy + 52 - legs * 2), R(w, h, cx + 6, cy + 28, cx + 18, cy + 52 - (1 - legs) * 2))
    torso = B(w, h, cx, cy, 34, 34, 451, 2.2, 22)
    arms = union(Ln(w, h, [(cx - 32, cy - 14), (cx - 46, cy + 14)], 12), Ln(w, h, [(cx + 32, cy - 14), (cx + 44, cy - 4 - arm), (cx + 40, cy - 22 - arm)], 12))
    head = R(w, h, cx - 14, cy - 56, cx + 14, cy - 28)
    lid = R(w, h, cx - 16, cy - 62, cx + 16, cy - 56)
    sil = union(lg, torso, arms, head, lid)
    paint(img, lg, DGREY)
    paint(img, torso, BLACK)
    shade(img, torso, DGREY, "checker", 1.0)
    for (x, y) in ((-20, -10), (10, 8), (-8, 20), (22, -2), (-26, 12)):
        paint(img, B(w, h, cx + x, cy + y, 7, 5, 452 + x, 1.0, 10), (30, 30, 40))
    paint(img, Ln(w, h, [(cx - 12, cy - 22), (cx + 18, cy + 10)], 1), BROWN)
    paint(img, arms, BROWN)
    shade(img, arms, DBROWN, "checker", 1.0)
    paint(img, head, STEEL)
    shade(img, head, DSTEEL, "checker", 1.0)
    paint(img, lid, GREY)
    for x in (cx - 8, cx, cx + 8):
        paint(img, Ln(w, h, [(x, cy - 54), (x, cy - 30)], 1), DSTEEL)
    for (x, y, r) in ((cx - 7, cy - 46, 4), (cx + 7, cy - 46, 3)):
        paint(img, B(w, h, x, y, r + 1, r + 1, 453 + x, 0.2, 8), BLACK)
        paint(img, B(w, h, x, y, r, r, 454 + x, 0.2, 8), YELLOW)
    if squint:
        paint(img, R(w, h, cx - 12, cy - 47, cx + 12, cy - 45), BLACK)
    paint(img, Pl(w, h, [(cx - 9, cy - 38), (cx + 9, cy - 38), (cx + 7, cy - 32 + mouth * 3), (cx - 7, cy - 32 + mouth * 3)]), BLACK)
    for x in (cx - 6, cx - 2, cx + 2, cx + 6):
        px(img, x, cy - 38, WHITE)
    paint(img, B(w, h, cx - 28, cy + 24, 4, 3, 455, 0.3, 8), PINK)
    return finish(img, sil)


def pigeon_papa(legs=0, mouth=0, squint=False, arm=0):
    w, h = CW, 112
    cx, cy = 56, 58
    img = new_img(w, h)
    wing_l = Pl(w, h, [(cx - 22, cy - 8), (cx - 50, cy - 18 - arm), (cx - 46, cy + 12), (cx - 22, cy + 18)])
    wing_r = Pl(w, h, [(cx + 22, cy - 8), (cx + 50, cy - 18 - arm), (cx + 46, cy + 12), (cx + 22, cy + 18)])
    body = B(w, h, cx, cy + 4, 28, 30, 461, 0.9, 18)
    head = B(w, h, cx, cy - 28, 14, 13, 462, 0.5, 14)
    hat = union(R(w, h, cx - 11, cy - 46, cx + 11, cy - 34), R(w, h, cx - 17, cy - 36, cx + 17, cy - 33))
    beak = Pl(w, h, [(cx - 3, cy - 24), (cx + 3, cy - 24), (cx, cy - 14 + mouth * 3)])
    feet = union(R(w, h, cx - 14, cy + 32, cx - 6, cy + 38 - legs), R(w, h, cx + 6, cy + 32, cx + 14, cy + 38 - (1 - legs)))
    sil = union(wing_l, wing_r, body, head, hat, beak, feet)
    paint(img, feet, PINK)
    paint(img, union(wing_l, wing_r), DGREY)
    shade(img, union(wing_l, wing_r), BLACK, "checker", 1.0)
    for k in range(4):
        paint(img, Ln(w, h, [(cx - 26 - k * 5, cy - 6 + k * 7), (cx - 44, cy - 10 + k * 8)], 1), STEEL)
        paint(img, Ln(w, h, [(cx + 26 + k * 5, cy - 6 + k * 7), (cx + 44, cy - 10 + k * 8)], 1), STEEL)
    paint(img, body, GREY)
    shade(img, body, DGREY, "checker", 1.0)
    paint(img, B(w, h, cx, cy - 12, 18, 7, 463, 0.5, 12), PURPLE)
    paint(img, B(w, h, cx + 4, cy - 12, 9, 4, 464, 0.4, 10), GREEN)
    for k in range(4):
        paint(img, B(w, h, cx - 12 + k * 8, cy + 18, 3, 3, 465 + k, 0.3, 8), WHITE)
    paint(img, head, GREY)
    shade(img, head, DGREY, "checker", 1.0)
    paint(img, hat, BLACK)
    paint(img, R(w, h, cx - 11, cy - 38, cx + 11, cy - 36), RED)
    paint(img, beak, YELLOW)
    _eye(img, w, h, cx - 6, cy - 29, 4, 3, 466, squint, RED)
    paint(img, B(w, h, cx + 7, cy - 29, 5, 5, 467, 0.1, 10), BLACK)
    paint(img, B(w, h, cx + 7, cy - 29, 3.4, 3.4, 468, 0.1, 10), YELLOW)
    paint(img, Ln(w, h, [(cx + 2, cy - 22), (cx + 12, cy - 20)], 2), BROWN)
    px(img, cx + 13, cy - 20, ORANGE)
    return finish(img, sil)


def mother_in_law(legs=0, mouth=0, squint=False, arm=0):
    w, h = CW, 120
    cx, cy = 56, 64
    img = new_img(w, h)
    lg = union(R(w, h, cx - 12, cy + 24, cx - 4, cy + 42 - legs * 2), R(w, h, cx + 4, cy + 24, cx + 12, cy + 42 - (1 - legs) * 2))
    slip = union(B(w, h, cx - 14, cy + 44 - legs * 2, 10, 5, 471, 0.4, 10), B(w, h, cx + 14, cy + 44 - (1 - legs) * 2, 10, 5, 472, 0.4, 10))
    robe = Pl(w, h, [(cx - 26, cy - 14), (cx + 26, cy - 14), (cx + 34, cy + 32), (cx - 34, cy + 32)])
    arms = union(Ln(w, h, [(cx - 26, cy - 10), (cx - 38, cy + 14)], 9), Ln(w, h, [(cx + 26, cy - 10), (cx + 38, cy - 24 - arm), (cx + 40, cy - 40 - arm)], 9))
    pin = R(w, h, cx + 34, cy - 58 - arm, cx + 44, cy - 38 - arm)
    head = B(w, h, cx, cy - 32, 16, 16, 473, 0.5, 14)
    curlers = union(*[B(w, h, cx - 16 + k * 8, cy - 46, 4, 4, 474 + k, 0.2, 8) for k in range(5)])
    sil = union(lg, slip, robe, arms, pin, head, curlers)
    paint(img, lg, SKIN)
    paint(img, slip, PINK)
    paint(img, robe, PINK)
    shade(img, robe, DPINK, "checker", 1.0)
    for (x, y) in ((-14, -4), (8, 6), (-6, 18), (18, 22), (-22, 24), (14, -8)):
        paint(img, B(w, h, cx + x, cy + y, 4, 4, 480 + x, 0.3, 8), YELLOW)
        px(img, cx + x, cy + y, RED)
    paint(img, B(w, h, cx - 10, cy + 14, 6, 6, 481, 0.3, 8), (240, 226, 190))
    paint(img, arms, SKIN)
    shade(img, arms, (200, 120, 90), "checker", 1.0)
    paint(img, pin, TAN)
    paint(img, R(w, h, cx + 36, cy - 58 - arm, cx + 42, cy - 56 - arm), CREAM)
    paint(img, head, SKIN)
    shade(img, head, (200, 120, 90), "checker", 1.0)
    paint(img, curlers, CYAN)
    paint(img, B(w, h, cx + 10, cy - 22, 3, 3, 482, 0.3, 8), BROWN)
    _eye(img, w, h, cx - 7, cy - 34, 4, 3, 483, squint)
    _eye(img, w, h, cx + 7, cy - 35, 3, 2, 484, squint)
    paint(img, Pl(w, h, [(cx - 12, cy - 26), (cx + 12, cy - 26), (cx + 10, cy - 12 + mouth * 6), (cx - 10, cy - 12 + mouth * 6)]), BLACK)
    for k in range(5):
        px(img, cx - 8 + k * 4, cy - 25, WHITE)
    paint(img, B(w, h, cx, cy - 16 + mouth * 3, 5, 3, 485, 0.3, 8), PINK)
    return finish(img, sil)


def uk(legs=0, mouth=0, squint=False, arm=0):
    w, h = CW, 128
    cx, cy = 56, 58
    img = new_img(w, h)
    leg_l = Ln(w, h, [(cx - 18, cy + 28), (cx - 22, cy + 48 - legs * 3), (cx - 16, cy + 62 - legs * 3)], 6)
    leg_r = Ln(w, h, [(cx + 18, cy + 28), (cx + 22, cy + 48 - (1 - legs) * 3), (cx + 28, cy + 62 - (1 - legs) * 3)], 6)
    claws = union(Pl(w, h, [(cx - 26, cy + 62 - legs * 3), (cx - 10, cy + 62 - legs * 3), (cx - 18, cy + 66 - legs * 3)]), Pl(w, h, [(cx + 20, cy + 62 - (1 - legs) * 3), (cx + 36, cy + 62 - (1 - legs) * 3), (cx + 28, cy + 66 - (1 - legs) * 3)]))
    box = R(w, h, cx - 34, cy - 36, cx + 34, cy + 30)
    roof = Pl(w, h, [(cx - 38, cy - 36), (cx + 38, cy - 36), (cx + 30, cy - 48), (cx - 30, cy - 48)])
    window = R(w, h, cx - 18, cy - 20, cx + 18, cy + 6)
    sign = R(w, h, cx - 14, cy - 44, cx + 14, cy - 36)
    sil = union(leg_l, leg_r, claws, box, roof, sign)
    paint(img, union(leg_l, leg_r, claws), YELLOW)
    shade(img, union(leg_l, leg_r), ORANGE, "checker", 1.0)
    paint(img, box, STEEL)
    shade(img, box, DSTEEL, "checker", 1.0)
    paint(img, roof, DGREY)
    paint(img, sign, WHITE)
    paint(img, R(w, h, cx - 12, cy - 43, cx - 8, cy - 37), BLACK)
    paint(img, R(w, h, cx - 8, cy - 40, cx - 5, cy - 38), BLACK)
    paint(img, R(w, h, cx + 2, cy - 43, cx + 4, cy - 37), BLACK)
    paint(img, Ln(w, h, [(cx + 4, cy - 40), (cx + 9, cy - 43)], 2), BLACK)
    paint(img, Ln(w, h, [(cx + 4, cy - 40), (cx + 9, cy - 37)], 2), BLACK)
    paint(img, window, BLACK)
    face = B(w, h, cx, cy - 7, 11, 11, 491, 0.4, 12)
    paint(img, face, SKIN)
    for k in range(4):
        paint(img, B(w, h, cx - 10 + k * 6, cy - 18, 3, 3, 492 + k, 0.2, 8), PINK)
    _eye(img, w, h, cx - 5, cy - 9, 3, 2, 496, squint, RED)
    _eye(img, w, h, cx + 5, cy - 10, 3, 2, 497, squint, RED)
    paint(img, Pl(w, h, [(cx - 6, cy - 1), (cx + 6, cy - 1), (cx + 4, cy + 3 + mouth * 3), (cx - 4, cy + 3 + mouth * 3)]), BLACK)
    paint(img, Ln(w, h, [(cx - 10, cy + 8 - arm), (cx - 24, cy + 14 - arm)], 3), SKIN)
    paint(img, R(w, h, cx + 22, cy + 8, cx + 32, cy + 20), RED)
    paint(img, Ln(w, h, [(cx + 22, cy + 10), (cx + 26, cy + 22)], 1), BLACK)
    paint(img, R(w, h, cx - 30, cy + 14, cx - 24, cy + 26), BROWN)
    paint(img, B(w, h, cx - 27, cy + 28, 5, 3, 498, 0.5, 8), BROWN)
    return finish(img, sil)


def blue_whale(legs=0, mouth=0, squint=False, arm=0):
    w, h = 128, 96
    cx, cy = 62, 56
    img = new_img(w, h)
    body = B(w, h, cx, cy, 50, 24, 501, 1.2, 24)
    tail = Pl(w, h, [(cx - 46, cy - 4), (cx - 62, cy - 22 - arm), (cx - 60, cy - 6), (cx - 62, cy + 10), (cx - 46, cy + 6)])
    belly = B(w, h, cx + 6, cy + 14, 38, 10, 502, 0.8, 18)
    fin = Pl(w, h, [(cx - 4, cy + 14), (cx - 22, cy + 30 + legs * 2), (cx + 10, cy + 20)])
    jaw = Pl(w, h, [(cx + 22, cy + 4), (cx + 52, cy + 10), (cx + 48, cy + 18 + mouth * 8), (cx + 18, cy + 14 + mouth * 6)])
    fountain = union(Ln(w, h, [(cx + 8, cy - 22), (cx + 6, cy - 38), (cx + 12, cy - 44)], 4), Ln(w, h, [(cx + 8, cy - 22), (cx + 18, cy - 36), (cx + 22, cy - 40)], 3))
    sil = union(body, tail, fin, jaw, fountain)
    paint(img, fountain, BROWN)
    paint(img, tail, BLUE)
    paint(img, body, BLUE)
    shade(img, body, (12, 12, 150), "checker", 1.0)
    paint(img, belly, CYAN)
    shade(img, belly, (60, 150, 200), "checker", 1.0)
    paint(img, fin, (12, 12, 150))
    for (x, y) in ((-20, -10), (-8, -16), (-30, 0), (4, -4)):
        paint(img, B(w, h, cx + x, cy + y, 3, 2, 503 + x, 0.4, 8), WHITE)
    paint(img, Ln(w, h, [(cx - 14, cy - 22), (cx - 24, cy - 34)], 2), STEEL)
    paint(img, jaw, BLACK)
    for k in range(6):
        x = cx + 24 + k * 4
        paint(img, Pl(w, h, [(x, cy + 6 + k // 2), (x + 3, cy + 6 + k // 2), (x + 1.5, cy + 10 + k // 2)]), WHITE)
    paint(img, B(w, h, cx + 36, cy + 14 + mouth * 3, 7, 3, 504, 0.4, 8), BROWN)
    paint(img, R(w, h, cx + 30, cy + 12 + mouth * 2, cx + 40, cy + 14 + mouth * 2), STEEL)
    _eye(img, w, h, cx + 30, cy - 4, 5, 3, 505, squint)
    paint(img, B(w, h, cx + 31, cy + 6, 2, 3, 506, 0.2, 8), CYAN)
    paint(img, B(w, h, cx + 31, cy + 11, 2, 3, 507, 0.2, 8), CYAN)
    return finish(img, sil)


def minion(legs=0, mouth=0, squint=False, arm=0):
    w, h = 96, 96
    cx, cy = 48, 52
    img = new_img(w, h)
    lg = union(R(w, h, cx - 12, cy + 22, cx - 4, cy + 34 - legs * 2), R(w, h, cx + 4, cy + 22, cx + 12, cy + 34 - (1 - legs) * 2))
    shoes = union(B(w, h, cx - 9, cy + 36 - legs * 2, 9, 4, 511, 0.3, 10), B(w, h, cx + 9, cy + 36 - (1 - legs) * 2, 9, 4, 512, 0.3, 10))
    body = Pl(w, h, [(cx - 20, cy - 22), (cx + 20, cy - 22), (cx + 22, cy + 28), (cx - 22, cy + 28)])
    top = B(w, h, cx, cy - 24, 20, 14, 513, 0.5, 14)
    arms = union(Ln(w, h, [(cx - 20, cy - 4), (cx - 32, cy + 12)], 6), Ln(w, h, [(cx + 20, cy - 4), (cx + 34, cy - 12 - arm), (cx + 36, cy - 26 - arm)], 6))
    wr = Ln(w, h, [(cx + 36, cy - 26 - arm), (cx + 40, cy - 40 - arm)], 3)
    sil = union(lg, shoes, body, top, arms, wr)
    paint(img, lg, DGREY)
    paint(img, shoes, BLACK)
    paint(img, body, YELLOW)
    paint(img, top, YELLOW)
    shade(img, union(body, top), ORANGE, "checker", 1.0)
    over = Pl(w, h, [(cx - 20, cy), (cx + 20, cy), (cx + 22, cy + 28), (cx - 22, cy + 28)])
    paint(img, over, BLUE)
    shade(img, over, (12, 12, 150), "checker", 1.0)
    paint(img, Ln(w, h, [(cx - 14, cy), (cx - 12, cy - 16)], 2), BLUE)
    paint(img, Ln(w, h, [(cx + 14, cy), (cx + 12, cy - 16)], 2), BLUE)
    paint(img, R(w, h, cx - 8, cy + 8, cx + 8, cy + 16), (12, 12, 150))
    paint(img, arms, YELLOW)
    paint(img, B(w, h, cx - 32, cy + 13, 4, 4, 514, 0.3, 8), BLACK)
    paint(img, B(w, h, cx + 36, cy - 27 - arm, 4, 4, 515, 0.3, 8), BLACK)
    paint(img, wr, STEEL)
    paint(img, R(w, h, cx + 37, cy - 44 - arm, cx + 43, cy - 40 - arm), STEEL)
    paint(img, Ln(w, h, [(cx - 18, cy - 28), (cx + 18, cy - 28)], 4), DGREY)
    goggle = B(w, h, cx, cy - 24, 13, 13, 516, 0.3, 14)
    paint(img, goggle, GREY)
    paint(img, B(w, h, cx, cy - 24, 10, 10, 517, 0.2, 12), WHITE)
    if squint:
        paint(img, Ln(w, h, [(cx - 8, cy - 24), (cx + 8, cy - 22)], 2), BLACK)
    else:
        paint(img, B(w, h, cx + 2, cy - 23, 5, 5, 518, 0.2, 10), BLACK)
        paint(img, B(w, h, cx + 2, cy - 23, 2.5, 2.5, 519, 0.2, 8), RED)
        paint(img, Ln(w, h, [(cx - 8, cy - 28), (cx - 3, cy - 24)], 1), RED)
    _mouth(img, w, h, cx, cy - 8, 9, mouth * 5, 5)
    return finish(img, sil)


BOSSES = {
    "boss_mega_hamster": (hamster, ["spit", "slam", "spin", "rage"], ORANGE, DORANGE, 80, 1.0, False),
    "boss_zakhar": (zakhar, ["throw", "roar", "slam", "rage", "spin"], BLUE, (12, 12, 150), 86, 1.0, False),
    "boss_rat_queen": (rat_queen, ["roar", "lunge", "spin", "rage"], GREY, DGREY, 80, 1.0, False),
    "boss_roach_king": (roach_king, ["lunge", "roar", "slam", "rage"], ORANGE, DBROWN, 84, 1.0, False),
    "boss_trash_golem": (trash_golem, ["throw", "slam", "roar", "rage"], BLACK, DGREY, 92, 1.0, False),
    "boss_pigeon_papa": (pigeon_papa, ["lunge", "spit", "spin", "rage"], GREY, DGREY, 84, 1.0, True),
    "boss_mother_in_law": (mother_in_law, ["roar", "lunge", "roar", "rage"], PINK, DPINK, 86, 1.0, False),
    "boss_uk": (uk, ["slam", "throw", "throw", "spit"], STEEL, DSTEEL, 86, 1.0, False),
    "boss_blue_whale": (blue_whale, ["spit", "slam", "roar", "rage"], BLUE, (12, 12, 150), 94, 1.0, False),
    "boss_minion": (minion, ["slam", "spit", "rage", "spin"], YELLOW, ORANGE, 80, 1.0, False),
}

ACTION = {  # (sx, sy, dx, dy, rot, mouth, arm) по 8 кадрам: замах, удар, возврат
    "slam": [(1.0, 1.06, 0, -3, 0, 0, 3), (0.97, 1.12, 0, -7, -2, 0, 7), (0.96, 1.14, 0, -9, -3, 0, 10), (1.1, 0.84, 0, 5, 3, 1, -2), (1.14, 0.8, 0, 7, 2, 1, -4), (1.06, 0.92, 0, 3, 0, 0, 0), (1.02, 0.97, 0, 1, 0, 0, 0), (1.0, 1.0, 0, 0, 0, 0, 0)],
    "throw": [(1.0, 1.03, -1, -2, -3, 0, 4), (0.97, 1.06, -3, -4, -6, 0, 9), (0.96, 1.08, -4, -5, -8, 0, 12), (1.04, 0.98, 4, -1, 6, 1, 0), (1.06, 0.95, 6, 0, 8, 1, -3), (1.03, 0.98, 3, 0, 4, 0, 0), (1.0, 1.0, 1, 0, 1, 0, 0), (1.0, 1.0, 0, 0, 0, 0, 0)],
    "spit": [(0.98, 1.04, -1, -1, -3, 0, 0), (0.96, 1.08, -2, -2, -6, 0, 0), (0.95, 1.1, -3, -3, -8, 0, 0), (1.06, 0.94, 3, 0, 4, 1, 0), (1.08, 0.92, 4, 1, 5, 1, 0), (1.04, 0.96, 2, 0, 3, 1, 0), (1.01, 0.99, 0, 0, 1, 0, 0), (1.0, 1.0, 0, 0, 0, 0, 0)],
    "lunge": [(0.96, 1.05, -3, -1, -4, 0, 2), (0.93, 1.08, -6, -2, -6, 0, 4), (0.94, 1.06, -7, -1, -7, 0, 5), (1.12, 0.94, 8, 0, 7, 1, 0), (1.16, 0.92, 12, 0, 8, 1, -2), (1.08, 0.96, 6, 0, 4, 0, 0), (1.02, 0.99, 2, 0, 1, 0, 0), (1.0, 1.0, 0, 0, 0, 0, 0)],
    "roar": [(1.0, 1.02, 0, -1, 0, 0, 2), (0.98, 1.06, 0, -3, -1, 1, 4), (0.97, 1.1, 0, -5, 1, 1, 6), (0.97, 1.12, 0, -6, -1, 1, 8), (0.97, 1.12, 0, -6, 1, 1, 8), (0.98, 1.08, 0, -4, -1, 1, 5), (1.0, 1.03, 0, -1, 0, 0, 2), (1.0, 1.0, 0, 0, 0, 0, 0)],
    "rage": [(1.04, 1.04, 1, -1, 1, 1, 6), (1.1, 1.08, -1, -2, -2, 1, 10), (1.12, 1.1, 1, -3, 2, 1, 12), (1.12, 1.1, -1, -2, -2, 1, 12), (1.12, 1.1, 1, -3, 2, 1, 12), (1.1, 1.08, -1, -2, -1, 1, 10), (1.06, 1.04, 1, -1, 1, 1, 6), (1.0, 1.0, 0, 0, 0, 0, 0)],
    "spin": [(1.0, 1.0, -2, 0, -7, 0, 2), (1.04, 0.98, 2, -1, 9, 1, 4), (1.06, 0.97, 4, -2, 14, 1, 6), (1.04, 0.98, 0, -1, 0, 1, 4), (1.06, 0.97, -4, -2, -14, 1, 6), (1.04, 0.98, -2, -1, -9, 1, 4), (1.02, 0.99, 1, 0, 4, 0, 1), (1.0, 1.0, 0, 0, 0, 0, 0)],
}


def boss_cycles(draw, acts, color, dark, fly=False):
    w, h = draw().size
    pivot = (w / 2.0, h - 6)
    walk = []
    for i in range(12):
        p = math.tau * i / 12
        s = math.sin(p)
        walk.append(xform(draw(legs=1 if s > 0 else 0, mouth=0.15 + 0.1 * abs(s)), 1.0, 1.0, s * 2, 0, -round(abs(s) * 2) if not fly else -round(s * 3 + 3), pivot))
    rows = {"walk": walk}
    for j, kind in enumerate(acts):
        fr = []
        for i, (sx, sy, dx, dy, rot, mouth, arm) in enumerate(ACTION[kind]):
            fr.append(xform(draw(legs=i % 2, mouth=mouth, arm=arm), sx, sy, rot, dx, dy, pivot))
        rows["attack" if j == 0 else "act%d" % (j + 1)] = fr
    hurt = []
    for i, (sx, sy, dx, rot) in enumerate([(1.1, 0.92, -4, -5), (1.06, 0.95, -3, -3), (1.03, 0.98, -1, -1), (1.0, 1.0, 0, 0)]):
        hurt.append(xform(draw(squint=i < 3, mouth=1 if i < 2 else 0), sx, sy, rot, dx, 0, pivot))
    rows["hurt"] = hurt
    death = []
    for i in range(14):
        if i < 5:
            death.append(xform(draw(squint=True, mouth=1), 1.0 + 0.03 * i, 1.0 - 0.02 * i, [-2, -4, -6, -8, -10][i], 0, i, pivot))
        elif i < 8:
            death.append(xform(draw(squint=True, mouth=1), 1.1 + 0.05 * (i - 5), 0.9 - 0.14 * (i - 5), -8, 0, 4 + (i - 5) * 4, pivot))
        else:
            death.append(puddle(w, h, color, dark, min(w * 0.4, 12 + (i - 8) * 5), 9))
    rows["death"] = death
    return rows
