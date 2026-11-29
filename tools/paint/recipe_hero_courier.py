"""Герой Courier: доставщик в зелёной куртке и кепке с огромным жёлтым термокоробом на спине,
из которого лезут щупальца, жижа и мухи, заказ ожил и смотрит одним глазом; впалые щёки,
цепь от велосипеда на руке, пицца с зубами на плече. Босой. Ряды: side/back/front + idle_*, по 8 кадров.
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

JACKET = ramp3((142, 255, 96), (58, 210, 32), (20, 106, 24))
DARKGREEN = ramp3((30, 102, 34), (16, 74, 20), (8, 42, 10))
PANTS = ramp3((100, 100, 114), (70, 70, 86), (42, 42, 56))
BOX = ramp3((255, 248, 124), (240, 210, 40), (154, 124, 12))
BOX4 = (100, 78, 8)
SKIN = ramp3((224, 212, 184), (188, 174, 142), (120, 106, 82))
TENT = ramp3((255, 152, 212), (214, 70, 160), (128, 22, 94))
SLUDGE = ramp3((198, 152, 94), (140, 96, 46), (70, 44, 16))
CHAIN = ramp3((216, 216, 226), (156, 156, 168), (86, 86, 98))
PIZZA = ramp3((255, 216, 122), (232, 166, 52), (146, 86, 20))
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    box = c.mask()
    c.rect(box, OX - 1, OY + 12 + bob, OX + 35, OY + 33 + bob)
    lid = c.mask()
    c.rect(lid, OX - 2, OY + 10 + bob, OX + 36, OY + 14 + bob)
    box_hole = c.mask()
    c.blob(box_hole, OX + 27, OY + 12 + bob, 3, 2.4, 301, 0.5, 10)
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 31 - ll), (OX + 15, OY + 31 - ll), (OX + 14.5, OY + 37 - ll), (OX + 11.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 18, OY + 31 - lr), (OX + 22, OY + 31 - lr), (OX + 21.5, OY + 37 - lr), (OX + 18.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11.5, OY + 37 - ll), (OX + 13.5, OY + 37 - ll), (OX + 14.5, OY + 38 - ll), (OX + 14.5, OY + 40 - ll), (OX + 10.5, OY + 40 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 19.5, OY + 37 - lr), (OX + 21.5, OY + 37 - lr), (OX + 22.5, OY + 38 - lr), (OX + 22.5, OY + 40 - lr), (OX + 18.5, OY + 40 - lr), (OX + 18.5, OY + 38 - lr)])
    coat = c.mask()
    c.poly(coat, [(OX + 6, OY + 18), (OX + 28, OY + 18), (OX + 29, OY + 32), (OX + 5, OY + 32)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 7, OY + 20), (OX + 3, OY + 30)], 4)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 27, OY + 20), (OX + 30, OY + 29)], 4)
    hand_l = c.mask()
    c.blob(hand_l, OX + 3, OY + 30, 2, 2, 302, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30, OY + 29, 2, 2, 303, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 6, 7, 304, 0.8, 14)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 6.5 + bob, 6.5, 4, 305, 0.5, 12)
    visor = c.mask()
    c.poly(visor, [(OX + 10 + hx, OY + 8 + bob), (OX + 25 + hx, OY + 8 + bob), (OX + 24 + hx, OY + 11 + bob), (OX + 11 + hx, OY + 11 + bob)])
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 14 + bob, 1.6, 1.8, 306, 0.3, 8)
    tent_a = c.mask()
    c.line(tent_a, [(OX + 8, OY + 12 + bob), (OX + 4, OY + 8 + bob), (OX + 6, OY + 3 + bob), (OX + 3, OY + 1 + bob)], 2)
    tent_b = c.mask()
    c.line(tent_b, [(OX + 26, OY + 12 + bob), (OX + 31, OY + 8 + bob), (OX + 29, OY + 4 + bob)], 2)
    tent_c = c.mask()
    c.line(tent_c, [(OX + 32, OY + 19 + bob), (OX + 35, OY + 22 + bob), (OX + 36, OY + 26 + bob)], 2)
    box_eye = c.mask()
    c.blob(box_eye, OX + 27, OY + 12 + bob, 2, 2, 307, 0.2, 8)
    box_iris = c.mask()
    c.blob(box_iris, OX + 27.5, OY + 12.5 + bob, 1, 1, 308, 0.2, 6)
    pizza = c.mask()
    c.poly(pizza, [(OX + 22, OY + 16), (OX + 31, OY + 17), (OX + 27, OY + 25)])
    crust = c.mask()
    c.poly(crust, [(OX + 22, OY + 16), (OX + 31, OY + 17), (OX + 30, OY + 18.5), (OX + 22, OY + 17.5)])
    tooth_a = c.mask()
    c.poly(tooth_a, [(OX + 24, OY + 21), (OX + 25.5, OY + 21), (OX + 24.6, OY + 23)])
    tooth_b = c.mask()
    c.poly(tooth_b, [(OX + 27, OY + 22), (OX + 28.5, OY + 22), (OX + 27.6, OY + 24)])
    strap_a = c.mask()
    c.line(strap_a, [(OX + 10, OY + 18), (OX + 13, OY + 30)], 2)
    strap_b = c.mask()
    c.line(strap_b, [(OX + 24, OY + 18), (OX + 21, OY + 30)], 2)
    zipper = c.mask()
    c.line(zipper, [(OX + 17, OY + 19), (OX + 17, OY + 31)], 1)
    cheeks_l = c.mask()
    c.blob(cheeks_l, OX + 12 + hx, OY + 14 + bob, 2, 1.4, 309, 0.4, 8)
    cheeks_r = c.mask()
    c.blob(cheeks_r, OX + 21 + hx, OY + 14 + bob, 2, 1.4, 310, 0.4, 8)
    parts = [(box, BOX), (lid, BOX), (legs, PANTS), (feet, SKIN), (coat, JACKET), (sl_l, JACKET), (sl_r, JACKET), (hand_l, SKIN), (hand_r, SKIN), (strap_a, DARKGREEN), (strap_b, DARKGREEN), (head, SKIN), (cap, JACKET), (visor, DARKGREEN), (nose, SKIN), (pizza, PIZZA), (crust, PIZZA), (tent_a, TENT), (tent_b, TENT), (tent_c, TENT)]
    body = union(box, lid, legs, feet, coat, sl_l, sl_r, hand_l, hand_r, strap_a, strap_b, head, cap, visor, nose, pizza, crust, tent_a, tent_b, tent_c, box_eye, zipper)
    items = [(zipper, BOX4), (box_hole, SLUDGE[2]), (box_eye, WHITE), (box_iris, (120, 30, 40)), (nose, (176, 120, 110)), (cheeks_l, (128, 112, 86)), (cheeks_r, (128, 112, 86)), (tooth_a, WHITE), (tooth_b, WHITE)]
    eyes = [(OX + 13 + hx, OY + 11 + bob, 2, 1, 1 + look, 0), (OX + 21 + hx, OY + 10 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(41), JACKET[1])
    cover = union(legs, feet, coat, sl_l, sl_r, hand_l, hand_r, head, cap, visor, nose, pizza, crust, tent_a, tent_b, tent_c, strap_a, strap_b)
    _box_lines(c, img, minus(box, cover), minus(lid, cover), bob)
    _tent_suckers(c, img, union(tent_a, tent_b, tent_c), bob)
    _chain_arm(c, img, bob, OX + 3)
    _sludge(c, img, [(OX + 1, OY + 28, 6), (OX + 31, OY + 27, 8), (OX + 5, OY + 32, 4)], [(OX + 10, OX + 15), (OX + 19, OX + 24)], bob)
    _cap_logo(c, img, cap, hx, bob)
    _stubble(c, img, hx, bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid_ = c.mask()
            c.line(lid_, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid_, BLACK)
        closed = c.mask()
        c.line(closed, [(OX + 25, OY + 12 + bob), (OX + 29, OY + 12 + bob)], 1)
        paint(img, closed, BLACK)
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 14 + hx, OY + 16, OX + 20 + hx, OY + 17 + mouth)
        paint(img, mth, BLACK)
    _flies(c, img, bob, [(OX + 3, OY + 2), (OX + 32, OY + 4)])
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 31 - ll), (OX + 15, OY + 31 - ll), (OX + 14.5, OY + 37 - ll), (OX + 11.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 18, OY + 31 - lr), (OX + 22, OY + 31 - lr), (OX + 21.5, OY + 37 - lr), (OX + 18.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11.5, OY + 37 - ll), (OX + 13.5, OY + 37 - ll), (OX + 14.5, OY + 38 - ll), (OX + 14.5, OY + 40 - ll), (OX + 10.5, OY + 40 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 19.5, OY + 37 - lr), (OX + 21.5, OY + 37 - lr), (OX + 22.5, OY + 38 - lr), (OX + 22.5, OY + 40 - lr), (OX + 18.5, OY + 40 - lr), (OX + 18.5, OY + 38 - lr)])
    coat = c.mask()
    c.poly(coat, [(OX + 6, OY + 18), (OX + 28, OY + 18), (OX + 29, OY + 32), (OX + 5, OY + 32)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 7, OY + 19), (OX + 3, OY + 29)], 4)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 27, OY + 19), (OX + 30, OY + 28)], 4)
    hand_l = c.mask()
    c.blob(hand_l, OX + 3, OY + 29, 2, 2, 311, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30, OY + 28, 2, 2, 312, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 6, 7, 313, 0.8, 14)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 7 + bob, 6.5, 5, 314, 0.5, 12)
    cap_band = c.mask()
    c.rect(cap_band, OX + 12 + hx, OY + 10 + bob, OX + 22 + hx, OY + 12 + bob)
    box = c.mask()
    c.rect(box, OX + 1, OY + 13 + bob, OX + 33, OY + 37 + bob)
    lid = c.mask()
    c.rect(lid, OX, OY + 11 + bob, OX + 34, OY + 15 + bob)
    box_hole = c.mask()
    c.blob(box_hole, OX + 17, OY + 14 + bob, 3.4, 2.6, 315, 0.5, 10)
    box_eye = c.mask()
    c.blob(box_eye, OX + 17, OY + 14 + bob, 2.2, 2.2, 316, 0.2, 8)
    box_iris = c.mask()
    c.blob(box_iris, OX + 17.5, OY + 14.5 + bob, 1.1, 1.1, 317, 0.2, 6)
    tent_a = c.mask()
    c.line(tent_a, [(OX + 7, OY + 13 + bob), (OX + 3, OY + 8 + bob), (OX + 6, OY + 3 + bob), (OX + 3, OY + 1 + bob)], 2)
    tent_b = c.mask()
    c.line(tent_b, [(OX + 28, OY + 13 + bob), (OX + 33, OY + 9 + bob), (OX + 31, OY + 4 + bob)], 2)
    tent_c = c.mask()
    c.line(tent_c, [(OX + 33, OY + 24 + bob), (OX + 37, OY + 27 + bob), (OX + 36, OY + 32 + bob)], 2)
    strap_a = c.mask()
    c.line(strap_a, [(OX + 8, OY + 16), (OX + 12, OY + 32)], 2)
    strap_b = c.mask()
    c.line(strap_b, [(OX + 26, OY + 16), (OX + 22, OY + 32)], 2)
    strap_c = c.mask()
    c.line(strap_c, [(OX + 10, OY + 22), (OX + 24, OY + 22)], 2)
    parts = [(legs, PANTS), (feet, SKIN), (coat, JACKET), (sl_l, JACKET), (sl_r, JACKET), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (cap, JACKET), (cap_band, DARKGREEN), (box, BOX), (lid, BOX), (strap_a, DARKGREEN), (strap_b, DARKGREEN), (strap_c, DARKGREEN), (tent_a, TENT), (tent_b, TENT), (tent_c, TENT)]
    body = union(legs, feet, coat, sl_l, sl_r, hand_l, hand_r, head, cap, cap_band, box, lid, strap_a, strap_b, strap_c, tent_a, tent_b, tent_c, box_eye)
    items = [(box_hole, SLUDGE[2]), (box_eye, WHITE), (box_iris, (120, 30, 40))]
    img = render(c, body, parts, RIM, [], items, random.Random(42), JACKET[1])
    cover = union(tent_a, tent_b, tent_c, box_eye, box_hole)
    _box_lines(c, img, minus(box, cover), minus(lid, cover), bob)
    _tent_suckers(c, img, union(tent_a, tent_b, tent_c), bob)
    _sludge(c, img, [(OX + 1, OY + 34, 5), (OX + 31, OY + 33, 7)], [(OX + 10, OX + 15), (OX + 19, OX + 24)], bob)
    if blink:
        closed = c.mask()
        c.line(closed, [(OX + 15, OY + 14 + bob), (OX + 19, OY + 14 + bob)], 1)
        paint(img, closed, BLACK)
    _flies(c, img, bob, [(OX + 2, OY + 3), (OX + 33, OY + 6)])
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 31 - la), (OX + 18, OY + 31 - la), (OX + 18 + sa, OY + 37 - la), (OX + 14 + sa, OY + 37 - la)])
    c.poly(leg_a, [(OX + 14 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la), (OX + 12 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 31 - lb), (OX + 18, OY + 31 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 14 + sb, OY + 37 - lb)])
    c.poly(leg_b, [(OX + 14 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb), (OX + 12 + sb, OY + 37 - lb)])
    box = c.mask()
    c.rect(box, OX + 15, OY + 12 + bob, OX + 34, OY + 33 + bob)
    lid = c.mask()
    c.rect(lid, OX + 14, OY + 10 + bob, OX + 35, OY + 14 + bob)
    box_hole = c.mask()
    c.blob(box_hole, OX + 23, OY + 13 + bob, 3, 2.4, 321, 0.5, 10)
    box_eye = c.mask()
    c.blob(box_eye, OX + 23, OY + 13 + bob, 2, 2, 322, 0.2, 8)
    box_iris = c.mask()
    c.blob(box_iris, OX + 23.5, OY + 13.5 + bob, 1, 1, 323, 0.2, 6)
    coat = c.mask()
    c.poly(coat, [(OX + 8, OY + 18), (OX + 26, OY + 18), (OX + 28, OY + 32), (OX + 7, OY + 32)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 19, OY + 20), (OX + 19 - arm, OY + 29)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 15, OY + 20), (OX + 12 + arm, OY + 30)], 4)
    hand = c.mask()
    c.blob(hand, OX + 12 + arm, OY + 30, 2, 2, 324, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 14 + hx, OY + 12 + bob, 5.5, 7, 325, 0.8, 12)
    cap = c.mask()
    c.blob(cap, OX + 14 + hx, OY + 6.5 + bob, 6, 4, 326, 0.5, 12)
    visor = c.mask()
    c.poly(visor, [(OX + 8 + hx, OY + 8 + bob), (OX + 16 + hx, OY + 8 + bob), (OX + 15 + hx, OY + 10 + bob), (OX + 7 + hx, OY + 10 + bob)])
    nose = c.mask()
    c.poly(nose, [(OX + 9 + hx, OY + 13 + bob), (OX + 6 + hx, OY + 15 + bob), (OX + 9 + hx, OY + 16 + bob)])
    tent_a = c.mask()
    c.line(tent_a, [(OX + 30, OY + 12 + bob), (OX + 34, OY + 7 + bob), (OX + 32, OY + 2 + bob)], 2)
    tent_b = c.mask()
    c.line(tent_b, [(OX + 21, OY + 12 + bob), (OX + 18, OY + 6 + bob), (OX + 20, OY + 2 + bob), (OX + 17, OY + 1 + bob)], 2)
    tent_c = c.mask()
    c.line(tent_c, [(OX + 34, OY + 20 + bob), (OX + 37, OY + 24 + bob), (OX + 36, OY + 29 + bob)], 2)
    pizza = c.mask()
    c.poly(pizza, [(OX + 11, OY + 17), (OX + 18, OY + 18), (OX + 14, OY + 25)])
    crust = c.mask()
    c.poly(crust, [(OX + 11, OY + 17), (OX + 18, OY + 18), (OX + 17, OY + 19.5), (OX + 11, OY + 18.5)])
    tooth_a = c.mask()
    c.poly(tooth_a, [(OX + 12, OY + 22), (OX + 13.5, OY + 22), (OX + 12.6, OY + 24)])
    strap = c.mask()
    c.line(strap, [(OX + 12, OY + 18), (OX + 14, OY + 30)], 2)
    cheeks = c.mask()
    c.blob(cheeks, OX + 10 + hx, OY + 14 + bob, 2, 1.4, 327, 0.4, 8)
    parts = [(box, BOX), (lid, BOX), (leg_a, PANTS), (leg_b, PANTS), (coat, JACKET), (arm_far, JACKET), (arm_near, JACKET), (hand, SKIN), (strap, DARKGREEN), (head, SKIN), (cap, JACKET), (visor, DARKGREEN), (nose, SKIN), (pizza, PIZZA), (crust, PIZZA), (tent_a, TENT), (tent_b, TENT), (tent_c, TENT)]
    body = union(box, lid, leg_a, leg_b, coat, arm_far, arm_near, hand, strap, head, cap, visor, nose, pizza, crust, tent_a, tent_b, tent_c, box_eye)
    items = [(box_hole, SLUDGE[2]), (box_eye, WHITE), (box_iris, (120, 30, 40)), (nose, (176, 120, 110)), (cheeks, (128, 112, 86)), (tooth_a, WHITE)]
    eyes = [(OX + 11 + hx, OY + 12 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(43), JACKET[1])
    cover = union(leg_a, leg_b, coat, arm_far, arm_near, hand, head, cap, visor, nose, pizza, crust, tent_c, box_eye, box_hole)
    _box_lines(c, img, minus(box, cover), minus(lid, cover), bob)
    _tent_suckers(c, img, union(tent_a, tent_b), bob)
    _chain_arm(c, img, bob, OX + 9)
    _sludge(c, img, [(OX + 15, OY + 33, 5), (OX + 33, OY + 29, 6)], [(OX + 11, OX + 16), (OX + 12, OX + 17)], bob)
    _cap_logo(c, img, cap, hx, bob)
    _stubble(c, img, hx, bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid_ = c.mask()
            c.line(lid_, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid_, BLACK)
        closed = c.mask()
        c.line(closed, [(OX + 21, OY + 13 + bob), (OX + 25, OY + 13 + bob)], 1)
        paint(img, closed, BLACK)
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 9 + hx, OY + 16, OX + 14 + hx, OY + 17 + mouth)
        paint(img, mth, BLACK)
    _flies(c, img, bob, [(OX + 17, OY + 1), (OX + 30, OY + 3)])
    return img


def _box_lines(c, img, box, lid, bob):
    for sx in range(0, 38, 5):
        line_m = c.mask()
        c.line(line_m, [(OX + sx, OY + 13 + bob), (OX + sx, OY + 32 + bob)], 1)
        paint(img, inter(line_m, box), BOX4)
    band = c.mask()
    c.line(band, [(OX - 1, OY + 22 + bob), (OX + 34, OY + 22 + bob)], 1)
    paint(img, inter(band, box), BOX[2])
    edge = c.mask()
    c.line(edge, [(OX - 1, OY + 10 + bob), (OX + 35, OY + 10 + bob)], 1)
    paint(img, inter(edge, lid), BOX[0])


def _tent_suckers(c, img, tents, bob):
    for sx, sy in [(OX + 5, OY + 6), (OX + 4, OY + 9), (OX + 30, OY + 6), (OX + 29, OY + 9), (OX + 31, OY + 10)]:
        suck = c.mask()
        c.blob(suck, sx, sy + bob, 0.9, 0.9, 331 + sx, 0.2, 6)
        paint(img, inter(suck, tents), TENT[2])


def _chain_arm(c, img, bob, x0):
    for i in range(3):
        loop = c.mask()
        c.line(loop, [(x0, OY + 25 + bob + i * 2), (x0 + 3, OY + 26.5 + bob + i * 2)], 1)
        paint(img, loop, CHAIN[1])
    px(img, int(round(x0 * c.k)), int(round((OY + 25 + bob) * c.k)), CHAIN[0])
    px(img, int(round((x0 + 1) * c.k)), int(round((OY + 27 + bob) * c.k)), CHAIN[0])


def _sludge(c, img, drips, foot_spans, bob):
    for dx, dy, h in drips:
        drip = c.mask()
        c.rect(drip, dx, dy + bob, dx + 1.5, dy + h + bob)
        paint(img, drip, SLUDGE[1])
        tip = c.mask()
        c.blob(tip, dx + 0.75, dy + h + bob, 0.9, 0.9, 341 + dx, 0.3, 6)
        paint(img, tip, SLUDGE[2])
    for x0, x1 in foot_spans:
        feet = c.mask()
        c.rect(feet, x0, OY + 39 + bob, x1, OY + 40 + bob)
        paint(img, feet, SLUDGE[1])
        for dx in (x0 + 1, x1 - 1):
            px(img, int(round(dx * c.k)), int(round((OY + 38 + bob) * c.k)), SLUDGE[1])


def _cap_logo(c, img, cap, hx, bob):
    arrow = c.mask()
    c.line(arrow, [(OX + 15 + hx, OY + 7 + bob), (OX + 19 + hx, OY + 7 + bob)], 1)
    c.line(arrow, [(OX + 18 + hx, OY + 6 + bob), (OX + 19 + hx, OY + 7 + bob), (OX + 18 + hx, OY + 8 + bob)], 1)
    paint(img, inter(arrow, cap), JACKET[0])


def _stubble(c, img, hx, bob):
    for sx, sy in [(OX + 13, OY + 16), (OX + 15, OY + 17), (OX + 18, OY + 17), (OX + 20, OY + 16)]:
        px(img, int(round((sx + hx) * c.k)), int(round((sy + bob) * c.k)), (86, 76, 58))


def _flies(c, img, bob, spots):
    for fx, fy in spots:
        px(img, int(round(fx * c.k)), int(round((fy + bob) * c.k)), BLACK)
        px(img, int(round((fx - 1) * c.k)), int(round((fy - 1 + bob) * c.k)), BLACK)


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
