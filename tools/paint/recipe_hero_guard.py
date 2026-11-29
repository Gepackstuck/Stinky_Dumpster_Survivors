"""Охранник Саныч (тёмно-синяя форма, фуражка с кокардой, седые усы, плесень на плечах,
кусок асфальта на ногах, кроссворд в паутине, дубинка, термос). Босой. Ряды side/back/front + idle_*, по 8 кадров.
frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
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

UNIFORM = ramp3((104, 132, 222), (54, 78, 172), (22, 34, 92))
TROUSERS = ramp3((78, 100, 176), (40, 56, 124), (16, 24, 64))
SKIN = ramp3((252, 204, 168), (232, 172, 132), (168, 112, 82))
DARK = ramp3((86, 80, 78), (52, 48, 48), (24, 22, 24))
BATON = ramp3((156, 112, 96), (108, 72, 60), (54, 34, 28))
ASPHALT = ramp3((118, 116, 122), (82, 80, 88), (46, 44, 52))
MOLD = ramp3((180, 230, 100), (112, 170, 58), (52, 96, 30))
PAPER = ramp3((238, 236, 220), (204, 200, 178), (146, 142, 122))
STEEL = ramp3((216, 218, 222), (164, 168, 174), (98, 102, 110))
COCKADE = ramp3((255, 216, 80), (230, 166, 24), (150, 96, 10))
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 29 - ll), (OX + 16, OY + 29 - ll), (OX + 15, OY + 38 - ll), (OX + 11, OY + 38 - ll)])
    c.poly(legs, [(OX + 19, OY + 29 - lr), (OX + 24, OY + 29 - lr), (OX + 24, OY + 38 - lr), (OX + 20, OY + 38 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11, OY + 36 - ll), (OX + 15, OY + 36 - ll), (OX + 15, OY + 39 - ll), (OX + 10, OY + 39 - ll), (OX + 10, OY + 37 - ll)])
    c.poly(feet, [(OX + 20, OY + 36 - lr), (OX + 24, OY + 36 - lr), (OX + 25, OY + 37 - lr), (OX + 25, OY + 39 - lr), (OX + 20, OY + 39 - lr)])
    slab = c.mask()
    c.poly(slab, [(OX + 4, OY + 37), (OX + 30, OY + 36), (OX + 32, OY + 40), (OX + 2, OY + 41)])
    coat = c.mask()
    c.poly(coat, [(OX + 6, OY + 19), (OX + 10, OY + 17), (OX + 25, OY + 17), (OX + 29, OY + 19), (OX + 30, OY + 30), (OX + 27, OY + 34), (OX + 8, OY + 34), (OX + 5, OY + 30)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 7, OY + 21), (OX + 6, OY + 27)], 5)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 28, OY + 21), (OX + 31, OY + 27)], 5)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 10 + bob, 8, 7.6, 71, 0.7, 14)
    jowl = c.mask()
    c.blob(jowl, OX + 17 + hx, OY + 15, 7, 3.4, 72, 0.8, 12)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 3 + bob, 9, 4, 73, 0.6, 14)
    band = c.mask()
    c.rect(band, OX + 8 + hx, OY + 6 + bob, OX + 26 + hx, OY + 8 + bob)
    visor = c.mask()
    c.poly(visor, [(OX + 6 + hx, OY + 8 + bob), (OX + 28 + hx, OY + 8 + bob), (OX + 29 + hx, OY + 9.6 + bob), (OX + 5 + hx, OY + 9.6 + bob)])
    stache_l = c.mask()
    c.blob(stache_l, OX + 11, OY + 17 + bob, 5.4, 3, 75, 0.8, 12)
    c.blob(stache_l, OX + 7, OY + 19 + bob, 3, 1.6, 76, 0.8, 10)
    stache_r = c.mask()
    c.blob(stache_r, OX + 23, OY + 17 + bob, 5, 2.8, 77, 0.8, 12)
    c.blob(stache_r, OX + 27, OY + 19 + bob, 2.8, 1.5, 78, 0.8, 10)
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 13 + bob, 2.8, 2.2, 79, 0.3, 10)
    collar = c.mask()
    c.poly(collar, [(OX + 12, OY + 18), (OX + 17, OY + 21), (OX + 22, OY + 18)])
    epaulet_l = c.mask()
    c.rect(epaulet_l, OX + 6, OY + 19, OX + 11, OY + 20)
    epaulet_r = c.mask()
    c.rect(epaulet_r, OX + 24, OY + 19, OX + 29, OY + 20)
    belt = c.mask()
    c.rect(belt, OX + 5, OY + 28, OX + 31, OY + 29)
    thermos = c.mask()
    c.rect(thermos, OX + 24, OY + 29, OX + 28, OY + 36)
    thermos_cap = c.mask()
    c.rect(thermos_cap, OX + 25, OY + 27, OX + 27, OY + 29)
    strap = c.mask()
    c.line(strap, [(OX + 26, OY + 30), (OX + 27, OY + 31)], 1)
    baton = c.mask()
    c.poly(baton, [(OX + 30, OY + 27), (OX + 33, OY + 27), (OX + 34, OY + 37), (OX + 31, OY + 37)])
    baton_grip = c.mask()
    c.rect(baton_grip, OX + 30, OY + 26, OX + 33, OY + 29)
    mold_l = c.mask()
    c.blob(mold_l, OX + 5, OY + 19, 3, 2.2, 81, 0.9, 12)
    c.blob(mold_l, OX + 7, OY + 20, 2, 1.4, 84, 0.9, 10)
    mold_r = c.mask()
    c.blob(mold_r, OX + 28, OY + 18, 3, 2.2, 82, 0.9, 12)
    c.blob(mold_r, OX + 26, OY + 19, 2, 1.4, 99, 0.9, 10)
    paper = c.mask()
    c.poly(paper, [(OX + 2, OY + 21), (OX + 10, OY + 20), (OX + 11, OY + 26), (OX + 3, OY + 27)])
    hand = c.mask()
    c.blob(hand, OX + 11, OY + 25, 2.2, 2, 111, 0.4, 8)
    buckle = c.mask()
    c.rect(buckle, OX + 16, OY + 28, OX + 19, OY + 30)
    cockade = c.mask()
    c.blob(cockade, OX + 17 + hx, OY + 4 + bob, 2, 2, 83, 0.15, 10)
    buttons = c.mask()
    for by in (22, 25):
        c.rect(buttons, OX + 17, OY + by, OX + 18, OY + by + 1)
    parts = [(legs, TROUSERS), (feet, SKIN), (slab, ASPHALT), (coat, UNIFORM), (arm_l, UNIFORM), (arm_r, UNIFORM), (head, SKIN), (jowl, SKIN), (nose, SKIN), (cap, UNIFORM), (band, DARK), (visor, TROUSERS), (collar, DARK), (epaulet_l, DARK), (epaulet_r, DARK), (stache_l, STEEL), (stache_r, STEEL), (belt, DARK), (thermos, STEEL), (thermos_cap, DARK), (strap, DARK), (baton, BATON), (baton_grip, DARK), (mold_l, MOLD), (mold_r, MOLD)]
    body = union(legs, feet, slab, coat, arm_l, arm_r, head, jowl, nose, cap, band, visor, collar, epaulet_l, epaulet_r, stache_l, stache_r, belt, thermos, thermos_cap, strap, baton, baton_grip, mold_l, mold_r, paper, hand, buckle, cockade, buttons)
    items = [(paper, PAPER[1]), (hand, SKIN[1]), (buckle, COCKADE[1]), (cockade, COCKADE[1]), (buttons, PAPER[2])]
    eyes = [(OX + 14 + hx, OY + 11 + bob, 3, 2, look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(21), UNIFORM[1])
    _mold_specks(c, img, [(mold_l, OX + 5, OY + 19 + bob), (mold_r, OX + 28, OY + 18 + bob)])
    _slab(c, img, slab)
    _crossword(c, img, paper, bob)
    _sleepy(c, img, eyes, blink, bob, hx)
    _mustache(c, img, stache_l, stache_r, bob, hx)
    _tooth(c, img, mouth)
    _badge(c, img, OX + 17 + hx, OY + 4 + bob)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 29 - ll), (OX + 16, OY + 29 - ll), (OX + 15, OY + 38 - ll), (OX + 11, OY + 38 - ll)])
    c.poly(legs, [(OX + 19, OY + 29 - lr), (OX + 24, OY + 29 - lr), (OX + 24, OY + 38 - lr), (OX + 20, OY + 38 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11, OY + 36 - ll), (OX + 15, OY + 36 - ll), (OX + 15, OY + 39 - ll), (OX + 10, OY + 39 - ll), (OX + 10, OY + 37 - ll)])
    c.poly(feet, [(OX + 20, OY + 36 - lr), (OX + 24, OY + 36 - lr), (OX + 25, OY + 37 - lr), (OX + 25, OY + 39 - lr), (OX + 20, OY + 39 - lr)])
    slab = c.mask()
    c.poly(slab, [(OX + 4, OY + 37), (OX + 30, OY + 36), (OX + 32, OY + 40), (OX + 2, OY + 41)])
    coat = c.mask()
    c.poly(coat, [(OX + 6, OY + 18), (OX + 10, OY + 16), (OX + 25, OY + 16), (OX + 29, OY + 18), (OX + 30, OY + 30), (OX + 27, OY + 34), (OX + 8, OY + 34), (OX + 5, OY + 30)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 7, OY + 20), (OX + 6, OY + 26)], 5)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 28, OY + 20), (OX + 31, OY + 26)], 5)
    neck = c.mask()
    c.rect(neck, OX + 15 + hx, OY + 12 + bob, OX + 19 + hx, OY + 17 + bob)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 10 + bob, 7, 6.4, 85, 0.7, 14)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 3 + bob, 9, 4.2, 86, 0.6, 14)
    band = c.mask()
    c.rect(band, OX + 8 + hx, OY + 6 + bob, OX + 26 + hx, OY + 8 + bob)
    hair = c.mask()
    c.rect(hair, OX + 13 + hx, OY + 8 + bob, OX + 21 + hx, OY + 10 + bob)
    ears = c.mask()
    c.blob(ears, OX + 9 + hx, OY + 11 + bob, 2, 2, 87, 0.2, 8)
    c.blob(ears, OX + 25 + hx, OY + 11 + bob, 2, 2, 88, 0.2, 8)
    epaulet_l = c.mask()
    c.rect(epaulet_l, OX + 6, OY + 17, OX + 11, OY + 18)
    epaulet_r = c.mask()
    c.rect(epaulet_r, OX + 24, OY + 17, OX + 29, OY + 18)
    belt = c.mask()
    c.rect(belt, OX + 5, OY + 28, OX + 31, OY + 29)
    thermos = c.mask()
    c.rect(thermos, OX + 24, OY + 28, OX + 28, OY + 34)
    thermos_cap = c.mask()
    c.rect(thermos_cap, OX + 25, OY + 26, OX + 27, OY + 28)
    baton = c.mask()
    c.poly(baton, [(OX + 30, OY + 27), (OX + 33, OY + 27), (OX + 34, OY + 37), (OX + 31, OY + 37)])
    baton_grip = c.mask()
    c.rect(baton_grip, OX + 30, OY + 26, OX + 33, OY + 29)
    mold_l = c.mask()
    c.blob(mold_l, OX + 6, OY + 17, 3.4, 2.4, 89, 0.9, 12)
    mold_r = c.mask()
    c.blob(mold_r, OX + 26, OY + 17, 3.4, 2.4, 90, 0.9, 12)
    parts = [(legs, TROUSERS), (feet, SKIN), (slab, ASPHALT), (coat, UNIFORM), (arm_l, UNIFORM), (arm_r, UNIFORM), (neck, SKIN), (head, SKIN), (cap, UNIFORM), (band, DARK), (hair, DARK), (ears, SKIN), (epaulet_l, DARK), (epaulet_r, DARK), (belt, DARK), (thermos, STEEL), (thermos_cap, DARK), (baton, BATON), (baton_grip, DARK), (mold_l, MOLD), (mold_r, MOLD)]
    body = union(legs, feet, slab, coat, arm_l, arm_r, neck, head, cap, band, hair, ears, epaulet_l, epaulet_r, belt, thermos, thermos_cap, baton, baton_grip, mold_l, mold_r)
    items = [(thermos, STEEL[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(22), UNIFORM[1])
    _mold_specks(c, img, [(mold_l, OX + 6, OY + 17 + bob), (mold_r, OX + 26, OY + 17 + bob)])
    _slab(c, img, slab)
    _cap_seam(c, img, cap, bob, hx)
    _collar_back(c, img, coat, bob)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 15 + sa, OY + 29 - la), (OX + 19 + sa, OY + 29 - la), (OX + 18 + sa, OY + 38 - la), (OX + 14 + sa, OY + 38 - la)])
    c.poly(leg_a, [(OX + 12 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 39 - la), (OX + 11 + sa, OY + 39 - la), (OX + 11 + sa, OY + 38 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 15 + sb, OY + 29 - lb), (OX + 18 + sb, OY + 29 - lb), (OX + 17 + sb, OY + 38 - lb), (OX + 14 + sb, OY + 38 - lb)])
    c.poly(leg_b, [(OX + 12 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 37 - lb), (OX + 17 + sb, OY + 39 - lb), (OX + 11 + sb, OY + 39 - lb), (OX + 11 + sb, OY + 38 - lb)])
    slab = c.mask()
    c.poly(slab, [(OX + 5, OY + 37), (OX + 30, OY + 36), (OX + 32, OY + 40), (OX + 3, OY + 41)])
    coat = c.mask()
    c.poly(coat, [(OX + 9, OY + 18), (OX + 14, OY + 16), (OX + 24, OY + 16), (OX + 29, OY + 24), (OX + 28, OY + 34), (OX + 9, OY + 34), (OX + 5, OY + 27)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 21, OY + 20), (OX + 24 - arm, OY + 28)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 20, OY + 20), (OX + 14 + arm, OY + 29)], 5)
    head = c.mask()
    c.blob(head, OX + 15 + hx, OY + 10 + bob, 7, 7.4, 91, 0.7, 12)
    jowl = c.mask()
    c.blob(jowl, OX + 14 + hx, OY + 15 + bob, 5.6, 3.2, 92, 0.8, 12)
    cap = c.mask()
    c.blob(cap, OX + 16 + hx, OY + 3 + bob, 8.6, 4.2, 93, 0.6, 14)
    band = c.mask()
    c.rect(band, OX + 9 + hx, OY + 6 + bob, OX + 24 + hx, OY + 8 + bob)
    visor = c.mask()
    c.poly(visor, [(OX + 4, OY + 7 + bob), (OX + 17, OY + 7 + bob), (OX + 18, OY + 10 + bob), (OX + 4, OY + 10 + bob)])
    stache = c.mask()
    c.blob(stache, OX + 9 + hx, OY + 16 + bob, 4.2, 2.4, 94, 0.8, 12)
    c.blob(stache, OX + 6 + hx, OY + 18 + bob, 2.4, 1.4, 95, 0.8, 10)
    nose = c.mask()
    c.blob(nose, OX + 8 + hx, OY + 12 + bob, 2.4, 2, 96, 0.3, 10)
    epaulet = c.mask()
    c.rect(epaulet, OX + 20, OY + 17, OX + 26, OY + 18)
    belt = c.mask()
    c.rect(belt, OX + 7, OY + 28, OX + 29, OY + 30)
    thermos = c.mask()
    c.rect(thermos, OX + 23, OY + 28, OX + 28, OY + 35)
    thermos_cap = c.mask()
    c.rect(thermos_cap, OX + 24, OY + 26, OX + 27, OY + 28)
    baton = c.mask()
    c.poly(baton, [(OX + 12 + arm, OY + 28), (OX + 15 + arm, OY + 28), (OX + 16 + arm, OY + 38), (OX + 13 + arm, OY + 38)])
    baton_grip = c.mask()
    c.rect(baton_grip, OX + 12 + arm, OY + 27, OX + 15 + arm, OY + 30)
    mold = c.mask()
    c.blob(mold, OX + 25, OY + 18, 3, 2.2, 97, 0.9, 12)
    paper = c.mask()
    c.poly(paper, [(OX + 4, OY + 21), (OX + 9, OY + 20), (OX + 10, OY + 26), (OX + 5, OY + 27)])
    cockade = c.mask()
    c.blob(cockade, OX + 11, OY + 4 + bob, 2, 2, 98, 0.3, 8)
    parts = [(leg_a, TROUSERS), (leg_b, TROUSERS), (slab, ASPHALT), (coat, UNIFORM), (arm_far, UNIFORM), (arm_near, UNIFORM), (head, SKIN), (jowl, SKIN), (nose, SKIN), (cap, UNIFORM), (band, DARK), (visor, TROUSERS), (stache, STEEL), (epaulet, DARK), (belt, DARK), (thermos, STEEL), (thermos_cap, DARK), (baton, BATON), (baton_grip, DARK), (mold, MOLD)]
    body = union(leg_a, leg_b, slab, coat, arm_far, arm_near, head, jowl, nose, cap, band, visor, stache, epaulet, belt, thermos, thermos_cap, baton, baton_grip, mold, paper, cockade)
    items = [(paper, PAPER[1]), (cockade, COCKADE[1])]
    eyes = [(OX + 12 + hx, OY + 11 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(23), UNIFORM[1])
    _mold_specks(c, img, [(mold, OX + 25, OY + 18 + bob)])
    _slab(c, img, slab)
    _crossword(c, img, paper, bob)
    _sleepy(c, img, eyes, blink, bob, hx)
    _mustache_side(c, img, stache, bob, hx)
    _tooth(c, img, mouth)
    _badge(c, img, OX + 11, OY + 4 + bob)
    return img


def _mold_specks(c, img, spots):
    for mask, cx, cy in spots:
        for dx, dy in ((-2, 0), (1, -1), (2, 1), (0, 2)):
            dot = c.mask()
            blob(dot, (cx + dx) * c.k, (cy + dy) * c.k, c.k * 0.6, c.k * 0.6, random.Random(600 + dx * 7 + dy * 3), 0.4, 6)
            paint(img, inter(dot, mask), MOLD[0])
        for sx in range(3):
            tip = c.mask()
            c.line(tip, [(cx - 2 + sx, cy + 1), (cx - 1 + sx, cy - 2)], 1)
            paint(img, inter(tip, mask), MOLD[2])


def _slab(c, img, slab):
    for sx in range(4):
        crack = c.mask()
        c.line(crack, [(OX + 5 + sx * 6, OY + 38), (OX + 8 + sx * 6, OY + 40)], 1)
        paint(img, inter(crack, slab), ASPHALT[2])
    stain = c.mask()
    blob(stain, (OX + 12) * c.k, (OY + 39) * c.k, 3 * c.k, 1.4 * c.k, random.Random(112), 0.6, 10)
    paint(img, inter(stain, slab), (62, 54, 46))
    edge = c.mask()
    c.line(edge, [(OX + 4, OY + 37), (OX + 30, OY + 36)], 1)
    paint(img, inter(edge, slab), ASPHALT[0])


def _crossword(c, img, paper, bob):
    edge = c.mask()
    c.line(edge, [(OX + 2, OY + 21), (OX + 10, OY + 20)], 1)
    c.line(edge, [(OX + 3, OY + 27), (OX + 11, OY + 26)], 1)
    c.line(edge, [(OX + 2, OY + 21), (OX + 3, OY + 27)], 1)
    c.line(edge, [(OX + 10, OY + 20), (OX + 11, OY + 26)], 1)
    paint(img, edge, DARK[2])
    grid = c.mask()
    for gx in (4, 7, 10):
        c.line(grid, [(OX + gx, OY + 21), (OX + gx, OY + 27)], 1)
    for gy in (22, 24, 26):
        c.line(grid, [(OX + 2, OY + gy), (OX + 11, OY + gy)], 1)
    paint(img, inter(grid, paper), (96, 92, 84))
    letters = c.mask()
    c.rect(letters, OX + 4, OY + 22, OX + 5, OY + 23)
    c.rect(letters, OX + 7, OY + 24, OX + 8, OY + 25)
    c.rect(letters, OX + 7, OY + 22, OX + 8, OY + 22)
    c.rect(letters, OX + 10, OY + 25, OX + 10, OY + 26)
    paint(img, inter(letters, paper), DARK[2])
    web = c.mask()
    hub_x = OX + 11
    hub_y = OY + 26 + bob
    for ex, ey in ((OX + 2, OY + 21), (OX + 6, OY + 20), (OX + 12, OY + 22), (OX + 3, OY + 28)):
        c.line(web, [(hub_x, hub_y), (ex, ey)], 1)
    c.line(web, [(OX + 4, OY + 23), (OX + 8, OY + 25), (OX + 10, OY + 23)], 1)
    paint(img, web, (232, 234, 228))
    shade = c.mask()
    c.line(shade, [(hub_x + 1, hub_y + 1), (OX + 3, OY + 22)], 1)
    paint(img, shade, (118, 122, 118))


def _sleepy(c, img, eyes, blink, bob, hx):
    cx, cy, r, _p, _x, _y = eyes[0]
    lid = c.mask()
    if blink:
        c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
    else:
        c.line(lid, [(cx - r, cy - 1), (cx + r, cy - 1)], 1)
    paint(img, lid, BLACK)
    closed = c.mask()
    c.line(closed, [(OX + 21 + hx, OY + 11 + bob), (OX + 26 + hx, OY + 11 + bob)], 1)
    paint(img, closed, BLACK)
    bag = c.mask()
    c.line(bag, [(OX + 12 + hx, OY + 13 + bob), (OX + 16 + hx, OY + 13 + bob)], 1)
    paint(img, bag, (110, 74, 82))
    bag2 = c.mask()
    c.line(bag2, [(OX + 21 + hx, OY + 13 + bob), (OX + 25 + hx, OY + 13 + bob)], 1)
    paint(img, bag2, (110, 74, 82))


def _mustache(c, img, stache_l, stache_r, bob, hx):
    paint(img, stache_l, STEEL[1])
    paint(img, stache_r, STEEL[1])
    for mask, cx in ((stache_l, OX + 10), (stache_r, OX + 24)):
        for sx in range(3):
            hair = c.mask()
            c.line(hair, [(cx - 3 + sx * 2, OY + 15 + bob), (cx - 4 + sx * 2, OY + 18 + bob)], 1)
            paint(img, inter(hair, mask), STEEL[2])
        shine = c.mask()
        c.line(shine, [(cx - 4, OY + 16 + bob), (cx + 2, OY + 16 + bob)], 1)
        paint(img, inter(shine, mask), STEEL[0])
    mth = c.mask()
    c.rect(mth, OX + 16, OY + 18, OX + 19, OY + 19)
    paint(img, mth, BLACK)


def _mustache_side(c, img, stache, bob, hx):
    paint(img, stache, STEEL[1])
    for sx in range(3):
        hair = c.mask()
        c.line(hair, [(OX + 8 + sx * 2 + hx, OY + 14 + bob), (OX + 6 + sx * 2 + hx, OY + 17 + bob)], 1)
        paint(img, inter(hair, stache), STEEL[2])
    mth = c.mask()
    c.rect(mth, OX + 7, OY + 17, OX + 10, OY + 18)
    paint(img, mth, BLACK)


def _badge(c, img, cx, cy):
    dot = c.mask()
    blob(dot, cx * c.k, cy * c.k, c.k * 0.8, c.k * 0.8, random.Random(113), 0.2, 8)
    paint(img, dot, COCKADE[2])


def _tooth(c, img, mouth):
    if mouth:
        tooth = c.mask()
        c.rect(tooth, OX + 17, OY + 18, OX + 18, OY + 19)
        paint(img, tooth, PAPER[0])


def _cap_seam(c, img, cap, bob, hx):
    seam = c.mask()
    c.line(seam, [(OX + 17 + hx, OY + 1 + bob), (OX + 17 + hx, OY + 6 + bob)], 1)
    paint(img, inter(seam, cap), UNIFORM[2])


def _collar_back(c, img, coat, bob):
    seam = c.mask()
    c.line(seam, [(OX + 17, OY + 19), (OX + 17, OY + 33)], 1)
    paint(img, inter(seam, coat), UNIFORM[2])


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
