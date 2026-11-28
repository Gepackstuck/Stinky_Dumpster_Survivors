"""Blinker: глючный бомж, хлебнувший зелья телепорта. Тело наполовину рассыпалось
в фиолетовые пиксели и помехи, голова сдвинута с шеи, в животе фиолетовая
воронка, в руке пустой пузырёк, рваное пальто.
Ряды: walk 8, attack 6, hurt 3, death 8. frames(K) -> [(имя_ряда, [Image])]."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 44
OLD_H = 60
FOOT = 46

COAT = ramp3((202, 172, 96), (158, 122, 54), (86, 62, 22))
SLEEVE = ramp3((176, 144, 74), (128, 96, 38), (64, 44, 12))
PANTS = ramp3((118, 118, 140), (80, 80, 100), (40, 40, 54))
SKIN = ramp3((206, 202, 166), (164, 156, 114), (96, 88, 54))
HAIR = ramp3((88, 84, 96), (58, 54, 64), (28, 26, 34))
GLASS = ramp3((168, 238, 226), (104, 190, 178), (48, 112, 104))
VIOLET = (150, 70, 255)
MAGENTA = (255, 60, 220)
CYAN = (70, 230, 255)
PALE = (232, 214, 255)
HOLE_DEEP = (44, 10, 68)
HOLE_MID = (124, 40, 200)
HOLE_HOT = (224, 70, 244)
PATCH_A = (240, 144, 52)
PATCH_B = (114, 206, 72)

GLITCH = [
    (33, 26, 3, 2, MAGENTA),
    (35.8, 28.6, 2, 3, VIOLET),
    (32, 30, 2, 2, CYAN),
    (35.8, 33, 2.6, 2, PALE),
    (34, 36, 2, 2, VIOLET),
    (36.4, 38.4, 2.2, 2, CYAN),
    (35, 42, 2, 2, MAGENTA),
    (30.4, 20, 2, 2, VIOLET),
    (38, 30.4, 1, 1, MAGENTA),
    (36, 24.6, 1, 1, CYAN),
]


def _blinker(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    sway = legs * 0.6

    coat = c.mask()
    c.poly(coat, [(11, 23), (29, 22), (31, 25), (31, 28), (33, 28), (33, 31), (31, 31), (31, 34), (34, 34), (34, 38), (30, 38), (29, 42), (27, 40), (25, 44), (22, 40), (18, 44), (15, 40), (12.4, 42), (9.6, 37), (9, 30)])
    collar = c.mask()
    c.poly(collar, [(11, 23), (17, 21), (21, 25), (16, 27)])

    arm_l = c.mask()
    c.line(arm_l, [(11.4, 25), (9, 31), (8, 36)], 4.6)
    hand_l = c.mask()
    c.blob(hand_l, 7.6, 38, 3, 3, 301, 0.4, 10)
    arm_r = c.mask()
    c.line(arm_r, [(29, 25.4), (32.4, 23.4), (34.6, 22)], 4.4)
    hand_r = c.mask()
    c.blob(hand_r, 35.8, 21.4, 2.8, 2.6, 302, 0.4, 10)

    leg_a = c.mask()
    c.rect(leg_a, 16, 41, 19.4, 45 - sway)
    leg_b = c.mask()
    c.rect(leg_b, 23.6, 41, 27, 45 - 0.6 + sway)
    foot_a = c.mask()
    c.blob(foot_a, 17.4, 45.2 - sway, 2.8, 1.4, 303, 0.3, 8)
    foot_b = c.mask()
    c.blob(foot_b, 25.6, 45.2 - 0.6 + sway, 2.8, 1.4, 304, 0.3, 8)

    neck = c.mask()
    c.poly(neck, [(23, 18), (26.4, 18.4), (26, 20.2), (22.6, 20)])

    head = c.mask()
    c.blob(head, 28.6, 12.6, 6.6, 7, 305, 0.6, 14)
    hair = c.mask()
    c.blob(hair, 28, 9, 8, 5.6, 306, 0.9, 14)
    beard = c.mask()
    c.blob(beard, 28.4, 18, 5.6, 3, 307, 0.7, 12)

    vial = c.mask()
    c.rect(vial, 34.2, 13.6, 38.2, 20.6)
    c.rect(vial, 35.2, 20.4, 37.2, 21.8)
    cork = c.mask()
    c.rect(cork, 34.8, 11.8, 37.6, 13.8)

    parts = [
        (coat, COAT),
        (collar, COAT),
        (leg_a, PANTS),
        (leg_b, PANTS),
        (arm_l, SLEEVE),
        (hand_l, SKIN),
        (arm_r, SLEEVE),
        (hand_r, SKIN),
        (foot_a, SKIN),
        (foot_b, SKIN),
        (neck, SKIN),
        (beard, HAIR),
        (head, SKIN),
        (hair, HAIR),
        (vial, GLASS),
        (cork, ramp3((154, 104, 54), (116, 74, 36), (64, 40, 18))),
    ]
    body_sil = union(coat, collar, leg_a, leg_b, arm_l, hand_l, arm_r, hand_r, foot_a, foot_b, neck, beard, head, hair, vial, cork)
    items = []
    for gx, gy, gw, gh, col in GLITCH:
        gm = c.mask()
        c.rect(gm, gx, gy, gx + gw, gy + gh)
        items.append((gm, col))
    body_sil = union(body_sil, *[m for m, _ in items])
    eyes = [(25.6, 11.6, 3, 2, 1, 1), (31.6, 12.4, 2.2, 1.6, -1, 0)]
    img = render(c, body_sil, parts, RIM_ENEMY, eyes, items, random.Random(43), COAT[1])

    hole = c.mask()
    c.blob(hole, 18, 34, 4.8, 5.2, 310, 0.5, 12)
    paint(img, hole, HOLE_DEEP)
    ring1 = c.mask()
    c.blob(ring1, 18, 34, 3.6, 4, 311, 0.4, 12)
    paint(img, ring1, HOLE_MID)
    ring2 = c.mask()
    c.blob(ring2, 18.2, 34, 2.5, 2.9, 312, 0.35, 10)
    paint(img, ring2, HOLE_HOT)
    core = c.mask()
    c.blob(core, 18.4, 34, 1.3, 1.5, 313, 0.3, 8)
    paint(img, core, (18, 4, 28))
    swirl = c.mask()
    c.line(swirl, [(15, 31.4), (19, 30.4), (22, 33), (19.4, 36.4), (15.4, 35.4), (14.6, 33)], 1)
    paint(img, swirl, PALE)
    for sx, sy in ((14.4, 30.4), (21.6, 36.6), (13.6, 36.6)):
        c.px(sx, sy, HOLE_HOT)

    brow = c.mask()
    c.line(brow, [(22.4, 8.6), (26, 7.6)], 1)
    c.line(brow, [(34, 9), (31, 8.4)], 1)
    paint(img, brow, HAIR[2])

    mo = 0.8 + mouth * 1.8
    mth = c.mask()
    c.blob(mth, 28.8, 16.8, 1.9 + mouth * 0.7, mo, 314, 0.3, 10)
    paint(img, mth, BLACK)
    if mouth:
        tooth = c.mask()
        c.line(tooth, [(27.6, 15.9), (30, 15.7)], 1)
        paint(img, inter(tooth, mth), WHITE)

    for px_, py_, pw, ph, col in ((14, 30, 5, 4, PATCH_A), (24.4, 36.4, 4.6, 3.4, PATCH_B)):
        patch = c.mask()
        c.rect(patch, px_, py_, px_ + pw, py_ + ph)
        paint(img, inter(patch, coat), col)
        stitch = c.mask()
        c.line(stitch, [(px_ + 0.4, py_ + 0.4), (px_ + pw - 0.4, py_ + 0.6)], 1)
        c.line(stitch, [(px_ + 0.4, py_ + ph - 0.6), (px_ + pw - 0.4, py_ + ph - 0.4)], 1)
        paint(img, stitch, (52, 34, 12))

    front = c.mask()
    c.line(front, [(20.6, 26), (20, 34), (20.6, 41)], 1)
    c.line(front, [(13.4, 24.6), (17, 27.4), (20.6, 26)], 1)
    paint(img, inter(front, coat), COAT[2])
    button = c.mask()
    c.blob(button, 21, 29.6, 1.1, 1.1, 320, 0.3, 6)
    paint(img, button, (206, 180, 110))
    button2 = c.mask()
    c.blob(button2, 21, 35.6, 1.1, 1.1, 321, 0.3, 6)
    paint(img, button2, (206, 180, 110))

    for gx, gy, gr, gc, gs in ((12.6, 32.6, 2.4, (112, 186, 62), 350), (27, 38.6, 2, (238, 214, 74), 351), (15.4, 37.4, 1.6, (168, 74, 196), 352)):
        gunk = c.mask()
        c.blob(gunk, gx, gy, gr, gr * 0.8, gs, 0.6, 8)
        paint(img, inter(gunk, coat), gc)

    tear = c.mask()
    c.line(tear, [(12, 26), (14, 30), (12.4, 34)], 1)
    c.line(tear, [(26, 24), (24.4, 28)], 1)
    paint(img, inter(tear, coat), COAT[2])

    glass_hi = c.mask()
    c.line(glass_hi, [(35, 14.8), (35, 19.6)], 1)
    paint(img, glass_hi, (226, 252, 248))
    glass_lo = c.mask()
    c.line(glass_lo, [(37.4, 14.8), (37.4, 19.6)], 1)
    paint(img, glass_lo, (48, 112, 104))
    drop = c.mask()
    c.blob(drop, 36.6, 19.6, 1.2, 0.9, 315, 0.3, 6)
    paint(img, inter(drop, vial), (198, 120, 250))

    for sx in (26.4, 28.4, 30.4, 32):
        c.px(sx, 15.4, HAIR[1])

    if squint:
        for ex, ey in ((25.6, 11.6), (31.6, 12.4)):
            lid = c.mask()
            c.line(lid, [(ex - 2.8, ey + 0.2), (ex + 2.8, ey - 0.2)], 2)
            paint(img, lid, BLACK)
    return img


def frames(K):
    return [
        ("walk", _walk(_blinker, 8, K, "waddle")),
        ("attack", _attack(_blinker, 6, K)),
        ("hurt", _hurt(_blinker, 3, K)),
        ("death", _death(_blinker, 8, K, OLD_W, OLD_H, COAT[1], COAT[2], 15)),
    ]
