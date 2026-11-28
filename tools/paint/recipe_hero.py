"""Эталон героя Вася (пальто 4 тона, заплатки, рваный подол, борода клочьями, глаза разного размера
с бельмом, вязаная шапка, бутылка, пакет, муха). Босой. Ряды: side/back/front + idle_*, по 8 кадров.
frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, blob, inter, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11
FOOT = 51

COAT = ramp3((116, 205, 92), (70, 150, 55), (28, 86, 24))
COAT4 = (48, 116, 40)
SKIN = ramp3((250, 200, 165), (240, 180, 140), (172, 118, 84))
BEARD = ramp3((250, 250, 250), (225, 225, 225), (158, 158, 164))
HAT = ramp3((186, 186, 196), (150, 150, 158), (88, 88, 100))
PANTS = ramp3((98, 98, 112), (70, 70, 86), (44, 44, 58))
BOTTLE = ramp3((150, 240, 255), (0, 180, 220), (0, 88, 128))
BAG = ramp3((188, 140, 66), (140, 95, 42), (78, 48, 26))
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.rect(legs, OX + 11, OY + 31 - ll, OX + 15, OY + 38 - ll)
    c.rect(legs, OX + 18, OY + 31 - lr, OX + 22, OY + 38 - lr)
    feet = c.mask()
    c.rect(feet, OX + 9, OY + 37 - ll, OX + 15, OY + 40 - ll)
    c.rect(feet, OX + 18, OY + 37 - lr, OX + 24, OY + 40 - lr)
    coat = c.mask()
    c.poly(coat, [(OX + 7, OY + 18), (OX + 27, OY + 18), (OX + 30, OY + 33), (OX + 4, OY + 33)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 7, OY + 20), (OX + 3, OY + 31)], 5)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 27, OY + 20), (OX + 31, OY + 30)], 5)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 7, 7, 71, 0.8, 14)
    beard = c.mask()
    c.blob(beard, OX + 17 + hx, OY + 19 + bob, 7, 6, 72, 1.1, 14)
    hat = c.mask()
    c.blob(hat, OX + 17 + hx, OY + 6 + bob, 9, 5, 73, 0.9, 14)
    fl_l = c.mask()
    c.rect(fl_l, OX + 6, OY + 6, OX + 9, OY + 15)
    fl_r = c.mask()
    c.poly(fl_r, [(OX + 26, OY + 6), (OX + 30, OY + 1), (OX + 31, OY + 3), (OX + 28, OY + 8)])
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 14 + bob, 3, 3, 74, 0.4, 8)
    bottle = c.mask()
    c.rect(bottle, OX + 0, OY + 24, OX + 3, OY + 32)
    c.rect(bottle, OX + 1, OY + 20, OX + 2, OY + 24)
    bag = c.mask()
    c.blob(bag, OX + 29, OY + 24, 4, 5, 78, 0.7, 10)
    parts = [(legs, PANTS), (feet, SKIN), (coat, COAT), (sl_l, COAT), (sl_r, COAT), (head, SKIN), (beard, BEARD), (hat, HAT), (fl_l, HAT), (fl_r, HAT)]
    body = union(legs, feet, coat, sl_l, sl_r, head, beard, hat, fl_l, fl_r, nose, bottle, bag)
    items = [(nose, (200, 60, 40)), (bottle, BOTTLE[1]), (bag, BAG[1])]
    eyes = [(OX + 13 + hx, OY + 11 + bob, 2, 1, 1 + look, 0), (OX + 21 + hx, OY + 10 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(11), COAT[1])
    _patches(c, img, coat, bob)
    _hat_knit(c, img, hat, bob)
    _beard_clumps(c, img, beard, bob, hx)
    _torn_hem(c, img, coat, bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    else:
        _belmo(c, img, eyes[0])
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 14, OY + 19, OX + 20, OY + 20 + mouth)
        paint(img, mth, BLACK)
    _fly(c, img, bob, hx)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.rect(legs, OX + 11, OY + 31 - ll, OX + 15, OY + 38 - ll)
    c.rect(legs, OX + 18, OY + 31 - lr, OX + 22, OY + 38 - lr)
    feet = c.mask()
    c.rect(feet, OX + 9, OY + 37 - ll, OX + 15, OY + 40 - ll)
    c.rect(feet, OX + 18, OY + 37 - lr, OX + 24, OY + 40 - lr)
    coat = c.mask()
    c.poly(coat, [(OX + 7, OY + 16), (OX + 27, OY + 16), (OX + 30, OY + 33), (OX + 4, OY + 33)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 7, OY + 19), (OX + 3, OY + 30)], 5)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 27, OY + 19), (OX + 31, OY + 29)], 5)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 14 + bob, 7, 4, 82, 0.8, 12)
    hat = c.mask()
    c.blob(hat, OX + 17 + hx, OY + 8 + bob, 9, 7, 83, 0.9, 14)
    fl_l = c.mask()
    c.rect(fl_l, OX + 6, OY + 8, OX + 9, OY + 17)
    fl_r = c.mask()
    c.poly(fl_r, [(OX + 26, OY + 7), (OX + 30, OY + 2), (OX + 31, OY + 4), (OX + 28, OY + 9)])
    ears = c.mask()
    c.blob(ears, OX + 9, OY + 13, 2, 2, 84, 0.2, 8)
    c.blob(ears, OX + 25, OY + 13, 2, 2, 85, 0.2, 8)
    bottle = c.mask()
    c.rect(bottle, OX + 29, OY + 26, OX + 32, OY + 33)
    c.rect(bottle, OX + 30, OY + 22, OX + 31, OY + 26)
    bag = c.mask()
    c.blob(bag, OX + 2, OY + 25, 4, 5, 79, 0.7, 10)
    parts = [(legs, PANTS), (feet, SKIN), (coat, COAT), (sl_l, COAT), (sl_r, COAT), (hair, BEARD), (hat, HAT), (fl_l, HAT), (fl_r, HAT), (ears, SKIN)]
    body = union(legs, feet, coat, sl_l, sl_r, hair, hat, fl_l, fl_r, ears, bottle, bag)
    items = [(bottle, BOTTLE[1]), (bag, BAG[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(12), COAT[1])
    _patches(c, img, coat, bob)
    _hat_knit(c, img, hat, bob)
    _torn_hem(c, img, coat, bob)
    _fly(c, img, bob, hx)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.rect(leg_a, OX + 14 + sa, OY + 31 - la, OX + 18 + sa, OY + 38 - la)
    c.rect(leg_a, OX + 11 + sa, OY + 37 - la, OX + 18 + sa, OY + 40 - la)
    leg_b = c.mask()
    c.rect(leg_b, OX + 14 + sb, OY + 31 - lb, OX + 18 + sb, OY + 38 - lb)
    c.rect(leg_b, OX + 11 + sb, OY + 37 - lb, OX + 18 + sb, OY + 40 - lb)
    coat = c.mask()
    c.poly(coat, [(OX + 10, OY + 18), (OX + 26, OY + 18), (OX + 28, OY + 33), (OX + 8, OY + 33)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 19, OY + 21), (OX + 19 - arm, OY + 31)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 18, OY + 21), (OX + 14 + arm, OY + 30)], 5)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 6, 7, 91, 0.8, 12)
    beard = c.mask()
    c.blob(beard, OX + 13 + hx, OY + 19 + bob, 5, 5, 92, 1.0, 12)
    hat = c.mask()
    c.blob(hat, OX + 18 + hx, OY + 6 + bob, 8, 5, 93, 0.9, 14)
    fl_back = c.mask()
    c.rect(fl_back, OX + 22, OY + 6, OX + 25, OY + 15)
    fl_up = c.mask()
    c.poly(fl_up, [(OX + 24, OY + 5), (OX + 28, OY + 0), (OX + 29, OY + 2), (OX + 26, OY + 7)])
    nose = c.mask()
    c.blob(nose, OX + 10 + hx, OY + 14 + bob, 3, 3, 94, 0.4, 8)
    bottle = c.mask()
    c.rect(bottle, OX + 7 + arm, OY + 26, OX + 10 + arm, OY + 33)
    c.rect(bottle, OX + 8 + arm, OY + 22, OX + 9 + arm, OY + 26)
    bag = c.mask()
    c.blob(bag, OX + 22, OY + 26, 4, 5, 80, 0.7, 10)
    parts = [(leg_a, PANTS), (leg_b, PANTS), (coat, COAT), (arm_far, COAT), (arm_near, COAT), (head, SKIN), (beard, BEARD), (hat, HAT), (fl_back, HAT), (fl_up, HAT)]
    body = union(leg_a, leg_b, coat, arm_far, arm_near, head, beard, hat, fl_back, fl_up, nose, bottle, bag)
    items = [(nose, (200, 60, 40)), (bottle, BOTTLE[1]), (bag, BAG[1])]
    eyes = [(OX + 13 + hx, OY + 10 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(13), COAT[1])
    _patches(c, img, coat, bob)
    _hat_knit(c, img, hat, bob)
    _beard_clumps(c, img, beard, bob, hx)
    _torn_hem(c, img, coat, bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 9, OY + 18, OX + 13, OY + 19 + mouth)
        paint(img, mth, BLACK)
    _fly(c, img, bob, hx)
    return img


def _patches(c, img, coat, bob):
    for x0, y0, x1, y1 in [(OX + 10, OY + 24, OX + 14, OY + 28), (OX + 20, OY + 21, OX + 23, OY + 24)]:
        patch = c.mask()
        c.rect(patch, x0, y0 + bob, x1, y1 + bob)
        paint(img, inter(patch, coat), COAT4)
    belt = c.mask()
    c.rect(belt, OX + 6, OY + 29, OX + 28, OY + 30)
    paint(img, belt, BAG[2])


def _hat_knit(c, img, hat, bob):
    for sx in range(4):
        knit = c.mask()
        c.line(knit, [(OX + 8 + sx * 3, OY + 4 + bob), (OX + 10 + sx * 3, OY + 10 + bob)], 1)
        paint(img, inter(knit, hat), HAT[2])


def _beard_clumps(c, img, beard, bob, hx):
    for dx in range(-4, 5, 2):
        clump = c.mask()
        c.line(clump, [(OX + 17 + hx + dx / 2.0, OY + 20 + bob), (OX + 17 + hx + dx, OY + 24 + bob)], 1)
        paint(img, inter(clump, beard), BEARD[2])


def _torn_hem(c, img, coat, bob):
    for cx in range(9, 31, 4):
        torn = c.mask()
        c.line(torn, [(cx, OY + 32 + bob), (cx + 1, OY + 34 + bob)], 1)
        paint(img, inter(torn, coat), COAT4)


def _belmo(c, img, eye):
    cx, cy, r, _p, _x, _y = eye
    belmo = c.mask()
    blob(belmo, cx * c.k, cy * c.k, r * c.k * 1.1, r * c.k * 1.1, random.Random(8), 0.2, 8)
    paint(img, belmo, (235, 235, 245))
    px(img, int(cx * c.k), int(cy * c.k), BLACK)


def _fly(c, img, bob, hx):
    flyx = OX + 5 + round(hx * 0.5)
    flyy = OY + 2 + bob
    px(img, int(flyx * c.k), int(flyy * c.k), BLACK)
    px(img, int((flyx - 1) * c.k), int((flyy - 1) * c.k), BLACK)


def _frame(view, i, n, k, walk):
    c = KCanvas(HW, HH, k)
    p = math.tau * i / n
    s = math.sin(p)
    if walk:
        bob = -round(abs(s) * 1.4)
        ll = round(max(0, s) * 3)
        lr = round(max(0, -s) * 3)
        hx = round(math.sin(p - 0.6) * 0.8)
        blink = False
        mouth = 0
        look = round(math.sin(p) * 0.6)
        sa = round(s * 4)
        sb = -round(s * 4)
        la = round(max(0, math.cos(p)) * 2)
        lb = round(max(0, -math.cos(p)) * 2)
        arm = round(s * 3)
    else:
        bob = -1 if 2 <= i <= 4 else 0
        ll = lr = 0
        hx = 1 if i in (3, 4) else 0
        blink = i == 6
        mouth = 1 if i in (3, 4) else 0
        look = -1 if i in (5, 6) else 0
        sa = sb = la = lb = arm = 0
    if view == "side":
        return _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth)
    if view == "back":
        return _back(c, bob, ll, lr, hx, blink, mouth)
    return _front(c, bob, ll, lr, hx, blink, mouth, look)


def frames(K):
    rows = []
    for v in ("side", "back", "front"):
        rows.append((v, [_frame(v, i, 8, K, True) for i in range(8)]))
    for v in ("side", "back", "front"):
        rows.append(("idle_" + v, [_frame(v, i, 8, K, False) for i in range(8)]))
    return rows
