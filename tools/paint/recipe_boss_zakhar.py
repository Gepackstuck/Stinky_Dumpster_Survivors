"""Zakhar from Morkovsk: mad village man with a giant carrot head, carrot-top hair, long beard,
quilted jacket, felt boots, a bandolier of carrots, a toxic fart cloud behind him and one leg
raised for a running kick. Canvas 112x120, soles on FOOT=114."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import boss_anim
from gen_art import BLACK, blob, dilate4, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_BOSS

OLD_W = 112
OLD_H = 120
FOOT = 114
ACTS = ["attack", "act2", "act3", "act4", "act5"]

CARROT = ramp3((252, 156, 44), (222, 108, 20), (132, 52, 8))
DEEP = (172, 68, 10)
HAIR = ramp3((126, 208, 66), (78, 158, 40), (34, 86, 22))
BEARD = ramp3((222, 214, 198), (178, 168, 150), (104, 96, 86))
JACKET = ramp3((198, 160, 104), (156, 118, 70), (94, 66, 38))
TROUSER = ramp3((94, 96, 108), (62, 64, 76), (30, 32, 42))
FELT = ramp3((176, 156, 136), (132, 112, 96), (72, 58, 48))
SKIN = ramp3((250, 202, 164), (212, 154, 114), (140, 88, 58))
TOXIC = ramp3((196, 252, 138), (132, 222, 82), (66, 146, 44))
LEATHER = (78, 50, 32)
TEETH = (250, 244, 200)
GOLD = (252, 202, 56)
MAW = ramp3((158, 40, 44), (112, 18, 26), (48, 6, 12))


def _cloud(c, legs):
    puffs = ((18.0, 100.0, 9.0, 7.0), (12.0, 107.0, 6.0, 4.0), (25.0, 107.0, 6.0, 4.0),
             (22.0, 89.0, 5.0, 5.0), (90.0, 104.0, 8.0, 6.0), (99.0, 106.0, 6.0, 5.0),
             (94.0, 94.0 + 2.0 * legs, 5.0, 5.0))
    m = c.mask()
    for j, (fx, fy, rx, ry) in enumerate(puffs):
        c.blob(m, fx, fy, rx, ry, 810 + j, 1.0, 16)
    paint(c.img, union(dilate4(m), dilate4(dilate4(m))), (44, 110, 34))
    paint(c.img, m, TOXIC[1])
    for j, (fx, fy, rx, ry) in enumerate(puffs):
        inner = c.mask()
        c.blob(inner, fx - 1.0, fy - 1.5, rx * 0.55, ry * 0.5, 830 + j, 0.6, 10)
        paint(c.img, inter(inner, m), TOXIC[0])
    for j, (bx, by) in enumerate(((13.0, 95.0), (23.0, 103.0), (87.0, 100.0), (97.0, 102.0))):
        bub = c.mask()
        c.blob(bub, bx, by + 1.0 * legs, 1.5, 1.5, 850 + j, 0.3, 6)
        paint(c.img, inter(bub, m), TOXIC[2])
    for j, (wx, wy, s) in enumerate(((12.0, 90.0, 1), (27.0, 88.0, -1), (97.0, 88.0, -1))):
        wisp = c.mask()
        c.line(wisp, [(wx, wy), (wx + 2.0 * s, wy - 6.0), (wx - 1.0 * s, wy - 12.0)], 2.0)
        paint(c.img, wisp, TOXIC[1])
    for j, (fx, fy) in enumerate(((27.0, 92.0 + 2.0 * legs), (95.0, 92.0 + 2.0 * (1 - legs)))):
        fly = c.mask()
        c.blob(fly, fx, fy, 1.2, 0.9, 860 + j, 0.3, 6)
        paint(c.img, fly, (30, 24, 20))
        wing = c.mask()
        c.line(wing, [(fx - 1.0, fy - 1.0), (fx - 3.0, fy - 2.2)], 1)
        c.line(wing, [(fx + 1.0, fy - 1.0), (fx + 3.0, fy - 2.0)], 1)
        paint(c.img, wing, (222, 230, 236))


def _draw(k, legs=0, mouth=0, squint=False, arm=0):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 56.0
    _cloud(c, legs)
    boot_l = c.mask()
    c.blob(boot_l, 42.0, 108.5, 11.0, 5.5, 801, 0.5, 14)
    toe_l = c.mask()
    c.blob(toe_l, 33.0, 108.0, 5.0, 4.0, 802, 0.4, 10)
    leg_l = c.mask()
    c.rect(leg_l, 33.0, 94.0, 51.0, 106.0)
    leg_r = c.mask()
    c.line(leg_r, [(71.0, 94.0), (75.0, 99.0), (81.0, 102.0 - 2.0 * legs)], 15.0)
    boot_r = c.mask()
    c.blob(boot_r, 83.0, 104.0 - 2.0 * legs, 9.5, 5.2, 803, 0.45, 14)
    sole_r = c.mask()
    c.blob(sole_r, 88.0, 105.5 - 2.0 * legs, 4.0, 3.4, 804, 0.3, 10)
    jacket = c.mask()
    c.blob(jacket, cx, 82.0, 31.0, 20.0, 805, 0.9, 24)
    shoulders = c.mask()
    c.blob(shoulders, cx, 66.0, 31.0, 12.0, 806, 0.7, 20)
    collar = c.mask()
    c.blob(collar, cx, 62.0, 14.0, 4.0, 807, 0.5, 14)
    arm_l = c.mask()
    c.line(arm_l, [(29.0, 68.0), (23.0, 80.0), (21.0, 87.0)], 9.0)
    fist_l = c.mask()
    c.blob(fist_l, 19.0, 90.0, 4.6, 4.2, 808, 0.4, 10)
    arm_r = c.mask()
    c.line(arm_r, [(84.0, 68.0), (93.0, 62.0 - 0.5 * arm), (89.0, 54.0 - 1.6 * arm)], 9.0)
    fist_r = c.mask()
    c.blob(fist_r, 89.0, 51.5 - 1.6 * arm, 5.2, 4.8, 809, 0.4, 10)
    head = c.mask()
    c.poly(head, [(30.0, 22.0), (82.0, 20.0), (80.0, 36.0), (68.0, 54.0), (58.0, 66.0), (50.0, 54.0), (34.0, 36.0)])
    crown = c.mask()
    c.blob(crown, cx, 26.0, 24.0, 10.0, 810, 0.7, 18)
    maw = c.mask()
    top = 52.0
    lip = 3.0 + 9.0 * mouth
    c.poly(maw, [(cx - 11.0, top), (cx + 11.0, top), (cx + 8.0, top + lip), (cx - 8.0, top + lip)])
    nose = c.mask()
    c.blob(nose, cx, 46.0, 3.6, 2.8, 814, 0.3, 8)
    parts = [
        (boot_l, FELT),
        (toe_l, FELT),
        (leg_l, TROUSER),
        (leg_r, TROUSER),
        (boot_r, FELT),
        (sole_r, FELT),
        (jacket, JACKET),
        (shoulders, JACKET),
        (collar, BEARD),
        (arm_l, JACKET),
        (fist_l, SKIN),
        (arm_r, JACKET),
        (fist_r, SKIN),
        (head, CARROT),
        (crown, CARROT),
        (maw, MAW),
        (nose, CARROT),
    ]
    sil = union(boot_l, toe_l, leg_l, leg_r, boot_r, sole_r, jacket, shoulders, collar, arm_l, fist_l,
                arm_r, fist_r, head, crown, maw, nose)
    eyes = [(44.0, 38.0, 5.5, 2, 1, 0), (68.0, 36.0, 4.6, 2, -1, 0)]
    img = render(c, sil, parts, RIM_BOSS, eyes, [], random.Random(8001), CARROT[1])
    ridge = c.mask()
    c.line(ridge, [(35.0, 32.0), (46.0, 34.0)], 1.8)
    c.line(ridge, [(66.0, 35.0), (78.0, 31.0)], 1.8)
    c.line(ridge, [(40.0, 42.0), (48.0, 44.0)], 1.4)
    c.line(ridge, [(64.0, 44.0), (71.0, 42.0)], 1.4)
    c.line(ridge, [(32.0, 27.0), (38.0, 28.0)], 1.4)
    c.line(ridge, [(74.0, 26.0), (80.0, 27.0)], 1.4)
    paint(img, inter(ridge, head), DEEP)
    _face(c, img, cx, top, lip, mouth, squint)
    _hair(c, img, legs)
    _club(c, img, arm)
    _beard(c, img, legs)
    _bandolier(c, img)
    _quilt(c, img, jacket)
    _beard_rot(c, img, legs)
    _boots(c, img, legs)
    return img


def _face(c, img, cx, top, lip, mouth, squint):
    for ex, ey, r, d in ((44.0, 38.0, 5.5, 1), (68.0, 36.0, 4.6, -1)):
        ball = c.mask()
        c.blob(ball, ex, ey, r * 1.02, r * 1.0, 820 + int(r), 0.3, 10)
        paint(img, ball, (236, 228, 200))
        for q in range(3):
            vein = c.mask()
            ang = 0.5 + q * 1.3
            c.line(vein, [(ex + math.cos(ang) * r * 0.2, ey + math.sin(ang) * r * 0.2),
                          (ex + math.cos(ang) * r, ey + math.sin(ang) * r)], 1)
            paint(img, inter(vein, ball), (198, 54, 48))
        pup = c.mask()
        c.blob(pup, ex + d * 1.2, ey - 0.4, r * 0.36, r * 0.42, 826 + int(r), 0.3, 8)
        paint(img, pup, (18, 10, 8))
        if squint:
            lid = c.mask()
            c.poly(lid, [(ex - r - 1.2, ey - r * 0.4), (ex + r + 1.2, ey - r * 0.5), (ex + r, ey + 1.4), (ex - r, ey + 1.4)])
            paint(img, lid, CARROT[2])
            c.line(lid, [(ex - r - 1.2, ey - r * 0.4), (ex + r + 1.2, ey - r * 0.5)], 1)
            paint(img, lid, BLACK)
    brow = c.mask()
    c.line(brow, [(37.0, 31.0), (49.0, 33.0)], 1.8)
    c.line(brow, [(63.0, 33.0), (74.0, 29.0)], 1.8)
    paint(img, brow, DEEP)
    teeth = c.mask()
    h = min(6.0, 2.0 + 6.0 * mouth)
    for j, x in enumerate((cx - 9.0, cx - 5.4, cx - 1.6, cx + 2.2, cx + 6.0)):
        tw = 3.2 - (j % 2) * 0.9
        c.poly(teeth, [(x, top), (x + tw, top), (x + tw * 0.5, top + h)])
    paint(img, teeth, TEETH)
    gold = c.mask()
    c.poly(gold, [(cx + 2.2, top + 1.0), (cx + 5.4, top + 1.0), (cx + 3.8, top + 4.8)])
    paint(img, gold, GOLD)
    if mouth > 0.4:
        tongue = c.mask()
        c.blob(tongue, cx, top + lip - 1.4, 5.6, 1.8, 828, 0.3, 10)
        paint(img, tongue, (206, 92, 100))
    spits = c.mask()
    c.line(spits, [(cx + 11.0, top + 2.0), (cx + 16.0, top - 1.0)], 1)
    c.line(spits, [(cx - 11.0, top + 3.0), (cx - 16.0, top + 1.0)], 1)
    paint(img, spits, (222, 236, 200))


def _hair(c, img, legs):
    sway = 1.5 if legs else -1.5
    blades = ((42.0, 24.0, 34.0, 17.0, 31.0, 14.0), (47.0, 23.0, 42.0, 12.0, 40.0, 10.0),
              (52.0, 22.0, 50.0, 11.0, 52.0, 9.0), (56.0, 21.0, 57.0, 10.0, 60.0, 8.0),
              (61.0, 22.0, 64.0, 11.0, 68.0, 9.0), (66.0, 23.0, 72.0, 12.0, 75.0, 11.0),
              (71.0, 24.0, 79.0, 17.0, 83.0, 15.0))
    for j, (x0, y0, x1, y1, x2, y2) in enumerate(blades):
        blade = c.mask()
        c.line(blade, [(x0, y0), (x1 + sway * (1 if j % 2 else -1), y1), (x2 + sway, y2)], 2.2)
        paint(img, blade, HAIR[1])
        tip = c.mask()
        c.blob(tip, x2 + sway, y2, 1.7, 1.7, 870 + j, 0.4, 8)
        paint(img, tip, HAIR[1])
        leaf = c.mask()
        c.blob(leaf, x1 - 3.4 + sway, y1 + 3.0, 3.0, 1.7, 880 + j, 0.4, 8)
        paint(img, leaf, HAIR[2])
        vein = c.mask()
        c.line(vein, [(x0, y0), (x1 + sway, y1)], 1)
        paint(img, vein, HAIR[0])


def _club(c, img, arm):
    fy = 51.5 - 1.6 * arm
    base = c.mask()
    c.poly(base, [(85.0, fy + 3.0), (93.0, fy + 3.5), (98.0, fy - 15.0), (89.0, fy - 19.0), (83.0, fy - 6.0)])
    paint(img, union(dilate4(base), dilate4(dilate4(base))), BLACK)
    paint(img, base, CARROT[1])
    light = c.mask()
    c.line(light, [(86.0, fy + 2.0), (89.0, fy - 9.0), (91.0, fy - 16.0)], 2.2)
    paint(img, light, CARROT[0])
    for j in range(3):
        ring = c.mask()
        ry0 = fy - 3.0 - j * 4.6
        c.line(ring, [(85.4, ry0 + 1.0), (95.0, ry0 - 0.6)], 1)
        paint(img, ring, DEEP)
    for j, (lx, ly, tx, ty) in enumerate(((90.0, fy - 18.0, 86.0, fy - 25.0), (92.0, fy - 18.0, 94.0, fy - 26.0),
                                          (94.0, fy - 17.0, 100.0, fy - 22.0), (88.0, fy - 18.0, 82.0, fy - 23.0))):
        leaf = c.mask()
        c.line(leaf, [(lx, ly), (tx, ty)], 2.4)
        paint(img, leaf, HAIR[1])
        lp = c.mask()
        c.blob(lp, tx, ty, 1.8, 1.8, 890 + j, 0.4, 8)
        paint(img, lp, HAIR[1])
    grip = c.mask()
    c.line(grip, [(86.0, fy + 1.0), (93.0, fy + 2.0)], 1.6)
    paint(img, grip, LEATHER)


def _bandolier(c, img):
    strap = c.mask()
    c.line(strap, [(38.0, 66.0), (56.0, 80.0), (75.0, 95.0)], 5.5)
    paint(img, strap, LEATHER)
    edge = c.mask()
    c.line(edge, [(38.0, 64.4), (56.0, 78.4), (75.0, 93.4)], 1)
    paint(img, edge, (128, 88, 52))
    for j, (cx0, cy0) in enumerate(((43.0, 70.0), (52.0, 77.0), (61.0, 84.0), (70.0, 91.0))):
        car = c.mask()
        c.poly(car, [(cx0 - 3.2, cy0 - 5.0), (cx0 + 2.2, cy0 - 6.2), (cx0 + 2.8, cy0 + 1.6), (cx0 - 2.2, cy0 - 0.2)])
        paint(img, car, CARROT[1])
        lite = c.mask()
        c.line(lite, [(cx0 - 2.4, cy0 - 4.4), (cx0 - 1.8, cy0 - 1.0)], 1)
        paint(img, lite, CARROT[0])
        leafs = c.mask()
        c.line(leafs, [(cx0 - 1.0, cy0 - 6.0), (cx0 - 3.6, cy0 - 9.4)], 1)
        c.line(leafs, [(cx0 + 1.0, cy0 - 6.2), (cx0 + 1.6, cy0 - 9.8)], 1)
        paint(img, leafs, HAIR[1])
    buckle = c.mask()
    c.poly(buckle, [(52.0, 74.0), (58.0, 77.0), (56.6, 81.0), (50.6, 78.0)])
    paint(img, buckle, (196, 176, 96))


def _quilt(c, img, jacket):
    for j in range(5):
        line_a = c.mask()
        c.line(line_a, [(27.0, 66.0 + j * 6.0), (85.0, 50.0 + j * 6.0)], 1)
        paint(img, inter(line_a, jacket), JACKET[2])
        line_b = c.mask()
        c.line(line_b, [(27.0, 50.0 + j * 6.0), (85.0, 66.0 + j * 6.0)], 1)
        paint(img, inter(line_b, jacket), JACKET[2])
    for j in range(5):
        stud = c.mask()
        c.blob(stud, 36.0 + j * 9.0, 72.0 + (j % 2) * 5.0, 0.9, 0.9, 900 + j, 0.3, 6)
        paint(img, inter(stud, jacket), JACKET[0])
    patch = c.mask()
    c.poly(patch, [(68.0, 72.0), (78.0, 70.0), (79.0, 78.0), (69.0, 80.0)])
    paint(img, inter(patch, jacket), (170, 122, 74))
    for j in range(4):
        st = c.mask()
        c.line(st, [(68.4 + j * 2.8, 72.6), (68.0 + j * 2.8, 79.2)], 1)
        paint(img, inter(st, jacket), JACKET[2])
    tear = c.mask()
    c.line(tear, [(40.0, 88.0), (45.0, 92.0), (43.0, 96.0)], 1.2)
    paint(img, inter(tear, jacket), (72, 34, 20))


def _beard_rot(c, img, legs):
    for j, (bx, by) in enumerate(((47.0 + 1.5 * legs, 74.0), (61.0 + 1.5 * legs, 80.0), (55.0 + 1.5 * legs, 92.0))):
        crumb = c.mask()
        c.blob(crumb, bx, by, 1.6, 1.2, 920 + j, 0.5, 6)
        paint(img, crumb, (214, 150, 70))
def _beard(c, img, legs):
    m = c.mask()
    for j, (bx, by, brx, bry) in enumerate(((44.0, 67.0, 5.4, 6.2), (51.0, 69.0, 5.8, 6.8),
                                            (59.0, 68.0, 5.6, 6.4), (66.0, 69.0, 5.0, 5.8),
                                            (46.0, 77.0, 4.8, 6.0), (54.0, 80.0, 5.6, 7.0),
                                            (62.0, 78.0, 5.0, 6.2), (50.0, 88.0, 4.2, 5.2),
                                            (59.0, 88.0, 4.0, 5.0))):
        c.blob(m, bx + 1.5 * legs, by, brx, bry, 811 + j, 0.9, 12)
    for j, (tx, ty) in enumerate(((46.5, 95.0), (55.5, 98.0), (64.0, 95.0))):
        c.poly(m, [(tx - 3.0 + 1.5 * legs, ty - 7.0), (tx + 3.0 + 1.5 * legs, ty - 7.0), (tx + 1.5 * legs, ty)])
    paint(img, union(dilate4(m), dilate4(dilate4(m))), (46, 34, 26))
    paint(img, m, BEARD[1])
    high = c.mask()
    for j, (bx, by) in enumerate(((45.0, 66.0), (52.0, 67.0), (60.0, 66.0), (48.0, 76.0), (56.0, 78.0))):
        c.blob(high, bx + 1.5 * legs, by, 3.2, 3.0, 815 + j, 0.6, 8)
    paint(img, inter(high, m), BEARD[0])
    for j, (x0, y0, y1) in enumerate(((47.0, 72.0, 90.0), (53.0, 75.0, 94.0), (60.0, 72.0, 90.0), (65.0, 73.0, 86.0))):
        shade = c.mask()
        c.line(shade, [(x0 + 1.5 * legs, y0), (x0 - 1.0 + 1.5 * legs, y1)], 1.2)
        paint(img, inter(shade, m), BEARD[2])
    deep = c.mask()
    c.line(deep, [(43.0, 70.0), (46.0 + 1.5 * legs, 84.0)], 1.0)
    c.line(deep, [(67.0, 70.0), (64.0 + 1.5 * legs, 84.0)], 1.0)
    paint(img, inter(deep, m), BEARD[2])
    lip = c.mask()
    c.line(lip, [(46.0, 65.0), (55.0, 67.0), (62.0, 64.0)], 1)
    paint(img, lip, BEARD[0])


def _boots(c, img, legs):
    cuff = c.mask()
    c.line(cuff, [(18.0, 86.0), (23.0, 88.5)], 1.6)
    paint(img, cuff, JACKET[2])
    st1 = c.mask()
    c.line(st1, [(34.0, 106.0), (44.0, 106.0), (50.0, 107.0)], 1)
    paint(img, st1, FELT[2])
    st2 = c.mask()
    c.line(st2, [(35.0, 110.0), (43.0, 111.0)], 1)
    paint(img, st2, FELT[2])
    st3 = c.mask()
    c.line(st3, [(77.0, 100.0 - 2.0 * legs), (83.0, 101.0 - 2.0 * legs), (89.0, 103.0 - 2.0 * legs)], 1)
    paint(img, st3, FELT[2])
    patch = c.mask()
    c.blob(patch, 79.0, 106.0 - 2.0 * legs, 2.6, 2.0, 940, 0.5, 8)
    paint(img, patch, (108, 86, 68))


def frames(K):
    return boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, (140, 176, 60), (78, 112, 34), ACTS, 39)
