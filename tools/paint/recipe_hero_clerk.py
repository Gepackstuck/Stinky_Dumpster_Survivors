"""Клерк: бледный офисный зомби. Рубашка в потных пятнах, галстук-удавка, бейдж, треснувшие очки
и выпавший глаз на нерве, рот на скрепках в крови, кружка с опарышами, степлер в черепе. Босой.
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

SHIRT = ramp3((240, 240, 233), (204, 204, 198), (150, 150, 158))
SKIN = ramp3((198, 216, 196), (166, 188, 170), (112, 136, 124))
PANTS = ramp3((92, 92, 110), (66, 66, 84), (38, 38, 50))
TIE = ramp3((255, 52, 78), (208, 0, 44), (112, 0, 26))
HAIR = ramp3((78, 54, 42), (50, 34, 26), (28, 18, 14))
GLASS = ramp3((176, 226, 240), (120, 172, 192), (52, 84, 100))
MUG = ramp3((232, 230, 222), (192, 190, 182), (136, 134, 130))
MAGGOT = ramp3((240, 234, 196), (204, 194, 144), (150, 138, 96))
STAPLE = ramp3((206, 210, 220), (156, 160, 172), (98, 102, 114))
BLOOD = (150, 12, 34)
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 12, OY + 31 - ll), (OX + 16, OY + 31 - ll), (OX + 15.5, OY + 37 - ll), (OX + 12.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 18, OY + 31 - lr), (OX + 22, OY + 31 - lr), (OX + 21.5, OY + 37 - lr), (OX + 18.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 12.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 15.5, OY + 38 - ll), (OX + 15.5, OY + 40 - ll), (OX + 11.5, OY + 40 - ll), (OX + 11.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 19.5, OY + 37 - lr), (OX + 21.5, OY + 37 - lr), (OX + 22.5, OY + 38 - lr), (OX + 22.5, OY + 40 - lr), (OX + 18.5, OY + 40 - lr), (OX + 18.5, OY + 38 - lr)])
    shirt = c.mask()
    c.poly(shirt, [(OX + 8, OY + 16), (OX + 26, OY + 16), (OX + 25, OY + 31), (OX + 9, OY + 31)])
    hips = c.mask()
    c.rect(hips, OX + 9, OY + 29, OX + 25, OY + 33)
    collar = c.mask()
    c.poly(collar, [(OX + 12, OY + 16), (OX + 17, OY + 20), (OX + 14, OY + 20)])
    c.poly(collar, [(OX + 23, OY + 16), (OX + 18, OY + 20), (OX + 21, OY + 20)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 9, OY + 18), (OX + 5, OY + 28)], 5)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 26, OY + 18), (OX + 30, OY + 27)], 5)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4, OY + 28, 2.2, 2.2, 61, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30, OY + 28, 2.2, 2.2, 62, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 11 + bob, 7.0, 7.2, 63, 0.7, 14)
    ears = c.mask()
    c.blob(ears, OX + 9 + hx, OY + 12 + bob, 1.8, 2.2, 64, 0.2, 8)
    c.blob(ears, OX + 25 + hx, OY + 12 + bob, 1.8, 2.2, 65, 0.2, 8)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 6 + bob, 7.0, 3.4, 66, 0.6, 12)
    c.blob(hair, OX + 10.5 + hx, OY + 8 + bob, 1.4, 2.6, 67, 0.4, 8)
    c.blob(hair, OX + 23.5 + hx, OY + 8 + bob, 1.4, 2.6, 68, 0.4, 8)
    tie = c.mask()
    c.rect(tie, OX + 12, OY + 16, OX + 22, OY + 19)
    c.poly(tie, [(OX + 14, OY + 19), (OX + 20, OY + 19), (OX + 19, OY + 23), (OX + 15, OY + 23)])
    c.poly(tie, [(OX + 15, OY + 23), (OX + 19, OY + 23), (OX + 21, OY + 34), (OX + 17, OY + 37), (OX + 14, OY + 33)])
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 13 + bob, 2.2, 2.6, 69, 0.3, 8)
    stapler = c.mask()
    c.poly(stapler, [(OX + 13, OY + 8), (OX + 22, OY + 4), (OX + 23, OY + 6), (OX + 14, OY + 10)])
    c.poly(stapler, [(OX + 15, OY + 7), (OX + 21, OY + 0), (OX + 23, OY + 1), (OX + 17, OY + 8)])
    c.blob(stapler, OX + 14.5, OY + 8, 1.8, 1.8, 96, 0.2, 8)
    mug = c.mask()
    c.poly(mug, [(OX + 1, OY + 25), (OX + 7, OY + 25), (OX + 6, OY + 33), (OX + 2, OY + 33)])
    c.line(mug, [(OX + 7, OY + 26), (OX + 9, OY + 28), (OX + 7, OY + 30)], 2)
    maggot = c.mask()
    c.blob(maggot, OX + 3, OY + 24, 1.3, 1.6, 71, 0.4, 8)
    c.blob(maggot, OX + 5, OY + 23, 1.2, 1.5, 72, 0.4, 8)
    c.blob(maggot, OX + 6, OY + 25, 1.4, 1.3, 73, 0.4, 8)
    badge = c.mask()
    c.rect(badge, OX + 23, OY + 23, OX + 28, OY + 26)
    frames = c.mask()
    c.blob(frames, OX + 13 + hx, OY + 11 + bob, 5.0, 4.8, 74, 0.2, 10)
    c.blob(frames, OX + 21 + hx, OY + 11 + bob, 5.0, 4.8, 75, 0.2, 10)
    c.rect(frames, OX + 17 + hx, OY + 10 + bob, OX + 18 + hx, OY + 12 + bob)
    inner = c.mask()
    c.blob(inner, OX + 13 + hx, OY + 11 + bob, 3.4, 3.2, 76, 0.2, 10)
    c.blob(inner, OX + 21 + hx, OY + 11 + bob, 3.4, 3.2, 77, 0.2, 10)
    frames = minus(frames, inner)
    parts = [(legs, PANTS), (feet, SKIN), (hips, PANTS), (shirt, SHIRT), (collar, SHIRT), (sl_l, SHIRT), (sl_r, SHIRT), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ears, SKIN), (hair, HAIR), (tie, TIE), (nose, SKIN), (stapler, STAPLE)]
    body = union(legs, feet, hips, shirt, collar, sl_l, sl_r, hand_l, hand_r, head, ears, hair, tie, nose, stapler, mug, maggot, badge, frames)
    items = [(mug, MUG[1]), (maggot, MAGGOT[0]), (badge, MUG[0]), (frames, GLASS[2])]
    eyes = [(OX + 21 + hx, OY + 11 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(68), SHIRT[1])
    _sweat(c, img, shirt)
    _belt(c, img, hips)
    _mug(c, img)
    _badge(c, img)
    _stapler(c, img, bob, hx)
    _cracks(c, img, hx, bob)
    _bags(c, img, bob, hx)
    _stubble(c, img, head, bob, hx)
    _mouth(c, img, bob, hx, mouth)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _popped(c, img, bob, hx)
    _fly(c, img, OX + 3, OY + 21)
    _fly(c, img, OX + 8, OY + 18)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 12, OY + 31 - ll), (OX + 16, OY + 31 - ll), (OX + 15.5, OY + 37 - ll), (OX + 12.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 18, OY + 31 - lr), (OX + 22, OY + 31 - lr), (OX + 21.5, OY + 37 - lr), (OX + 18.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 12.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 15.5, OY + 38 - ll), (OX + 15.5, OY + 40 - ll), (OX + 11.5, OY + 40 - ll), (OX + 11.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 19.5, OY + 37 - lr), (OX + 21.5, OY + 37 - lr), (OX + 22.5, OY + 38 - lr), (OX + 22.5, OY + 40 - lr), (OX + 18.5, OY + 40 - lr), (OX + 18.5, OY + 38 - lr)])
    shirt = c.mask()
    c.poly(shirt, [(OX + 8, OY + 16), (OX + 26, OY + 16), (OX + 25, OY + 31), (OX + 9, OY + 31)])
    hips = c.mask()
    c.rect(hips, OX + 9, OY + 29, OX + 25, OY + 33)
    sl_l = c.mask()
    c.line(sl_l, [(OX + 9, OY + 18), (OX + 5, OY + 28)], 5)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 26, OY + 18), (OX + 30, OY + 29)], 5)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4, OY + 29, 2.2, 2.2, 61, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30, OY + 30, 2.2, 2.2, 62, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 11 + bob, 7.0, 7.2, 63, 0.7, 14)
    ears = c.mask()
    c.blob(ears, OX + 9 + hx, OY + 12 + bob, 1.8, 2.2, 64, 0.2, 8)
    c.blob(ears, OX + 25 + hx, OY + 12 + bob, 1.8, 2.2, 65, 0.2, 8)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 13 + bob, 7.0, 5.8, 66, 0.6, 12)
    crown = c.mask()
    c.blob(crown, OX + 17 + hx, OY + 8 + bob, 3.8, 3.2, 67, 0.4, 10)
    collar = c.mask()
    c.rect(collar, OX + 12, OY + 16, OX + 22, OY + 18)
    stapler = c.mask()
    c.poly(stapler, [(OX + 13, OY + 8), (OX + 22, OY + 4), (OX + 23, OY + 6), (OX + 14, OY + 10)])
    c.poly(stapler, [(OX + 15, OY + 7), (OX + 21, OY + 0), (OX + 23, OY + 1), (OX + 17, OY + 8)])
    c.blob(stapler, OX + 14.5, OY + 8, 1.8, 1.8, 96, 0.2, 8)
    mug = c.mask()
    c.poly(mug, [(OX + 27, OY + 26), (OX + 33, OY + 26), (OX + 32, OY + 33), (OX + 28, OY + 33)])
    c.line(mug, [(OX + 33, OY + 27), (OX + 35, OY + 29), (OX + 33, OY + 31)], 2)
    maggot = c.mask()
    c.blob(maggot, OX + 29, OY + 25, 1.3, 1.6, 71, 0.4, 8)
    c.blob(maggot, OX + 31, OY + 24, 1.2, 1.5, 72, 0.4, 8)
    parts = [(legs, PANTS), (feet, SKIN), (hips, PANTS), (shirt, SHIRT), (sl_l, SHIRT), (sl_r, SHIRT), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ears, SKIN), (hair, HAIR), (crown, SKIN), (collar, TIE), (stapler, STAPLE)]
    body = union(legs, feet, hips, shirt, sl_l, sl_r, hand_l, hand_r, head, ears, hair, crown, collar, stapler, mug, maggot)
    items = [(mug, MUG[1]), (maggot, MAGGOT[0])]
    img = render(c, body, parts, RIM, [], items, random.Random(66), SHIRT[1])
    _sweat(c, img, shirt)
    _belt(c, img, hips)
    _mug(c, img)
    _stapler(c, img, bob, hx)
    _prongs(c, img, bob, hx)
    _fly(c, img, OX + 27, OY + 4)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 31 - la), (OX + 18, OY + 31 - la), (OX + 18 + sa, OY + 37 - la), (OX + 14 + sa, OY + 37 - la)])
    c.poly(leg_a, [(OX + 14 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la), (OX + 12 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 31 - lb), (OX + 18, OY + 31 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 14 + sb, OY + 37 - lb)])
    c.poly(leg_b, [(OX + 14 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb), (OX + 12 + sb, OY + 37 - lb)])
    shirt = c.mask()
    c.poly(shirt, [(OX + 9, OY + 17), (OX + 26, OY + 17), (OX + 25, OY + 31), (OX + 8, OY + 31)])
    hips = c.mask()
    c.rect(hips, OX + 9, OY + 29, OX + 25, OY + 33)
    arm_far = c.mask()
    c.line(arm_far, [(OX + 19, OY + 20), (OX + 19 - arm, OY + 30)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 18, OY + 20), (OX + 12 + arm, OY + 27)], 5)
    hand = c.mask()
    c.blob(hand, OX + 11 + arm, OY + 28, 2.0, 2.0, 60, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 16 + hx, OY + 11 + bob, 6.6, 7.0, 63, 0.7, 14)
    nose = c.mask()
    c.blob(nose, OX + 9 + hx, OY + 13 + bob, 2.2, 2.4, 69, 0.3, 8)
    hair = c.mask()
    c.blob(hair, OX + 20 + hx, OY + 7 + bob, 4.4, 3.4, 66, 0.6, 10)
    collar = c.mask()
    c.poly(collar, [(OX + 13, OY + 17), (OX + 17, OY + 21), (OX + 14, OY + 20)])
    tie = c.mask()
    c.poly(tie, [(OX + 13, OY + 18), (OX + 17, OY + 18), (OX + 16, OY + 33), (OX + 12, OY + 32)])
    stapler = c.mask()
    c.poly(stapler, [(OX + 13, OY + 8), (OX + 22, OY + 4), (OX + 23, OY + 6), (OX + 14, OY + 10)])
    c.poly(stapler, [(OX + 15, OY + 7), (OX + 21, OY + 0), (OX + 23, OY + 1), (OX + 17, OY + 8)])
    c.blob(stapler, OX + 14.5, OY + 8, 1.8, 1.8, 96, 0.2, 8)
    glasses_out = c.mask()
    c.blob(glasses_out, OX + 12 + hx, OY + 11 + bob, 5.2, 4.8, 74, 0.2, 10)
    c.line(glasses_out, [(OX + 16 + hx, OY + 10 + bob), (OX + 22 + hx, OY + 10 + bob)], 1)
    glasses_in = c.mask()
    c.blob(glasses_in, OX + 12 + hx, OY + 11 + bob, 3.4, 3.0, 76, 0.2, 10)
    glasses = minus(glasses_out, glasses_in)
    c.rect(glasses, OX + 17 + hx, OY + 10 + bob, OX + 18 + hx, OY + 11 + bob)
    mug = c.mask()
    c.poly(mug, [(OX + 6 + arm, OY + 24), (OX + 12 + arm, OY + 24), (OX + 11 + arm, OY + 31), (OX + 7 + arm, OY + 31)])
    c.line(mug, [(OX + 12 + arm, OY + 25), (OX + 14 + arm, OY + 27), (OX + 12 + arm, OY + 29)], 2)
    maggot = c.mask()
    c.blob(maggot, OX + 8 + arm, OY + 23, 1.3, 1.6, 71, 0.4, 8)
    c.blob(maggot, OX + 10 + arm, OY + 22, 1.2, 1.5, 72, 0.4, 8)
    parts = [(leg_a, PANTS), (leg_b, PANTS), (hips, PANTS), (shirt, SHIRT), (collar, SHIRT), (arm_far, SHIRT), (arm_near, SHIRT), (hand, SKIN), (head, SKIN), (nose, SKIN), (hair, HAIR), (tie, TIE), (stapler, STAPLE)]
    body = union(leg_a, leg_b, hips, shirt, collar, arm_far, arm_near, hand, head, nose, hair, tie, stapler, glasses, mug, maggot)
    items = [(mug, MUG[1]), (maggot, MAGGOT[0]), (glasses, GLASS[2])]
    eyes = [(OX + 12 + hx, OY + 11 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(112), SHIRT[1])
    _sweat(c, img, shirt)
    _belt(c, img, hips)
    _mug(c, img)
    _stapler(c, img, bob, hx)
    _cracks(c, img, hx, bob)
    _bags(c, img, bob, hx)
    _stubble(c, img, head, bob, hx)
    _mouth_side(c, img, bob, hx, mouth)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _popped_side(c, img, bob, hx)
    _fly(c, img, OX + 28, OY + 22)
    return img


def _stapler(c, img, bob, hx):
    slot = c.mask()
    c.line(slot, [(OX + 17, OY + 6 + bob), (OX + 20, OY + 2 + bob)], 1)
    paint(img, slot, STAPLE[2])
    jaw = c.mask()
    c.line(jaw, [(OX + 15, OY + 8 + bob), (OX + 21, OY + 5 + bob)], 1)
    paint(img, jaw, STAPLE[2])
    for dx in (0, 2):
        pin = c.mask()
        c.rect(pin, OX + 17 + hx + dx, OY + 9 + bob, OX + 17 + hx + dx, OY + 11 + bob)
        paint(img, pin, STAPLE[2])


def _sweat(c, img, shirt):
    for cx, cy, rx, ry, seed in [(OX + 9, OY + 22, 2.8, 3.4, 81), (OX + 25, OY + 21, 2.2, 2.8, 82), (OX + 16, OY + 30, 3.4, 1.8, 83), (OX + 12, OY + 26, 1.8, 2.2, 85)]:
        st = c.mask()
        c.blob(st, cx, cy, rx, ry, seed, 0.7, 12)
        paint(img, inter(st, shirt), MAGGOT[1])
        st2 = c.mask()
        c.blob(st2, cx + 1, cy + 1, rx * 0.45, ry * 0.45, seed + 10, 0.5, 10)
        paint(img, inter(st2, shirt), MAGGOT[2])
    for dx, ln in ((0, 3), (2, 2)):
        drip = c.mask()
        c.rect(drip, OX + 24 + dx, OY + 23, OX + 25 + dx, OY + 23 + ln)
        paint(img, inter(drip, shirt), MAGGOT[1])


def _badge(c, img):
    brd = c.mask()
    c.rect(brd, OX + 23, OY + 23, OX + 28, OY + 23)
    c.rect(brd, OX + 23, OY + 26, OX + 28, OY + 26)
    c.rect(brd, OX + 23, OY + 23, OX + 23, OY + 26)
    c.rect(brd, OX + 28, OY + 23, OX + 28, OY + 26)
    paint(img, brd, (64, 64, 74))
    for y in (OY + 24, OY + 25):
        ln = c.mask()
        c.line(ln, [(OX + 24, y), (OX + 27, y)], 1)
        paint(img, ln, (64, 64, 74))


def _cracks(c, img, hx, bob):
    for pts in ([(OX + 11 + hx, OY + 8 + bob), (OX + 13 + hx, OY + 12 + bob), (OX + 11 + hx, OY + 14 + bob)], [(OX + 23 + hx, OY + 9 + bob), (OX + 21 + hx, OY + 12 + bob)]):
        cr = c.mask()
        c.line(cr, pts, 1)
        paint(img, cr, GLASS[0])
    hole = c.mask()
    c.blob(hole, OX + 12 + hx, OY + 13 + bob, 0.9, 0.8, 84, 0.2, 6)
    paint(img, hole, (28, 44, 52))


def _bags(c, img, bob, hx):
    for cx in (OX + 13, OX + 21):
        lid = c.mask()
        c.line(lid, [(cx + hx - 2.4, OY + 13 + bob), (cx + hx + 2.4, OY + 13 + bob)], 1)
        paint(img, lid, (54, 66, 74))


def _stubble(c, img, head, bob, hx):
    for dx, dy in ((-4, 14), (-2, 16), (1, 17), (4, 16), (-3, 15), (2, 14), (5, 14), (-1, 14), (-4, 17), (3, 17)):
        dot = c.mask()
        c.blob(dot, OX + 17 + hx + dx, OY + dy + bob, 0.7, 0.7, 100 + dx + dy, 0.15, 6)
        paint(img, inter(dot, head), (86, 92, 88))


def _belt(c, img, hips):
    belt = c.mask()
    c.rect(belt, OX + 9, OY + 30, OX + 25, OY + 31)
    paint(img, inter(belt, hips), PANTS[2])
    buckle = c.mask()
    c.rect(buckle, OX + 16, OY + 30, OX + 18, OY + 31)
    paint(img, inter(buckle, hips), STAPLE[1])


def _mug(c, img):
    rim = c.mask()
    c.rect(rim, OX + 1, OY + 25, OX + 7, OY + 26)
    paint(img, rim, MUG[2])
    band = c.mask()
    c.rect(band, OX + 2, OY + 29, OX + 6, OY + 30)
    paint(img, band, MUG[2])
    handle = c.mask()
    c.line(handle, [(OX + 7, OY + 26), (OX + 9, OY + 28), (OX + 7, OY + 30)], 1)
    paint(img, handle, MUG[2])


def _mouth(c, img, bob, hx, mouth):
    mth = c.mask()
    c.rect(mth, OX + 14 + hx, OY + 15 + bob, OX + 21 + hx, OY + 16 + mouth + bob)
    paint(img, mth, BLACK)
    for dx, ln in ((1, 3), (4, 2), (6, 4)):
        dr = c.mask()
        c.rect(dr, OX + 14 + hx + dx, OY + 16 + bob, OX + 15 + hx + dx, OY + 16 + ln + bob)
        paint(img, dr, BLOOD)
    for sx in (OX + 15, OX + 17, OX + 19, OX + 21):
        st = c.mask()
        c.line(st, [(sx + hx, OY + 14 + bob), (sx + hx, OY + 17 + bob)], 1)
        paint(img, st, STAPLE[1])


def _mouth_side(c, img, bob, hx, mouth):
    mth = c.mask()
    c.rect(mth, OX + 8 + hx, OY + 15 + bob, OX + 13 + hx, OY + 16 + mouth + bob)
    paint(img, mth, BLACK)
    dr = c.mask()
    c.rect(dr, OX + 9 + hx, OY + 16 + bob, OX + 10 + hx, OY + 20 + bob)
    paint(img, dr, BLOOD)
    for sx in (OX + 10, OX + 12):
        st = c.mask()
        c.line(st, [(sx + hx, OY + 14 + bob), (sx + hx, OY + 17 + bob)], 1)
        paint(img, st, STAPLE[1])


def _popped(c, img, bob, hx):
    hole = c.mask()
    c.blob(hole, OX + 13 + hx, OY + 11 + bob, 2.5, 2.3, 91, 0.3, 10)
    paint(img, hole, (72, 10, 20))
    socket = c.mask()
    c.blob(socket, OX + 13 + hx, OY + 11 + bob, 3.6, 3.2, 95, 0.2, 10)
    socket = minus(socket, hole)
    paint(img, socket, (40, 6, 12))
    nerve = c.mask()
    c.line(nerve, [(OX + 13 + hx, OY + 13 + bob), (OX + 11 + hx, OY + 15 + bob), (OX + 9.5 + hx, OY + 16 + bob)], 1)
    paint(img, nerve, (188, 46, 62))
    rim = c.mask()
    c.blob(rim, OX + 9 + hx, OY + 17 + bob, 2.7, 2.7, 92, 0.2, 10)
    paint(img, rim, BLACK)
    ball = c.mask()
    c.blob(ball, OX + 9 + hx, OY + 17 + bob, 2.1, 2.1, 93, 0.2, 10)
    paint(img, ball, (234, 238, 232))
    px(img, int((OX + 9 + hx) * c.k), int((OY + 17 + bob) * c.k), (60, 120, 160))
    px(img, int((OX + 8 + hx) * c.k), int((OY + 18 + bob) * c.k), (188, 46, 62))


def _popped_side(c, img, bob, hx):
    hole = c.mask()
    c.blob(hole, OX + 13 + hx, OY + 11 + bob, 1.6, 1.6, 94, 0.2, 8)
    paint(img, hole, (72, 10, 20))
    nerve = c.mask()
    c.line(nerve, [(OX + 13 + hx, OY + 13 + bob), (OX + 14 + hx, OY + 16 + bob)], 1)
    paint(img, nerve, (188, 46, 62))
    rim = c.mask()
    c.blob(rim, OX + 15 + hx, OY + 17 + bob, 2.6, 2.6, 92, 0.2, 10)
    paint(img, rim, BLACK)
    ball = c.mask()
    c.blob(ball, OX + 15 + hx, OY + 17 + bob, 2.0, 2.0, 93, 0.2, 10)
    paint(img, ball, (234, 238, 232))
    px(img, int((OX + 15 + hx) * c.k), int((OY + 17 + bob) * c.k), (60, 120, 160))


def _prongs(c, img, bob, hx):
    for dx in (1, 3):
        pr = c.mask()
        c.line(pr, [(OX + 18 + hx + dx, OY + 8 + bob), (OX + 18 + hx + dx, OY + 11 + bob)], 1)
        paint(img, pr, STAPLE[1])


def _fly(c, img, x, y):
    px(img, int(round(x * c.k)), int(round(y * c.k)), BLACK)
    px(img, int(round((x - 1) * c.k)), int(round((y - 1) * c.k)), WHITE)
    px(img, int(round((x + 1) * c.k)), int(round((y - 1) * c.k)), WHITE)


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
