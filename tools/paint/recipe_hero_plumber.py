"""Сантехник Валера (красная кепка, огромные усы, синий комбинезон на жёлтой майке, ржавая труба
сквозь грудь с крысой, вантуз на голове, разводной ключ, жижа). Босой.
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

OVERALL = ramp3((104, 156, 240), (48, 96, 186), (20, 46, 116))
SHIRT = ramp3((255, 240, 136), (234, 200, 66), (162, 122, 22))
SKIN = ramp3((252, 198, 160), (230, 162, 124), (158, 98, 68))
CAP = ramp3((255, 84, 68), (206, 34, 36), (116, 14, 20))
STACHE = ramp3((112, 80, 52), (74, 50, 30), (34, 20, 12))
PIPE = ramp3((182, 174, 166), (124, 114, 108), (64, 56, 54))
SLUDGE = ramp3((166, 122, 58), (112, 78, 32), (58, 38, 14))
RUBBER = ramp3((122, 90, 90), (80, 56, 56), (38, 28, 28))
RAT = ramp3((184, 184, 192), (138, 138, 150), (82, 82, 94))
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 29 - ll), (OX + 16, OY + 29 - ll), (OX + 15, OY + 38 - ll), (OX + 11, OY + 38 - ll)])
    c.poly(legs, [(OX + 19, OY + 29 - lr), (OX + 24, OY + 29 - lr), (OX + 24, OY + 38 - lr), (OX + 20, OY + 38 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11, OY + 36 - ll), (OX + 15, OY + 36 - ll), (OX + 15, OY + 39 - ll), (OX + 10, OY + 39 - ll), (OX + 10, OY + 37 - ll)])
    c.poly(feet, [(OX + 20, OY + 36 - lr), (OX + 24, OY + 36 - lr), (OX + 25, OY + 37 - lr), (OX + 25, OY + 39 - lr), (OX + 20, OY + 39 - lr)])
    puddle = c.mask()
    c.blob(puddle, OX + 17, OY + 39, 11, 2.1, 71, 0.6, 12)
    c.blob(puddle, OX + 9, OY + 38.4, 3.4, 1.5, 72, 0.6, 8)
    shirt = c.mask()
    c.poly(shirt, [(OX + 5, OY + 19), (OX + 11, OY + 16), (OX + 23, OY + 16), (OX + 29, OY + 19), (OX + 30, OY + 30), (OX + 28, OY + 33), (OX + 6, OY + 33), (OX + 4, OY + 30)])
    bib = c.mask()
    c.poly(bib, [(OX + 7, OY + 24.5), (OX + 27, OY + 24.5), (OX + 28, OY + 32), (OX + 6, OY + 32)])
    strap_l = c.mask()
    c.line(strap_l, [(OX + 12, OY + 18), (OX + 14, OY + 25)], 2)
    strap_r = c.mask()
    c.line(strap_r, [(OX + 22, OY + 18), (OX + 20, OY + 25)], 2)
    arm_l = c.mask()
    c.line(arm_l, [(OX + 6, OY + 21), (OX + 4, OY + 29)], 6)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 28, OY + 21), (OX + 31, OY + 28)], 6)
    hand_l = c.mask()
    c.blob(hand_l, OX + 3, OY + 30, 2.4, 2.2, 73, 0.4, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 31, OY + 29, 2.6, 2.4, 74, 0.4, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 10 + bob, 7.6, 7, 75, 0.7, 14)
    chin = c.mask()
    c.blob(chin, OX + 17 + hx, OY + 16 + bob, 5, 2.6, 76, 0.7, 12)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 3 + bob, 9, 4.2, 77, 0.6, 14)
    visor = c.mask()
    c.poly(visor, [(OX + 5 + hx, OY + 7 + bob), (OX + 29 + hx, OY + 7 + bob), (OX + 30 + hx, OY + 8.6 + bob), (OX + 4 + hx, OY + 8.6 + bob)])
    plunger = c.mask()
    c.blob(plunger, OX + 17 + hx, OY + 0.6 + bob, 5.6, 2, 78, 0.6, 12)
    handle = c.mask()
    c.rect(handle, OX + 16 + hx, OY - 4 + bob, OX + 18 + hx, OY + 0 + bob)
    stache_l = c.mask()
    c.blob(stache_l, OX + 12, OY + 14.5 + bob, 5, 2.3, 79, 0.9, 12)
    c.blob(stache_l, OX + 8.5, OY + 16.5 + bob, 2.4, 1.5, 80, 0.9, 10)
    stache_r = c.mask()
    c.blob(stache_r, OX + 22, OY + 14.5 + bob, 4.6, 2.2, 81, 0.9, 12)
    c.blob(stache_r, OX + 25.5, OY + 16.5 + bob, 2.2, 1.4, 82, 0.9, 10)
    bridge = c.mask()
    c.blob(bridge, OX + 17, OY + 15 + bob, 2.6, 1.8, 83, 0.7, 10)
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 11.5 + bob, 3, 2.6, 84, 0.4, 10)
    pipe = c.mask()
    c.rect(pipe, OX - 1, OY + 21.5, OX + 33, OY + 25)
    collar_l = c.mask()
    c.rect(collar_l, OX + 3, OY + 20.5, OX + 5, OY + 25.5)
    collar_r = c.mask()
    c.rect(collar_r, OX + 29, OY + 20.5, OX + 31, OY + 25.5)
    rat = c.mask()
    c.blob(rat, OX + 0, OY + 22.5, 2.6, 2.4, 85, 0.5, 10)
    rat_ear = c.mask()
    c.blob(rat_ear, OX + 0, OY + 20.1, 1.4, 1.2, 86, 0.4, 8)
    wrench = c.mask()
    c.rect(wrench, OX + 30, OY + 25, OX + 33, OY + 36)
    jaw = c.mask()
    c.poly(jaw, [(OX + 28, OY + 35), (OX + 36, OY + 34), (OX + 36, OY + 39), (OX + 28, OY + 38)])
    parts = [(legs, OVERALL), (feet, SKIN), (puddle, SLUDGE), (shirt, SHIRT), (bib, OVERALL), (strap_l, OVERALL), (strap_r, OVERALL), (arm_l, SHIRT), (arm_r, SHIRT), (hand_l, SKIN), (hand_r, SKIN), (head, SKIN), (chin, SKIN), (cap, CAP), (visor, CAP), (plunger, RUBBER), (handle, PIPE), (stache_l, STACHE), (stache_r, STACHE), (bridge, STACHE), (nose, SKIN), (pipe, PIPE), (collar_l, PIPE), (collar_r, PIPE), (rat, RAT), (rat_ear, RAT), (wrench, PIPE), (jaw, PIPE)]
    body = union(legs, feet, puddle, shirt, bib, strap_l, strap_r, arm_l, arm_r, hand_l, hand_r, head, chin, cap, visor, plunger, handle, stache_l, stache_r, bridge, nose, pipe, collar_l, collar_r, rat, rat_ear, wrench, jaw)
    items = [(rat_ear, RAT[1])]
    eyes = [(OX + 14 + hx, OY + 10 + bob, 2, 1, look, 0), (OX + 21 + hx, OY + 9 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(41), OVERALL[1])
    _rust(c, img, pipe, collar_l, collar_r)
    _pipe_holes(c, img, 0)
    _rat_face(c, img, 0)
    _wrench_marks(c, img, wrench, jaw, 0)
    _sludge(c, img, puddle, 0, bob, hx)
    _stache_hairs(c, img, stache_l, stache_r, 0, bob)
    _cap_marks(c, img, cap, visor, plunger, handle, bob, hx, 0)
    _face(c, img, eyes, blink, bob, hx, mouth)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 29 - ll), (OX + 16, OY + 29 - ll), (OX + 15, OY + 38 - ll), (OX + 11, OY + 38 - ll)])
    c.poly(legs, [(OX + 19, OY + 29 - lr), (OX + 24, OY + 29 - lr), (OX + 24, OY + 38 - lr), (OX + 20, OY + 38 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11, OY + 36 - ll), (OX + 15, OY + 36 - ll), (OX + 15, OY + 39 - ll), (OX + 10, OY + 39 - ll), (OX + 10, OY + 37 - ll)])
    c.poly(feet, [(OX + 20, OY + 36 - lr), (OX + 24, OY + 36 - lr), (OX + 25, OY + 37 - lr), (OX + 25, OY + 39 - lr), (OX + 20, OY + 39 - lr)])
    puddle = c.mask()
    c.blob(puddle, OX + 17, OY + 39, 11, 2.1, 87, 0.6, 12)
    c.blob(puddle, OX + 9, OY + 38.4, 3.4, 1.5, 88, 0.6, 8)
    shirt = c.mask()
    c.poly(shirt, [(OX + 5, OY + 18), (OX + 11, OY + 15), (OX + 23, OY + 15), (OX + 29, OY + 18), (OX + 30, OY + 30), (OX + 28, OY + 33), (OX + 6, OY + 33), (OX + 4, OY + 30)])
    bib = c.mask()
    c.poly(bib, [(OX + 7, OY + 23), (OX + 27, OY + 23), (OX + 28, OY + 32), (OX + 6, OY + 32)])
    strap_l = c.mask()
    c.line(strap_l, [(OX + 12, OY + 17), (OX + 14, OY + 24)], 2)
    strap_r = c.mask()
    c.line(strap_r, [(OX + 22, OY + 17), (OX + 20, OY + 24)], 2)
    arm_l = c.mask()
    c.line(arm_l, [(OX + 6, OY + 20), (OX + 4, OY + 28)], 6)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 28, OY + 20), (OX + 31, OY + 27)], 6)
    hand_l = c.mask()
    c.blob(hand_l, OX + 3, OY + 29, 2.4, 2.2, 89, 0.4, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 31, OY + 28, 2.6, 2.4, 90, 0.4, 8)
    neck = c.mask()
    c.rect(neck, OX + 15 + hx, OY + 12 + bob, OX + 19 + hx, OY + 17 + bob)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 10 + bob, 7, 6.2, 91, 0.7, 14)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 3 + bob, 9, 4.2, 92, 0.6, 14)
    plunger = c.mask()
    c.blob(plunger, OX + 17 + hx, OY + 0.6 + bob, 5.6, 2, 93, 0.6, 12)
    handle = c.mask()
    c.rect(handle, OX + 16 + hx, OY - 4 + bob, OX + 18 + hx, OY + 0 + bob)
    pipe = c.mask()
    c.rect(pipe, OX - 1, OY + 21.5, OX + 33, OY + 25)
    collar_l = c.mask()
    c.rect(collar_l, OX + 3, OY + 20.5, OX + 5, OY + 25.5)
    collar_r = c.mask()
    c.rect(collar_r, OX + 29, OY + 20.5, OX + 31, OY + 25.5)
    rat = c.mask()
    c.blob(rat, OX + 0, OY + 21, 2.4, 2.2, 94, 0.5, 10)
    rat_ear = c.mask()
    c.blob(rat_ear, OX + 0, OY + 18.8, 1.3, 1.1, 95, 0.4, 8)
    wrench = c.mask()
    c.rect(wrench, OX + 30, OY + 25, OX + 33, OY + 36)
    jaw = c.mask()
    c.poly(jaw, [(OX + 28, OY + 35), (OX + 36, OY + 34), (OX + 36, OY + 39), (OX + 28, OY + 38)])
    pocket_l = c.mask()
    c.rect(pocket_l, OX + 9, OY + 26, OX + 10, OY + 29)
    pocket_r = c.mask()
    c.rect(pocket_r, OX + 24, OY + 26, OX + 25, OY + 29)
    parts = [(legs, OVERALL), (feet, SKIN), (puddle, SLUDGE), (shirt, SHIRT), (bib, OVERALL), (strap_l, OVERALL), (strap_r, OVERALL), (arm_l, SHIRT), (arm_r, SHIRT), (hand_l, SKIN), (hand_r, SKIN), (neck, SKIN), (head, SKIN), (cap, CAP), (plunger, RUBBER), (handle, PIPE), (pipe, PIPE), (collar_l, PIPE), (collar_r, PIPE), (rat, RAT), (rat_ear, RAT), (wrench, PIPE), (jaw, PIPE)]
    body = union(legs, feet, puddle, shirt, bib, strap_l, strap_r, arm_l, arm_r, hand_l, hand_r, neck, head, cap, plunger, handle, pipe, collar_l, collar_r, rat, rat_ear, wrench, jaw)
    img = render(c, body, parts, RIM, [], [], random.Random(42), OVERALL[1])
    _rust(c, img, pipe, collar_l, collar_r)
    _pipe_holes(c, img, 1)
    _rat_face(c, img, 1)
    _wrench_marks(c, img, wrench, jaw, 1)
    _sludge(c, img, puddle, 1, bob, hx)
    _cap_marks(c, img, cap, cap, plunger, handle, bob, hx, 1)
    _pockets(c, img, pocket_l, pocket_r)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 15 + sa, OY + 29 - la), (OX + 19 + sa, OY + 29 - la), (OX + 18 + sa, OY + 38 - la), (OX + 14 + sa, OY + 38 - la)])
    c.poly(leg_a, [(OX + 12 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 39 - la), (OX + 11 + sa, OY + 39 - la), (OX + 11 + sa, OY + 38 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 15 + sb, OY + 29 - lb), (OX + 18 + sb, OY + 29 - lb), (OX + 17 + sb, OY + 38 - lb), (OX + 14 + sb, OY + 38 - lb)])
    c.poly(leg_b, [(OX + 12 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 39 - lb), (OX + 11 + sb, OY + 39 - lb), (OX + 11 + sb, OY + 38 - lb)])
    puddle = c.mask()
    c.blob(puddle, OX + 15, OY + 39, 10, 2.1, 96, 0.6, 12)
    shirt = c.mask()
    c.poly(shirt, [(OX + 9, OY + 18), (OX + 15, OY + 16), (OX + 24, OY + 17), (OX + 28, OY + 24), (OX + 27, OY + 33), (OX + 9, OY + 33), (OX + 6, OY + 26)])
    bib = c.mask()
    c.poly(bib, [(OX + 8, OY + 24), (OX + 27, OY + 24), (OX + 27, OY + 32), (OX + 8, OY + 32)])
    strap = c.mask()
    c.line(strap, [(OX + 19, OY + 17), (OX + 20, OY + 25)], 2)
    arm_far = c.mask()
    c.line(arm_far, [(OX + 21, OY + 20), (OX + 22 - arm, OY + 28)], 5)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 19, OY + 20), (OX + 14 + arm, OY + 28)], 6)
    hand_near = c.mask()
    c.blob(hand_near, OX + 13 + arm, OY + 29, 2.4, 2.2, 97, 0.4, 8)
    head = c.mask()
    c.blob(head, OX + 15 + hx, OY + 10 + bob, 7.2, 7, 98, 0.7, 14)
    chin = c.mask()
    c.blob(chin, OX + 13 + hx, OY + 16 + bob, 4, 2.4, 99, 0.7, 10)
    cap = c.mask()
    c.blob(cap, OX + 16 + hx, OY + 3 + bob, 8.6, 4.2, 100, 0.6, 14)
    visor = c.mask()
    c.poly(visor, [(OX + 3, OY + 6.6 + bob), (OX + 17, OY + 7 + bob), (OX + 18, OY + 8.6 + bob), (OX + 3, OY + 8.2 + bob)])
    plunger = c.mask()
    c.blob(plunger, OX + 15 + hx, OY + 0.6 + bob, 5.4, 2, 101, 0.6, 12)
    handle = c.mask()
    c.rect(handle, OX + 14 + hx, OY - 4 + bob, OX + 16 + hx, OY + 0 + bob)
    stache = c.mask()
    c.blob(stache, OX + 7 + hx, OY + 14.5 + bob, 5.4, 2.8, 102, 0.9, 12)
    c.blob(stache, OX + 3 + hx, OY + 17 + bob, 3, 1.7, 103, 0.9, 10)
    nose = c.mask()
    c.blob(nose, OX + 6 + hx, OY + 11.5 + bob, 2.8, 2.4, 104, 0.4, 10)
    pipe = c.mask()
    c.rect(pipe, OX - 1, OY + 21.5, OX + 33, OY + 25)
    collar_f = c.mask()
    c.rect(collar_f, OX + 3, OY + 20.5, OX + 5, OY + 25.5)
    collar_b = c.mask()
    c.rect(collar_b, OX + 29, OY + 20.5, OX + 31, OY + 25.5)
    rat = c.mask()
    c.blob(rat, OX + 0, OY + 22.5, 2.6, 2.4, 105, 0.5, 10)
    rat_ear = c.mask()
    c.blob(rat_ear, OX + 0, OY + 20.1, 1.4, 1.2, 106, 0.4, 8)
    wrench = c.mask()
    c.rect(wrench, OX + 13 + arm, OY + 28, OX + 16 + arm, OY + 37)
    jaw = c.mask()
    c.poly(jaw, [(OX + 12 + arm, OY + 36), (OX + 17 + arm, OY + 35), (OX + 17 + arm, OY + 39), (OX + 12 + arm, OY + 39)])
    parts = [(leg_a, OVERALL), (leg_b, OVERALL), (puddle, SLUDGE), (shirt, SHIRT), (bib, OVERALL), (strap, OVERALL), (arm_far, SHIRT), (arm_near, SHIRT), (hand_near, SKIN), (head, SKIN), (chin, SKIN), (cap, CAP), (visor, CAP), (plunger, RUBBER), (handle, PIPE), (stache, STACHE), (nose, SKIN), (pipe, PIPE), (collar_f, PIPE), (collar_b, PIPE), (rat, RAT), (rat_ear, RAT), (wrench, PIPE), (jaw, PIPE)]
    body = union(leg_a, leg_b, puddle, shirt, bib, strap, arm_far, arm_near, hand_near, head, chin, cap, visor, plunger, handle, stache, nose, pipe, collar_f, collar_b, rat, rat_ear, wrench, jaw)
    items = [(rat_ear, RAT[1])]
    eyes = [(OX + 12 + hx, OY + 10 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(43), OVERALL[1])
    _rust(c, img, pipe, collar_f, collar_b)
    _pipe_holes(c, img, 2)
    _rat_face(c, img, 2)
    _wrench_marks(c, img, wrench, jaw, 2)
    _sludge(c, img, puddle, 2, bob, hx)
    _stache_hairs(c, img, stache, stache, 1, bob)
    _cap_marks(c, img, cap, visor, plunger, handle, bob, hx, 2)
    _face(c, img, eyes, blink, bob, hx, mouth)
    return img


def _rust(c, img, pipe, collar_a, collar_b):
    for i in range(5):
        pit = c.mask()
        blob(pit, (OX + 4 + i * 6) * c.k, (OY + 22.5 + i % 2) * c.k, c.k * 0.9, c.k * 0.9, random.Random(500 + i), 0.4, 6)
        paint(img, inter(pit, pipe), SLUDGE[1])
    for mask, cx in ((collar_a, OX + 4), (collar_b, OX + 30)):
        ring = c.mask()
        blob(ring, cx * c.k, (OY + 22.5) * c.k, 2 * c.k, 2 * c.k, random.Random(505 + cx), 0.5, 8)
        paint(img, inter(ring, mask), PIPE[0])


def _pipe_holes(c, img, view):
    if view == 2:
        hole = c.mask()
        blob(hole, (OX - 0.4) * c.k, (OY + 23.3) * c.k, 1.4 * c.k, 1.4 * c.k, random.Random(510), 0.3, 8)
    else:
        hole = c.mask()
        blob(hole, (OX + 32.4) * c.k, (OY + 23.3) * c.k, 1.4 * c.k, 1.4 * c.k, random.Random(511), 0.3, 8)
    paint(img, hole, (26, 18, 12))


def _rat_face(c, img, view):
    if view == 2:
        eye = (OX - 1.3, OY + 22.1)
        nose = (OX - 2.4, OY + 24.1)
    else:
        eye = (OX + 1.3, OY + 21.9)
        nose = (OX + 2.2, OY + 24.1)
    paint(img, _dot(c, eye[0], eye[1], 0.7), (16, 12, 10))
    paint(img, _dot(c, nose[0], nose[1], 0.6), (206, 130, 130))
    for i in range(2):
        wh = c.mask()
        c.line(wh, [(eye[0] - 1.2, eye[1] + 1.6 + i * 0.8), (eye[0] - 3.4, eye[1] + 1.4 + i * 0.8)], 1)
        paint(img, wh, (214, 214, 218))


def _dot(c, cx, cy, r):
    m = c.mask()
    blob(m, cx * c.k, cy * c.k, r * c.k, r * c.k, random.Random(int(cx * 10 + cy)), 0.3, 6)
    return m


def _wrench_marks(c, img, wrench, jaw, view):
    slot = c.mask()
    if view == 2:
        c.rect(slot, OX + 14 + 0, OY + 35, OX + 16, OY + 36)
    else:
        c.rect(slot, OX + 31, OY + 35, OX + 33, OY + 36)
    paint(img, slot, (40, 28, 20))
    grip = c.mask()
    if view == 2:
        c.rect(grip, OX + 13, OY + 29, OX + 16, OY + 31)
    else:
        c.rect(grip, OX + 30, OY + 26, OX + 33, OY + 28)
    paint(img, inter(grip, wrench), RUBBER[1])
    shine = c.mask()
    if view == 2:
        c.line(shine, [(OX + 14, OY + 30), (OX + 15, OY + 36)], 1)
    else:
        c.line(shine, [(OX + 31, OY + 27), (OX + 32, OY + 34)], 1)
    paint(img, inter(shine, wrench), PIPE[0])


def _sludge(c, img, puddle, view, bob, hx):
    for i in range(3):
        drip = c.mask()
        bx = OX + 7 + i * 6
        blob(drip, bx * c.k, (OY + 39.4 + i % 2) * c.k, 1.6 * c.k, 1 * c.k, random.Random(520 + i), 0.5, 8)
        paint(img, inter(drip, puddle), SLUDGE[1])
    spill = c.mask()
    blob(spill, (OX + 14) * c.k, (OY + 39.6) * c.k, 4 * c.k, 1 * c.k, random.Random(525), 0.5, 8)
    paint(img, inter(spill, puddle), SLUDGE[0])
    if view == 2:
        run = c.mask()
        c.line(run, [(OX + 1, OY + 25), (OX + 1, OY + 30), (OX + 2, OY + 33)], 1)
        paint(img, run, SLUDGE[1])
        splat = c.mask()
        blob(splat, (OX + 3) * c.k, (OY + 23) * c.k, 2 * c.k, 1.4 * c.k, random.Random(530), 0.6, 8)
        paint(img, splat, SLUDGE[1])
    else:
        run = c.mask()
        c.line(run, [(OX + 32, OY + 25), (OX + 32, OY + 31)], 1)
        paint(img, run, SLUDGE[1])
        splat = c.mask()
        blob(splat, (OX + 27) * c.k, (OY + 25) * c.k, 2 * c.k, 1.4 * c.k, random.Random(531), 0.6, 8)
        paint(img, splat, SLUDGE[1])


def _stache_hairs(c, img, stache_l, stache_r, view, bob):
    if view:
        spans = ((stache_l, OX + 4),)
    else:
        spans = ((stache_l, OX + 9), (stache_r, OX + 24))
    for mask, cx in spans:
        for sx in range(3):
            hair = c.mask()
            c.line(hair, [(cx - 3 + sx * 2, OY + 13.5 + bob), (cx - 4 + sx * 2, OY + 17 + bob)], 1)
            paint(img, inter(hair, mask), STACHE[2])
        shine = c.mask()
        c.line(shine, [(cx - 4, OY + 12.5 + bob), (cx + 3, OY + 12.5 + bob)], 1)
        paint(img, inter(shine, mask), STACHE[0])


def _face(c, img, eyes, blink, bob, hx, mouth):
    cx, cy, r, _p, _x, _y = eyes[-1]
    lid = c.mask()
    if blink:
        c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
    else:
        c.line(lid, [(cx - r, cy - 1), (cx + r, cy - 1)], 1)
    paint(img, lid, BLACK)
    mth = c.mask()
    c.rect(mth, OX + 15 + hx, OY + 16 + bob, OX + 19 + hx, OY + 17 + mouth + bob)
    paint(img, mth, BLACK)
    if mouth:
        tooth = c.mask()
        c.rect(tooth, OX + 16 + hx, OY + 16 + bob, OX + 17 + hx, OY + 17 + bob)
        paint(img, tooth, (240, 236, 210))


def _cap_marks(c, img, cap, visor, plunger, handle, bob, hx, view):
    paint(img, plunger, RUBBER[1])
    cup = c.mask()
    if view == 2:
        c.line(cup, [(OX + 10 + hx, OY + 1.8 + bob), (OX + 20 + hx, OY + 1.8 + bob)], 1)
    else:
        c.line(cup, [(OX + 11 + hx, OY + 1.8 + bob), (OX + 23 + hx, OY + 1.8 + bob)], 1)
    paint(img, cup, RUBBER[2])
    paint(img, handle, PIPE[1])
    grip = c.mask()
    if view == 2:
        c.rect(grip, OX + 14 + hx, OY - 4 + bob, OX + 16 + hx, OY - 3 + bob)
    else:
        c.rect(grip, OX + 16 + hx, OY - 4 + bob, OX + 18 + hx, OY - 3 + bob)
    paint(img, grip, RUBBER[1])
    if view != 1:
        vis = c.mask()
        if view == 2:
            c.line(vis, [(OX + 3, OY + 8.4 + bob), (OX + 18, OY + 8.8 + bob)], 1)
        else:
            c.line(vis, [(OX + 4, OY + 8.6 + bob), (OX + 30, OY + 8.6 + bob)], 1)
        paint(img, inter(vis, visor), CAP[2])
        shine = c.mask()
        if view == 2:
            c.line(shine, [(OX + 7, OY + 2 + bob), (OX + 12, OY + 1 + bob)], 1)
        else:
            c.line(shine, [(OX + 10, OY + 2 + bob), (OX + 17, OY + 1.2 + bob)], 1)
        paint(img, inter(shine, cap), CAP[0])


def _pockets(c, img, pocket_l, pocket_r):
    for m in (pocket_l, pocket_r):
        paint(img, m, OVERALL[2])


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
