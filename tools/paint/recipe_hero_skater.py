"""Вечный скейтер (красный козырёк, жёлтая майка, большие наушники, скейт под мышкой с зубами
и языком, зелёнка на коленях, кость из голени, пластыри, заплывший глаз, щербатая улыбка). Босой.
Ряды side/back/front + idle_*, по 8 кадров. frames(K) -> [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, blob, inter, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11

SHIRT = ramp3((255, 250, 128), (228, 218, 22), (160, 152, 0))
SKIN = ramp3((246, 206, 178), (224, 172, 140), (158, 106, 78))
PANTS = ramp3((104, 104, 120), (74, 74, 90), (44, 44, 58))
VISOR = ramp3((255, 62, 74), (206, 26, 44), (118, 8, 24))
GEAR = ramp3((78, 78, 92), (52, 52, 64), (26, 26, 34))
BOARD = ramp3((212, 152, 90), (160, 102, 52), (92, 56, 26))
ZEL = ramp3((120, 255, 150), (36, 190, 88), (10, 96, 46))
BONE = ramp3((242, 238, 220), (206, 200, 176), (146, 140, 118))
PLASTER = ramp3((242, 216, 168), (208, 176, 120), (144, 114, 70))
TONGUE = ramp3((250, 148, 164), (248, 112, 136), (184, 54, 86))
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 10.5, OY + 29 - ll), (OX + 15.5, OY + 29 - ll), (OX + 15, OY + 36 - ll), (OX + 11, OY + 36 - ll)])
    c.poly(legs, [(OX + 23.5, OY + 29 - lr), (OX + 18.5, OY + 29 - lr), (OX + 19, OY + 36 - lr), (OX + 23, OY + 36 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11, OY + 36 - ll), (OX + 14, OY + 36 - ll), (OX + 15, OY + 37 - ll), (OX + 15, OY + 39 - ll), (OX + 10, OY + 39 - ll), (OX + 10, OY + 37 - ll)])
    c.poly(feet, [(OX + 23, OY + 36 - lr), (OX + 20, OY + 36 - lr), (OX + 19, OY + 37 - lr), (OX + 19, OY + 39 - lr), (OX + 24, OY + 39 - lr), (OX + 24, OY + 37 - lr)])
    knee_l = c.mask()
    c.blob(knee_l, OX + 14, OY + 31 - ll, 2.4, 2, 61, 0.6, 10)
    knee_r = c.mask()
    c.blob(knee_r, OX + 21, OY + 31 - lr, 2.4, 2, 62, 0.6, 10)
    bone = c.mask()
    c.poly(bone, [(OX + 8, OY + 32 - ll), (OX + 12, OY + 31 - ll), (OX + 12, OY + 34 - ll), (OX + 9, OY + 34 - ll)])
    shirt = c.mask()
    c.poly(shirt, [(OX + 9, OY + 17), (OX + 25, OY + 17), (OX + 26, OY + 30), (OX + 8, OY + 30)])
    collar = c.mask()
    c.poly(collar, [(OX + 13, OY + 17), (OX + 21, OY + 17), (OX + 17, OY + 20)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 9, OY + 19), (OX + 4, OY + 28)], 2)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 25, OY + 19), (OX + 30, OY + 25)], 2)
    hand_l = c.mask()
    c.blob(hand_l, OX + 3.6, OY + 28.6, 1.8, 1.8, 63, 0.4, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30.5, OY + 25.5, 1.8, 1.8, 64, 0.4, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 11.5 + bob, 6.8, 6.8, 71, 0.7, 14)
    ear_l = c.mask()
    c.blob(ear_l, OX + 11 + hx, OY + 12 + bob, 1.6, 2, 72, 0.4, 8)
    ear_r = c.mask()
    c.blob(ear_r, OX + 23 + hx, OY + 12 + bob, 1.6, 2, 73, 0.4, 8)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 4.4 + bob, 5.2, 2.2, 74, 0.9, 12)
    c.poly(hair, [(OX + 12.5 + hx, OY + 6 + bob), (OX + 14.5 + hx, OY + 1.6 + bob), (OX + 16 + hx, OY + 5 + bob)])
    c.poly(hair, [(OX + 19 + hx, OY + 5 + bob), (OX + 21 + hx, OY + 1.2 + bob), (OX + 22 + hx, OY + 6 + bob)])
    band = c.mask()
    c.rect(band, OX + 10 + hx, OY + 5 + bob, OX + 24 + hx, OY + 7 + bob)
    brim = c.mask()
    c.poly(brim, [(OX + 8 + hx, OY + 7 + bob), (OX + 26 + hx, OY + 7 + bob), (OX + 25 + hx, OY + 9 + bob), (OX + 9 + hx, OY + 9 + bob)])
    cup_l = c.mask()
    c.blob(cup_l, OX + 10.6 + hx, OY + 12.4 + bob, 2.2, 2.5, 75, 0.5, 10)
    cup_r = c.mask()
    c.blob(cup_r, OX + 23.4 + hx, OY + 12.4 + bob, 2.2, 2.5, 76, 0.5, 10)
    hoop = c.mask()
    c.line(hoop, [(OX + 11 + hx, OY + 10 + bob), (OX + 12 + hx, OY + 3.5 + bob), (OX + 17 + hx, OY + 0.6 + bob), (OX + 22 + hx, OY + 3.5 + bob), (OX + 23 + hx, OY + 10 + bob)], 1)
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 13 + bob, 2, 1.6, 77, 0.3, 8)
    deck = c.mask()
    c.poly(deck, [(OX + 24, OY + 21), (OX + 37, OY + 20.5), (OX + 37, OY + 25.5), (OX + 24, OY + 26)])
    wheel_l = c.mask()
    c.blob(wheel_l, OX + 27, OY + 26.8, 1.5, 1.5, 78, 0.3, 8)
    wheel_r = c.mask()
    c.blob(wheel_r, OX + 34.5, OY + 26.2, 1.5, 1.5, 79, 0.3, 8)
    tongue = c.mask()
    c.poly(tongue, [(OX + 29.5, OY + 25.5), (OX + 32, OY + 25.4), (OX + 31, OY + 29.6), (OX + 30, OY + 29.2)])
    parts = [(legs, SKIN), (feet, SKIN), (knee_l, ZEL), (knee_r, ZEL), (bone, BONE), (shirt, SHIRT), (collar, SHIRT),
             (arm_l, SKIN), (arm_r, SKIN), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ear_l, SKIN), (ear_r, SKIN),
             (hair, BOARD), (band, VISOR), (brim, VISOR), (cup_l, GEAR), (cup_r, GEAR), (hoop, GEAR), (nose, SKIN),
             (deck, BOARD), (wheel_l, GEAR), (wheel_r, GEAR), (tongue, TONGUE)]
    body = union(legs, feet, knee_l, knee_r, bone, shirt, arm_l, arm_r, hand_l, hand_r, head, ear_l, ear_r, hair, band,
                 brim, cup_l, cup_r, hoop, nose, deck, wheel_l, wheel_r, tongue)
    items = [(tongue, TONGUE[1]), (wheel_l, GEAR[1]), (wheel_r, GEAR[1])]
    eyes = [(OX + 21 + hx, OY + 11 + bob, 3, 2, -1 + look, 0)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(45), SHIRT[1])
    _clean_face(c, img, OX + 17 + hx, OY + 12.5 + bob)
    _zelenka(c, img, knee_l, OX + 14, OY + 31 - ll)
    _zelenka(c, img, knee_r, OX + 21, OY + 31 - lr)
    _bone_shard(c, img, bone, OY + 32 - ll)
    _deck_teeth(c, img, OX + 25.6, OY + 25.4, 6)
    _tape(c, img, [(OX + 22 + hx, OY + 14 + bob, 2.6, 1.1), (OX + 6, OY + 24, 2.2, 1), (OX + 18, OY + 35 - lr, 2.6, 1.1)])
    _stripe(c, img, shirt, bob)
    _swollen(c, img, OX + 13.4 + hx, OY + 11 + bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _grin(c, img, hx, bob, mouth, OX + 15, OX + 20, OY + 15.6)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 10.5, OY + 29 - ll), (OX + 15.5, OY + 29 - ll), (OX + 15, OY + 36 - ll), (OX + 11, OY + 36 - ll)])
    c.poly(legs, [(OX + 23.5, OY + 29 - lr), (OX + 18.5, OY + 29 - lr), (OX + 19, OY + 36 - lr), (OX + 23, OY + 36 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11, OY + 36 - ll), (OX + 14, OY + 36 - ll), (OX + 15, OY + 37 - ll), (OX + 15, OY + 39 - ll), (OX + 10, OY + 39 - ll), (OX + 10, OY + 37 - ll)])
    c.poly(feet, [(OX + 23, OY + 36 - lr), (OX + 20, OY + 36 - lr), (OX + 19, OY + 37 - lr), (OX + 19, OY + 39 - lr), (OX + 24, OY + 39 - lr), (OX + 24, OY + 37 - lr)])
    knee_l = c.mask()
    c.blob(knee_l, OX + 14, OY + 31 - ll, 2.4, 2, 81, 0.6, 10)
    knee_r = c.mask()
    c.blob(knee_r, OX + 21, OY + 31 - lr, 2.4, 2, 82, 0.6, 10)
    bone = c.mask()
    c.poly(bone, [(OX + 8, OY + 32 - ll), (OX + 12, OY + 31 - ll), (OX + 12, OY + 34 - ll), (OX + 9, OY + 34 - ll)])
    shirt = c.mask()
    c.poly(shirt, [(OX + 9, OY + 17), (OX + 25, OY + 17), (OX + 26, OY + 30), (OX + 8, OY + 30)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 9, OY + 19), (OX + 4, OY + 28)], 2)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 25, OY + 19), (OX + 30, OY + 25)], 2)
    hand_l = c.mask()
    c.blob(hand_l, OX + 3.6, OY + 28.6, 1.8, 1.8, 83, 0.4, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30.5, OY + 25.5, 1.8, 1.8, 84, 0.4, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 11.5 + bob, 6.8, 6.8, 85, 0.7, 14)
    ear_l = c.mask()
    c.blob(ear_l, OX + 11 + hx, OY + 12 + bob, 1.6, 2, 86, 0.4, 8)
    ear_r = c.mask()
    c.blob(ear_r, OX + 23 + hx, OY + 12 + bob, 1.6, 2, 87, 0.4, 8)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 8 + bob, 6, 4.6, 88, 0.9, 12)
    c.poly(hair, [(OX + 12 + hx, OY + 10 + bob), (OX + 13 + hx, OY + 2 + bob), (OX + 16 + hx, OY + 4 + bob)])
    c.poly(hair, [(OX + 21 + hx, OY + 4 + bob), (OX + 23 + hx, OY + 1 + bob), (OX + 24 + hx, OY + 9 + bob)])
    band = c.mask()
    c.rect(band, OX + 10 + hx, OY + 6 + bob, OX + 24 + hx, OY + 8 + bob)
    strap = c.mask()
    c.rect(strap, OX + 15 + hx, OY + 8 + bob, OX + 19 + hx, OY + 9 + bob)
    cup_l = c.mask()
    c.blob(cup_l, OX + 10.4 + hx, OY + 12.4 + bob, 2.4, 2.8, 89, 0.5, 10)
    cup_r = c.mask()
    c.blob(cup_r, OX + 23.6 + hx, OY + 12.4 + bob, 2.4, 2.8, 90, 0.5, 10)
    hoop = c.mask()
    c.line(hoop, [(OX + 11 + hx, OY + 9 + bob), (OX + 13 + hx, OY + 3 + bob), (OX + 17 + hx, OY + 1 + bob), (OX + 21 + hx, OY + 3 + bob), (OX + 23 + hx, OY + 9 + bob)], 1)
    deck = c.mask()
    c.poly(deck, [(OX + 24, OY + 21), (OX + 37, OY + 20.5), (OX + 37, OY + 25.5), (OX + 24, OY + 26)])
    wheel_l = c.mask()
    c.blob(wheel_l, OX + 27, OY + 26.8, 1.5, 1.5, 91, 0.3, 8)
    wheel_r = c.mask()
    c.blob(wheel_r, OX + 34.5, OY + 26.2, 1.5, 1.5, 92, 0.3, 8)
    parts = [(legs, SKIN), (feet, SKIN), (knee_l, ZEL), (knee_r, ZEL), (bone, BONE), (shirt, SHIRT), (arm_l, SKIN),
             (arm_r, SKIN), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ear_l, SKIN), (ear_r, SKIN), (hair, BOARD),
             (band, VISOR), (strap, VISOR), (cup_l, GEAR), (cup_r, GEAR), (hoop, GEAR), (deck, BOARD), (wheel_l, GEAR),
             (wheel_r, GEAR)]
    body = union(legs, feet, knee_l, knee_r, bone, shirt, arm_l, arm_r, hand_l, hand_r, head, ear_l, ear_r, hair, band,
                 strap, cup_l, cup_r, hoop, deck, wheel_l, wheel_r)
    items = [(wheel_l, GEAR[1]), (wheel_r, GEAR[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(42), SHIRT[1])
    _zelenka(c, img, knee_l, OX + 14, OY + 31 - ll)
    _zelenka(c, img, knee_r, OX + 21, OY + 31 - lr)
    _bone_shard(c, img, bone, OY + 32 - ll)
    _deck_teeth(c, img, OX + 25.6, OY + 25.4, 6)
    _tape(c, img, [(OX + 6, OY + 24, 2.2, 1), (OX + 21, OY + 20, 2.6, 1.1)])
    _stripe(c, img, shirt, bob)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 29 - la), (OX + 18, OY + 29 - la), (OX + 18 + sa, OY + 36 - la), (OX + 14 + sa, OY + 36 - la)])
    c.poly(leg_a, [(OX + 14 + sa, OY + 36 - la), (OX + 18 + sa, OY + 36 - la), (OX + 18 + sa, OY + 39 - la), (OX + 11 + sa, OY + 39 - la), (OX + 11 + sa, OY + 37 - la), (OX + 12 + sa, OY + 36 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 29 - lb), (OX + 18, OY + 29 - lb), (OX + 18 + sb, OY + 36 - lb), (OX + 14 + sb, OY + 36 - lb)])
    c.poly(leg_b, [(OX + 14 + sb, OY + 36 - lb), (OX + 18 + sb, OY + 36 - lb), (OX + 18 + sb, OY + 39 - lb), (OX + 11 + sb, OY + 39 - lb), (OX + 11 + sb, OY + 37 - lb), (OX + 12 + sb, OY + 36 - lb)])
    knee = c.mask()
    c.blob(knee, OX + 15 + sa, OY + 31 - la, 2.4, 2, 61, 0.6, 10)
    bone = c.mask()
    c.poly(bone, [(OX + 6 + sa, OY + 31 - la), (OX + 11 + sa, OY + 31 - la), (OX + 11 + sa, OY + 34 - la), (OX + 8 + sa, OY + 34 - la)])
    shirt = c.mask()
    c.poly(shirt, [(OX + 10, OY + 17), (OX + 24, OY + 17), (OX + 25, OY + 30), (OX + 9, OY + 30)])
    collar = c.mask()
    c.poly(collar, [(OX + 14, OY + 17), (OX + 17, OY + 17), (OX + 15, OY + 20)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 22, OY + 19), (OX + 26 - arm, OY + 26)], 2)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 12, OY + 19), (OX + 6 + arm, OY + 27)], 2)
    hand_near = c.mask()
    c.blob(hand_near, OX + 5.5 + arm, OY + 27.5, 1.8, 1.8, 62, 0.4, 8)
    head = c.mask()
    c.blob(head, OX + 16 + hx, OY + 11.5 + bob, 6.9, 7, 71, 0.7, 14)
    ear = c.mask()
    c.blob(ear, OX + 17 + hx, OY + 12 + bob, 1.6, 2, 72, 0.4, 8)
    hair = c.mask()
    c.blob(hair, OX + 18 + hx, OY + 4.6 + bob, 5, 2.4, 73, 0.9, 12)
    c.poly(hair, [(OX + 21 + hx, OY + 5 + bob), (OX + 23 + hx, OY + 1.2 + bob), (OX + 24 + hx, OY + 6 + bob)])
    c.poly(hair, [(OX + 13 + hx, OY + 6 + bob), (OX + 13.5 + hx, OY + 1.8 + bob), (OX + 16 + hx, OY + 5 + bob)])
    band = c.mask()
    c.rect(band, OX + 10 + hx, OY + 5 + bob, OX + 23 + hx, OY + 7 + bob)
    brim = c.mask()
    c.poly(brim, [(OX + 2 + hx, OY + 7 + bob), (OX + 21 + hx, OY + 7 + bob), (OX + 21 + hx, OY + 9 + bob), (OX + 2 + hx, OY + 9.5 + bob)])
    cup = c.mask()
    c.blob(cup, OX + 17 + hx, OY + 12.4 + bob, 2.4, 2.5, 74, 0.5, 10)
    hoop = c.mask()
    c.line(hoop, [(OX + 17 + hx, OY + 10 + bob), (OX + 18 + hx, OY + 3 + bob), (OX + 22 + hx, OY + 2.4 + bob), (OX + 24 + hx, OY + 9 + bob)], 1)
    nose = c.mask()
    c.blob(nose, OX + 9.5 + hx, OY + 12.5 + bob, 2, 1.7, 75, 0.3, 8)
    deck = c.mask()
    c.poly(deck, [(OX + 4, OY + 22), (OX + 17, OY + 21.5), (OX + 17, OY + 26.5), (OX + 4, OY + 27)])
    wheel_a = c.mask()
    c.blob(wheel_a, OX + 7, OY + 27.8, 1.5, 1.5, 76, 0.3, 8)
    wheel_b = c.mask()
    c.blob(wheel_b, OX + 14, OY + 27.2, 1.5, 1.5, 77, 0.3, 8)
    tongue = c.mask()
    c.poly(tongue, [(OX + 2.5, OY + 26.5), (OX + 5.5, OY + 26.4), (OX + 4.5, OY + 30.6), (OX + 3, OY + 30.2)])
    parts = [(leg_a, SKIN), (leg_b, SKIN), (knee, ZEL), (bone, BONE), (shirt, SHIRT), (collar, SHIRT), (arm_far, SKIN),
             (arm_near, SKIN), (hand_near, SKIN), (head, SKIN), (ear, SKIN), (hair, BOARD), (band, VISOR), (brim, VISOR),
             (cup, GEAR), (hoop, GEAR), (nose, SKIN), (deck, BOARD), (wheel_a, GEAR), (wheel_b, GEAR), (tongue, TONGUE)]
    body = union(leg_a, leg_b, knee, bone, shirt, collar, arm_far, arm_near, hand_near, head, ear, hair, band, brim, cup,
                 hoop, nose, deck, wheel_a, wheel_b, tongue)
    items = [(tongue, TONGUE[1]), (wheel_a, GEAR[1]), (wheel_b, GEAR[1])]
    eyes = [(OX + 12 + hx, OY + 11 + bob, 3, 2, -1, 0)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(43), SHIRT[1])
    _clean_face(c, img, OX + 14 + hx, OY + 12.5 + bob)
    _zelenka(c, img, knee, OX + 15 + sa, OY + 31 - la)
    _bone_shard(c, img, bone, OY + 31 - la)
    _deck_teeth(c, img, OX + 4.6, OY + 26.4, 6)
    _tape(c, img, [(OX + 20 + hx, OY + 14 + bob, 2.6, 1.1), (OX + 7, OY + 24, 2.2, 1)])
    _stripe(c, img, shirt, bob)
    _swollen(c, img, OX + 12 + hx, OY + 11 + bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _grin(c, img, hx, bob, mouth, OX + 8, OX + 13, OY + 16.6)
    return img


def _clean_face(c, img, cx, cy):
    face = c.mask()
    c.blob(face, cx, cy, 5.2, 4.4, 170, 0.4, 12)
    a = np.array(img)
    area = np.array(face) > 0
    rot = np.zeros(area.shape, bool)
    for col in ((210, 30, 60), (120, 10, 40), (60, 190, 120), (240, 235, 80)):
        rot |= (a[:, :, 0] == col[0]) & (a[:, :, 1] == col[1]) & (a[:, :, 2] == col[2])
    hit = Image.fromarray(((area & rot) * 255).astype("uint8"), "L")
    paint(img, hit, SKIN[1])


def _zelenka(c, img, mask, cx, cy):
    for dx, dy in ((-0.6, -0.4), (0.6, 0.2), (-0.2, 0.7)):
        px(img, int(round((cx + dx) * c.k)), int(round((cy + dy) * c.k)), ZEL[0])
    drips = c.mask()
    c.line(drips, [(cx, cy + 1.4), (cx + 0.6, cy + 3)], 1)
    paint(img, inter(drips, mask), ZEL[1])


def _bone_shard(c, img, bone, y):
    tip = c.mask()
    c.rect(tip, OX + 8, y + 1, OX + 9, y + 2)
    paint(img, inter(tip, bone), BONE[0])
    socket = c.mask()
    c.rect(socket, OX + 10, y + 1, OX + 11.5, y + 3.5)
    paint(img, inter(socket, bone), (150, 30, 44))


def _deck_teeth(c, img, x0, y0, count):
    for i in range(count):
        px(img, int(round((x0 + i * 1.6) * c.k)), int(round((y0 - 0.2) * c.k)), BONE[0])
    for i in range(3):
        px(img, int(round((x0 + 2 + i * 2.4) * c.k)), int(round((y0 + 0.6) * c.k)), BLACK)


def _tape(c, img, spots):
    for cx, cy, w, h in spots:
        pad = c.mask()
        c.rect(pad, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        paint(img, pad, PLASTER[1])
        mark = c.mask()
        c.line(mark, [(cx - w / 3, cy), (cx + w / 3, cy)], 1)
        paint(img, mark, (180, 120, 96))


def _stripe(c, img, shirt, bob):
    for sx in range(2):
        line = c.mask()
        c.line(line, [(OX + 8 + sx * 17, OY + 18), (OX + 8 + sx * 17, OY + 29)], 1)
        paint(img, inter(line, shirt), SHIRT[2])


def _swollen(c, img, cx, cy):
    puff = c.mask()
    c.blob(puff, cx, cy, 2.6, 2.2, 150, 0.4, 10)
    paint(img, puff, SKIN[0])
    bruise = c.mask()
    c.blob(bruise, cx - 0.6, cy + 1, 1.4, 0.9, 151, 0.5, 8)
    paint(img, inter(bruise, puff), (132, 74, 100))
    slit = c.mask()
    c.line(slit, [(cx - 1.8, cy), (cx + 1.8, cy)], 1)
    paint(img, slit, BLACK)


def _grin(c, img, hx, bob, mouth, x0, x1, y):
    mth = c.mask()
    c.rect(mth, x0 + hx, y + bob, x1 + hx, y + 1.8 + bob + mouth)
    paint(img, mth, BLACK)
    for tx in (x0 + 0.6, x0 + 2, x1 - 1.4):
        px(img, int(round((tx + hx) * c.k)), int(round((y + bob) * c.k)), BONE[0])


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
