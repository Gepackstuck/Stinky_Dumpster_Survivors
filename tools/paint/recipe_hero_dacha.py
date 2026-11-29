"""Тётя Зина с дачи (соломенная шляпа с зубастыми цветами, розовое платье, белый фартук,
ведро с навозом и червями, рассада из ушей и со спины, лопатка в крови, длинные ногти). Босая.
Ряды side/back/front + idle_*, по 8 кадров. frames(K) -> [(имя_ряда, [Image])] в плотности K."""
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

DRESS = ramp3((255, 102, 190), (206, 44, 148), (120, 16, 86))
APRON = ramp3((246, 242, 230), (208, 202, 186), (138, 132, 116))
SKIN = ramp3((252, 202, 170), (232, 172, 136), (166, 108, 80))
STRAW = ramp3((252, 228, 122), (214, 180, 64), (138, 110, 32))
FLOWER = ramp3((255, 58, 98), (204, 20, 64), (120, 8, 34))
SPROUT = ramp3((150, 226, 92), (84, 166, 42), (36, 92, 20))
BUCKET = ramp3((210, 210, 216), (148, 148, 158), (82, 82, 92))
MANURE = ramp3((130, 92, 52), (90, 60, 32), (48, 30, 14))
HAIR = ramp3((176, 170, 156), (128, 122, 110), (78, 74, 66))
CHEEK = (238, 128, 156)
WORM = CHEEK
BLOOD = (196, 22, 42)
RIM = (80, 255, 60)


def _petals(c, cx, cy, size, seed):
    m = c.mask()
    for dx, dy in ((0, -1), (0.9, -0.5), (0.9, 0.5), (0, 1), (-0.9, 0.5), (-0.9, -0.5)):
        c.blob(m, cx + dx * size, cy + dy * size, size * 0.8, size * 0.8, seed + int(dx * 7) + int(dy * 5), 0.5, 8)
    return m


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 30 - ll), (OX + 16, OY + 30 - ll), (OX + 15.5, OY + 36 - ll), (OX + 11.5, OY + 36 - ll)])
    c.poly(legs, [(OX + 19, OY + 30 - lr), (OX + 24, OY + 30 - lr), (OX + 23.5, OY + 36 - lr), (OX + 19.5, OY + 36 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11.5, OY + 36 - ll), (OX + 14.5, OY + 36 - ll), (OX + 15.5, OY + 37 - ll), (OX + 15.5, OY + 39 - ll), (OX + 10.5, OY + 39 - ll), (OX + 10.5, OY + 37 - ll)])
    c.poly(feet, [(OX + 20.5, OY + 36 - lr), (OX + 23.5, OY + 36 - lr), (OX + 24.5, OY + 37 - lr), (OX + 24.5, OY + 39 - lr), (OX + 19.5, OY + 39 - lr), (OX + 19.5, OY + 37 - lr)])
    dress = c.mask()
    c.poly(dress, [(OX + 8, OY + 17), (OX + 26, OY + 17), (OX + 29, OY + 31), (OX + 5, OY + 31)])
    hem = c.mask()
    c.poly(hem, [(OX + 5, OY + 29), (OX + 29, OY + 29), (OX + 29, OY + 31), (OX + 5, OY + 31)])
    apron = c.mask()
    c.poly(apron, [(OX + 12, OY + 18), (OX + 22, OY + 18), (OX + 23, OY + 31), (OX + 11, OY + 31)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 8, OY + 19), (OX + 4, OY + 27)], 3)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 26, OY + 19), (OX + 31, OY + 25)], 3)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4, OY + 28, 1.8, 1.8, 61, 0.4, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 31, OY + 26, 1.8, 1.8, 62, 0.4, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 7.2, 7.0, 71, 0.7, 14)
    ear_l = c.mask()
    c.blob(ear_l, OX + 10 + hx, OY + 13 + bob, 1.6, 2, 72, 0.4, 8)
    ear_r = c.mask()
    c.blob(ear_r, OX + 24 + hx, OY + 13 + bob, 1.6, 2, 73, 0.4, 8)
    cheek_l = c.mask()
    c.blob(cheek_l, OX + 12.5 + hx, OY + 16 + bob, 2, 1.4, 74, 0.4, 10)
    cheek_r = c.mask()
    c.blob(cheek_r, OX + 21.5 + hx, OY + 16 + bob, 2, 1.4, 75, 0.4, 10)
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 14 + bob, 2.2, 1.8, 76, 0.3, 8)
    brim = c.mask()
    c.blob(brim, OX + 17 + hx, OY + 6 + bob, 12.6, 3, 77, 0.7, 18)
    crown = c.mask()
    c.blob(crown, OX + 17 + hx, OY + 2 + bob, 6.6, 3.4, 78, 0.6, 14)
    fl_a = _petals(c, OX + 8.5 + hx, OY + 5 + bob, 1.5, 90)
    fl_b = _petals(c, OX + 16 + hx, OY + 2 + bob, 1.7, 100)
    fl_c = _petals(c, OX + 23.5 + hx, OY + 5 + bob, 1.5, 110)
    sprout_l = c.mask()
    c.line(sprout_l, [(OX + 10 + hx, OY + 11 + bob), (OX + 5 + hx, OY + 8 + bob)], 1)
    c.blob(sprout_l, OX + 5 + hx, OY + 8 + bob, 2.4, 1.3, 81, 0.7, 8)
    c.blob(sprout_l, OX + 8 + hx, OY + 6.5 + bob, 1.8, 1.1, 82, 0.6, 8)
    sprout_r = c.mask()
    c.line(sprout_r, [(OX + 24 + hx, OY + 11 + bob), (OX + 29 + hx, OY + 8 + bob)], 1)
    c.blob(sprout_r, OX + 29 + hx, OY + 8 + bob, 2.4, 1.3, 83, 0.7, 8)
    c.blob(sprout_r, OX + 26 + hx, OY + 6.5 + bob, 1.8, 1.1, 84, 0.6, 8)
    shoulder_sprout_l = c.mask()
    c.blob(shoulder_sprout_l, OX + 6, OY + 17, 2.4, 1.6, 85, 0.8, 8)
    c.line(shoulder_sprout_l, [(OX + 6, OY + 17), (OX + 4, OY + 14)], 1)
    shoulder_sprout_r = c.mask()
    c.blob(shoulder_sprout_r, OX + 28, OY + 17, 2.4, 1.6, 86, 0.8, 8)
    c.line(shoulder_sprout_r, [(OX + 28, OY + 17), (OX + 30, OY + 14)], 1)
    bucket = c.mask()
    c.poly(bucket, [(OX + 28, OY + 28), (OX + 36, OY + 28), (OX + 35, OY + 36), (OX + 29, OY + 36)])
    bucket_rim = c.mask()
    c.rect(bucket_rim, OX + 27, OY + 27, OX + 37, OY + 29)
    manure = c.mask()
    c.blob(manure, OX + 32, OY + 27, 3.4, 1.6, 87, 0.8, 10)
    trowel = c.mask()
    c.rect(trowel, OX + 4, OY + 22, OX + 6, OY + 26)
    c.poly(trowel, [(OX + 4, OY + 26), (OX + 8, OY + 26), (OX + 7, OY + 31), (OX + 5, OY + 31)])
    parts = [(legs, SKIN), (feet, SKIN), (dress, DRESS), (hem, DRESS), (apron, APRON), (arm_l, SKIN), (arm_r, SKIN),
             (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ear_l, SKIN), (ear_r, SKIN), (nose, SKIN), (brim, STRAW),
             (crown, STRAW), (fl_a, FLOWER), (fl_b, FLOWER), (fl_c, FLOWER), (sprout_l, SPROUT), (sprout_r, SPROUT),
             (shoulder_sprout_l, SPROUT), (shoulder_sprout_r, SPROUT), (bucket, BUCKET), (bucket_rim, BUCKET), (manure, MANURE), (trowel, BUCKET)]
    body = union(legs, feet, dress, apron, arm_l, arm_r, hand_l, hand_r, head, ear_l, ear_r, cheek_l, cheek_r, brim, crown,
                 fl_a, fl_b, fl_c, sprout_l, sprout_r, shoulder_sprout_l, shoulder_sprout_r, bucket, bucket_rim, manure, trowel)
    items = [(cheek_l, CHEEK), (cheek_r, CHEEK), (manure, MANURE[1])]
    eyes = [(OX + 14 + hx, OY + 12 + bob, 2, 1, 1 + look, 0), (OX + 21 + hx, OY + 12 + bob, 3, 2, -1 + look, 0)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(31), DRESS[1])
    _straw_weave(c, img, brim, crown, bob, hx)
    _flower_maws(c, img, [(OX + 8.5 + hx, OY + 5 + bob), (OX + 16 + hx, OY + 2 + bob), (OX + 23.5 + hx, OY + 5 + bob)])
    _apron_stains(c, img, apron, bob)
    _trowel_blood(c, img, trowel, bob)
    _bucket_detail(c, img, bucket_rim, OX + 27, OY + 27 + bob)
    _handle(c, img, OX + 31, OY + 26 + bob, OX + 32, OY + 28 + bob)
    _nails(c, img, [(OX + 3, OY + 29), (OX + 31, OY + 27)])
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    else:
        _veins(c, img, eyes[1])
    _smile(c, img, hx, bob, mouth, OX + 14, OX + 21)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 30 - ll), (OX + 16, OY + 30 - ll), (OX + 15.5, OY + 36 - ll), (OX + 11.5, OY + 36 - ll)])
    c.poly(legs, [(OX + 19, OY + 30 - lr), (OX + 24, OY + 30 - lr), (OX + 23.5, OY + 36 - lr), (OX + 19.5, OY + 36 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11.5, OY + 36 - ll), (OX + 14.5, OY + 36 - ll), (OX + 15.5, OY + 37 - ll), (OX + 15.5, OY + 39 - ll), (OX + 10.5, OY + 39 - ll), (OX + 10.5, OY + 37 - ll)])
    c.poly(feet, [(OX + 20.5, OY + 36 - lr), (OX + 23.5, OY + 36 - lr), (OX + 24.5, OY + 37 - lr), (OX + 24.5, OY + 39 - lr), (OX + 19.5, OY + 39 - lr), (OX + 19.5, OY + 37 - lr)])
    dress = c.mask()
    c.poly(dress, [(OX + 8, OY + 17), (OX + 26, OY + 17), (OX + 29, OY + 31), (OX + 5, OY + 31)])
    hem = c.mask()
    c.poly(hem, [(OX + 5, OY + 29), (OX + 29, OY + 29), (OX + 29, OY + 31), (OX + 5, OY + 31)])
    bow = c.mask()
    c.poly(bow, [(OX + 14, OY + 20), (OX + 20, OY + 20), (OX + 19, OY + 23), (OX + 15, OY + 23)])
    bow_l = c.mask()
    c.poly(bow_l, [(OX + 14, OY + 21), (OX + 9, OY + 19), (OX + 10, OY + 24)])
    bow_r = c.mask()
    c.poly(bow_r, [(OX + 20, OY + 21), (OX + 25, OY + 19), (OX + 24, OY + 24)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 8, OY + 19), (OX + 4, OY + 27)], 3)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 26, OY + 19), (OX + 31, OY + 25)], 3)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4, OY + 28, 1.8, 1.8, 63, 0.4, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 31, OY + 26, 1.8, 1.8, 64, 0.4, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 7.2, 7.0, 65, 0.7, 14)
    ear_l = c.mask()
    c.blob(ear_l, OX + 10 + hx, OY + 13 + bob, 1.6, 2, 66, 0.4, 8)
    ear_r = c.mask()
    c.blob(ear_r, OX + 24 + hx, OY + 13 + bob, 1.6, 2, 67, 0.4, 8)
    brim = c.mask()
    c.blob(brim, OX + 17 + hx, OY + 6 + bob, 12.6, 3, 68, 0.7, 18)
    crown = c.mask()
    c.blob(crown, OX + 17 + hx, OY + 2 + bob, 6.6, 3.4, 69, 0.6, 14)
    fl_a = _petals(c, OX + 8.5 + hx, OY + 5 + bob, 1.5, 91)
    fl_b = _petals(c, OX + 16 + hx, OY + 2 + bob, 1.7, 101)
    fl_c = _petals(c, OX + 23.5 + hx, OY + 5 + bob, 1.5, 111)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 14 + bob, 6.6, 5.2, 96, 0.8, 14)
    bun = c.mask()
    c.blob(bun, OX + 17 + hx, OY + 19 + bob, 3.4, 2.6, 97, 0.8, 10)
    potting = c.mask()
    c.blob(potting, OX + 11, OY + 18, 2.6, 1.8, 92, 0.8, 8)
    c.blob(potting, OX + 23, OY + 18, 2.6, 1.8, 93, 0.8, 8)
    c.blob(potting, OX + 9, OY + 15, 2, 1.4, 94, 0.7, 8)
    c.blob(potting, OX + 25, OY + 15, 2, 1.4, 95, 0.7, 8)
    c.line(potting, [(OX + 13, OY + 22), (OX + 11, OY + 18)], 1)
    c.line(potting, [(OX + 21, OY + 22), (OX + 23, OY + 18)], 1)
    c.line(potting, [(OX + 11, OY + 18), (OX + 9, OY + 15)], 1)
    c.line(potting, [(OX + 23, OY + 18), (OX + 25, OY + 15)], 1)
    bucket = c.mask()
    c.poly(bucket, [(OX + 28, OY + 28), (OX + 36, OY + 28), (OX + 35, OY + 36), (OX + 29, OY + 36)])
    bucket_rim = c.mask()
    c.rect(bucket_rim, OX + 27, OY + 27, OX + 37, OY + 29)
    manure = c.mask()
    c.blob(manure, OX + 32, OY + 27, 3.4, 1.6, 88, 0.8, 10)
    parts = [(legs, SKIN), (feet, SKIN), (dress, DRESS), (hem, DRESS), (bow, APRON), (bow_l, APRON), (bow_r, APRON),
             (arm_l, SKIN), (arm_r, SKIN), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (ear_l, SKIN), (ear_r, SKIN),
             (hair, HAIR), (bun, HAIR), (brim, STRAW), (crown, STRAW), (fl_a, FLOWER), (fl_b, FLOWER), (fl_c, FLOWER),
             (potting, SPROUT), (bucket, BUCKET), (bucket_rim, BUCKET), (manure, MANURE)]
    body = union(legs, feet, dress, hem, bow, bow_l, bow_r, arm_l, arm_r, hand_l, hand_r, head, ear_l, ear_r, hair, bun,
                 brim, crown, fl_a, fl_b, fl_c, potting, bucket, bucket_rim, manure)
    items = [(manure, MANURE[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(35), DRESS[1])
    _straw_weave(c, img, brim, crown, bob, hx)
    _potting_stems(c, img, potting, bob)
    _hair_bun(c, img, bun, bob, hx)
    _apron_stains(c, img, bow, bob)
    _bucket_detail(c, img, bucket_rim, OX + 27, OY + 27 + bob)
    _handle(c, img, OX + 31, OY + 26 + bob, OX + 32, OY + 28 + bob)
    _nails(c, img, [(OX + 3, OY + 29), (OX + 31, OY + 27)])
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 30 - la), (OX + 18, OY + 30 - la), (OX + 18 + sa, OY + 36 - la), (OX + 14 + sa, OY + 36 - la)])
    c.poly(leg_a, [(OX + 14 + sa, OY + 36 - la), (OX + 18 + sa, OY + 36 - la), (OX + 18 + sa, OY + 39 - la), (OX + 11 + sa, OY + 39 - la), (OX + 11 + sa, OY + 37 - la), (OX + 12 + sa, OY + 36 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 30 - lb), (OX + 18, OY + 30 - lb), (OX + 18 + sb, OY + 36 - lb), (OX + 14 + sb, OY + 36 - lb)])
    c.poly(leg_b, [(OX + 14 + sb, OY + 36 - lb), (OX + 18 + sb, OY + 36 - lb), (OX + 18 + sb, OY + 39 - lb), (OX + 11 + sb, OY + 39 - lb), (OX + 11 + sb, OY + 37 - lb), (OX + 12 + sb, OY + 36 - lb)])
    dress = c.mask()
    c.poly(dress, [(OX + 9, OY + 17), (OX + 24, OY + 17), (OX + 26, OY + 31), (OX + 7, OY + 31)])
    hem = c.mask()
    c.poly(hem, [(OX + 7, OY + 29), (OX + 26, OY + 29), (OX + 26, OY + 31), (OX + 7, OY + 31)])
    apron = c.mask()
    c.poly(apron, [(OX + 8, OY + 18), (OX + 13, OY + 18), (OX + 12, OY + 31), (OX + 6, OY + 31)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 22, OY + 19), (OX + 26 - arm, OY + 26)], 3)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 12, OY + 19), (OX + 8 + arm, OY + 27)], 3)
    hand_near = c.mask()
    c.blob(hand_near, OX + 8 + arm, OY + 28, 1.8, 1.8, 70, 0.4, 8)
    head = c.mask()
    c.blob(head, OX + 15 + hx, OY + 12 + bob, 7, 7, 71, 0.7, 14)
    ear = c.mask()
    c.blob(ear, OX + 16 + hx, OY + 13 + bob, 1.6, 2, 72, 0.4, 8)
    cheek = c.mask()
    c.blob(cheek, OX + 11 + hx, OY + 16 + bob, 2, 1.4, 73, 0.4, 10)
    nose = c.mask()
    c.blob(nose, OX + 8 + hx, OY + 13 + bob, 1.9, 1.7, 74, 0.3, 8)
    brim = c.mask()
    c.blob(brim, OX + 15 + hx, OY + 6 + bob, 11.2, 3, 75, 0.7, 18)
    crown = c.mask()
    c.blob(crown, OX + 14 + hx, OY + 2 + bob, 6.2, 3.2, 76, 0.6, 14)
    fl_a = _petals(c, OX + 8.5 + hx, OY + 5 + bob, 1.5, 92)
    fl_b = _petals(c, OX + 16 + hx, OY + 2 + bob, 1.7, 102)
    sprout_back = c.mask()
    c.line(sprout_back, [(OX + 23, OY + 18), (OX + 26, OY + 13)], 1)
    c.blob(sprout_back, OX + 26, OY + 13, 2.4, 1.6, 77, 0.8, 8)
    c.blob(sprout_back, OX + 24, OY + 10, 1.8, 1.2, 78, 0.7, 8)
    bucket = c.mask()
    c.poly(bucket, [(OX + 3, OY + 29), (OX + 11, OY + 29), (OX + 10, OY + 37), (OX + 4, OY + 37)])
    bucket_rim = c.mask()
    c.rect(bucket_rim, OX + 2, OY + 28, OX + 12, OY + 30)
    manure = c.mask()
    c.blob(manure, OX + 6.5, OY + 28, 3.4, 1.6, 79, 0.8, 10)
    trowel = c.mask()
    c.rect(trowel, OX + 20, OY + 22, OX + 22, OY + 25)
    c.poly(trowel, [(OX + 19, OY + 25), (OX + 23, OY + 25), (OX + 22, OY + 30), (OX + 20, OY + 30)])
    parts = [(leg_a, SKIN), (leg_b, SKIN), (dress, DRESS), (hem, DRESS), (apron, APRON), (arm_far, SKIN), (arm_near, SKIN),
             (hand_near, SKIN), (head, SKIN), (ear, SKIN), (nose, SKIN), (brim, STRAW), (crown, STRAW), (fl_a, FLOWER),
             (fl_b, FLOWER), (sprout_back, SPROUT), (bucket, BUCKET), (bucket_rim, BUCKET), (manure, MANURE), (trowel, BUCKET)]
    body = union(leg_a, leg_b, dress, hem, apron, arm_far, arm_near, hand_near, head, ear, cheek, nose, brim, crown,
                 fl_a, fl_b, sprout_back, bucket, bucket_rim, manure, trowel)
    items = [(cheek, CHEEK), (manure, MANURE[1])]
    eyes = [(OX + 11.5 + hx, OY + 12 + bob, 3, 2, -1, 0)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(33), DRESS[1])
    _straw_weave(c, img, brim, crown, bob, hx)
    _flower_maws(c, img, [(OX + 8.5 + hx, OY + 5 + bob), (OX + 16 + hx, OY + 2 + bob)])
    _sprout_leaves(c, img, sprout_back, bob)
    _apron_stains(c, img, apron, bob)
    _trowel_blood(c, img, trowel, bob)
    _bucket_detail(c, img, bucket_rim, OX + 2, OY + 28 + bob)
    _handle(c, img, OX + 7 + arm, OY + 28 + bob, OX + 7, OY + 30 + bob)
    _nails(c, img, [(OX + 7 + arm, OY + 29)])
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _smile(c, img, hx, bob, mouth, OX + 8, OX + 13)
    return img


def _straw_weave(c, img, brim, crown, bob, hx):
    for sx in range(5):
        line = c.mask()
        c.line(line, [(OX + 6 + sx * 5 + hx, OY + 5 + bob), (OX + 9 + sx * 5 + hx, OY + 9 + bob)], 1)
        paint(img, inter(line, brim), STRAW[2])
    for sx in range(3):
        line = c.mask()
        c.line(line, [(OX + 13 + sx * 3 + hx, OY + 1 + bob), (OX + 15 + sx * 3 + hx, OY + 5 + bob)], 1)
        paint(img, inter(line, crown), STRAW[0])


def _flower_maws(c, img, spots):
    for cx, cy in spots:
        maw = c.mask()
        c.rect(maw, cx - 1.6, cy - 1.4, cx + 1.6, cy + 1.4)
        paint(img, maw, BLACK)
        for tx, ty in ((-1.2, -0.8), (0, -0.8), (1.2, -0.8), (-0.6, 0.8), (0.6, 0.8)):
            px(img, int(round((cx + tx) * c.k)), int(round((cy + ty) * c.k)), APRON[0])


def _apron_stains(c, img, apron, bob):
    for dx, dy, r in ((2, 8, 1.8), (6, 12, 2.2), (9, 5, 1.4)):
        spot = c.mask()
        c.blob(spot, OX + dx, OY + dy + bob, r, r * 0.8, 140 + dx + dy, 0.7, 10)
        paint(img, inter(spot, apron), (120, 96, 62))
    for dx in range(3):
        drip = c.mask()
        c.line(drip, [(OX + 10 + dx * 5, OY + 20), (OX + 11 + dx * 5, OY + 26)], 1)
        paint(img, inter(drip, apron), (150, 140, 118))


def _trowel_blood(c, img, trowel, bob):
    for dx in (-1, 0, 1):
        drip = c.mask()
        c.line(drip, [(OX + 6 + dx, OY + 30), (OX + 6 + dx, OY + 34 + bob)], 1)
        paint(img, drip, BLOOD)
    smear = c.mask()
    c.rect(smear, OX + 4, OY + 27, OX + 7, OY + 29)
    paint(img, inter(smear, trowel), BLOOD)


def _handle(c, img, x0, y0, x1, y1):
    h = c.mask()
    c.line(h, [(x0, y0), (x1, y1)], 1)
    paint(img, h, BUCKET[2])


def _bucket_detail(c, img, rim, x0, y0):
    shine = c.mask()
    c.line(shine, [(x0 + 1, y0 + 1), (x0 + 8, y0 + 1)], 1)
    paint(img, inter(shine, rim), BUCKET[0])
    muck = c.mask()
    c.rect(muck, x0 + 1, y0, x0 + 8, y0 + 2)
    paint(img, inter(muck, rim), MANURE[2])
    for wx in (x0 + 1.5, x0 + 5):
        w = c.mask()
        c.line(w, [(wx, y0 - 0.5), (wx + 0.8, y0 + 2)], 1)
        paint(img, w, WORM)


def _hair_bun(c, img, bun, bob, hx):
    for dx in (-2, 0, 2):
        strand = c.mask()
        c.line(strand, [(OX + 17 + hx + dx, OY + 18 + bob), (OX + 18 + hx + dx, OY + 21 + bob)], 1)
        paint(img, inter(strand, bun), HAIR[2])
    knot = c.mask()
    c.rect(knot, OX + 15.5 + hx, OY + 18 + bob, OX + 19.5 + hx, OY + 19 + bob)
    paint(img, inter(knot, bun), APRON[0])


def _potting_stems(c, img, potting, bob):
    for sx in range(3):
        stem = c.mask()
        c.line(stem, [(OX + 13 + sx * 4, OY + 15), (OX + 13 + sx * 4, OY + 20)], 1)
        paint(img, inter(stem, potting), SPROUT[2])


def _sprout_leaves(c, img, sprout, bob):
    for sy in range(2):
        vein = c.mask()
        c.line(vein, [(OX + 24, OY + 17 - sy * 2), (OX + 26, OY + 14 - sy * 2)], 1)
        paint(img, inter(vein, sprout), SPROUT[2])


def _nails(c, img, hands):
    for hx, hy in hands:
        for dx in (-1, 0, 1):
            px(img, int(round((hx + dx) * c.k)), int(round((hy + 1) * c.k)), (240, 236, 210))


def _veins(c, img, eye):
    cx, cy, r, _p, _x, _y = eye
    for dx in (-1, 1):
        v = c.mask()
        c.line(v, [(cx + dx * r * 0.4, cy - r), (cx + dx * r, cy + r * 0.3)], 1)
        paint(img, v, (198, 32, 52))


def _smile(c, img, hx, bob, mouth, x0, x1):
    mth = c.mask()
    c.rect(mth, x0 + hx, OY + 17 + bob, x1 + hx, OY + 18 + bob + mouth)
    paint(img, mth, BLACK)
    for tx in (x0 + 1, x0 + 4, x1 - 1):
        px(img, int(round((tx + hx) * c.k)), int(round((OY + 17 + bob) * c.k)), (222, 206, 164))
    px(img, int(round((x0 + 4 + hx) * c.k)), int(round((OY + 16 + bob) * c.k)), (196, 22, 42))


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
