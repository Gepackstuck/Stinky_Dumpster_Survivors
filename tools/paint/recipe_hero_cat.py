"""Герой Cat: серый полосатый уличный кот на двух лапах, разорванное ухо, шрам через
морду, разный глаза (жёлтый и бельмо), рыбный скелет в зубах, девять зарубок на груди,
облезлый хвост с бинтом, блохи, наглая морда. Босой.
Ряды: side/back/front + idle_*, по 8 кадров.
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

FUR = ramp3((204, 208, 220), (140, 144, 160), (74, 76, 92))
STRIPE = ramp3((168, 172, 188), (108, 110, 128), (56, 58, 74))
BELLY = ramp3((238, 236, 238), (206, 204, 212), (148, 146, 158))
NOSE = ramp3((255, 168, 176), (226, 108, 124), (150, 52, 70))
BAND = ramp3((250, 244, 222), (228, 220, 194), (166, 156, 130))
BONE = ramp3((250, 248, 236), (232, 228, 210), (176, 172, 156))
EYE_Y = (250, 214, 48)
EYE_M = (238, 238, 228)
SCAR = (158, 66, 76)
RIM = (80, 255, 60)


def _eye(c, img, cx, cy, r, color, seed, blink, slit, look):
    if blink:
        lid = c.mask()
        c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
        paint(img, lid, BLACK)
        return
    ring = c.mask()
    c.blob(ring, cx, cy, r + 1, r + 0.9, seed, 0.3, 10)
    paint(img, ring, BLACK)
    ball = c.mask()
    c.blob(ball, cx, cy, r, r - 0.1, seed + 1, 0.2, 10)
    paint(img, ball, color)
    if slit:
        pup = c.mask()
        c.rect(pup, cx - 0.4 + look * 0.5, cy - r * 0.8, cx + 0.4 + look * 0.5, cy + r * 0.8)
        paint(img, pup, BLACK)
    else:
        cpx = cx + look * 0.6
        px(img, int(round(cpx * c.k)), int(round(cy * c.k)), BLACK)
        px(img, int(round((cpx - 0.5) * c.k)), int(round((cy - 0.5) * c.k)), BLACK)
        px(img, int(round((cx + r * 0.5) * c.k)), int(round((cy + r * 0.4) * c.k)), (206, 206, 194))
        px(img, int(round((cx - r * 0.4) * c.k)), int(round((cy + r * 0.5) * c.k)), (206, 206, 194))
    px(img, int(round((cx - r * 0.35) * c.k)), int(round((cy - r * 0.45) * c.k)), WHITE)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 10, OY + 31 - ll), (OX + 15, OY + 31 - ll), (OX + 14.5, OY + 37 - ll), (OX + 10.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 19, OY + 31 - lr), (OX + 24, OY + 31 - lr), (OX + 23.5, OY + 37 - lr), (OX + 19.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 10.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 14.5, OY + 40 - ll), (OX + 9.5, OY + 40 - ll), (OX + 9.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 19.5, OY + 37 - lr), (OX + 23.5, OY + 37 - lr), (OX + 24.5, OY + 38 - lr), (OX + 24.5, OY + 40 - lr), (OX + 19.5, OY + 40 - lr)])
    torso = c.mask()
    c.poly(torso, [(OX + 7, OY + 18), (OX + 27, OY + 18), (OX + 29, OY + 29), (OX + 27, OY + 34), (OX + 7, OY + 34), (OX + 5, OY + 29)])
    belly = c.mask()
    c.blob(belly, OX + 17, OY + 26 + bob, 6.4, 6.6, 403, 0.7, 14)
    arm_l = c.mask()
    c.line(arm_l, [(OX + 7, OY + 20), (OX + 4, OY + 29)], 4)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 27, OY + 20), (OX + 30, OY + 29)], 4)
    paw_l = c.mask()
    c.blob(paw_l, OX + 4, OY + 30, 2.1, 2, 404, 0.3, 8)
    paw_r = c.mask()
    c.blob(paw_r, OX + 30, OY + 30, 2.1, 2, 405, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 11 + bob, 8, 6.6, 406, 0.7, 14)
    ear_l = c.mask()
    c.poly(ear_l, [(OX + 8.6 + hx, OY + 7.4 + bob), (OX + 10.4 + hx, OY + 1.4 + bob), (OX + 15 + hx, OY + 5.6 + bob)])
    ear_r = c.mask()
    c.poly(ear_r, [(OX + 19.4 + hx, OY + 5.6 + bob), (OX + 23.6 + hx, OY + 1.6 + bob), (OX + 25.4 + hx, OY + 7.4 + bob)])
    notch = c.mask()
    c.poly(notch, [(OX + 9.4 + hx, OY + 4.2 + bob), (OX + 11.6 + hx, OY + 2.4 + bob), (OX + 11.2 + hx, OY + 5.6 + bob)])
    muzzle = c.mask()
    c.blob(muzzle, OX + 17 + hx, OY + 14.6 + bob, 4.6, 3.2, 407, 0.6, 12)
    nose = c.mask()
    c.poly(nose, [(OX + 16.2 + hx, OY + 13.2 + bob), (OX + 17.8 + hx, OY + 13.2 + bob), (OX + 17 + hx, OY + 14.4 + bob)])
    stripe_a = c.mask()
    c.line(stripe_a, [(OX + 13 + hx, OY + 5.6 + bob), (OX + 16 + hx, OY + 6.4 + bob)], 1)
    stripe_b = c.mask()
    c.line(stripe_b, [(OX + 18.4 + hx, OY + 6.4 + bob), (OX + 21.4 + hx, OY + 5.6 + bob)], 1)
    stripe_c = c.mask()
    c.line(stripe_c, [(OX + 6, OY + 23), (OX + 9, OY + 24.6)], 1)
    stripe_d = c.mask()
    c.line(stripe_d, [(OX + 25, OY + 24.6), (OX + 28, OY + 23)], 1)
    tail = c.mask()
    c.line(tail, [(OX + 27, OY + 30), (OX + 32, OY + 29), (OX + 35, OY + 24), (OX + 33, OY + 18.4)], 3)
    band = c.mask()
    c.rect(band, OX + 32.4, OY + 20.6, OX + 34.8, OY + 22)
    parts = [(legs, FUR), (feet, BELLY), (torso, FUR), (belly, BELLY), (arm_l, FUR), (arm_r, FUR),
             (paw_l, BELLY), (paw_r, BELLY), (tail, FUR), (head, FUR), (ear_l, FUR), (ear_r, FUR),
             (muzzle, BELLY), (stripe_a, STRIPE), (stripe_b, STRIPE), (stripe_c, STRIPE), (stripe_d, STRIPE),
             (band, BAND)]
    body = union(legs, feet, torso, belly, arm_l, arm_r, paw_l, paw_r, tail, head, ear_l, ear_r, muzzle,
                 stripe_a, stripe_b, stripe_c, stripe_d, nose, band)
    items = [(nose, NOSE[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(31), FUR[1])
    _torn_ear(c, img, ear_l, notch, bob, hx)
    _tallies(c, img, bob)
    _fish(c, img, bob, hx)
    _whiskers(c, img, bob, hx)
    _bandage(c, img, bob)
    _scar(c, img, bob, hx)
    _eye(c, img, OX + 13.4 + hx, OY + 10.6 + bob, 2, EYE_M, 410, blink, False, look)
    _eye(c, img, OX + 21 + hx, OY + 10.4 + bob, 3, EYE_Y, 420, blink, True, look)
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 15.4 + hx, OY + 15 + bob, OX + 18.6 + hx, OY + 16 + mouth + bob)
        paint(img, mth, BLACK)
    _fleas(c, img, bob)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 10, OY + 31 - ll), (OX + 15, OY + 31 - ll), (OX + 14.5, OY + 37 - ll), (OX + 10.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 19, OY + 31 - lr), (OX + 24, OY + 31 - lr), (OX + 23.5, OY + 37 - lr), (OX + 19.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 10.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 14.5, OY + 40 - ll), (OX + 9.5, OY + 40 - ll), (OX + 9.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 19.5, OY + 37 - lr), (OX + 23.5, OY + 37 - lr), (OX + 24.5, OY + 38 - lr), (OX + 24.5, OY + 40 - lr), (OX + 19.5, OY + 40 - lr)])
    torso = c.mask()
    c.poly(torso, [(OX + 7, OY + 18), (OX + 27, OY + 18), (OX + 29, OY + 29), (OX + 27, OY + 34), (OX + 7, OY + 34), (OX + 5, OY + 29)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 7, OY + 20), (OX + 4, OY + 29)], 4)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 27, OY + 20), (OX + 30, OY + 29)], 4)
    paw_l = c.mask()
    c.blob(paw_l, OX + 4, OY + 30, 2.1, 2, 433, 0.3, 8)
    paw_r = c.mask()
    c.blob(paw_r, OX + 30, OY + 30, 2.1, 2, 434, 0.3, 8)
    back_stripe_a = c.mask()
    c.line(back_stripe_a, [(OX + 11, OY + 21.4), (OX + 23, OY + 21.4)], 2)
    back_stripe_b = c.mask()
    c.line(back_stripe_b, [(OX + 9, OY + 25), (OX + 25, OY + 25)], 2)
    back_stripe_c = c.mask()
    c.line(back_stripe_c, [(OX + 10, OY + 28.6), (OX + 24, OY + 28.6)], 2)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 11 + bob, 8, 6.6, 435, 0.7, 14)
    ear_l = c.mask()
    c.poly(ear_l, [(OX + 8.6 + hx, OY + 7.4 + bob), (OX + 10.4 + hx, OY + 1.4 + bob), (OX + 15 + hx, OY + 5.6 + bob)])
    ear_r = c.mask()
    c.poly(ear_r, [(OX + 19.4 + hx, OY + 5.6 + bob), (OX + 23.6 + hx, OY + 1.6 + bob), (OX + 25.4 + hx, OY + 7.4 + bob)])
    notch = c.mask()
    c.poly(notch, [(OX + 9.4 + hx, OY + 4.2 + bob), (OX + 11.6 + hx, OY + 2.4 + bob), (OX + 11.2 + hx, OY + 5.6 + bob)])
    tail = c.mask()
    c.line(tail, [(OX + 25, OY + 31), (OX + 30, OY + 31.6), (OX + 34, OY + 27.6), (OX + 32, OY + 21.6)], 3)
    band = c.mask()
    c.rect(band, OX + 31.6, OY + 28.6, OX + 33.8, OY + 30.8)
    parts = [(legs, FUR), (feet, BELLY), (torso, FUR), (arm_l, FUR), (arm_r, FUR), (paw_l, BELLY), (paw_r, BELLY),
             (tail, FUR), (head, FUR), (ear_l, FUR), (ear_r, FUR),
             (back_stripe_a, STRIPE), (back_stripe_b, STRIPE), (back_stripe_c, STRIPE), (band, BAND)]
    body = union(legs, feet, torso, arm_l, arm_r, paw_l, paw_r, tail, head, ear_l, ear_r,
                 back_stripe_a, back_stripe_b, back_stripe_c, notch, band)
    img = render(c, body, parts, RIM, [], [], random.Random(32), FUR[1])
    _torn_ear(c, img, ear_l, notch, bob, hx)
    _back_stripes(c, img, back_stripe_a, back_stripe_b, back_stripe_c, bob)
    _bandage(c, img, bob)
    _fleas(c, img, bob)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 31 - la), (OX + 18, OY + 31 - la), (OX + 18 + sa, OY + 37 - la), (OX + 14 + sa, OY + 37 - la)])
    foot_a = c.mask()
    c.poly(foot_a, [(OX + 14 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la), (OX + 12 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 31 - lb), (OX + 18, OY + 31 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 14 + sb, OY + 37 - lb)])
    foot_b = c.mask()
    c.poly(foot_b, [(OX + 14 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb), (OX + 12 + sb, OY + 37 - lb)])
    torso = c.mask()
    c.poly(torso, [(OX + 9, OY + 18), (OX + 26, OY + 18), (OX + 27, OY + 29), (OX + 26, OY + 34), (OX + 10, OY + 34), (OX + 9, OY + 29)])
    belly = c.mask()
    c.blob(belly, OX + 14, OY + 26 + bob, 4.6, 6, 443, 0.7, 12)
    arm_far = c.mask()
    c.line(arm_far, [(OX + 20, OY + 20), (OX + 20 - arm, OY + 30)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 17, OY + 20), (OX + 13 + arm, OY + 30)], 4)
    paw = c.mask()
    c.blob(paw, OX + 13 + arm, OY + 30.6, 2.1, 2, 444, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 15 + hx, OY + 11 + bob, 7.6, 6.4, 445, 0.7, 14)
    ear_near = c.mask()
    c.poly(ear_near, [(OX + 10 + hx, OY + 7 + bob), (OX + 11 + hx, OY + 1.6 + bob), (OX + 16 + hx, OY + 5.4 + bob)])
    ear_far = c.mask()
    c.poly(ear_far, [(OX + 15 + hx, OY + 5.2 + bob), (OX + 19 + hx, OY + 2.4 + bob), (OX + 20 + hx, OY + 7 + bob)])
    notch = c.mask()
    c.poly(notch, [(OX + 10.6 + hx, OY + 4.6 + bob), (OX + 12.4 + hx, OY + 3 + bob), (OX + 12 + hx, OY + 5.8 + bob)])
    muzzle = c.mask()
    c.blob(muzzle, OX + 9.6 + hx, OY + 14 + bob, 4, 3, 446, 0.6, 12)
    nose = c.mask()
    c.poly(nose, [(OX + 7.2 + hx, OY + 12.8 + bob), (OX + 8.8 + hx, OY + 13 + bob), (OX + 8 + hx, OY + 14 + bob)])
    tail = c.mask()
    c.line(tail, [(OX + 24, OY + 31), (OX + 30, OY + 31), (OX + 34, OY + 26), (OX + 32, OY + 20)], 3)
    band = c.mask()
    c.rect(band, OX + 31.6, OY + 24.4, OX + 33.6, OY + 26.6)
    parts = [(leg_a, FUR), (leg_b, FUR), (foot_a, BELLY), (foot_b, BELLY), (torso, FUR), (belly, BELLY),
             (arm_far, FUR), (arm_near, FUR), (paw, BELLY), (tail, FUR),
             (head, FUR), (ear_near, FUR), (ear_far, FUR), (muzzle, BELLY), (band, BAND)]
    body = union(leg_a, leg_b, foot_a, foot_b, torso, belly, arm_far, arm_near, paw, tail, head, ear_near, ear_far,
                 muzzle, nose, band)
    items = [(nose, NOSE[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(33), FUR[1])
    _torn_ear(c, img, ear_near, notch, bob, hx)
    _fish_side(c, img, bob, hx)
    _whiskers_side(c, img, bob, hx)
    _bandage(c, img, bob)
    _scar_side(c, img, bob, hx)
    _eye(c, img, OX + 12.4 + hx, OY + 10.6 + bob, 3, EYE_Y, 450, blink, True, -1)
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 7.6 + hx, OY + 14.6 + bob, OX + 11 + hx, OY + 15.6 + mouth + bob)
        paint(img, mth, BLACK)
    _fleas(c, img, bob)
    return img


def _torn_ear(c, img, ear, notch, bob, hx):
    inner = c.mask()
    c.line(inner, [(OX + 10.6 + hx, OY + 6 + bob), (OX + 11.2 + hx, OY + 3 + bob)], 1)
    paint(img, inter(inner, ear), (188, 92, 106))
    rag = c.mask()
    c.line(rag, [(OX + 11.4 + hx, OY + 3.4 + bob), (OX + 13.2 + hx, OY + 4.6 + bob)], 1)
    paint(img, inter(rag, ear), (120, 58, 68))


def _tallies(c, img, bob):
    for x in (10.6, 12.2, 13.8, 15.4):
        t = c.mask()
        c.line(t, [(OX + x, OY + 21.6 + bob), (OX + x, OY + 25.4 + bob)], 1)
        paint(img, t, SCAR)
    cross = c.mask()
    c.line(cross, [(OX + 10.2, OY + 24.6 + bob), (OX + 15.8, OY + 22 + bob)], 1)
    paint(img, cross, (198, 44, 58))
    for x in (19.6, 21.2, 22.8):
        t = c.mask()
        c.line(t, [(OX + x, OY + 22 + bob), (OX + x, OY + 25.6 + bob)], 1)
        paint(img, t, SCAR)
    cross_b = c.mask()
    c.line(cross_b, [(OX + 19.2, OY + 24.8 + bob), (OX + 23.2, OY + 22.4 + bob)], 1)
    paint(img, cross_b, (198, 44, 58))


def _fish(c, img, bob, hx):
    spine = c.mask()
    c.line(spine, [(OX + 19 + hx, OY + 17.4 + bob), (OX + 22.6 + hx, OY + 23.6 + bob)], 1)
    paint(img, spine, BONE[1])
    for i in range(4):
        rib = c.mask()
        rx = OX + 19.6 + hx + i * 0.9
        ry = OY + 18.6 + bob + i * 1.5
        c.line(rib, [(rx - 1.4, ry), (rx + 1.4, ry + 0.4)], 1)
        paint(img, rib, BONE[1])
    tail = c.mask()
    c.poly(tail, [(OX + 22.6 + hx, OY + 23.6 + bob), (OX + 24.2 + hx, OY + 24.8 + bob), (OX + 22.2 + hx, OY + 25.4 + bob)])
    paint(img, tail, BONE[1])
    skull = c.mask()
    c.blob(skull, OX + 18.4 + hx, OY + 16.8 + bob, 1.3, 1.1, 470, 0.3, 8)
    paint(img, skull, BONE[1])
    px(img, int(round((OX + 18 + hx) * c.k)), int(round((OY + 16.6 + bob) * c.k)), BLACK)


def _fish_side(c, img, bob, hx):
    spine = c.mask()
    c.line(spine, [(OX + 8.4 + hx, OY + 16.6 + bob), (OX + 13.4 + hx, OY + 22.4 + bob)], 1)
    paint(img, spine, BONE[1])
    for i in range(4):
        rib = c.mask()
        rx = OX + 9.4 + hx + i * 1.1
        ry = OY + 18 + bob + i * 1.4
        c.line(rib, [(rx - 1.4, ry), (rx + 1.2, ry + 0.4)], 1)
        paint(img, rib, BONE[1])
    tail = c.mask()
    c.poly(tail, [(OX + 13.4 + hx, OY + 22.4 + bob), (OX + 15 + hx, OY + 23.5 + bob), (OX + 12.8 + hx, OY + 24.2 + bob)])
    paint(img, tail, BONE[1])


def _whiskers(c, img, bob, hx):
    for dy, dx in [(13.6, 3.4), (14.6, 3.8), (15.6, 3.4)]:
        w = c.mask()
        c.line(w, [(OX + 12.6 + hx, OY + dy + bob), (OX + 12.6 - dx + hx, OY + dy - 0.6 + bob)], 1)
        paint(img, w, (200, 200, 210))
        wb = c.mask()
        c.line(wb, [(OX + 21.4 + hx, OY + dy + bob), (OX + 21.4 + dx + hx, OY + dy - 0.6 + bob)], 1)
        paint(img, wb, (200, 200, 210))


def _whiskers_side(c, img, bob, hx):
    for dy in (9.6, 11, 12.4):
        w = c.mask()
        c.line(w, [(OX + 7.6 + hx, OY + dy + bob), (OX + 3.4 + hx, OY + dy - 0.8 + bob)], 1)
        paint(img, w, (200, 200, 210))


def _bandage(c, img, bob):
    for i in range(3):
        wrap = c.mask()
        c.line(wrap, [(OX + 32.4 + i * 0.7, OY + 19.4 + bob + i * 1.2), (OX + 35.2 + i * 0.4, OY + 20.4 + bob + i * 1.2)], 1)
        paint(img, wrap, BAND[1])
    stain = c.mask()
    c.line(stain, [(OX + 33.4, OY + 21 + bob), (OX + 34.4, OY + 22 + bob)], 1)
    paint(img, stain, (170, 44, 52))


def _scar(c, img, bob, hx):
    line = c.mask()
    c.line(line, [(OX + 10.4 + hx, OY + 6.6 + bob), (OX + 19.4 + hx, OY + 16 + bob)], 1)
    paint(img, line, SCAR)
    for i in range(3):
        stitch = c.mask()
        sx = OX + 11.6 + hx + i * 2.4
        sy = OY + 8 + bob + i * 2.4
        c.line(stitch, [(sx - 0.8, sy + 0.6), (sx + 0.6, sy - 0.8)], 1)
        paint(img, stitch, (206, 96, 100))


def _scar_side(c, img, bob, hx):
    line = c.mask()
    c.line(line, [(OX + 9.4 + hx, OY + 6 + bob), (OX + 16.4 + hx, OY + 13.6 + bob)], 1)
    paint(img, line, SCAR)


def _back_stripes(c, img, a, b, d, bob):
    for dx in range(-5, 6, 3):
        tick = c.mask()
        c.line(tick, [(OX + 17 + dx, OY + 19.4), (OX + 17 + dx, OY + 22.6)], 1)
        paint(img, inter(tick, a), STRIPE[2])
    for dx in range(-4, 5, 4):
        tick_b = c.mask()
        c.line(tick_b, [(OX + 17 + dx, OY + 23), (OX + 17 + dx, OY + 26.6)], 1)
        paint(img, inter(tick_b, b), STRIPE[2])
    for dx in range(-5, 6, 5):
        tick_d = c.mask()
        c.line(tick_d, [(OX + 17 + dx, OY + 26.6), (OX + 17 + dx, OY + 30)], 1)
        paint(img, inter(tick_d, d), STRIPE[2])


def _fleas(c, img, bob):
    for x, y in [(8.6, 16), (22.6, 7), (31.6, 27), (13, 29.6)]:
        px(img, int(round((OX + x) * c.k)), int(round((OY + y + bob) * c.k)), BLACK)
        px(img, int(round((OX + x + 1) * c.k)), int(round((OY + y - 1 + bob) * c.k)), BLACK)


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
