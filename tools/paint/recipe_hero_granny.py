"""Герой Granny: злая бабка со скамейки в жёлтом гороховом платке, толстых очках,
слишком широкой акульей ухмылке, цветастом халате, клюке, горбу с третьей рукой
и авоське с семечками и живыми глазами. Босая, вены на ногах. Ряды: side/back/front + idle_*, по 8 кадров.
frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, blob, inter, minus, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11
FOOT = 51

SKIN = ramp3((242, 216, 198), (208, 172, 150), (136, 100, 82))
HAIR = ramp3((236, 236, 236), (186, 186, 192), (118, 118, 126))
SCARF = ramp3((255, 252, 96), (226, 206, 0), (148, 130, 0))
ROBE = ramp3((255, 96, 198), (206, 38, 148), (126, 12, 90))
ROBE4 = (98, 10, 68)
CANE = ramp3((180, 130, 70), (124, 84, 40), (62, 40, 16))
BAG = ramp3((204, 242, 124), (152, 206, 80), (96, 140, 46))
GLASS = ramp3((90, 90, 100), (38, 38, 46), (16, 16, 20))
VEIN = (86, 108, 178)
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 10, OY + 32 - ll), (OX + 14, OY + 32 - ll), (OX + 13.5, OY + 37 - ll), (OX + 10.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 17, OY + 32 - lr), (OX + 21, OY + 32 - lr), (OX + 20.5, OY + 37 - lr), (OX + 17.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 10.5, OY + 37 - ll), (OX + 13.5, OY + 37 - ll), (OX + 13.5, OY + 40 - ll), (OX + 9.5, OY + 40 - ll), (OX + 9.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 17.5, OY + 37 - lr), (OX + 20.5, OY + 37 - lr), (OX + 21.5, OY + 38 - lr), (OX + 21.5, OY + 40 - lr), (OX + 17.5, OY + 40 - lr)])
    hump = c.mask()
    c.blob(hump, OX + 17 + hx, OY + 18 + bob, 11, 5.5, 201, 0.8, 12)
    coat = c.mask()
    c.poly(coat, [(OX + 7, OY + 19), (OX + 27, OY + 19), (OX + 31, OY + 35), (OX + 3, OY + 35)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 8, OY + 21), (OX + 6, OY + 25)], 4)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 26, OY + 21), (OX + 28, OY + 26)], 4)
    hand_l = c.mask()
    c.blob(hand_l, OX + 6, OY + 25, 2, 2, 202, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 28, OY + 27, 2, 2, 203, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 16 + hx, OY + 13 + bob, 6.5, 6, 204, 0.8, 14)
    scarf = c.mask()
    c.blob(scarf, OX + 16 + hx, OY + 6 + bob, 9, 4.5, 205, 0.7, 14)
    knot = c.mask()
    c.blob(knot, OX + 8 + hx, OY + 11 + bob, 2.4, 2.4, 206, 0.4, 8)
    tail_a = c.mask()
    c.poly(tail_a, [(OX + 8 + hx, OY + 12 + bob), (OX + 5 + hx, OY + 17 + bob), (OX + 7 + hx, OY + 18 + bob), (OX + 9 + hx, OY + 13 + bob)])
    tail_b = c.mask()
    c.poly(tail_b, [(OX + 8 + hx, OY + 12 + bob), (OX + 4 + hx, OY + 14 + bob), (OX + 5 + hx, OY + 15 + bob), (OX + 9 + hx, OY + 13 + bob)])
    hair = c.mask()
    c.blob(hair, OX + 10 + hx, OY + 17 + bob, 2.5, 3.5, 207, 0.9, 10)
    nose = c.mask()
    c.blob(nose, OX + 16 + hx, OY + 15.5 + bob, 2.2, 2.0, 208, 0.3, 8)
    arm3 = c.mask()
    c.line(arm3, [(OX + 7, OY + 16 + bob), (OX + 4, OY + 11 + bob)], 2)
    palm3 = c.mask()
    c.blob(palm3, OX + 3.5, OY + 10 + bob, 2, 2, 209, 0.3, 8)
    for fx in range(3):
        c.line(arm3, [(OX + 3 + fx * 1.2, OY + 9 + bob), (OX + 2.6 + fx * 1.2, OY + 6 + bob)], 1)
    tips3 = [(OX + 2.6 + fx * 1.2, OY + 5.6) for fx in range(3)]
    cane = c.mask()
    c.rect(cane, OX + 28, OY + 23, OX + 29, OY + 40)
    c.line(cane, [(OX + 28, OY + 23), (OX + 27, OY + 20), (OX + 24, OY + 20), (OX + 24, OY + 22)], 1)
    bag = c.mask()
    c.blob(bag, OX + 5, OY + 31, 4, 5, 210, 0.7, 10)
    handle = c.mask()
    c.line(handle, [(OX + 5, OY + 26), (OX + 6, OY + 24)], 1)
    eye_a = c.mask()
    c.blob(eye_a, OX + 4, OY + 29, 2, 2, 211, 0.2, 8)
    eye_b = c.mask()
    c.blob(eye_b, OX + 7, OY + 32, 1.7, 1.7, 212, 0.2, 8)
    iris_a = c.mask()
    c.blob(iris_a, OX + 4.5, OY + 29.5, 1, 1, 213, 0.2, 6)
    iris_b = c.mask()
    c.blob(iris_b, OX + 7.5, OY + 32.5, 0.9, 0.9, 214, 0.2, 6)
    lens_o = c.mask()
    c.blob(lens_o, OX + 13 + hx, OY + 14 + bob, 4.0, 3.6, 215, 0.2, 12)
    lens_i = c.mask()
    c.blob(lens_i, OX + 13 + hx, OY + 14 + bob, 3.1, 2.9, 216, 0.2, 12)
    lens_a = minus(lens_o, lens_i)
    lens2_o = c.mask()
    c.blob(lens2_o, OX + 20 + hx, OY + 13 + bob, 3.2, 3.0, 217, 0.2, 12)
    lens2_i = c.mask()
    c.blob(lens2_i, OX + 20 + hx, OY + 13 + bob, 2.4, 2.2, 218, 0.2, 12)
    lens_b = minus(lens2_o, lens2_i)
    bridge = c.mask()
    c.line(bridge, [(OX + 16 + hx, OY + 14 + bob), (OX + 18 + hx, OY + 13 + bob)], 1)
    temple = c.mask()
    c.line(temple, [(OX + 10 + hx, OY + 13 + bob), (OX + 9 + hx, OY + 16 + bob)], 1)
    parts = [(legs, SKIN), (feet, SKIN), (coat, ROBE), (hump, ROBE), (sl_l, ROBE), (sl_r, ROBE), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (hair, HAIR), (nose, SKIN), (scarf, SCARF), (knot, SCARF), (tail_a, SCARF), (tail_b, SCARF), (arm3, SKIN), (palm3, SKIN)]
    body = union(legs, feet, coat, hump, sl_l, sl_r, hand_l, hand_r, head, hair, nose, scarf, knot, tail_a, tail_b, arm3, palm3, cane, bag, handle, eye_a, eye_b)
    items = [(nose, (196, 120, 112)), (cane, CANE[1]), (bag, BAG[1]), (handle, BAG[2]), (eye_a, (238, 238, 244)), (eye_b, (232, 232, 240)), (iris_a, (96, 128, 196)), (iris_b, (150, 120, 60)), (lens_a, GLASS[1]), (lens_b, GLASS[1]), (bridge, GLASS[1]), (temple, GLASS[2])]
    eyes = [(OX + 13 + hx, OY + 14 + bob, 2, 1, 1 + look, 0), (OX + 20 + hx, OY + 13 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(31), ROBE[1])
    _dots(c, img, scarf, bob, hx)
    _flowers(c, img, coat, bob)
    _torn(c, img, coat, bob)
    _glasses(c, img, lens_a, lens_b, bob)
    _grin(c, img, bob, hx, mouth, 0)
    _seeds(c, img, bob, hx, 0)
    _bag_net(c, img, bag, OX + 5, bob)
    _bag_pupils(c, img, [(OX + 4.6, OY + 29.4), (OX + 7.5, OY + 32.4)], bob, blink)
    _veins(c, img, union(legs, feet), bob, 0)
    _third_hand_nails(c, img, tips3, bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 10, OY + 32 - ll), (OX + 14, OY + 32 - ll), (OX + 13.5, OY + 37 - ll), (OX + 10.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 17, OY + 32 - lr), (OX + 21, OY + 32 - lr), (OX + 20.5, OY + 37 - lr), (OX + 17.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 10.5, OY + 37 - ll), (OX + 13.5, OY + 37 - ll), (OX + 13.5, OY + 40 - ll), (OX + 9.5, OY + 40 - ll), (OX + 9.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 17.5, OY + 37 - lr), (OX + 20.5, OY + 37 - lr), (OX + 21.5, OY + 38 - lr), (OX + 21.5, OY + 40 - lr), (OX + 17.5, OY + 40 - lr)])
    hump = c.mask()
    c.blob(hump, OX + 17 + hx, OY + 19 + bob, 11, 7, 221, 0.9, 14)
    coat = c.mask()
    c.poly(coat, [(OX + 7, OY + 19), (OX + 27, OY + 19), (OX + 31, OY + 35), (OX + 3, OY + 35)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 8, OY + 20), (OX + 6, OY + 26)], 4)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 26, OY + 20), (OX + 28, OY + 26)], 4)
    hand_l = c.mask()
    c.blob(hand_l, OX + 6, OY + 26, 2, 2, 222, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 28, OY + 27, 2, 2, 223, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 16 + hx, OY + 13 + bob, 6.5, 6, 224, 0.8, 14)
    scarf = c.mask()
    c.blob(scarf, OX + 16 + hx, OY + 9 + bob, 9.5, 6.5, 225, 0.7, 14)
    knot = c.mask()
    c.blob(knot, OX + 23 + hx, OY + 13 + bob, 2.4, 2.4, 226, 0.4, 8)
    tail_a = c.mask()
    c.poly(tail_a, [(OX + 23 + hx, OY + 14 + bob), (OX + 26 + hx, OY + 19 + bob), (OX + 24 + hx, OY + 20 + bob), (OX + 22 + hx, OY + 15 + bob)])
    hair = c.mask()
    c.blob(hair, OX + 10 + hx, OY + 16 + bob, 2.5, 3, 227, 0.9, 10)
    arm3 = c.mask()
    c.line(arm3, [(OX + 24, OY + 16 + bob), (OX + 27, OY + 11 + bob)], 2)
    palm3 = c.mask()
    c.blob(palm3, OX + 27, OY + 10 + bob, 2, 2, 228, 0.3, 8)
    for fx in range(3):
        c.line(arm3, [(OX + 26.4 + fx, OY + 9.5 + bob), (OX + 26.8 + fx, OY + 7 + bob)], 1)
    tips3 = [(OX + 26.8 + fx, OY + 6.6) for fx in range(3)]
    cane = c.mask()
    c.rect(cane, OX + 29, OY + 24, OX + 30, OY + 40)
    bag = c.mask()
    c.blob(bag, OX + 3, OY + 31, 4, 5, 229, 0.7, 10)
    parts = [(legs, SKIN), (feet, SKIN), (hump, ROBE), (coat, ROBE), (sl_l, ROBE), (sl_r, ROBE), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (hair, HAIR), (scarf, SCARF), (knot, SCARF), (tail_a, SCARF), (arm3, SKIN), (palm3, SKIN)]
    body = union(legs, feet, hump, coat, sl_l, sl_r, hand_l, hand_r, head, hair, scarf, knot, tail_a, arm3, palm3, cane, bag)
    items = [(cane, CANE[1]), (bag, BAG[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(32), ROBE[1])
    _dots(c, img, scarf, bob, hx)
    _flowers(c, img, coat, bob)
    _torn(c, img, coat, bob)
    _hump_shade(c, img, hump, bob, OX + 7, OX + 27, OY + 16, OY + 25)
    _bag_net(c, img, bag, OX + 3, bob)
    _veins(c, img, union(legs, feet), bob, 0)
    _third_hand_nails(c, img, tips3, bob)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 32 - la), (OX + 17, OY + 32 - la), (OX + 17 + sa, OY + 37 - la), (OX + 14 + sa, OY + 37 - la)])
    c.poly(leg_a, [(OX + 14 + sa, OY + 37 - la), (OX + 17 + sa, OY + 37 - la), (OX + 17 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la), (OX + 12 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 32 - lb), (OX + 17, OY + 32 - lb), (OX + 17 + sb, OY + 37 - lb), (OX + 14 + sb, OY + 37 - lb)])
    c.poly(leg_b, [(OX + 14 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb), (OX + 12 + sb, OY + 37 - lb)])
    hump = c.mask()
    c.blob(hump, OX + 21 + hx, OY + 18 + bob, 8, 6, 231, 0.9, 14)
    coat = c.mask()
    c.poly(coat, [(OX + 9, OY + 19), (OX + 27, OY + 19), (OX + 29, OY + 35), (OX + 7, OY + 35)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 19, OY + 21), (OX + 19 - arm, OY + 27)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 13, OY + 21), (OX + 10 + arm, OY + 27)], 4)
    hand = c.mask()
    c.blob(hand, OX + 10 + arm, OY + 28, 2, 2, 232, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 13 + hx, OY + 13 + bob, 6, 6, 233, 0.8, 12)
    scarf = c.mask()
    c.blob(scarf, OX + 14 + hx, OY + 6 + bob, 8, 4.5, 234, 0.7, 14)
    knot = c.mask()
    c.blob(knot, OX + 20 + hx, OY + 12 + bob, 2.4, 2.4, 235, 0.4, 8)
    tail_a = c.mask()
    c.poly(tail_a, [(OX + 20 + hx, OY + 13 + bob), (OX + 23 + hx, OY + 18 + bob), (OX + 21 + hx, OY + 19 + bob), (OX + 19 + hx, OY + 14 + bob)])
    nose = c.mask()
    c.poly(nose, [(OX + 8 + hx, OY + 13 + bob), (OX + 4 + hx, OY + 15 + bob), (OX + 5 + hx, OY + 16 + bob), (OX + 8 + hx, OY + 15 + bob)])
    hair = c.mask()
    c.blob(hair, OX + 9 + hx, OY + 17 + bob, 2.2, 3, 236, 0.9, 10)
    arm3 = c.mask()
    c.line(arm3, [(OX + 24, OY + 14 + bob), (OX + 27, OY + 9 + bob)], 2)
    palm3 = c.mask()
    c.blob(palm3, OX + 27, OY + 8 + bob, 2, 2, 237, 0.3, 8)
    for fx in range(3):
        c.line(arm3, [(OX + 26.4 + fx, OY + 7.5 + bob), (OX + 26.6 + fx, OY + 5 + bob)], 1)
    tips3 = [(OX + 26.6 + fx, OY + 4.6) for fx in range(3)]
    cane = c.mask()
    c.rect(cane, OX + 9, OY + 26, OX + 10, OY + 40)
    c.line(cane, [(OX + 10, OY + 26), (OX + 12, OY + 23), (OX + 14, OY + 24), (OX + 14, OY + 26)], 1)
    bag = c.mask()
    c.blob(bag, OX + 27, OY + 30, 4, 5, 238, 0.7, 10)
    eye_a = c.mask()
    c.blob(eye_a, OX + 26, OY + 28, 1.8, 1.8, 239, 0.2, 8)
    iris_a = c.mask()
    c.blob(iris_a, OX + 26.5, OY + 28.5, 0.9, 0.9, 240, 0.2, 6)
    lens_o = c.mask()
    c.blob(lens_o, OX + 10 + hx, OY + 13 + bob, 3.2, 3.0, 241, 0.2, 12)
    lens_i = c.mask()
    c.blob(lens_i, OX + 10 + hx, OY + 13 + bob, 2.4, 2.2, 242, 0.2, 12)
    lens_a = minus(lens_o, lens_i)
    temple = c.mask()
    c.line(temple, [(OX + 13 + hx, OY + 12 + bob), (OX + 16 + hx, OY + 12 + bob)], 1)
    parts = [(leg_a, SKIN), (leg_b, SKIN), (hump, ROBE), (coat, ROBE), (arm_far, ROBE), (arm_near, ROBE), (hand, SKIN), (head, SKIN), (hair, HAIR), (nose, SKIN), (scarf, SCARF), (knot, SCARF), (tail_a, SCARF), (arm3, SKIN), (palm3, SKIN)]
    body = union(leg_a, leg_b, hump, coat, arm_far, arm_near, hand, head, hair, nose, scarf, knot, tail_a, arm3, palm3, cane, bag, eye_a)
    items = [(nose, (196, 120, 112)), (cane, CANE[1]), (bag, BAG[1]), (eye_a, (238, 238, 244)), (iris_a, (96, 128, 196)), (lens_a, GLASS[1]), (temple, GLASS[2])]
    eyes = [(OX + 10 + hx, OY + 13 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(33), ROBE[1])
    _dots(c, img, scarf, bob, hx)
    _flowers(c, img, coat, bob)
    _torn(c, img, coat, bob)
    _hump_shade(c, img, hump, bob, OX + 15, OX + 29, OY + 14, OY + 23)
    _glasses(c, img, lens_a, c.mask(), bob)
    _grin(c, img, bob, hx, mouth, -3)
    _seeds(c, img, bob, hx, -3)
    _bag_net(c, img, bag, OX + 27, bob)
    _bag_pupils(c, img, [(OX + 26.5, OY + 28.5)], bob, blink)
    _veins(c, img, union(leg_a, leg_b), bob, -3)
    _third_hand_nails(c, img, tips3, bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    return img


def _dots(c, img, scarf, bob, hx):
    for dx, dy, r in [(-5, 0, 1.2), (-1, -2, 1.1), (3, 0, 1.2), (-3, 3, 1.0), (5, 3, 1.0), (1, 2, 0.9)]:
        dot = c.mask()
        c.blob(dot, OX + 16 + hx + dx, OY + 6 + bob + dy, r, r, 251 + dx * 3 + dy, 0.2, 6)
        paint(img, inter(dot, scarf), (250, 246, 232))


def _flowers(c, img, coat, bob):
    for fx, fy in [(OX + 9, OY + 25), (OX + 22, OY + 23), (OX + 6, OY + 31), (OX + 25, OY + 30), (OX + 15, OY + 30)]:
        for ang in range(4):
            petal = c.mask()
            c.blob(petal, fx + math.cos(math.radians(ang * 90)) * 1.2, fy + bob + math.sin(math.radians(ang * 90)) * 1.2, 0.9, 0.9, 252 + ang + fx, 0.2, 6)
            paint(img, inter(petal, coat), (250, 240, 225))
        dot = c.mask()
        c.blob(dot, fx, fy + bob, 0.8, 0.8, 253 + fx, 0.2, 6)
        paint(img, inter(dot, coat), (250, 210, 60))


def _hump_shade(c, img, hump, bob, x0, x1, y0, y1):
    light = c.mask()
    c.line(light, [(x0, y0 + bob), (x0 + 1, y0 - 1 + bob), (x1 - 1, y0 - 1 + bob), (x1, y0 + bob)], 1)
    paint(img, inter(light, hump), ROBE[0])
    dark = c.mask()
    c.line(dark, [(x0, y1 + bob), (x0 + 1, y1 + 1 + bob), (x1 - 1, y1 + 1 + bob), (x1, y1 + bob)], 1)
    paint(img, inter(dark, hump), ROBE4)


def _torn(c, img, coat, bob):
    for cx in range(6, 32, 4):
        torn = c.mask()
        c.line(torn, [(cx, OY + 33 + bob), (cx + 1, OY + 35 + bob)], 1)
        paint(img, inter(torn, coat), ROBE4)


def _glasses(c, img, lens_a, lens_b, bob):
    for lens, ox in ((lens_a, 11), (lens_b, 18)):
        shine = c.mask()
        c.blob(shine, OX + ox, OY + 12 + bob, 0.8, 0.8, 263 + ox, 0.2, 6)
        paint(img, inter(shine, lens), (220, 250, 255))
    crack = c.mask()
    c.line(crack, [(OX + 11, OY + 12 + bob), (OX + 13, OY + 14 + bob), (OX + 11, OY + 16 + bob)], 1)
    paint(img, inter(crack, lens_a), GLASS[2])


def _grin(c, img, bob, hx, mouth, dx):
    m = c.mask()
    c.poly(m, [(OX + 8 + hx + dx, OY + 17 + bob), (OX + 24 + hx + dx, OY + 16 + bob), (OX + 23 + hx + dx, OY + 19 + bob + mouth), (OX + 9 + hx + dx, OY + 20 + bob + mouth)])
    paint(img, m, (52, 8, 18))
    for tx in range(9, 24, 3):
        t = c.mask()
        c.poly(t, [(OX + tx + hx + dx, OY + 17 + bob), (OX + tx + 2 + hx + dx, OY + 17 + bob), (OX + tx + 1 + hx + dx, OY + 19 + bob)])
        paint(img, t, (240, 236, 222))
    for tx in range(10, 24, 4):
        t = c.mask()
        c.poly(t, [(OX + tx + hx + dx, OY + 20 + bob + mouth), (OX + tx + 2 + hx + dx, OY + 20 + bob + mouth), (OX + tx + 1 + hx + dx, OY + 18 + bob)])
        paint(img, t, (230, 224, 208))


def _seeds(c, img, bob, hx, dx):
    for sx, sy in [(OX + 11, OY + 18), (OX + 16, OY + 19), (OX + 20, OY + 17), (OX + 13, OY + 20)]:
        husk = c.mask()
        c.rect(husk, sx + hx + dx, sy + bob, sx + 1 + hx + dx, sy + 1 + bob)
        paint(img, husk, (168, 132, 70))
    drip = c.mask()
    c.rect(drip, OX + 8 + hx + dx, OY + 19 + bob, OX + 9 + hx + dx, OY + 22 + bob)
    paint(img, drip, (176, 18, 42))
    px(img, int(round((OX + 8 + hx + dx) * c.k)), int(round((OY + 22 + bob) * c.k)), (176, 18, 42))


def _bag_net(c, img, bag, cx, bob):
    for i in range(-4, 5, 2):
        net_a = c.mask()
        c.line(net_a, [(cx + i, OY + 27 + bob), (cx - i, OY + 35 + bob)], 1)
        paint(img, inter(net_a, bag), BAG[2])
        net_b = c.mask()
        c.line(net_b, [(cx - i, OY + 27 + bob), (cx + i, OY + 35 + bob)], 1)
        paint(img, inter(net_b, bag), BAG[2])


def _bag_pupils(c, img, spots, bob, blink):
    for sx, sy in spots:
        if blink:
            lid = c.mask()
            c.line(lid, [(sx - 1.2, sy + bob), (sx + 1.2, sy + bob)], 1)
            paint(img, lid, BLACK)
        else:
            px(img, int(round(sx * c.k)), int(round((sy + bob) * c.k)), BLACK)


def _veins(c, img, legs, bob, dx):
    for lx in (OX + 11, OX + 18):
        for vx in (0, 1):
            vein = c.mask()
            c.line(vein, [(lx + vx + dx, OY + 33 + bob), (lx + 1 - vx + dx, OY + 36 + bob), (lx + vx + dx, OY + 38 + bob)], 1)
            paint(img, inter(vein, legs), VEIN)


def _third_hand_nails(c, img, tips, bob):
    for tx, ty in tips:
        nail = c.mask()
        c.rect(nail, tx, ty + bob, tx + 0.9, ty + 1.5)
        paint(img, nail, (90, 60, 50))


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
