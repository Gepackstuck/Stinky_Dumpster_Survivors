"""Дворник Палыч: кепка, огромные седые усы с мусором, оранжевый жилет со светоотражающими полосами,
мышь из кармана, глаз-крышка от бутылки, метла из позвоночника и волос, жижа на ступнях. Босой.
frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, blob, inter, minus, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11
FOOT = 51

VEST = ramp3((255, 164, 64), (236, 116, 20), (154, 58, 6))
SHIRT = ramp3((146, 134, 116), (112, 102, 86), (66, 60, 50))
PANTS = ramp3((100, 100, 114), (74, 74, 88), (44, 44, 56))
SKIN = ramp3((244, 200, 162), (216, 168, 130), (150, 104, 74))
STACHE = ramp3((242, 242, 246), (206, 206, 214), (146, 146, 158))
CAP = ramp3((132, 138, 158), (96, 102, 122), (52, 56, 74))
SPINE = ramp3((240, 232, 206), (202, 190, 154), (138, 124, 94))
STRAW = ramp3((214, 182, 126), (168, 132, 80), (104, 78, 44))
STRIPE = (222, 244, 176)
SLUDGE = (108, 68, 28)
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 30 - ll), (OX + 16, OY + 30 - ll), (OX + 15.5, OY + 37 - ll), (OX + 11.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 19, OY + 30 - lr), (OX + 24, OY + 30 - lr), (OX + 23.5, OY + 37 - lr), (OX + 19.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 15.5, OY + 38 - ll), (OX + 15.5, OY + 40 - ll), (OX + 10.5, OY + 40 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 20.5, OY + 37 - lr), (OX + 23.5, OY + 37 - lr), (OX + 24.5, OY + 38 - lr), (OX + 24.5, OY + 40 - lr), (OX + 19.5, OY + 40 - lr), (OX + 19.5, OY + 38 - lr)])
    hips = c.mask()
    c.rect(hips, OX + 8, OY + 29, OX + 26, OY + 33)
    shirt = c.mask()
    c.poly(shirt, [(OX + 8, OY + 17), (OX + 26, OY + 17), (OX + 27, OY + 31), (OX + 7, OY + 31)])
    collar = c.mask()
    c.poly(collar, [(OX + 13, OY + 17), (OX + 17, OY + 21), (OX + 14, OY + 21)])
    c.poly(collar, [(OX + 22, OY + 17), (OX + 18, OY + 21), (OX + 21, OY + 21)])
    vest_l = c.mask()
    c.poly(vest_l, [(OX + 7, OY + 17), (OX + 14, OY + 17), (OX + 13, OY + 32), (OX + 5, OY + 32)])
    vest_r = c.mask()
    c.poly(vest_r, [(OX + 29, OY + 17), (OX + 21, OY + 17), (OX + 21, OY + 32), (OX + 29, OY + 32)])
    arms = c.mask()
    c.line(arms, [(OX + 8, OY + 19), (OX + 3, OY + 28)], 4)
    c.line(arms, [(OX + 26, OY + 19), (OX + 32, OY + 25)], 4)
    hand_l = c.mask()
    c.blob(hand_l, OX + 2, OY + 29, 2.0, 2.0, 61, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 33, OY + 26, 2.0, 2.0, 62, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 6.6, 7.0, 63, 0.7, 14)
    ears = c.mask()
    c.blob(ears, OX + 10 + hx, OY + 13.5 + bob, 1.8, 2.2, 64, 0.2, 8)
    c.blob(ears, OX + 24 + hx, OY + 13.5 + bob, 1.8, 2.2, 65, 0.2, 8)
    hair = c.mask()
    c.blob(hair, OX + 9.5 + hx, OY + 12.5 + bob, 1.4, 2.6, 66, 0.4, 8)
    c.blob(hair, OX + 24.5 + hx, OY + 12.5 + bob, 1.4, 2.6, 67, 0.4, 8)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 5.2 + bob, 7.0, 4.0, 68, 0.7, 14)
    band = c.mask()
    c.rect(band, OX + 9.4 + hx, OY + 8 + bob, OX + 24.6 + hx, OY + 9.2 + bob)
    visor = c.mask()
    c.poly(visor, [(OX + 8 + hx, OY + 9.2 + bob), (OX + 26 + hx, OY + 9.2 + bob), (OX + 25 + hx, OY + 10.6 + bob), (OX + 9 + hx, OY + 10.6 + bob)])
    stache = c.mask()
    c.blob(stache, OX + 13 + hx, OY + 18.5 + bob, 3.8, 2.2, 69, 0.8, 14)
    c.blob(stache, OX + 21 + hx, OY + 18.5 + bob, 3.8, 2.2, 70, 0.8, 14)
    c.poly(stache, [(OX + 9 + hx, OY + 18.2 + bob), (OX + 11 + hx, OY + 16.4 + bob), (OX + 12 + hx, OY + 20 + bob), (OX + 10 + hx, OY + 22.4 + bob), (OX + 8 + hx, OY + 20 + bob)])
    c.poly(stache, [(OX + 25 + hx, OY + 18.2 + bob), (OX + 23 + hx, OY + 16.4 + bob), (OX + 22 + hx, OY + 20 + bob), (OX + 24 + hx, OY + 22.4 + bob), (OX + 26 + hx, OY + 20 + bob)])
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 15.2 + bob, 2.6, 2.4, 71, 0.3, 8)
    cap_eye = c.mask()
    c.blob(cap_eye, OX + 13 + hx, OY + 12.6 + bob, 2.9, 2.9, 72, 0.2, 12)
    rat = c.mask()
    c.blob(rat, OX + 23.5, OY + 25.5, 2.8, 2.6, 73, 0.5, 10)
    c.blob(rat, OX + 21.9, OY + 23.7, 1.2, 1.5, 74, 0.3, 8)
    c.blob(rat, OX + 25.1, OY + 23.7, 1.2, 1.5, 75, 0.3, 8)
    spine = c.mask()
    c.line(spine, [(OX + 34, OY + 3), (OX + 33, OY + 32)], 3)
    broom = c.mask()
    for i in range(9):
        top_x = OX + 28.5 + i * 0.9
        bot_x = OX + 26.5 + i * 1.25
        ln = 8 + (i % 3)
        c.line(broom, [(top_x, OY + 30), (bot_x, OY + 30 + ln)], 2)
    parts = [(legs, PANTS), (feet, SKIN), (hips, PANTS), (shirt, SHIRT), (collar, SHIRT), (vest_l, VEST), (vest_r, VEST), (arms, SKIN), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ears, SKIN), (hair, STACHE), (cap, CAP), (band, CAP), (visor, CAP), (stache, STACHE), (nose, SKIN), (rat, STACHE), (spine, SPINE), (broom, STRAW)]
    body = union(legs, feet, hips, shirt, collar, vest_l, vest_r, arms, hand_l, hand_r, head, ears, hair, cap, band, visor, stache, nose, cap_eye, rat, spine, broom)
    items = [(cap_eye, CAP[1]), (nose, (210, 122, 96)), (rat, STACHE[1])]
    eyes = [(OX + 21 + hx, OY + 12.6 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(36), SHIRT[1])
    _stripes_front(c, img, vest_l, vest_r)
    _cap_eye(c, img, bob, hx)
    _rat(c, img)
    _bristles(c, img)
    _garbage(c, img, stache, bob, hx)
    _mouth(c, img, bob, hx, mouth)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _sludge(c, img, feet)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 30 - ll), (OX + 16, OY + 30 - ll), (OX + 15.5, OY + 37 - ll), (OX + 11.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 19, OY + 30 - lr), (OX + 24, OY + 30 - lr), (OX + 23.5, OY + 37 - lr), (OX + 19.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 15.5, OY + 38 - ll), (OX + 15.5, OY + 40 - ll), (OX + 10.5, OY + 40 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 20.5, OY + 37 - lr), (OX + 23.5, OY + 37 - lr), (OX + 24.5, OY + 38 - lr), (OX + 24.5, OY + 40 - lr), (OX + 19.5, OY + 40 - lr), (OX + 19.5, OY + 38 - lr)])
    hips = c.mask()
    c.rect(hips, OX + 8, OY + 29, OX + 26, OY + 33)
    shirt = c.mask()
    c.poly(shirt, [(OX + 8, OY + 16), (OX + 26, OY + 16), (OX + 27, OY + 31), (OX + 7, OY + 31)])
    vest = c.mask()
    c.poly(vest, [(OX + 6, OY + 17), (OX + 28, OY + 17), (OX + 29, OY + 32), (OX + 5, OY + 32)])
    arms = c.mask()
    c.line(arms, [(OX + 8, OY + 19), (OX + 3, OY + 28)], 4)
    c.line(arms, [(OX + 26, OY + 19), (OX + 32, OY + 26)], 4)
    hand_l = c.mask()
    c.blob(hand_l, OX + 2, OY + 29, 2.0, 2.0, 61, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 33, OY + 27, 2.0, 2.0, 62, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 6.6, 7.0, 63, 0.7, 14)
    ears = c.mask()
    c.blob(ears, OX + 10 + hx, OY + 13.5 + bob, 1.8, 2.2, 64, 0.2, 8)
    c.blob(ears, OX + 24 + hx, OY + 13.5 + bob, 1.8, 2.2, 65, 0.2, 8)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 13.5 + bob, 6.4, 5.4, 66, 0.6, 12)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 5.4 + bob, 7.0, 4.0, 68, 0.7, 14)
    band = c.mask()
    c.rect(band, OX + 9.6 + hx, OY + 8.2 + bob, OX + 24.4 + hx, OY + 9.4 + bob)
    stache = c.mask()
    c.blob(stache, OX + 8.5 + hx, OY + 18.5 + bob, 2.2, 2.2, 69, 0.6, 10)
    c.blob(stache, OX + 25.5 + hx, OY + 18.5 + bob, 2.2, 2.2, 70, 0.6, 10)
    spine = c.mask()
    c.line(spine, [(OX + 34, OY + 3), (OX + 33, OY + 32)], 3)
    broom = c.mask()
    for i in range(9):
        top_x = OX + 28.5 + i * 0.9
        bot_x = OX + 26.5 + i * 1.25
        ln = 8 + (i % 3)
        c.line(broom, [(top_x, OY + 30), (bot_x, OY + 30 + ln)], 2)
    parts = [(legs, PANTS), (feet, SKIN), (hips, PANTS), (shirt, SHIRT), (vest, VEST), (arms, SKIN), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ears, SKIN), (hair, STACHE), (cap, CAP), (band, CAP), (stache, STACHE), (spine, SPINE), (broom, STRAW)]
    body = union(legs, feet, hips, shirt, vest, arms, hand_l, hand_r, head, ears, hair, cap, band, stache, spine, broom)
    img = render(c, body, parts, RIM, [], [], random.Random(34), SHIRT[1])
    _stripes_back(c, img, vest)
    _bristles(c, img)
    _garbage(c, img, stache, bob, hx)
    _sludge(c, img, feet)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 13, OY + 30 - la), (OX + 18, OY + 30 - la), (OX + 18 + sa, OY + 37 - la), (OX + 13 + sa, OY + 37 - la)])
    c.poly(leg_a, [(OX + 13 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 10 + sa, OY + 40 - la), (OX + 10 + sa, OY + 38 - la), (OX + 11 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 13, OY + 30 - lb), (OX + 18, OY + 30 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 13 + sb, OY + 37 - lb)])
    c.poly(leg_b, [(OX + 13 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 40 - lb), (OX + 10 + sb, OY + 40 - lb), (OX + 10 + sb, OY + 38 - lb), (OX + 11 + sb, OY + 37 - lb)])
    hips = c.mask()
    c.rect(hips, OX + 8, OY + 29, OX + 26, OY + 33)
    shirt = c.mask()
    c.poly(shirt, [(OX + 9, OY + 17), (OX + 26, OY + 17), (OX + 27, OY + 31), (OX + 8, OY + 31)])
    vest = c.mask()
    c.poly(vest, [(OX + 8, OY + 17), (OX + 26, OY + 17), (OX + 27, OY + 32), (OX + 7, OY + 32)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 18, OY + 20), (OX + 18 - arm, OY + 29)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 17, OY + 20), (OX + 24 + arm, OY + 26)], 4)
    hand = c.mask()
    c.blob(hand, OX + 25 + arm, OY + 27, 2.0, 2.0, 60, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 16 + hx, OY + 12 + bob, 6.4, 6.8, 63, 0.7, 14)
    nose = c.mask()
    c.blob(nose, OX + 9 + hx, OY + 15.2 + bob, 2.4, 2.2, 71, 0.3, 8)
    ear = c.mask()
    c.blob(ear, OX + 21 + hx, OY + 13.5 + bob, 1.8, 2.2, 64, 0.2, 8)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 5.4 + bob, 7.2, 4.0, 68, 0.7, 14)
    visor = c.mask()
    c.poly(visor, [(OX + 6 + hx, OY + 9.2 + bob), (OX + 18 + hx, OY + 9.2 + bob), (OX + 17 + hx, OY + 10.6 + bob), (OX + 5 + hx, OY + 10.6 + bob)])
    stache = c.mask()
    c.blob(stache, OX + 12 + hx, OY + 18.5 + bob, 5.0, 2.4, 69, 0.8, 14)
    c.poly(stache, [(OX + 8 + hx, OY + 18.2 + bob), (OX + 10 + hx, OY + 16.4 + bob), (OX + 11 + hx, OY + 20 + bob), (OX + 9 + hx, OY + 22.4 + bob), (OX + 7 + hx, OY + 20 + bob)])
    cap_eye = c.mask()
    c.blob(cap_eye, OX + 12 + hx, OY + 12.6 + bob, 2.9, 2.9, 72, 0.2, 12)
    spine = c.mask()
    c.line(spine, [(OX + 31, OY + 3), (OX + 32, OY + 32)], 3)
    broom = c.mask()
    for i in range(9):
        top_x = OX + 28.0 + i * 0.85
        bot_x = OX + 25.6 + i * 1.2
        ln = 8 + (i % 3)
        c.line(broom, [(top_x, OY + 30), (bot_x, OY + 30 + ln)], 2)
    parts = [(leg_a, PANTS), (leg_b, PANTS), (hips, PANTS), (shirt, SHIRT), (vest, VEST), (arm_far, SKIN), (arm_near, SKIN), (hand, SKIN), (head, SKIN), (nose, SKIN), (ear, SKIN), (cap, CAP), (visor, CAP), (stache, STACHE), (spine, SPINE), (broom, STRAW)]
    body = union(leg_a, leg_b, hips, shirt, vest, arm_far, arm_near, hand, head, nose, ear, cap, visor, stache, cap_eye, spine, broom)
    items = [(cap_eye, CAP[1]), (nose, (210, 122, 96))]
    img = render(c, body, parts, RIM, [], items, random.Random(30), SHIRT[1])
    _stripes_side(c, img, vest)
    _cap_eye(c, img, bob, hx)
    _bristles(c, img)
    _garbage(c, img, stache, bob, hx)
    _mouth_side(c, img, bob, hx, mouth)
    _sludge(c, img, leg_a)
    return img


def _stripes_front(c, img, vest_l, vest_r):
    for y in (OY + 23, OY + 28):
        band = c.mask()
        c.rect(band, OX + 4, y, OX + 30, y + 1)
        paint(img, inter(band, vest_l), STRIPE)
        paint(img, inter(band, vest_r), STRIPE)
    for x in (OX + 9, OX + 25):
        v = c.mask()
        c.rect(v, x, OY + 18, x + 1, OY + 22)
        paint(img, inter(v, vest_l), STRIPE)
        paint(img, inter(v, vest_r), STRIPE)


def _stripes_back(c, img, vest):
    for y in (OY + 22, OY + 28):
        band = c.mask()
        c.rect(band, OX + 5, y, OX + 29, y + 1)
        paint(img, inter(band, vest), STRIPE)
    for x in (OX + 12, OX + 22):
        v = c.mask()
        c.rect(v, x, OY + 17, x + 1, OY + 32)
        paint(img, inter(v, vest), STRIPE)


def _stripes_side(c, img, vest):
    for y in (OY + 23, OY + 28):
        band = c.mask()
        c.rect(band, OX + 7, y, OX + 28, y + 1)
        paint(img, inter(band, vest), STRIPE)
    v = c.mask()
    c.rect(v, OX + 20, OY + 17, OX + 21, OY + 32)
    paint(img, inter(v, vest), STRIPE)


def _cap_eye(c, img, bob, hx):
    rim = c.mask()
    c.blob(rim, OX + 13 + hx, OY + 12.6 + bob, 3.2, 3.2, 81, 0.2, 12)
    paint(img, rim, CAP[2])
    top = c.mask()
    c.blob(top, OX + 13 + hx, OY + 12.6 + bob, 2.2, 2.2, 82, 0.2, 10)
    paint(img, top, CAP[0])
    for i in range(6):
        a = math.tau * i / 6
        ridge = c.mask()
        c.line(ridge, [(OX + 13 + hx + math.cos(a) * 1.4, OY + 12.6 + bob + math.sin(a) * 1.4), (OX + 13 + hx + math.cos(a) * 2.8, OY + 12.6 + bob + math.sin(a) * 2.8)], 1)
        paint(img, ridge, CAP[2])
    px(img, int((OX + 13 + hx) * c.k), int((OY + 12.6 + bob) * c.k), (60, 40, 20))


def _rat(c, img):
    pocket = c.mask()
    c.rect(pocket, OX + 20, OY + 27, OX + 27, OY + 30)
    paint(img, pocket, VEST[2])
    flap = c.mask()
    c.rect(flap, OX + 20, OY + 27, OX + 27, OY + 27)
    paint(img, flap, STRIPE)
    head = c.mask()
    c.blob(head, OX + 23.5, OY + 25.5, 2.8, 2.6, 83, 0.3, 10)
    paint(img, head, STACHE[2])
    for ex in (OX + 22, OX + 25):
        ear = c.mask()
        c.blob(ear, ex, OY + 23.6, 1.2, 1.5, 84, 0.2, 8)
        paint(img, ear, STACHE[2])
        inner = c.mask()
        c.blob(inner, ex, OY + 23.7, 0.6, 0.8, 85, 0.2, 6)
        paint(img, inner, (222, 142, 150))
    eye = c.mask()
    c.rect(eye, OX + 22, OY + 25, OX + 22, OY + 25)
    paint(img, eye, BLACK)
    eye2 = c.mask()
    c.rect(eye2, OX + 25, OY + 25, OX + 25, OY + 25)
    paint(img, eye2, BLACK)
    nose = c.mask()
    c.blob(nose, OX + 23.5, OY + 27, 0.9, 0.8, 86, 0.2, 6)
    paint(img, nose, (222, 142, 150))
    for dx in (-2, 2):
        wh = c.mask()
        c.line(wh, [(OX + 24, OY + 27), (OX + 24 + dx, OY + 29)], 1)
        paint(img, wh, STACHE[2])


def _bristles(c, img):
    for dx in range(1, 11, 2):
        br = c.mask()
        c.line(br, [(OX + 26 + dx, OY + 32), (OX + 25 + dx * 1.2, OY + 39)], 1)
        paint(img, br, STRAW[2])
    for dy in range(3, 30, 3):
        v = c.mask()
        c.line(v, [(OX + 32, OY + dy), (OX + 35, OY + dy)], 1)
        paint(img, v, SPINE[2])


def _garbage(c, img, stache, bob, hx):
    for cx, cy, r, col, seed in [(OX + 10, OY + 18, 1.2, SPINE[2], 84), (OX + 24, OY + 18.5, 1.1, CAP[2], 85), (OX + 11, OY + 20, 0.9, STRIPE, 86)]:
        bit = c.mask()
        c.blob(bit, cx + hx, cy + bob, r, r, seed, 0.4, 6)
        paint(img, inter(bit, stache), col)
    peel = c.mask()
    c.line(peel, [(OX + 24 + hx, OY + 20 + bob), (OX + 26 + hx, OY + 22 + bob)], 1)
    paint(img, inter(peel, stache), STRAW[2])


def _mouth(c, img, bob, hx, mouth):
    mth = c.mask()
    c.rect(mth, OX + 14 + hx, OY + 19 + bob, OX + 20 + hx, OY + 20 + mouth + bob)
    paint(img, mth, BLACK)
    for dx in (1, 3, 5):
        tooth = c.mask()
        c.rect(tooth, OX + 14 + hx + dx, OY + 19 + bob, OX + 14 + hx + dx, OY + 20 + bob)
        paint(img, tooth, STRAW[0])
    dr = c.mask()
    c.rect(dr, OX + 16 + hx, OY + 20 + bob, OX + 17 + hx, OY + 23 + bob)
    paint(img, dr, (150, 12, 34))


def _mouth_side(c, img, bob, hx, mouth):
    mth = c.mask()
    c.rect(mth, OX + 7 + hx, OY + 19 + bob, OX + 11 + hx, OY + 20 + mouth + bob)
    paint(img, mth, BLACK)
    for dx in (0, 2):
        tooth = c.mask()
        c.rect(tooth, OX + 7 + hx + dx, OY + 19 + bob, OX + 7 + hx + dx, OY + 20 + bob)
        paint(img, tooth, STRAW[0])


def _sludge(c, img, feet):
    mud = c.mask()
    c.blob(mud, OX + 13, OY + 40, 6.0, 1.8, 87, 0.6, 12)
    paint(img, inter(mud, feet), SLUDGE)
    for dx, dx2, ln in ((0, 0, 3), (5, 1, 2), (10, -1, 2)):
        drip = c.mask()
        c.rect(drip, OX + 10 + dx, OY + 39, OX + 11 + dx, OY + 39 + ln)
        paint(img, drip, SLUDGE)
        drip2 = c.mask()
        c.rect(drip2, OX + 10 + dx + dx2, OY + 39 + ln, OX + 11 + dx + dx2, OY + 40 + ln)
        paint(img, drip2, SLUDGE)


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
