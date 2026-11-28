"""Glutton: чудовищно жирная тварь, почти целиком состоящая из пасти, сидит в
сломанном кресле, язык до пола, жуёт чужую ногу, на подбородках жир и зелёная
блевотина, вокруг кости и обёртки, живот расходится по швам.
Ряды: walk 8, attack 6, hurt 3, death 8. frames(K) -> [(имя_ряда, [Image])]."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 60
OLD_H = 56
FOOT = 46

CHAIR = ramp3((116, 134, 92), (74, 92, 62), (36, 48, 30))
METAL = ramp3((182, 182, 196), (128, 128, 146), (68, 68, 84))
FLESH = ramp3((250, 194, 146), (214, 134, 86), (134, 64, 34))
TONGUE = ramp3((252, 142, 172), (214, 78, 124), (118, 30, 62))
BONE = ramp3((250, 246, 226), (216, 206, 178), (140, 128, 100))
MEAT = ramp3((214, 44, 74), (154, 20, 46), (86, 10, 24))
VOMIT = (132, 224, 58)
BILE = (86, 190, 40)
WRAP = (255, 216, 56)
PLASTIC = (255, 84, 198)
GREASE = (255, 236, 104)
GULLET = (34, 8, 16)


def _glutton(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)

    back_l = c.mask()
    c.blob(back_l, 13, 18.4, 6.4, 10.6, 201, 0.5, 14)
    back_r = c.mask()
    c.blob(back_r, 47, 18.4, 6.4, 10.6, 202, 0.5, 14)
    seat = c.mask()
    c.blob(seat, 30, 37.6, 18.6, 8.4, 203, 0.5, 16)
    body = c.mask()
    c.blob(body, 30, 24.4, 16, 13, 204, 0.9, 18)
    jaw = c.mask()
    c.blob(jaw, 30, 33.6, 14.4, 7.6, 205, 0.6, 16)
    arm_l = c.mask()
    c.blob(arm_l, 13, 33, 4.9, 9.4, 206, 0.5, 12)
    arm_r = c.mask()
    c.blob(arm_r, 47, 34, 4.9, 9.4, 207, 0.5, 12)

    parts = [
        (back_l, CHAIR),
        (back_r, CHAIR),
        (seat, CHAIR),
        (body, FLESH),
        (jaw, FLESH),
        (arm_l, CHAIR),
        (arm_r, CHAIR),
    ]
    body_sil = union(back_l, back_r, seat, body, jaw, arm_l, arm_r)
    eyes = [(24.4, 15.8, 2.8, 2, 1, 1), (35.2, 15, 2, 1.6, -1, 1)]
    img = render(c, body_sil, parts, RIM_ENEMY, eyes, [], random.Random(42), FLESH[1])

    for bx, by in ((12, 15), (12.6, 21), (48, 15), (47.4, 21)):
        btn = c.mask()
        c.blob(btn, bx, by, 1.8, 1.8, 211 + int(bx + by), 0.3, 8)
        paint(img, inter(btn, body_sil), CHAIR[2])
        c.px(bx - 0.6, by - 0.7, CHAIR[0])

    tuft = c.mask()
    c.line(tuft, [(12, 12.4), (12.6, 20), (12.2, 27)], 1)
    c.line(tuft, [(48, 12.4), (47.4, 20), (47.8, 27)], 1)
    c.line(tuft, [(9.4, 24), (16, 25.4)], 1)
    c.line(tuft, [(50.6, 24), (44, 25.4)], 1)
    paint(img, inter(tuft, body_sil), CHAIR[2])

    rip = c.mask()
    c.poly(rip, [(43.6, 12.6), (50.4, 14.6), (49.4, 20.4), (43, 18.6)])
    paint(img, inter(rip, back_r), (24, 34, 22))
    fluff = c.mask()
    c.blob(fluff, 47.6, 16.6, 2.8, 2.4, 216, 0.9, 10)
    paint(img, inter(fluff, rip), (240, 226, 170))
    c.px(49.4, 19, (240, 226, 170))
    c.px(45.4, 14, (240, 226, 170))

    top_edge = c.mask()
    c.line(top_edge, [(9, 11.6), (15, 9)], 1)
    c.line(top_edge, [(44, 9), (50.6, 11.4)], 1)
    paint(img, inter(top_edge, body_sil), CHAIR[0])

    coil = c.mask()
    for cyy in (29.6, 33, 36.4):
        c.line(coil, [(50, cyy), (53, cyy + 1.6)], 1)
    paint(img, coil, METAL[2])
    coil_hi = c.mask()
    for cyy in (29.6, 33, 36.4):
        c.line(coil_hi, [(50, cyy - 0.5), (53, cyy + 1.1)], 1)
    paint(img, coil_hi, METAL[0])

    mry = 4.4 + mouth * 2.6
    mth = c.mask()
    c.blob(mth, 30, 24.6, 11.4, mry, 212, 0.25, 16)
    paint(img, mth, GULLET)
    gut = c.mask()
    c.blob(gut, 30, 23.2, 6.6, 2.4, 213, 0.4, 12)
    paint(img, inter(gut, mth), (72, 16, 34))
    for j in range(5):
        x = 20.4 + j * 4.2
        tooth = c.mask()
        c.poly(tooth, [(x, 20.2), (x + 2.8, 20), (x + 1.9, 22.2 + mouth * 1.2)])
        paint(img, inter(tooth, mth), (238, 230, 196) if j != 2 else (196, 168, 120))
    for j in range(4):
        x = 22.6 + j * 4.4
        yb = 24.6 + mry - 0.4
        tooth = c.mask()
        c.poly(tooth, [(x, yb), (x + 2.4, yb - 0.4), (x + 1.4, yb - 2.2 - mouth)])
        paint(img, inter(tooth, mth), (232, 218, 176))

    for cy_, xoff in ((33.4, 0), (36.4, 1), (39.4, 2)):
        chin = c.mask()
        c.line(chin, [(17.4 + xoff, cy_), (24, cy_ + 1.6), (30, cy_ + 1.8), (36, cy_ + 1.5), (42.6 - xoff, cy_)], 1)
        paint(img, inter(chin, jaw), FLESH[2])
        fold = c.mask()
        c.line(fold, [(18.4 + xoff, cy_ + 0.9), (24, cy_ + 2.5), (30, cy_ + 2.6), (36, cy_ + 2.3), (41.6 - xoff, cy_ + 0.9)], 1)
        paint(img, inter(fold, jaw), FLESH[0])

    tongue = c.mask()
    c.line(tongue, [(29.8, 27.6), (31.2, 35), (32, 42.6)], 5.4)
    c.blob(tongue, 32, 43.6, 3.6, 2.2, 207, 0.4, 10)
    paint(img, tongue, TONGUE[1])
    gloss = c.mask()
    c.line(gloss, [(29.4, 29), (30.6, 34), (31.4, 40)], 1)
    paint(img, gloss, TONGUE[0])
    tline = c.mask()
    c.line(tline, [(31.4, 30), (32.4, 39)], 1)
    paint(img, tline, TONGUE[2])

    bone = c.mask()
    c.line(bone, [(39, 28.6), (46, 26.4), (51.6, 24.4)], 2.4)
    paint(img, bone, BONE[1])
    c.px(51.4, 23.6, BONE[0])
    c.px(50.4, 23, BONE[0])
    knob = c.mask()
    c.blob(knob, 51.8, 24, 2.4, 2, 209, 0.35, 8)
    paint(img, knob, BONE[0])
    meat = c.mask()
    c.blob(meat, 41.4, 27.4, 4.2, 3.2, 210, 0.7, 10)
    paint(img, meat, MEAT[1])
    meat_hi = c.mask()
    c.blob(meat_hi, 40.2, 26.2, 2, 1.4, 215, 0.3, 8)
    paint(img, meat_hi, MEAT[0])
    c.px(44, 29.4, MEAT[1])
    c.px(45, 28.6, MEAT[2])

    for vx, vy, vr in ((23.4, 33.4, 3.2), (34.4, 34.6, 2.8), (28.6, 38.4, 2.2)):
        drop = c.mask()
        c.blob(drop, vx, vy, vr, vr * 0.8, 214 + int(vx), 0.5, 8)
        paint(img, drop, VOMIT)
        c.px(vx, vy + vr, BILE)
        c.px(vx + 1, vy + vr + 1.2, BILE)
    for gx, gy in ((21.6, 30.6), (38, 31.4), (30.4, 37)):
        shine = c.mask()
        c.blob(shine, gx, gy, 1.7, 1.2, 220 + int(gx), 0.3, 6)
        paint(img, inter(shine, body), GREASE)

    seam = c.mask()
    c.line(seam, [(17.4, 30.4), (16.4, 34.4), (18.4, 37.4), (17, 40.4)], 1)
    paint(img, seam, (42, 10, 10))
    for sy in (31.8, 34.4, 37, 39.6):
        stitch = c.mask()
        c.line(stitch, [(15.4, sy - 0.8), (19, sy + 0.8)], 1)
        paint(img, stitch, (236, 228, 190))

    for bx, by, ba in ((9.6, 43.6, -0.5), (52, 42.4, 0.6)):
        shaft = c.mask()
        c.line(shaft, [(bx - 3.4 * math.cos(ba), by + 2.6 * math.sin(ba)), (bx + 3.4 * math.cos(ba), by - 2.6 * math.sin(ba))], 1.4)
        paint(img, shaft, BONE[0])
        for ex, ey in ((bx - 3.6, by + 2.8), (bx + 3.6, by - 2.8)):
            knob = c.mask()
            c.blob(knob, ex, ey, 1.5, 1.5, 225 + int(ex), 0.3, 6)
            paint(img, knob, BONE[1])
    paper = c.mask()
    c.blob(paper, 47.4, 44.4, 2.6, 1.8, 227, 0.5, 8)
    paint(img, paper, WRAP)
    bag = c.mask()
    c.blob(bag, 8.4, 38.4, 2.4, 1.9, 228, 0.5, 8)
    paint(img, bag, PLASTIC)

    for fx, fy in ((12.4, 5.6), (50, 9.4)):
        c.px(fx, fy, BLACK)
        c.px(fx + 1, fy - 0.6, (190, 190, 200))
        c.px(fx - 1, fy - 0.8, (190, 190, 200))

    if squint:
        for ex, ey in ((24.4, 16), (35.2, 15.2)):
            lid = c.mask()
            c.line(lid, [(ex - 2.8, ey + 0.2), (ex + 2.8, ey - 0.2)], 2)
            paint(img, lid, BLACK)
    return img


def frames(K):
    return [
        ("walk", _walk(_glutton, 8, K, "waddle")),
        ("attack", _attack(_glutton, 6, K)),
        ("hurt", _hurt(_glutton, 3, K)),
        ("death", _death(_glutton, 8, K, OLD_W, OLD_H, FLESH[1], FLESH[2], 19)),
    ]
