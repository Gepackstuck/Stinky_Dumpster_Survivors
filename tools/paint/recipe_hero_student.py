"""Студент-должник (фиолетовое худи, косматая шевелюра, синие мешки под красными глазами,
энергетик, вросший в кулак, лапша изо рта, квитанция на лбу, рюкзак с черепом). Босой.
Ряды side/back/front + idle_*, по 8 кадров. frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, blob, inter, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11

HOODIE = ramp3((202, 100, 250), (130, 44, 190), (62, 16, 104))
HAIR = ramp3((146, 96, 52), (98, 56, 26), (48, 24, 10))
SKIN = ramp3((242, 214, 200), (220, 186, 172), (152, 116, 102))
PANTS = ramp3((112, 112, 128), (76, 76, 94), (40, 40, 54))
CAN = ramp3((186, 255, 120), (74, 206, 44), (24, 110, 26))
PACK = ramp3((110, 100, 72), (76, 68, 46), (38, 32, 20))
BONE = ramp3((246, 244, 234), (208, 208, 196), (146, 146, 136))
PAPER = ramp3((248, 244, 214), (216, 208, 174), (150, 142, 110))
NOODLE = ramp3((255, 236, 140), (228, 192, 74), (156, 116, 28))
RIM = (80, 255, 60)


def _hair(c, cx, cy, bob, hx):
    hair = c.mask()
    c.blob(hair, cx, cy, 7.6, 4.4, 71, 1.0, 14)
    c.blob(hair, cx - 6, cy + 2, 3, 3, 72, 1.1, 10)
    c.blob(hair, cx + 6, cy + 2, 3, 3, 73, 1.1, 10)
    c.blob(hair, cx - 3, cy - 2.6, 2.6, 2.4, 74, 1.1, 10)
    c.blob(hair, cx + 3, cy - 2, 2.2, 2.8, 75, 1.1, 10)
    for sx in range(4):
        c.poly(hair, [(cx - 6 + sx * 4, cy - 2), (cx - 7 + sx * 4, cy - 8), (cx - 4 + sx * 4, cy - 3)])
    c.poly(hair, [(cx - 8, cy), (cx - 11, cy - 4), (cx - 9, cy + 2)])
    c.poly(hair, [(cx + 8, cy), (cx + 11, cy - 3), (cx + 9, cy + 2)])
    return hair


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 12, OY + 30 - ll), (OX + 16, OY + 30 - ll), (OX + 15.5, OY + 38 - ll), (OX + 12.5, OY + 38 - ll)])
    c.poly(legs, [(OX + 19, OY + 30 - lr), (OX + 23, OY + 30 - lr), (OX + 22.5, OY + 38 - lr), (OX + 19.5, OY + 38 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 12.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 15.5, OY + 38 - ll), (OX + 15.5, OY + 40 - ll), (OX + 11.5, OY + 40 - ll), (OX + 11.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 22.5, OY + 37 - lr), (OX + 20.5, OY + 37 - lr), (OX + 19.5, OY + 38 - lr), (OX + 19.5, OY + 40 - lr), (OX + 23.5, OY + 40 - lr), (OX + 23.5, OY + 38 - lr)])
    pack = c.mask()
    c.rect(pack, OX + 6, OY + 19, OX + 9, OY + 28)
    c.rect(pack, OX + 25, OY + 19, OX + 28, OY + 28)
    torso = c.mask()
    c.poly(torso, [(OX + 9, OY + 19), (OX + 13, OY + 17), (OX + 21, OY + 17), (OX + 25, OY + 19), (OX + 26, OY + 31), (OX + 8, OY + 31)])
    hood = c.mask()
    c.blob(hood, OX + 17 + hx, OY + 19.5, 7.4, 2.4, 76, 0.7, 12)
    arm_l = c.mask()
    c.line(arm_l, [(OX + 9, OY + 21), (OX + 8, OY + 29)], 3)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 25, OY + 21), (OX + 27, OY + 27)], 3)
    hand_l = c.mask()
    c.blob(hand_l, OX + 8, OY + 30, 2, 1.8, 77, 0.4, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 10 + bob, 7, 7.4, 78, 0.7, 14)
    hair = _hair(c, OX + 17 + hx, OY + 4 + bob, bob, hx)
    receipt = c.mask()
    c.poly(receipt, [(OX + 14, OY + 4.5 + bob), (OX + 20, OY + 3.5 + bob), (OX + 21, OY + 7.5 + bob), (OX + 15, OY + 8.5 + bob)])
    can = c.mask()
    c.rect(can, OX + 26, OY + 27, OX + 29, OY + 33)
    can_top = c.mask()
    c.rect(can_top, OX + 26, OY + 26, OX + 28, OY + 27)
    fist = c.mask()
    c.blob(fist, OX + 27, OY + 26, 2.4, 2.2, 79, 0.4, 8)
    noodle_a = c.mask()
    c.line(noodle_a, [(OX + 15, OY + 16), (OX + 14, OY + 19), (OX + 15, OY + 23), (OX + 14, OY + 26)], 1)
    noodle_b = c.mask()
    c.line(noodle_b, [(OX + 18, OY + 16), (OX + 19, OY + 20), (OX + 18, OY + 23), (OX + 19, OY + 25)], 1)
    noodle_c = c.mask()
    c.line(noodle_c, [(OX + 20, OY + 16), (OX + 21, OY + 19), (OX + 20, OY + 22)], 1)
    skull = c.mask()
    c.blob(skull, OX + 5, OY + 21, 2.6, 2.6, 80, 0.5, 10)
    parts = [(legs, PANTS), (feet, SKIN), (pack, PACK), (torso, HOODIE), (hood, HOODIE), (arm_l, HOODIE), (arm_r, HOODIE), (hand_l, SKIN), (fist, SKIN), (head, SKIN), (hair, HAIR), (can, CAN), (noodle_a, NOODLE), (noodle_b, NOODLE), (noodle_c, NOODLE)]
    body = union(legs, feet, pack, torso, hood, arm_l, arm_r, hand_l, fist, head, hair, can, can_top, noodle_a, noodle_b, noodle_c, receipt, skull)
    items = [(receipt, PAPER[1]), (skull, BONE[1])]
    eyes = [(OX + 13 + hx, OY + 10 + bob, 2, 1, look, 0), (OX + 21 + hx, OY + 10 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(31), HOODIE[1])
    _bags(c, img, bob, hx, 0)
    _receipt(c, img, receipt, bob, 0)
    _noodle_over(c, img, noodle_a, noodle_b, noodle_c)
    _can_lines(c, img, can, 0)
    _veins(c, img, fist, arm_r, bob, 0)
    _skull_face(c, img, skull, 0)
    _hoodie_marks(c, img, torso, bob)
    _eyes_done(c, img, eyes, blink, bob, hx, 0)
    _mouth(c, img, mouth, 0)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 12, OY + 30 - ll), (OX + 16, OY + 30 - ll), (OX + 15.5, OY + 38 - ll), (OX + 12.5, OY + 38 - ll)])
    c.poly(legs, [(OX + 19, OY + 30 - lr), (OX + 23, OY + 30 - lr), (OX + 22.5, OY + 38 - lr), (OX + 19.5, OY + 38 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 12.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 15.5, OY + 38 - ll), (OX + 15.5, OY + 40 - ll), (OX + 11.5, OY + 40 - ll), (OX + 11.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 22.5, OY + 37 - lr), (OX + 20.5, OY + 37 - lr), (OX + 19.5, OY + 38 - lr), (OX + 19.5, OY + 40 - lr), (OX + 23.5, OY + 40 - lr), (OX + 23.5, OY + 38 - lr)])
    torso = c.mask()
    c.poly(torso, [(OX + 9, OY + 18), (OX + 13, OY + 16), (OX + 21, OY + 16), (OX + 25, OY + 18), (OX + 26, OY + 31), (OX + 8, OY + 31)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 8, OY + 20), (OX + 7, OY + 28)], 3)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 26, OY + 20), (OX + 28, OY + 26)], 3)
    hand_l = c.mask()
    c.blob(hand_l, OX + 7, OY + 29, 2, 1.8, 81, 0.4, 8)
    fist = c.mask()
    c.blob(fist, OX + 28, OY + 27, 2.2, 2, 82, 0.4, 8)
    can = c.mask()
    c.rect(can, OX + 26, OY + 28, OX + 29, OY + 34)
    can_top = c.mask()
    c.rect(can_top, OX + 26, OY + 27, OX + 28, OY + 28)
    neck = c.mask()
    c.rect(neck, OX + 15 + hx, OY + 13 + bob, OX + 19 + hx, OY + 18 + bob)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 10 + bob, 6.6, 6.8, 83, 0.7, 14)
    hair = _hair(c, OX + 17 + hx, OY + 4 + bob, bob, hx)
    c.blob(hair, OX + 17 + hx, OY + 9 + bob, 7, 4.4, 86, 0.9, 14)
    pack = c.mask()
    c.poly(pack, [(OX + 8, OY + 18), (OX + 26, OY + 18), (OX + 28, OY + 25), (OX + 27, OY + 33), (OX + 8, OY + 33), (OX + 6, OY + 25)])
    skull = c.mask()
    c.blob(skull, OX + 17, OY + 24, 5, 4.6, 84, 0.4, 14)
    strap_l = c.mask()
    c.line(strap_l, [(OX + 11, OY + 18), (OX + 12, OY + 27)], 2)
    strap_r = c.mask()
    c.line(strap_r, [(OX + 23, OY + 18), (OX + 22, OY + 27)], 2)
    parts = [(legs, PANTS), (feet, SKIN), (torso, HOODIE), (arm_l, HOODIE), (arm_r, HOODIE), (hand_l, SKIN), (fist, SKIN), (can, CAN), (neck, SKIN), (head, SKIN), (hair, HAIR), (pack, PACK), (strap_l, PACK), (strap_r, PACK)]
    body = union(legs, feet, torso, arm_l, arm_r, hand_l, fist, can, can_top, neck, head, hair, pack, skull, strap_l, strap_r)
    items = [(skull, BONE[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(32), HOODIE[1])
    _can_lines(c, img, can, 1)
    _skull_face(c, img, skull, 1)
    _pack_seams(c, img, pack)
    _hair_tips(c, img, hair, bob, hx)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 30 - la), (OX + 18, OY + 30 - la), (OX + 18 + sa, OY + 38 - la), (OX + 14 + sa, OY + 38 - la)])
    c.poly(leg_a, [(OX + 14 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la), (OX + 12 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 30 - lb), (OX + 18, OY + 30 - lb), (OX + 18 + sb, OY + 38 - lb), (OX + 14 + sb, OY + 38 - lb)])
    c.poly(leg_b, [(OX + 14 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb), (OX + 12 + sb, OY + 37 - lb)])
    torso = c.mask()
    c.poly(torso, [(OX + 9, OY + 18), (OX + 15, OY + 16), (OX + 22, OY + 17), (OX + 24, OY + 24), (OX + 23, OY + 31), (OX + 9, OY + 31)])
    hood = c.mask()
    c.blob(hood, OX + 22, OY + 17, 4.4, 3, 91, 0.7, 12)
    pack = c.mask()
    c.poly(pack, [(OX + 21, OY + 19), (OX + 28, OY + 19), (OX + 30, OY + 25), (OX + 29, OY + 32), (OX + 21, OY + 32)])
    skull = c.mask()
    c.blob(skull, OX + 26, OY + 25, 3.4, 3.2, 92, 0.4, 12)
    arm_far = c.mask()
    c.line(arm_far, [(OX + 19, OY + 20), (OX + 20 - arm, OY + 28)], 3)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 18, OY + 20), (OX + 14 + arm, OY + 27)], 3)
    fist = c.mask()
    c.blob(fist, OX + 13 + arm, OY + 27, 2.2, 2, 93, 0.4, 8)
    can = c.mask()
    c.rect(can, OX + 11 + arm, OY + 28, OX + 14 + arm, OY + 34)
    can_top = c.mask()
    c.rect(can_top, OX + 11 + arm, OY + 27, OX + 13 + arm, OY + 28)
    head = c.mask()
    c.blob(head, OX + 15 + hx, OY + 10 + bob, 6.4, 7.2, 94, 0.7, 12)
    hair = _hair(c, OX + 15 + hx, OY + 4 + bob, bob, hx)
    receipt = c.mask()
    c.poly(receipt, [(OX + 9, OY + 4.5 + bob), (OX + 15, OY + 3.5 + bob), (OX + 16, OY + 7.5 + bob), (OX + 10, OY + 8.5 + bob)])
    noodle_a = c.mask()
    c.line(noodle_a, [(OX + 8, OY + 17), (OX + 7, OY + 20), (OX + 8, OY + 23)], 1)
    noodle_b = c.mask()
    c.line(noodle_b, [(OX + 10, OY + 17), (OX + 10, OY + 21), (OX + 11, OY + 24)], 1)
    parts = [(leg_a, PANTS), (leg_b, PANTS), (pack, PACK), (torso, HOODIE), (hood, HOODIE), (arm_far, HOODIE), (arm_near, HOODIE), (fist, SKIN), (can, CAN), (head, SKIN), (hair, HAIR), (noodle_a, NOODLE), (noodle_b, NOODLE)]
    body = union(leg_a, leg_b, pack, torso, hood, arm_far, arm_near, fist, can, can_top, head, hair, noodle_a, noodle_b, receipt, skull)
    items = [(receipt, PAPER[1]), (skull, BONE[1])]
    eyes = [(OX + 12 + hx, OY + 10 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(33), HOODIE[1])
    _can_lines(c, img, can, 1)
    _veins(c, img, fist, arm_near, bob, 1)
    _skull_face(c, img, skull, 2)
    _receipt(c, img, receipt, bob, 1)
    _noodle_over(c, img, noodle_a, noodle_b, noodle_a)
    _bags(c, img, bob, hx, 1)
    _eyes_done(c, img, eyes, blink, bob, hx, 1)
    _mouth(c, img, mouth, 1)
    return img


def _bags(c, img, bob, hx, view):
    if view:
        cx, cy = OX + 12, OY + 13
        bag = c.mask()
        blob(bag, (cx + hx) * c.k, (cy + bob) * c.k, 2.8 * c.k, 1.4 * c.k, random.Random(97), 0.5, 10)
        paint(img, bag, HOODIE[2])
        return
    for cx, cy, rx, ry in ((OX + 13, OY + 13.5, 2.6, 0.9), (OX + 21, OY + 13.5, 3, 1)):
        bag = c.mask()
        blob(bag, (cx + hx) * c.k, (cy + bob) * c.k, rx * c.k, ry * c.k, random.Random(int(cx)), 0.5, 10)
        paint(img, bag, (98, 82, 118))
    droop = c.mask()
    c.line(droop, [(OX + 11 + hx, OY + 15 + bob), (OX + 15 + hx, OY + 15 + bob)], 1)
    paint(img, droop, (86, 70, 106))


def _receipt(c, img, receipt, bob, view):
    nail = c.mask()
    if view:
        c.rect(nail, OX + 12, OY + 5 + bob, OX + 13, OY + 6 + bob)
    else:
        c.rect(nail, OX + 16, OY + 4 + bob, OX + 17, OY + 5 + bob)
    paint(img, nail, (60, 60, 64))
    ink = c.mask()
    for i in range(2):
        if view:
            c.line(ink, [(OX + 10, OY + 5 + i * 2 + bob), (OX + 15 - i, OY + 5 + i * 2 + bob)], 1)
        else:
            c.line(ink, [(OX + 15, OY + 4 + i * 2 + bob), (OX + 20 - i, OY + 4 + i * 2 + bob)], 1)
    paint(img, inter(ink, receipt), (118, 110, 90))
    torn = c.mask()
    if view:
        c.rect(torn, OX + 10, OY + 7 + bob, OX + 16, OY + 7 + bob)
    else:
        c.rect(torn, OX + 15, OY + 7 + bob, OX + 21, OY + 7 + bob)
    paint(img, inter(torn, receipt), PAPER[2])


def _noodle_over(c, img, noodle_a, noodle_b, noodle_c):
    for mask in (noodle_a, noodle_b, noodle_c):
        paint(img, mask, NOODLE[1])
        shine = c.mask()
        c.line(shine, [(OX + 13, OY + 19), (OX + 14, OY + 24)], 1)
        paint(img, inter(shine, mask), NOODLE[0])
        shade = c.mask()
        c.line(shade, [(OX + 16, OY + 20), (OX + 17, OY + 24)], 1)
        paint(img, inter(shade, mask), NOODLE[2])
    drop = c.mask()
    c.rect(drop, OX + 14, OY + 26, OX + 14, OY + 27)
    paint(img, drop, NOODLE[1])


def _can_lines(c, img, can, view):
    shine = c.mask()
    if view:
        c.line(shine, [(OX + 27, OY + 28), (OX + 27, OY + 32)], 1)
    else:
        c.line(shine, [(OX + 26, OY + 28), (OX + 26, OY + 32)], 1)
    paint(img, inter(shine, can), CAN[0])
    mark = c.mask()
    c.rect(mark, OX + 27, OY + 29, OX + 28, OY + 30)
    paint(img, inter(mark, can), CAN[2])
    band = c.mask()
    c.rect(band, OX + 25, OY + 29, OX + 29, OY + 29)
    paint(img, inter(band, can), (238, 238, 232))
    lid = c.mask()
    c.line(lid, [(OX + 25, OY + 26), (OX + 29, OY + 26)], 1)
    paint(img, lid, (208, 212, 214))


def _veins(c, img, fist, arm, bob, view):
    for sx in range(2):
        vein = c.mask()
        if view:
            c.line(vein, [(OX + 13 + sx, OY + 25 + bob), (OX + 15 - sx, OY + 22 + bob)], 1)
        else:
            c.line(vein, [(OX + 26 + sx, OY + 25 + bob), (OX + 28 - sx, OY + 22 + bob)], 1)
        paint(img, inter(vein, arm), (44, 128, 66))
    knot = c.mask()
    if view:
        blob(knot, (OX + 13) * c.k, (OY + 26 + bob) * c.k, 1.8 * c.k, 1.4 * c.k, random.Random(55), 0.5, 8)
    else:
        blob(knot, (OX + 27) * c.k, (OY + 27 + bob) * c.k, 2 * c.k, 1.6 * c.k, random.Random(56), 0.5, 8)
    paint(img, inter(knot, fist), (56, 146, 74))


def _skull_face(c, img, skull, view):
    if view == 0:
        holes = ((OX + 4, OY + 20.5), (OX + 6.5, OY + 20.5))
        teeth_y = OX + 0
    elif view == 1:
        holes = ((OX + 14, OY + 23), (OX + 20, OY + 23))
        teeth_y = OX + 0
    else:
        holes = ((OX + 25, OY + 24),)
        teeth_y = OX + 0
    for ex, ey in holes:
        hole = c.mask()
        blob(hole, ex * c.k, ey * c.k, 1.1 * c.k, 1.1 * c.k, random.Random(int(ex)), 0.3, 8)
        paint(img, hole, (30, 26, 24))
    if view == 0:
        jaw = c.mask()
        c.line(jaw, [(OX + 3, OY + 22), (OX + 7, OY + 22)], 1)
        paint(img, inter(jaw, skull), (150, 148, 138))
    elif view == 1:
        jaw = c.mask()
        c.line(jaw, [(OX + 13, OY + 27), (OX + 21, OY + 27)], 1)
        paint(img, inter(jaw, skull), (150, 148, 138))
        for tx in range(3):
            gap = c.mask()
            c.line(gap, [(OX + 15 + tx * 2, OY + 26), (OX + 15 + tx * 2, OY + 28)], 1)
            paint(img, inter(gap, skull), (150, 148, 138))
    else:
        jaw = c.mask()
        c.line(jaw, [(OX + 24, OY + 27), (OX + 28, OY + 27)], 1)
        paint(img, inter(jaw, skull), (150, 148, 138))


def _hoodie_marks(c, img, torso, bob):
    pocket = c.mask()
    c.line(pocket, [(OX + 12, OY + 24), (OX + 21, OY + 24)], 2)
    c.line(pocket, [(OX + 12, OY + 24), (OX + 13, OY + 28)], 2)
    c.line(pocket, [(OX + 21, OY + 24), (OX + 20, OY + 28)], 2)
    paint(img, inter(pocket, torso), HOODIE[2])
    cord_l = c.mask()
    c.line(cord_l, [(OX + 15, OY + 19), (OX + 14, OY + 23)], 1)
    paint(img, inter(cord_l, torso), PAPER[1])
    cord_r = c.mask()
    c.line(cord_r, [(OX + 19, OY + 19), (OX + 20, OY + 22)], 1)
    paint(img, inter(cord_r, torso), PAPER[1])


def _pack_seams(c, img, pack):
    seam = c.mask()
    c.line(seam, [(OX + 9, OY + 21), (OX + 25, OY + 21)], 1)
    c.line(seam, [(OX + 9, OY + 30), (OX + 26, OY + 30)], 1)
    paint(img, inter(seam, pack), PACK[2])
    buckle = c.mask()
    c.rect(buckle, OX + 11, OY + 23, OX + 13, OY + 25)
    c.rect(buckle, OX + 22, OY + 23, OX + 24, OY + 25)
    paint(img, buckle, (198, 170, 62))


def _hair_tips(c, img, hair, bob, hx):
    for sd in range(4):
        tip = c.mask()
        c.line(tip, [(OX + 13 + sd * 2, OY + 6 + bob), (OX + 12 + sd * 3, OY + 11 + bob)], 1)
        paint(img, inter(tip, hair), HAIR[2])


def _eyes_done(c, img, eyes, blink, bob, hx, view):
    cx, cy, r, _p, _x, _y = eyes[-1]
    lid = c.mask()
    if blink:
        c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
    else:
        c.line(lid, [(cx - r, cy - 1), (cx + r, cy - 1)], 1)
    paint(img, lid, BLACK)
    if not view:
        closed = c.mask()
        c.rect(closed, OX + 11 + hx, OY + 11 + bob, OX + 15 + hx, OY + 11 + bob)
        paint(img, closed, BLACK)


def _mouth(c, img, mouth, view):
    mth = c.mask()
    if view:
        c.rect(mth, OX + 6, OY + 16, OX + 10, OY + 16 + mouth)
    else:
        c.rect(mth, OX + 15, OY + 16, OX + 19, OY + 16 + mouth)
    paint(img, mth, BLACK)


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
