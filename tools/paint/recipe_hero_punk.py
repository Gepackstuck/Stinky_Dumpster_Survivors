"""Герой-крыса панк: высокий кислотно-зелёный ирокез, драные розовые уши с английскими булавками,
длинные жёлтые зубы, чёрная косуха с заклёпками, красная кнопка вместо глаза, облезлая шерсть,
хвост торчком с ржавым кольцом, разбитая бутылка в лапе, анархия нацарапана на брюхе. Босой.
Ряды: side/back/front + idle_*, по 8 кадров. frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, inter, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11
FOOT = 51

FUR = ramp3((176, 168, 162), (128, 120, 114), (76, 70, 66))
BELLY = ramp3((214, 196, 182), (178, 158, 144), (114, 96, 86))
JACKET = ramp3((86, 86, 100), (48, 48, 58), (18, 18, 26))
MOHAWK = ramp3((170, 255, 76), (72, 240, 30), (18, 138, 8))
EAR = ramp3((255, 150, 174), (222, 96, 130), (148, 48, 80))
TEETH = ramp3((255, 248, 170), (226, 206, 96), (158, 138, 40))
GLASS = ramp3((152, 255, 198), (24, 224, 124), (0, 114, 64))
METAL = ramp3((214, 216, 226), (152, 154, 168), (90, 92, 104))
RING = ramp3((216, 112, 52), (168, 76, 30), (102, 44, 16))
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    leg_l = c.mask()
    c.poly(leg_l, [(OX + 13, OY + 31 - ll), (OX + 16, OY + 31 - ll), (OX + 15, OY + 38 - ll), (OX + 13, OY + 38 - ll)])
    leg_r = c.mask()
    c.poly(leg_r, [(OX + 19, OY + 31 - lr), (OX + 22, OY + 31 - lr), (OX + 22, OY + 38 - lr), (OX + 20, OY + 38 - lr)])
    foot_l = c.mask()
    c.poly(foot_l, [(OX + 13, OY + 37 - ll), (OX + 15, OY + 37 - ll), (OX + 15, OY + 40 - ll), (OX + 10, OY + 40 - ll), (OX + 10, OY + 38 - ll)])
    foot_r = c.mask()
    c.poly(foot_r, [(OX + 20, OY + 37 - lr), (OX + 22, OY + 37 - lr), (OX + 25, OY + 38 - lr), (OX + 25, OY + 40 - lr), (OX + 20, OY + 40 - lr)])
    tail = c.mask()
    c.line(tail, [(OX + 23, OY + 30), (OX + 28, OY + 27), (OX + 31, OY + 21), (OX + 31, OY + 15)], 2)
    jacket = c.mask()
    c.poly(jacket, [(OX + 10, OY + 20), (OX + 26, OY + 20), (OX + 27, OY + 31), (OX + 9, OY + 31)])
    belly = c.mask()
    c.rect(belly, OX + 15, OY + 20, OX + 21, OY + 30)
    arm_l = c.mask()
    c.line(arm_l, [(OX + 11, OY + 21), (OX + 7, OY + 29)], 3)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 25, OY + 21), (OX + 29, OY + 29)], 3)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12.5 + bob, 7, 6.8, 101, 0.5, 14)
    muzzle = c.mask()
    c.poly(muzzle, [(OX + 14.5, OY + 14 + bob), (OX + 20, OY + 14 + bob), (OX + 18.2 + hx, OY + 20 + bob), (OX + 16 + hx, OY + 20 + bob)])
    nose = c.mask()
    c.blob(nose, OX + 17.1 + hx, OY + 19.4 + bob, 1.8, 1.3, 102, 0.3, 8)
    tooth_l = c.mask()
    c.rect(tooth_l, OX + 16.2, OY + 19 + bob, OX + 17.8, OY + 23.5 + bob)
    tooth_r = c.mask()
    c.rect(tooth_r, OX + 18.2, OY + 19 + bob, OX + 19.6, OY + 23 + bob)
    ear_l = c.mask()
    c.blob(ear_l, OX + 9.5, OY + 6.8, 3.4, 3.4, 103, 0.5, 10)
    ear_r = c.mask()
    c.blob(ear_r, OX + 24.8, OY + 6.6, 3.4, 3.6, 104, 0.5, 10)
    mohawk = c.mask()
    c.poly(mohawk, [(OX + 11, OY + 8.5), (OX + 23, OY + 8.5), (OX + 22.5, OY + 6), (OX + 11.5, OY + 6)])
    for mx, mt in ((OX + 12, OY + 2.5), (OX + 14.8, OY + 0.5), (OX + 17.5, OY + 1.5), (OX + 20.2, OY + 0), (OX + 22, OY + 3)):
        c.poly(mohawk, [(mx - 1.2, OY + 8.5), (mx, mt), (mx + 1.2, OY + 8.5)])
    bottle = c.mask()
    c.rect(bottle, OX + 3, OY + 25, OX + 8, OY + 32)
    c.rect(bottle, OX + 4.5, OY + 21, OX + 6.5, OY + 25)
    c.poly(bottle, [(OX + 4.5, OY + 21), (OX + 5.2, OY + 18.5), (OX + 5.8, OY + 21), (OX + 6.4, OY + 19), (OX + 6.5, OY + 21)])
    hand_l = c.mask()
    c.blob(hand_l, OX + 6.5, OY + 29, 2, 2, 105, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30, OY + 30, 2, 2, 106, 0.3, 8)
    parts = [(tail, FUR), (leg_l, FUR), (leg_r, FUR), (foot_l, FUR), (foot_r, FUR), (jacket, JACKET), (belly, BELLY), (arm_l, FUR), (arm_r, FUR), (head, FUR), (muzzle, BELLY), (ear_l, EAR), (ear_r, EAR), (mohawk, MOHAWK), (tooth_l, TEETH), (tooth_r, TEETH), (bottle, GLASS)]
    body = union(tail, leg_l, leg_r, foot_l, foot_r, jacket, belly, arm_l, arm_r, head, muzzle, ear_l, ear_r, mohawk, nose, tooth_l, tooth_r, bottle, hand_l, hand_r)
    items = [(nose, (32, 26, 26)), (hand_l, FUR[1]), (hand_r, FUR[1])]
    eyes = [(OX + 14 + hx, OY + 11.5 + bob, 2, 1, 1 + look, 0), (OX + 21 + hx, OY + 10.5 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(31), FUR[1])
    _studs(c, img, jacket, bob)
    _anarchy(c, img, belly)
    _mange(c, img, head, jacket, bob, hx)
    _pins(c, img, bob)
    _glass(c, img, bottle, bob)
    _ring(c, img, bob)
    _claws(c, img, 11, ll, 20, lr)
    _flies(c, img, bob, hx)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    else:
        _button(c, img, eyes[1])
    _mouth_slit(c, img, bob, mouth, hx)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    leg_l = c.mask()
    c.poly(leg_l, [(OX + 13, OY + 31 - ll), (OX + 16, OY + 31 - ll), (OX + 15, OY + 38 - ll), (OX + 13, OY + 38 - ll)])
    leg_r = c.mask()
    c.poly(leg_r, [(OX + 19, OY + 31 - lr), (OX + 22, OY + 31 - lr), (OX + 22, OY + 38 - lr), (OX + 20, OY + 38 - lr)])
    foot_l = c.mask()
    c.poly(foot_l, [(OX + 13, OY + 37 - ll), (OX + 15, OY + 37 - ll), (OX + 15, OY + 40 - ll), (OX + 10, OY + 40 - ll), (OX + 10, OY + 38 - ll)])
    foot_r = c.mask()
    c.poly(foot_r, [(OX + 20, OY + 37 - lr), (OX + 22, OY + 37 - lr), (OX + 25, OY + 38 - lr), (OX + 25, OY + 40 - lr), (OX + 20, OY + 40 - lr)])
    tail = c.mask()
    c.line(tail, [(OX + 21, OY + 30), (OX + 26, OY + 26), (OX + 29, OY + 19), (OX + 28, OY + 13)], 2)
    jacket = c.mask()
    c.poly(jacket, [(OX + 10, OY + 20), (OX + 26, OY + 20), (OX + 27, OY + 31), (OX + 9, OY + 31)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 11, OY + 21), (OX + 7, OY + 29)], 3)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 25, OY + 21), (OX + 29, OY + 29)], 3)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12.5 + bob, 7, 6.8, 107, 0.5, 14)
    ear_l = c.mask()
    c.blob(ear_l, OX + 9.5, OY + 7, 3.6, 3.6, 108, 0.5, 10)
    ear_r = c.mask()
    c.blob(ear_r, OX + 24.8, OY + 7, 3.6, 3.6, 109, 0.5, 10)
    mohawk = c.mask()
    c.poly(mohawk, [(OX + 11, OY + 8.5), (OX + 23, OY + 8.5), (OX + 22.5, OY + 6), (OX + 11.5, OY + 6)])
    for mx, mt in ((OX + 12, OY + 3), (OX + 14.8, OY + 1), (OX + 17.5, OY + 2), (OX + 20.2, OY + 0.5), (OX + 22, OY + 3.5)):
        c.poly(mohawk, [(mx - 1.2, OY + 8.5), (mx, mt), (mx + 1.2, OY + 8.5)])
    bottle = c.mask()
    c.rect(bottle, OX + 3, OY + 25, OX + 7, OY + 32)
    c.rect(bottle, OX + 4, OY + 21, OX + 6, OY + 25)
    c.poly(bottle, [(OX + 4, OY + 21), (OX + 4.7, OY + 18.5), (OX + 5.3, OY + 21), (OX + 5.9, OY + 19), (OX + 6, OY + 21)])
    hand_l = c.mask()
    c.blob(hand_l, OX + 6.5, OY + 30, 2, 2, 110, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30, OY + 30, 2, 2, 111, 0.3, 8)
    parts = [(tail, FUR), (leg_l, FUR), (leg_r, FUR), (foot_l, FUR), (foot_r, FUR), (jacket, JACKET), (arm_l, FUR), (arm_r, FUR), (head, FUR), (ear_l, EAR), (ear_r, EAR), (mohawk, MOHAWK), (bottle, GLASS)]
    body = union(tail, leg_l, leg_r, foot_l, foot_r, jacket, arm_l, arm_r, head, ear_l, ear_r, mohawk, bottle, hand_l, hand_r)
    items = [(hand_l, FUR[1]), (hand_r, FUR[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(32), FUR[1])
    _studs(c, img, jacket, bob)
    _mange(c, img, head, jacket, bob, hx)
    _pins(c, img, bob)
    _glass(c, img, bottle, bob)
    _ring(c, img, bob)
    _claws(c, img, 11, ll, 20, lr)
    _flies(c, img, bob, hx)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 15 + sa, OY + 31 - la), (OX + 19 + sa, OY + 31 - la), (OX + 18 + sa, OY + 38 - la), (OX + 14 + sa, OY + 38 - la)])
    c.poly(leg_a, [(OX + 12 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 15 + sb, OY + 31 - lb), (OX + 18 + sb, OY + 31 - lb), (OX + 17 + sb, OY + 38 - lb), (OX + 14 + sb, OY + 38 - lb)])
    c.poly(leg_b, [(OX + 12 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb)])
    tail = c.mask()
    c.line(tail, [(OX + 23, OY + 30), (OX + 29, OY + 26), (OX + 32, OY + 19), (OX + 31, OY + 13)], 2)
    jacket = c.mask()
    c.poly(jacket, [(OX + 8, OY + 20), (OX + 26, OY + 20), (OX + 27, OY + 31), (OX + 7, OY + 31)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 20, OY + 21), (OX + 26, OY + 30)], 3)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 13, OY + 21), (OX + 8 + arm, OY + 30)], 3)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12.5 + bob, 7, 6.8, 112, 0.5, 14)
    muzzle = c.mask()
    c.poly(muzzle, [(OX + 12 + hx, OY + 13 + bob), (OX + 5 + hx, OY + 16 + bob), (OX + 12 + hx, OY + 19 + bob)])
    nose = c.mask()
    c.blob(nose, OX + 5 + hx, OY + 16 + bob, 1.6, 1.4, 113, 0.3, 8)
    tooth = c.mask()
    c.rect(tooth, OX + 8 + hx, OY + 17 + bob, OX + 10 + hx, OY + 22 + bob)
    ear = c.mask()
    c.blob(ear, OX + 19, OY + 7, 3.3, 3.5, 114, 0.5, 10)
    mohawk = c.mask()
    c.poly(mohawk, [(OX + 12, OY + 8.5), (OX + 24, OY + 8.5), (OX + 23.5, OY + 6), (OX + 12.5, OY + 6)])
    for mx, mt in ((OX + 13.5, OY + 3), (OX + 16, OY + 0.5), (OX + 18.5, OY + 1.5), (OX + 21, OY + 0), (OX + 23, OY + 3.5)):
        c.poly(mohawk, [(mx - 1.2, OY + 8.5), (mx, mt), (mx + 1.2, OY + 8.5)])
    bottle = c.mask()
    c.rect(bottle, OX + 4 + arm, OY + 25, OX + 8 + arm, OY + 32)
    c.rect(bottle, OX + 5 + arm, OY + 21, OX + 7 + arm, OY + 25)
    c.poly(bottle, [(OX + 5 + arm, OY + 21), (OX + 5.7 + arm, OY + 18.5), (OX + 6.3 + arm, OY + 21), (OX + 6.9 + arm, OY + 19), (OX + 7 + arm, OY + 21)])
    hand_near = c.mask()
    c.blob(hand_near, OX + 7 + arm, OY + 30, 2, 2, 115, 0.3, 8)
    hand_far = c.mask()
    c.blob(hand_far, OX + 27, OY + 30, 2, 2, 116, 0.3, 8)
    parts = [(tail, FUR), (leg_a, FUR), (leg_b, FUR), (jacket, JACKET), (arm_far, FUR), (arm_near, FUR), (head, FUR), (muzzle, BELLY), (ear, EAR), (mohawk, MOHAWK), (tooth, TEETH), (bottle, GLASS)]
    body = union(tail, leg_a, leg_b, jacket, arm_far, arm_near, head, muzzle, ear, mohawk, nose, tooth, bottle, hand_near, hand_far)
    items = [(nose, (32, 26, 26)), (hand_near, FUR[1]), (hand_far, FUR[1])]
    eyes = [(OX + 14 + hx, OY + 12 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(33), FUR[1])
    _studs(c, img, jacket, bob)
    _mange(c, img, head, jacket, bob, hx)
    _pins(c, img, bob)
    _glass(c, img, bottle, bob)
    _ring(c, img, bob)
    _claws(c, img, 12 + sa, la, 13 + sb, lb)
    _flies(c, img, bob, hx)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _mouth_slit_side(c, img, bob, mouth, hx)
    return img


def _studs(c, img, jacket, bob):
    for x, y in ((12, 21), (24, 21), (11, 24), (25, 24), (12, 27), (24, 27), (13, 30), (23, 30)):
        stud = c.mask()
        c.rect(stud, OX + x, OY + y + bob, OX + x + 1, OY + y + 1 + bob)
        paint(img, inter(stud, jacket), METAL[0])


def _anarchy(c, img, belly):
    ring = c.mask()
    c.blob(ring, OX + 18, OY + 25, 3.2, 3.2, 117, 0.2, 10)
    paint(img, inter(ring, belly), (60, 20, 26))
    hole = c.mask()
    c.blob(hole, OX + 18, OY + 25, 2.3, 2.3, 118, 0.2, 10)
    paint(img, inter(hole, belly), BELLY[1])
    for a, b in (((17, 23.5), (15.5, 27)), ((17, 23.5), (18.5, 27)), ((16, 25.5), (18, 25.5))):
        bar = c.mask()
        c.line(bar, [(OX + a[0], OY + a[1]), (OX + b[0], OY + b[1])], 1)
        paint(img, inter(bar, belly), (60, 20, 26))


def _mange(c, img, head, jacket, bob, hx):
    for cx, cy, rx, ry, seed in ((OX + 13, OY + 9, 2, 1.4, 121), (OX + 24, OY + 16, 1.8, 2.0, 122), (OX + 9, OY + 24, 1.6, 2.2, 123)):
        patch = c.mask()
        c.blob(patch, cx + hx * 0.4, cy + bob, rx, ry, seed, 0.5, 8)
        paint(img, inter(patch, union(head, jacket)), EAR[0])
        edge = c.mask()
        c.line(edge, [(cx - rx + hx * 0.4, cy + bob), (cx + rx * 0.6 + hx * 0.4, cy + ry * 0.6 + bob)], 1)
        paint(img, inter(edge, union(head, jacket)), (150, 108, 104))


def _pins(c, img, bob):
    for x, y, dy in ((OX + 7, OY + 5 + bob, 2), (OX + 26, OY + 4.5 + bob, -2)):
        pin = c.mask()
        c.line(pin, [(x, y), (x + 4, y + dy)], 1)
        paint(img, pin, METAL[0])
        px(img, int(round((x + 4.4) * c.k)), int(round((y + dy) * c.k)), METAL[1])
        px(img, int(round(x * c.k)), int(round(y * c.k)), (250, 240, 120))


def _glass(c, img, bottle, bob):
    for x, y0, y1 in ((4, 26, 31), (6, 27, 30)):
        shine = c.mask()
        c.line(shine, [(OX + x, OY + y0 + bob), (OX + x + 0.6, OY + y1 + bob)], 1)
        paint(img, inter(shine, bottle), (220, 255, 236))
    crack = c.mask()
    c.line(crack, [(OX + 4.4, OY + 23.5 + bob), (OX + 6, OY + 22 + bob), (OX + 5.6, OY + 20 + bob)], 1)
    paint(img, inter(crack, bottle), GLASS[2])


def _ring(c, img, bob):
    ring = c.mask()
    c.blob(ring, OX + 30.5, OY + 18 + bob, 1.6, 1.2, 124, 0.3, 8)
    paint(img, ring, RING[1])
    gap = c.mask()
    c.blob(gap, OX + 30.5, OY + 18 + bob, 0.8, 0.6, 125, 0.2, 6)
    paint(img, gap, RING[2])


def _claws(c, img, xa, da, xb, db):
    for dx, d in ((xa, da), (xb, db)):
        for t in range(3):
            claw = c.mask()
            c.rect(claw, OX + dx + t * 2.4, OY + 39 - d, OX + dx + t * 2.4 + 0.7, OY + 40 - d)
            paint(img, claw, (238, 222, 196))


def _button(c, img, eye):
    cx, cy, r, _p, _x, _y = eye
    disc = c.mask()
    c.blob(disc, cx, cy, r, r, 126, 0.2, 12)
    paint(img, disc, (226, 26, 40))
    for dx, dy in ((-1, -0.6), (1, 0.8)):
        px(img, int(round((cx + dx) * c.k)), int(round((cy + dy) * c.k)), BLACK)
    px(img, int(round((cx - r * 0.5) * c.k)), int(round((cy - r * 0.7) * c.k)), (255, 150, 150))


def _mouth_slit(c, img, bob, mouth, hx):
    mth = c.mask()
    c.rect(mth, OX + 16 + hx, OY + 17.6 + bob, OX + 19.6 + hx, OY + 18.2 + mouth + bob)
    paint(img, mth, BLACK)


def _mouth_slit_side(c, img, bob, mouth, hx):
    mth = c.mask()
    c.line(mth, [(OX + 6.5 + hx, OY + 17 + bob), (OX + 12 + hx, OY + 17.8 + mouth + bob)], 1)
    paint(img, mth, BLACK)


def _flies(c, img, bob, hx):
    fx = OX + 26 + round(hx * 0.5)
    fy = OY + 2 + bob
    px(img, int(fx * c.k), int(fy * c.k), BLACK)
    px(img, int((fx - 1) * c.k), int((fy - 1) * c.k), BLACK)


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
