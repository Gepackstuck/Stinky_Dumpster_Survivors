"""Герой-мутант голубь: жирное серое тело с белыми полосами на крыльях, радужная шея, выпуклые глаза
и третий красный глаз на лбу, болячки без перьев, розовые чешуйчатые лапы с лишним пальцем, крошки,
помёт, корона из пивной пробки, человеческий палец в клюве. Босой. Ряды: side/back/front + idle_*, по 8 кадров.
frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11
FOOT = 51

FUR = ramp3((214, 214, 226), (158, 158, 168), (88, 88, 102))
WING = ramp3((170, 170, 184), (118, 118, 132), (62, 62, 78))
NECK = ramp3((120, 255, 170), (56, 196, 128), (120, 52, 200))
LEG = ramp3((255, 158, 182), (216, 86, 126), (140, 40, 78))
BEAK = ramp3((255, 230, 110), (230, 160, 40), (146, 88, 18))
CAP = ramp3((236, 82, 92), (188, 26, 52), (104, 12, 30))
BREAD = ramp3((242, 214, 146), (202, 162, 94), (128, 96, 46))
SKIN = ramp3((250, 200, 165), (232, 168, 132), (168, 112, 82))
DROP = (226, 238, 216)
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    leg_l = c.mask()
    c.poly(leg_l, [(OX + 12, OY + 30 - ll), (OX + 15, OY + 30 - ll), (OX + 14, OY + 38 - ll), (OX + 12, OY + 38 - ll)])
    leg_r = c.mask()
    c.poly(leg_r, [(OX + 19, OY + 30 - lr), (OX + 22, OY + 30 - lr), (OX + 22, OY + 38 - lr), (OX + 20, OY + 38 - lr)])
    foot_l = c.mask()
    c.poly(foot_l, [(OX + 11, OY + 37 - ll), (OX + 15, OY + 37 - ll), (OX + 15, OY + 40 - ll), (OX + 9, OY + 40 - ll), (OX + 9, OY + 38 - ll)])
    foot_r = c.mask()
    c.poly(foot_r, [(OX + 20, OY + 37 - lr), (OX + 24, OY + 37 - lr), (OX + 26, OY + 38 - lr), (OX + 26, OY + 40 - lr), (OX + 20, OY + 40 - lr)])
    torso = c.mask()
    c.poly(torso, [(OX + 8, OY + 18), (OX + 26, OY + 18), (OX + 30, OY + 25), (OX + 27, OY + 31), (OX + 7, OY + 31), (OX + 4, OY + 25)])
    wing_l = c.mask()
    c.poly(wing_l, [(OX + 7, OY + 18), (OX + 1, OY + 26), (OX + 3, OY + 32), (OX + 9, OY + 32), (OX + 11, OY + 23)])
    wing_r = c.mask()
    c.poly(wing_r, [(OX + 27, OY + 18), (OX + 33, OY + 26), (OX + 31, OY + 32), (OX + 25, OY + 32), (OX + 23, OY + 23)])
    neck = c.mask()
    c.blob(neck, OX + 17 + hx, OY + 21 + bob, 6.5, 3.6, 41, 0.4, 12)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 13 + bob, 8, 8, 42, 0.5, 14)
    beak = c.mask()
    c.poly(beak, [(OX + 13, OY + 15 + bob), (OX + 21, OY + 15 + bob), (OX + 17 + hx, OY + 21.5 + bob)])
    crown = c.mask()
    c.poly(crown, [(OX + 10, OY + 5), (OX + 11, OY + 6), (OX + 12, OY + 5), (OX + 13, OY + 6), (OX + 14, OY + 5), (OX + 15, OY + 6), (OX + 16, OY + 5), (OX + 17, OY + 6), (OX + 18, OY + 5), (OX + 19, OY + 6), (OX + 20, OY + 5), (OX + 21, OY + 6), (OX + 22, OY + 5), (OX + 23, OY + 6), (OX + 24, OY + 5), (OX + 24, OY + 2), (OX + 10, OY + 2)])
    finger = c.mask()
    c.rect(finger, OX + 16.4, OY + 19.5 + bob, OX + 18, OY + 24 + bob)
    crumb_a = c.mask()
    c.blob(crumb_a, OX + 11, OY + 23, 1.6, 1.1, 51, 0.3, 6)
    crumb_b = c.mask()
    c.blob(crumb_b, OX + 24, OY + 26, 1.3, 1.3, 52, 0.3, 6)
    parts = [(leg_l, LEG), (leg_r, LEG), (foot_l, LEG), (foot_r, LEG), (torso, FUR), (wing_l, WING), (wing_r, WING), (neck, NECK), (head, FUR), (beak, BEAK), (crown, CAP)]
    body = union(leg_l, leg_r, foot_l, foot_r, torso, wing_l, wing_r, neck, head, beak, crown, finger, crumb_a, crumb_b)
    items = [(finger, SKIN[1]), (crumb_a, BREAD[1]), (crumb_b, BREAD[1])]
    eyes = [(OX + 14.5 + hx, OY + 12.5 + bob, 2, 1, 1 + look, 0), (OX + 21 + hx, OY + 12 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(21), FUR[1])
    _wing_bars(c, img, wing_l, wing_r)
    _neck_sheen(c, img, neck, bob)
    _toes(c, img, 10, ll, 20, lr)
    _scabs(c, img, torso, bob)
    _droppings(c, img, torso, bob)
    _crown_cap(c, img, crown, bob)
    _third_eye(c, img, bob, hx)
    _beak_slit(c, img, bob, mouth, hx)
    _nail(c, img, bob, hx)
    _flies(c, img, bob, hx)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    leg_l = c.mask()
    c.poly(leg_l, [(OX + 12, OY + 30 - ll), (OX + 15, OY + 30 - ll), (OX + 14, OY + 38 - ll), (OX + 12, OY + 38 - ll)])
    leg_r = c.mask()
    c.poly(leg_r, [(OX + 19, OY + 30 - lr), (OX + 22, OY + 30 - lr), (OX + 22, OY + 38 - lr), (OX + 20, OY + 38 - lr)])
    foot_l = c.mask()
    c.poly(foot_l, [(OX + 11, OY + 37 - ll), (OX + 15, OY + 37 - ll), (OX + 15, OY + 40 - ll), (OX + 9, OY + 40 - ll), (OX + 9, OY + 38 - ll)])
    foot_r = c.mask()
    c.poly(foot_r, [(OX + 20, OY + 37 - lr), (OX + 24, OY + 37 - lr), (OX + 26, OY + 38 - lr), (OX + 26, OY + 40 - lr), (OX + 20, OY + 40 - lr)])
    tail = c.mask()
    c.poly(tail, [(OX + 7, OY + 27), (OX + 5, OY + 38), (OX + 10, OY + 35), (OX + 13, OY + 39), (OX + 17, OY + 35), (OX + 21, OY + 39), (OX + 24, OY + 35), (OX + 29, OY + 38), (OX + 27, OY + 27)])
    torso = c.mask()
    c.poly(torso, [(OX + 8, OY + 18), (OX + 26, OY + 18), (OX + 29, OY + 25), (OX + 26, OY + 31), (OX + 8, OY + 31), (OX + 5, OY + 25)])
    wing_l = c.mask()
    c.poly(wing_l, [(OX + 8, OY + 18), (OX + 3, OY + 27), (OX + 7, OY + 31), (OX + 12, OY + 28), (OX + 12, OY + 21)])
    wing_r = c.mask()
    c.poly(wing_r, [(OX + 26, OY + 18), (OX + 31, OY + 27), (OX + 27, OY + 31), (OX + 22, OY + 28), (OX + 22, OY + 21)])
    neck = c.mask()
    c.blob(neck, OX + 17 + hx, OY + 21 + bob, 6.5, 3.6, 43, 0.4, 12)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 13 + bob, 8, 8, 44, 0.5, 14)
    crown = c.mask()
    c.poly(crown, [(OX + 10, OY + 5), (OX + 11, OY + 6), (OX + 12, OY + 5), (OX + 13, OY + 6), (OX + 14, OY + 5), (OX + 15, OY + 6), (OX + 16, OY + 5), (OX + 17, OY + 6), (OX + 18, OY + 5), (OX + 19, OY + 6), (OX + 20, OY + 5), (OX + 21, OY + 6), (OX + 22, OY + 5), (OX + 23, OY + 6), (OX + 24, OY + 5), (OX + 24, OY + 2), (OX + 10, OY + 2)])
    parts = [(tail, WING), (leg_l, LEG), (leg_r, LEG), (foot_l, LEG), (foot_r, LEG), (torso, FUR), (wing_l, WING), (wing_r, WING), (neck, NECK), (head, FUR), (crown, CAP)]
    body = union(leg_l, leg_r, foot_l, foot_r, tail, torso, wing_l, wing_r, neck, head, crown)
    img = render(c, body, parts, RIM, [], [], random.Random(22), FUR[1])
    _wing_bars(c, img, wing_l, wing_r)
    _neck_sheen(c, img, neck, bob)
    _toes(c, img, 10, ll, 20, lr)
    _tail_feathers(c, img, tail)
    _scabs(c, img, torso, bob)
    _crown_cap(c, img, crown, bob)
    _flies(c, img, bob, hx)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 15 + sa, OY + 30 - la), (OX + 19 + sa, OY + 30 - la), (OX + 18 + sa, OY + 38 - la), (OX + 14 + sa, OY + 38 - la)])
    c.poly(leg_a, [(OX + 12 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 15 + sb, OY + 30 - lb), (OX + 18 + sb, OY + 30 - lb), (OX + 17 + sb, OY + 38 - lb), (OX + 14 + sb, OY + 38 - lb)])
    c.poly(leg_b, [(OX + 12 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb)])
    tail = c.mask()
    c.poly(tail, [(OX + 23, OY + 22), (OX + 34, OY + 25), (OX + 33, OY + 31), (OX + 24, OY + 31)])
    torso = c.mask()
    c.poly(torso, [(OX + 7, OY + 18), (OX + 24, OY + 17), (OX + 27, OY + 26), (OX + 23, OY + 31), (OX + 8, OY + 31), (OX + 4, OY + 25)])
    wing = c.mask()
    c.poly(wing, [(OX + 16, OY + 19), (OX + 8, OY + 26), (OX + 13, OY + 30), (OX + 21, OY + 28), (OX + 22, OY + 22)])
    neck = c.mask()
    c.blob(neck, OX + 18 + hx, OY + 21 + bob, 5, 3.6, 45, 0.4, 12)
    head = c.mask()
    c.blob(head, OX + 18 + hx, OY + 13 + bob, 7, 8, 46, 0.5, 14)
    beak = c.mask()
    c.poly(beak, [(OX + 13 + hx, OY + 10 + bob), (OX + 7 + hx, OY + 14.5 + bob), (OX + 13 + hx, OY + 18 + bob)])
    crown = c.mask()
    c.poly(crown, [(OX + 11 + hx, OY + 5), (OX + 12 + hx, OY + 6), (OX + 13 + hx, OY + 5), (OX + 14 + hx, OY + 6), (OX + 15 + hx, OY + 5), (OX + 16 + hx, OY + 6), (OX + 17 + hx, OY + 5), (OX + 18 + hx, OY + 6), (OX + 19 + hx, OY + 5), (OX + 20 + hx, OY + 6), (OX + 21 + hx, OY + 5), (OX + 22 + hx, OY + 6), (OX + 23 + hx, OY + 5), (OX + 24 + hx, OY + 6), (OX + 25 + hx, OY + 5), (OX + 25 + hx, OY + 2), (OX + 11 + hx, OY + 2)])
    finger = c.mask()
    c.rect(finger, OX + 5 + hx, OY + 13.6 + bob, OX + 8 + hx, OY + 15 + bob)
    parts = [(leg_a, LEG), (leg_b, LEG), (tail, WING), (torso, FUR), (wing, WING), (neck, NECK), (head, FUR), (beak, BEAK), (crown, CAP)]
    body = union(leg_a, leg_b, tail, torso, wing, neck, head, beak, crown, finger)
    items = [(finger, SKIN[1])]
    eyes = [(OX + 15 + hx, OY + 12.5 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(23), FUR[1])
    _wing_bars(c, img, wing, wing)
    _neck_sheen(c, img, neck, bob)
    _toes(c, img, 12 + sa, la, 13 + sb, lb)
    _tail_feathers(c, img, tail)
    _scabs(c, img, torso, bob)
    _droppings(c, img, torso, bob)
    _crown_cap(c, img, crown, bob)
    _third_eye(c, img, bob, hx)
    _beak_slit_side(c, img, bob, mouth, hx)
    _nail_side(c, img, bob, hx)
    _flies(c, img, bob, hx)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    return img


def _wing_bars(c, img, wing_l, wing_r):
    for m, flip in ((wing_l, 1), (wing_r, -1)):
        for i in range(3):
            bar = c.mask()
            y = OY + 26 + i * 2
            c.line(bar, [(OX + 3 + (i % 2) if flip > 0 else OX + 31 - (i % 2), y), (OX + 8 + (i % 2) if flip > 0 else OX + 26 - (i % 2), y + 1)], 1)
            paint(img, inter(bar, m), WHITE)


def _neck_sheen(c, img, neck, bob):
    for i in range(3):
        sheen = c.mask()
        y = OY + 21.5 + i + bob
        c.line(sheen, [(OX + 12, y), (OX + 21, y + 1)], 1)
        paint(img, inter(sheen, neck), (126, 54, 204) if i % 2 else (110, 250, 170))


def _toes(c, img, xa, da, xb, db):
    for dx, d in ((xa, da), (xb, db)):
        for t in range(4):
            toe = c.mask()
            c.line(toe, [(OX + dx + t * 2, OY + 38 - d), (OX + dx + t * 2 - 1, OY + 40 - d)], 1)
            paint(img, toe, LEG[2])


def _scabs(c, img, torso, bob):
    for cx, cy, rx, ry, seed in ((OX + 10, OY + 22, 2.2, 1.3, 61), (OX + 26, OY + 27, 1.8, 2.2, 62)):
        scab = c.mask()
        c.blob(scab, cx, cy + bob, rx, ry, seed, 0.5, 8)
        paint(img, inter(scab, torso), LEG[0])
        crust = c.mask()
        c.line(crust, [(cx - rx * 0.5, cy - ry * 0.2 + bob), (cx + rx * 0.4, cy + ry * 0.5 + bob)], 1)
        paint(img, inter(crust, torso), (176, 74, 96))


def _droppings(c, img, torso, bob):
    for cx, cy, rx, ry, seed in ((OX + 10, OY + 21, 1.7, 1.1, 64), (OX + 21, OY + 28, 1.5, 1.0, 65)):
        smear = c.mask()
        c.blob(smear, cx, cy + bob, rx, ry, seed, 0.5, 8)
        paint(img, inter(smear, torso), DROP)
        drip = c.mask()
        c.line(drip, [(cx, cy + ry + bob), (cx + 1, cy + ry + 2 + bob)], 1)
        paint(img, inter(drip, torso), DROP)


def _crown_cap(c, img, crown, bob):
    rim = c.mask()
    c.rect(rim, OX + 10, OY + 4.5, OX + 24, OY + 5.5)
    paint(img, inter(rim, crown), (198, 194, 204))
    shine = c.mask()
    c.line(shine, [(OX + 11, OY + 2.4 + bob), (OX + 23, OY + 2.4 + bob)], 1)
    paint(img, inter(shine, crown), CAP[0])
    for x in (OX + 12, OX + 18, OX + 22):
        dent = c.mask()
        c.line(dent, [(x, OY + 2.5 + bob), (x, OY + 4 + bob)], 1)
        paint(img, inter(dent, crown), CAP[2])
    mold = c.mask()
    c.line(mold, [(OX + 20, OY + 3 + bob), (OX + 23, OY + 3.6 + bob)], 1)
    paint(img, inter(mold, crown), (120, 190, 90))


def _third_eye(c, img, bob, hx):
    cx, cy = OX + 13 + hx, OY + 7.6 + bob
    ring = c.mask()
    c.blob(ring, cx, cy, 2.3, 2.1, 66, 0.3, 10)
    paint(img, ring, BLACK)
    ball = c.mask()
    c.blob(ball, cx, cy, 1.7, 1.6, 67, 0.3, 10)
    paint(img, ball, (238, 24, 46))
    px(img, int(round(cx * c.k)), int(round(cy * c.k)), BLACK)
    px(img, int(round((cx - 0.6) * c.k)), int(round((cy - 0.6) * c.k)), (255, 150, 150))


def _beak_slit(c, img, bob, mouth, hx):
    mth = c.mask()
    c.rect(mth, OX + 14.5 + hx, OY + 17.2 + bob, OX + 19.5 + hx, OY + 17.7 + mouth + bob)
    paint(img, mth, BLACK)
    nostril = c.mask()
    c.rect(nostril, OX + 15.4, OY + 16 + bob, OX + 16.2, OY + 16.6 + bob)
    paint(img, nostril, BEAK[2])


def _beak_slit_side(c, img, bob, mouth, hx):
    mth = c.mask()
    c.line(mth, [(OX + 4.5 + hx, OY + 14.4 + bob), (OX + 13 + hx, OY + 15.2 + mouth + bob)], 1)
    paint(img, mth, BLACK)


def _nail(c, img, bob, hx):
    nail = c.mask()
    c.rect(nail, OX + 16.4 + hx, OY + 23 + bob, OX + 18 + hx, OY + 24 + bob)
    paint(img, nail, (240, 226, 200))


def _nail_side(c, img, bob, hx):
    nail = c.mask()
    c.rect(nail, OX + 4.6 + hx, OY + 13.6 + bob, OX + 5.8 + hx, OY + 15 + bob)
    paint(img, nail, (240, 226, 200))


def _tail_feathers(c, img, tail):
    for i in range(3):
        shaft = c.mask()
        c.line(shaft, [(OX + 12 + i * 4, OY + 31), (OX + 12 + i * 4, OY + 36)], 1)
        paint(img, inter(shaft, tail), WING[2])


def _flies(c, img, bob, hx):
    for dx, dy in ((2, 1), (28, 5)):
        fx = OX + dx + round(hx * 0.5)
        fy = OY + dy + bob
        px(img, int(fx * c.k), int(fy * c.k), BLACK)
        px(img, int((fx - 1) * c.k), int((fy - 1) * c.k), BLACK)
        px(img, int((fx + 1) * c.k), int((fy - 1) * c.k), (60, 60, 70))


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
