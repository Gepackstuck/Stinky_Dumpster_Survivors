"""Дядя Витя: пузатый алкаш в грязной майке, лысый с седыми клочьями, сизый нос, печень в дыре в боку
на манер сумочки, блевотина на майке, сигарета за ухом, бутылка из кармана штанов. Босой.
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

SHIRT = ramp3((234, 232, 220), (196, 194, 182), (142, 140, 134))
SKIN = ramp3((250, 196, 168), (228, 166, 138), (172, 108, 88))
PANTS = ramp3((60, 84, 190), (38, 58, 140), (22, 32, 84))
HAIR = ramp3((196, 196, 200), (160, 160, 166), (108, 108, 116))
NOSE = ramp3((236, 138, 178), (198, 82, 138), (128, 44, 92))
BOTTLE = ramp3((186, 242, 250), (96, 202, 220), (36, 116, 146))
LIVER = ramp3((168, 74, 64), (126, 46, 42), (74, 24, 24))
VOMIT = ramp3((156, 222, 66), (104, 182, 32), (52, 112, 18))
CIG = (242, 242, 232)
EMBER = (255, 140, 30)
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 10, OY + 33 - ll), (OX + 16, OY + 33 - ll), (OX + 15.5, OY + 38 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(legs, [(OX + 19, OY + 33 - lr), (OX + 25, OY + 33 - lr), (OX + 24.5, OY + 38 - lr), (OX + 19.5, OY + 38 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 10.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 15.5, OY + 38 - ll), (OX + 15.5, OY + 40 - ll), (OX + 9.5, OY + 40 - ll), (OX + 9.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 24.5, OY + 37 - lr), (OX + 20.5, OY + 37 - lr), (OX + 19.5, OY + 38 - lr), (OX + 19.5, OY + 40 - lr), (OX + 25.5, OY + 40 - lr), (OX + 25.5, OY + 38 - lr)])
    hips = c.mask()
    c.rect(hips, OX + 8, OY + 30, OX + 26, OY + 35)
    chest = c.mask()
    c.poly(chest, [(OX + 10, OY + 16), (OX + 24, OY + 16), (OX + 27, OY + 22), (OX + 7, OY + 22)])
    belly = c.mask()
    c.blob(belly, OX + 17, OY + 25, 13.0, 9.0, 61, 0.7, 16)
    shirt = union(chest, belly)
    arm_l = c.mask()
    c.line(arm_l, [(OX + 9, OY + 18), (OX + 4, OY + 22)], 5)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 25, OY + 18), (OX + 31, OY + 27)], 5)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4, OY + 22, 2.2, 2.2, 62, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 32, OY + 28, 2.2, 2.2, 63, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 10 + bob, 6.6, 6.2, 64, 0.7, 14)
    ears = c.mask()
    c.blob(ears, OX + 10 + hx, OY + 11 + bob, 1.9, 2.2, 65, 0.2, 8)
    c.blob(ears, OX + 24 + hx, OY + 11 + bob, 1.9, 2.2, 66, 0.2, 8)
    hair = c.mask()
    c.blob(hair, OX + 9.4 + hx, OY + 10 + bob, 1.6, 3.0, 67, 0.4, 8)
    c.blob(hair, OX + 24.6 + hx, OY + 10 + bob, 1.6, 3.0, 68, 0.4, 8)
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 11.5 + bob, 2.7, 2.5, 70, 0.4, 10)
    liver = c.mask()
    c.blob(liver, OX + 4, OY + 27, 4.4, 3.4, 71, 0.7, 12)
    c.blob(liver, OX + 2.6, OY + 29, 2.8, 2.6, 72, 0.6, 10)
    vein = c.mask()
    c.line(vein, [(OX + 5, OY + 24), (OX + 4, OY + 21)], 1)
    bottle = c.mask()
    c.poly(bottle, [(OX + 27, OY + 28), (OX + 31, OY + 28), (OX + 31, OY + 35), (OX + 27, OY + 35)])
    c.poly(bottle, [(OX + 27.5, OY + 29), (OX + 30.5, OY + 29), (OX + 30, OY + 25), (OX + 28, OY + 25)])
    c.rect(bottle, OX + 28.4, OY + 24, OX + 29.6, OY + 26)
    cig = c.mask()
    c.line(cig, [(OX + 23 + hx, OY + 7 + bob), (OX + 26 + hx, OY + 3 + bob)], 1)
    parts = [(legs, PANTS), (feet, SKIN), (hips, PANTS), (shirt, SHIRT), (arm_l, SKIN), (arm_r, SKIN), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ears, SKIN), (hair, HAIR), (nose, NOSE), (liver, LIVER), (bottle, BOTTLE)]
    body = union(legs, feet, hips, shirt, arm_l, arm_r, hand_l, hand_r, head, ears, hair, nose, liver, vein, bottle, cig)
    items = [(nose, NOSE[1]), (liver, LIVER[1]), (bottle, BOTTLE[1]), (cig, CIG)]
    eyes = [(OX + 13 + hx, OY + 9.5 + bob, 2, 1, 1 + look, 0), (OX + 21 + hx, OY + 9 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(78), SHIRT[1])
    _belly(c, img, belly, bob)
    _sweat(c, img, shirt)
    _vomit(c, img, shirt)
    _hole(c, img, shirt)
    _liver_veins(c, img, liver, 0, 0)
    _bottle(c, img, bottle, 0)
    _cig(c, img, bob, hx, 0)
    _stubble(c, img, head, bob, hx)
    _bags(c, img, bob, hx)
    _mouth(c, img, bob, hx, mouth)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 10, OY + 33 - ll), (OX + 16, OY + 33 - ll), (OX + 15.5, OY + 38 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(legs, [(OX + 19, OY + 33 - lr), (OX + 25, OY + 33 - lr), (OX + 24.5, OY + 38 - lr), (OX + 19.5, OY + 38 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 10.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 15.5, OY + 38 - ll), (OX + 15.5, OY + 40 - ll), (OX + 9.5, OY + 40 - ll), (OX + 9.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 24.5, OY + 37 - lr), (OX + 20.5, OY + 37 - lr), (OX + 19.5, OY + 38 - lr), (OX + 19.5, OY + 40 - lr), (OX + 25.5, OY + 40 - lr), (OX + 25.5, OY + 38 - lr)])
    hips = c.mask()
    c.rect(hips, OX + 8, OY + 30, OX + 26, OY + 35)
    back = c.mask()
    c.poly(back, [(OX + 9, OY + 15), (OX + 25, OY + 15), (OX + 29, OY + 25), (OX + 27, OY + 33), (OX + 7, OY + 33), (OX + 5, OY + 25)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 9, OY + 18), (OX + 4, OY + 24)], 5)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 25, OY + 18), (OX + 31, OY + 27)], 5)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4, OY + 25, 2.2, 2.2, 62, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 32, OY + 28, 2.2, 2.2, 63, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 10 + bob, 6.6, 6.2, 64, 0.7, 14)
    ears = c.mask()
    c.blob(ears, OX + 10 + hx, OY + 11 + bob, 1.9, 2.2, 65, 0.2, 8)
    c.blob(ears, OX + 24 + hx, OY + 11 + bob, 1.9, 2.2, 66, 0.2, 8)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 11 + bob, 6.5, 5.0, 67, 0.6, 12)
    crown = c.mask()
    c.blob(crown, OX + 17 + hx, OY + 7 + bob, 3.8, 2.6, 68, 0.4, 10)
    liver = c.mask()
    c.blob(liver, OX + 30, OY + 27, 3.6, 3.0, 71, 0.7, 12)
    vein = c.mask()
    c.line(vein, [(OX + 30, OY + 24), (OX + 31, OY + 21)], 1)
    bottle = c.mask()
    c.poly(bottle, [(OX + 4, OY + 28), (OX + 8, OY + 28), (OX + 8, OY + 35), (OX + 4, OY + 35)])
    c.rect(bottle, OX + 5, OY + 24, OX + 7, OY + 28)
    cig = c.mask()
    c.line(cig, [(OX + 23 + hx, OY + 7 + bob), (OX + 26 + hx, OY + 3 + bob)], 1)
    parts = [(legs, PANTS), (feet, SKIN), (hips, PANTS), (back, SHIRT), (arm_l, SKIN), (arm_r, SKIN), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ears, SKIN), (hair, HAIR), (crown, SKIN), (liver, LIVER), (bottle, BOTTLE)]
    body = union(legs, feet, hips, back, arm_l, arm_r, hand_l, hand_r, head, ears, hair, crown, liver, vein, bottle, cig)
    items = [(liver, LIVER[1]), (bottle, BOTTLE[1]), (cig, CIG)]
    img = render(c, body, parts, RIM, [], items, random.Random(56), SHIRT[1])
    _sweat(c, img, back)
    _liver_veins(c, img, liver, 26, 0)
    _bottle(c, img, bottle, -23)
    _cig(c, img, bob, hx, 0)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 12, OY + 33 - la), (OX + 18, OY + 33 - la), (OX + 18 + sa, OY + 38 - la), (OX + 14 + sa, OY + 38 - la)])
    c.poly(leg_a, [(OX + 14 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la), (OX + 12 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 12, OY + 33 - lb), (OX + 18, OY + 33 - lb), (OX + 18 + sb, OY + 38 - lb), (OX + 14 + sb, OY + 38 - lb)])
    c.poly(leg_b, [(OX + 14 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb), (OX + 12 + sb, OY + 37 - lb)])
    hips = c.mask()
    c.rect(hips, OX + 9, OY + 30, OX + 27, OY + 35)
    belly = c.mask()
    c.blob(belly, OX + 15, OY + 24, 12.5, 9.0, 61, 0.7, 16)
    shirt = belly
    arm_far = c.mask()
    c.line(arm_far, [(OX + 19, OY + 18), (OX + 21, OY + 27)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 16, OY + 18), (OX + 10 + arm, OY + 26)], 5)
    hand = c.mask()
    c.blob(hand, OX + 9 + arm, OY + 27, 2.2, 2.2, 62, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 16 + hx, OY + 10 + bob, 6.4, 6.2, 64, 0.7, 14)
    nose = c.mask()
    c.blob(nose, OX + 8.5 + hx, OY + 11.8 + bob, 2.7, 2.5, 70, 0.4, 10)
    ear = c.mask()
    c.blob(ear, OX + 21 + hx, OY + 11 + bob, 1.9, 2.2, 65, 0.2, 8)
    hair = c.mask()
    c.blob(hair, OX + 20 + hx, OY + 7.5 + bob, 3.6, 2.8, 67, 0.6, 10)
    c.blob(hair, OX + 9 + hx, OY + 8 + bob, 1.4, 2.4, 68, 0.4, 8)
    liver = c.mask()
    c.blob(liver, OX + 8, OY + 30, 4.0, 3.2, 71, 0.7, 12)
    vein = c.mask()
    c.line(vein, [(OX + 9, OY + 27), (OX + 10, OY + 24)], 1)
    bottle = c.mask()
    c.poly(bottle, [(OX + 25, OY + 28), (OX + 29, OY + 28), (OX + 29, OY + 35), (OX + 25, OY + 35)])
    c.rect(bottle, OX + 26, OY + 24, OX + 28, OY + 28)
    cig = c.mask()
    c.line(cig, [(OX + 20 + hx, OY + 7 + bob), (OX + 24 + hx, OY + 3 + bob)], 1)
    parts = [(leg_a, PANTS), (leg_b, PANTS), (hips, PANTS), (shirt, SHIRT), (arm_far, SKIN), (arm_near, SKIN), (hand, SKIN), (head, SKIN), (nose, NOSE), (ear, SKIN), (hair, HAIR), (liver, LIVER), (bottle, BOTTLE)]
    body = union(leg_a, leg_b, hips, shirt, arm_far, arm_near, hand, head, nose, ear, hair, liver, vein, bottle, cig)
    items = [(nose, NOSE[1]), (liver, LIVER[1]), (bottle, BOTTLE[1]), (cig, CIG)]
    img = render(c, body, parts, RIM, [], items, random.Random(87), SHIRT[1])
    _sweat(c, img, shirt)
    _vomit_side(c, img, shirt)
    _hole_side(c, img, shirt)
    _liver_veins(c, img, liver, 4, 3)
    _bottle(c, img, bottle, -2)
    _cig(c, img, bob, hx, -3)
    _stubble(c, img, head, bob, hx)
    _mouth_side(c, img, bob, hx, mouth)
    return img


def _belly(c, img, belly, bob):
    for cx, cy, rx, ry, seed in [(OX + 11, OY + 27, 2.4, 1.6, 81), (OX + 15, OY + 30, 3.0, 1.4, 82), (OX + 21, OY + 27, 2.2, 1.5, 83), (OX + 17, OY + 32, 2.6, 1.2, 84)]:
        curl = c.mask()
        c.blob(curl, cx, cy, rx, ry, seed, 0.7, 10)
        paint(img, inter(curl, belly), HAIR[2])
    navel = c.mask()
    c.blob(navel, OX + 17, OY + 30, 1.2, 1.0, 85, 0.2, 8)
    paint(img, inter(navel, belly), (120, 104, 96))
    px(img, int((OX + 17) * c.k), int((OY + 30) * c.k), (72, 60, 56))
    waist = c.mask()
    c.rect(waist, OX + 8, OY + 34, OX + 26, OY + 35)
    paint(img, waist, PANTS[2])


def _sweat(c, img, back):
    for cx, cy, rx, ry, seed in [(OX + 12, OY + 21, 3.4, 4.0, 86), (OX + 24, OY + 23, 2.6, 3.2, 87)]:
        st = c.mask()
        c.blob(st, cx, cy, rx, ry, seed, 0.7, 12)
        paint(img, inter(st, back), (176, 168, 134))
        st2 = c.mask()
        c.blob(st2, cx + 1, cy + 2, rx * 0.4, ry * 0.4, seed + 10, 0.5, 8)
        paint(img, inter(st2, back), (142, 132, 100))


def _vomit(c, img, shirt):
    for cx, cy, rx, ry, seed in [(OX + 14, OY + 18, 3.2, 2.0, 91), (OX + 16, OY + 21, 2.4, 3.0, 92), (OX + 20, OY + 19, 1.8, 1.6, 93)]:
        chunk = c.mask()
        c.blob(chunk, cx, cy, rx, ry, seed, 0.8, 12)
        paint(img, inter(chunk, shirt), VOMIT[1])
        top = c.mask()
        c.blob(top, cx - 0.5, cy - 0.5, rx * 0.55, ry * 0.55, seed + 10, 0.5, 8)
        paint(img, inter(top, shirt), VOMIT[0])
    for dx, top, ln in ((0, OY + 21, 4), (3, OY + 22, 3), (-2, OY + 20, 2)):
        drip = c.mask()
        c.rect(drip, OX + 14 + dx, top, OX + 15 + dx, top + ln)
        paint(img, inter(drip, shirt), VOMIT[2])
    blob_px = [(OX + 13, OY + 20), (OX + 18, OY + 23), (OX + 15, OY + 24)]
    for x, y in blob_px:
        px(img, int(x * c.k), int(y * c.k), VOMIT[2])


def _vomit_side(c, img, shirt):
    for cx, cy, rx, ry, seed in [(OX + 12, OY + 19, 3.0, 2.2, 91), (OX + 13, OY + 23, 2.2, 2.6, 92)]:
        chunk = c.mask()
        c.blob(chunk, cx, cy, rx, ry, seed, 0.8, 12)
        paint(img, inter(chunk, shirt), VOMIT[1])
        top = c.mask()
        c.blob(top, cx - 0.5, cy - 0.5, rx * 0.55, ry * 0.55, seed + 10, 0.5, 8)
        paint(img, inter(top, shirt), VOMIT[0])
    drip = c.mask()
    c.rect(drip, OX + 12, OY + 23, OX + 13, OY + 28)
    paint(img, inter(drip, shirt), VOMIT[2])


def _hole(c, img, shirt):
    rim = c.mask()
    c.blob(rim, OX + 7, OY + 23, 3.0, 2.6, 94, 0.8, 12)
    paint(img, inter(rim, shirt), (94, 16, 22))
    inner = c.mask()
    c.blob(inner, OX + 7, OY + 23, 1.8, 1.6, 95, 0.5, 10)
    paint(img, inter(inner, shirt), (58, 6, 12))
    for dx in (0, 2):
        drip = c.mask()
        c.rect(drip, OX + 8 + dx, OY + 24, OX + 9 + dx, OY + 29)
        paint(img, drip, (140, 14, 26))


def _hole_side(c, img, shirt):
    rim = c.mask()
    c.blob(rim, OX + 9, OY + 29, 2.8, 2.4, 94, 0.8, 12)
    paint(img, inter(rim, shirt), (94, 16, 22))
    inner = c.mask()
    c.blob(inner, OX + 9, OY + 29, 1.6, 1.4, 95, 0.5, 10)
    paint(img, inter(inner, shirt), (58, 6, 12))


def _liver_veins(c, img, liver, dx, dy):
    for pts in ([(OX + 6 + dx, OY + 26 + dy), (OX + 5 + dx, OY + 28 + dy), (OX + 7 + dx, OY + 29 + dy)], [(OX + 3 + dx, OY + 28 + dy), (OX + 4 + dx, OY + 30 + dy)]):
        v = c.mask()
        c.line(v, pts, 1)
        paint(img, inter(v, liver), LIVER[2])
    shine = c.mask()
    c.blob(shine, OX + 3 + dx, OY + 27 + dy, 1.0, 1.2, 96, 0.2, 6)
    paint(img, inter(shine, liver), (196, 110, 96))


def _bottle(c, img, bottle, dx):
    shine = c.mask()
    c.line(shine, [(OX + 28 + dx, OY + 30), (OX + 28 + dx, OY + 34)], 1)
    paint(img, inter(shine, bottle), BOTTLE[0])
    level = c.mask()
    c.line(level, [(OX + 27 + dx, OY + 32), (OX + 31 + dx, OY + 32)], 1)
    paint(img, inter(level, bottle), BOTTLE[2])
    label = c.mask()
    c.rect(label, OX + 27 + dx, OY + 33, OX + 31 + dx, OY + 34)
    paint(img, inter(label, bottle), CIG)
    cap = c.mask()
    c.rect(cap, OX + 28 + dx, OY + 24, OX + 30 + dx, OY + 25)
    paint(img, inter(cap, bottle), (196, 196, 206))


def _cig(c, img, bob, hx, sx):
    px(img, int((OX + 26 + hx + sx) * c.k), int((OY + 3 + bob) * c.k), EMBER)
    px(img, int((OX + 26 + hx + sx) * c.k), int((OY + 2 + bob) * c.k), (255, 206, 110))
    for dx, dy in ((0, 0), (1, -1), (0, -2), (-1, -3)):
        px(img, int((OX + 27 + hx + sx + dx) * c.k), int((OY + 1 + bob + dy) * c.k), (196, 196, 194))


def _stubble(c, img, head, bob, hx):
    for dx, dy in ((-4, 14), (-2, 16), (1, 17), (4, 16), (-3, 15), (2, 14), (5, 14), (-1, 14), (-4, 16), (3, 17), (0, 18), (-2, 13)):
        dot = c.mask()
        c.blob(dot, OX + 17 + hx + dx, OY + dy + bob, 0.55, 0.55, 110 + dx + dy, 0.1, 6)
        paint(img, inter(dot, head), SKIN[2])


def _bags(c, img, bob, hx):
    for cx, cy, half in ((OX + 13, OY + 10.8, 1.8), (OX + 21, OY + 10.8, 2.2)):
        bag = c.mask()
        c.line(bag, [(cx + hx - half, cy + bob), (cx + hx + half, cy + bob)], 1)
        paint(img, bag, (132, 76, 82))


def _mouth(c, img, bob, hx, mouth):
    mth = c.mask()
    c.rect(mth, OX + 14 + hx, OY + 14.5 + bob, OX + 20 + hx, OY + 15.5 + mouth + bob)
    paint(img, mth, BLACK)
    for dx in (1, 3):
        tooth = c.mask()
        c.rect(tooth, OX + 14 + hx + dx, OY + 14.5 + bob, OX + 14 + hx + dx, OY + 15.5 + bob)
        paint(img, tooth, (206, 196, 160))
    drool = c.mask()
    c.rect(drool, OX + 19 + hx, OY + 15.5 + bob, OX + 20 + hx, OY + 17.5 + bob)
    paint(img, drool, (170, 214, 190))


def _mouth_side(c, img, bob, hx, mouth):
    mth = c.mask()
    c.rect(mth, OX + 8 + hx, OY + 14.5 + bob, OX + 12 + hx, OY + 15.5 + mouth + bob)
    paint(img, mth, BLACK)
    drool = c.mask()
    c.rect(drool, OX + 8 + hx, OY + 15.5 + bob, OX + 9 + hx, OY + 18.5 + bob)
    paint(img, drool, (170, 214, 190))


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
