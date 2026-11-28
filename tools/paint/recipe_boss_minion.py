import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from PIL import Image

import boss_anim
from gen_art import BLACK, WHITE, inter, minus, paint, union
from layers import KCanvas, ramp3, render
import recipe_enemies
from recipe_enemies import RIM_BOSS

_ORIG_XFORM = recipe_enemies._xform

OLD_W = 96
OLD_H = 96
FOOT = 90
ACTS = ["attack", "act2", "act3", "act4"]
PAD = 14


def _pad(im):
    out = Image.new("RGBA", (im.width + PAD * 2, im.height + PAD * 2), (0, 0, 0, 0))
    out.alpha_composite(im, (PAD, PAD))
    return out


def _xform_pad(im, sx=1.0, sy=1.0, rot=0.0, dx=0, dy=0, pivot=None):
    big = Image.new("RGBA", (im.width + PAD * 2, im.height + PAD * 2), (0, 0, 0, 0))
    big.alpha_composite(im, (PAD, PAD))
    if pivot is None:
        pivot = (im.width / 2.0 + PAD, im.height - 4 + PAD)
    else:
        pivot = (pivot[0] + PAD, pivot[1] + PAD)
    return _ORIG_XFORM(big, sx, sy, rot, dx, dy, pivot)


def _draw(k, legs=0, mouth=0, squint=False, arm=0):
    c = KCanvas(OLD_W, OLD_H, k)
    up_l = legs * 2
    up_r = (1 - legs) * 2
    sway = legs * 2
    yellow = ramp3((252, 226, 96), (232, 182, 48), (156, 102, 16))
    denim = ramp3((120, 164, 240), (56, 96, 182), (24, 42, 108))
    metal = ramp3((200, 200, 210), (148, 148, 164), (84, 84, 100))
    leather = ramp3((222, 190, 148), (172, 132, 92), (104, 72, 44))
    rust = ramp3((198, 124, 60), (150, 82, 34), (78, 40, 16))
    sludge = ramp3((156, 102, 54), (112, 66, 30), (62, 34, 14))
    gore = ramp3((198, 84, 96), (150, 42, 60), (86, 16, 30))

    leg_l = c.mask()
    c.rect(leg_l, 34, 72, 44, 86 - up_l)
    leg_r = c.mask()
    c.rect(leg_r, 52, 72, 62, 86 - up_r)
    shoe_l = c.mask()
    c.blob(shoe_l, 37, 87 - up_l, 9, 2.6, 701, 0.3, 12)
    shoe_r = c.mask()
    c.blob(shoe_r, 59, 87 - up_r, 9, 2.6, 702, 0.3, 12)

    body = c.mask()
    c.blob(body, 48, 24, 26, 14, 703, 0.4, 20)
    c.rect(body, 22, 24, 74, 62)
    c.blob(body, 48, 62, 25, 14, 704, 0.4, 20)

    arm_l = c.mask()
    c.line(arm_l, [(24, 44), (14, 58 + legs), (12, 62 + legs)], 8)
    hand_l = c.mask()
    c.blob(hand_l, 11, 64 + legs, 5, 5, 705, 0.3, 10)
    arm_r = c.mask()
    c.line(arm_r, [(72, 44), (82, 39 - arm * 0.25), (84, 30 - arm * 0.5)], 8)
    hand_r = c.mask()
    c.blob(hand_r, 84, 28 - arm * 0.5, 5, 5, 706, 0.3, 10)

    over = c.mask()
    c.poly(over, [(22, 62), (34, 59), (48, 58), (62, 59), (74, 62), (74, 76), (22, 76)])
    c.blob(over, 48, 76, 25, 6, 707, 0.3, 16)
    strap_l = c.mask()
    c.line(strap_l, [(28, 60), (25, 40 + legs)], 3)
    strap_r = c.mask()
    c.line(strap_r, [(68, 60), (71, 40 + legs)], 3)
    pocket = c.mask()
    c.rect(pocket, 54, 66, 70, 75)

    hair = c.mask()
    c.line(hair, [(48, 13), (45 + sway, 9), (47 + sway, 6)], 1)
    c.line(hair, [(50, 13), (53 + sway, 9)], 1)
    c.line(hair, [(46, 13), (41 + sway, 10)], 1)
    bolt_hair = c.mask()
    c.blob(bolt_hair, 46 + sway, 8, 2, 2, 708, 0.2, 8)

    wrench = c.mask()
    c.line(wrench, [(84, 28 - arm * 0.5), (82, 20 - arm * 0.5)], 3)
    c.rect(wrench, 74, 10 - arm * 0.5, 86, 20 - arm * 0.5)
    jaw = c.mask()
    c.rect(jaw, 78, 8 - arm * 0.5, 84, 15 - arm * 0.5)
    wrench = minus(wrench, jaw)
    spare = c.mask()
    c.line(spare, [(60, 74), (66, 62)], 2)
    c.poly(spare, [(66, 62), (72, 58), (74, 62), (69, 66)])

    strap_l2 = c.mask()
    c.line(strap_l2, [(11, 68 + legs), (14 + sway, 74), (13 + sway, 78)], 2)
    buckle = c.mask()
    c.rect(buckle, 12 + sway, 72, 17 + sway, 76)
    strap_r2 = c.mask()
    c.line(strap_r2, [(81, 41 - arm * 0.25), (86, 54), (85, 60)], 2)
    buckle2 = c.mask()
    c.rect(buckle2, 82, 54, 87, 58)

    parts = [(leg_l, denim), (leg_r, denim), (shoe_l, metal), (shoe_r, metal), (body, yellow), (arm_l, yellow), (arm_r, yellow),
             (hand_l, yellow), (hand_r, yellow), (over, denim), (pocket, denim), (strap_l, leather), (strap_r, leather),
             (strap_l2, leather), (strap_r2, leather), (buckle, metal), (buckle2, metal), (hair, yellow), (bolt_hair, metal),
             (wrench, rust), (spare, rust)]
    sil = union(leg_l, leg_r, shoe_l, shoe_r, body, arm_l, arm_r, hand_l, hand_r, over, pocket, strap_l, strap_r,
                strap_l2, strap_r2, buckle, buckle2, hair, bolt_hair, wrench, spare)
    eyes = [(48, 28, 12, 5, 0, 0)]
    img = render(c, sil, parts, RIM_BOSS, eyes, [], random.Random(760), yellow[1])

    puddle = c.mask()
    c.blob(puddle, 48, 87, 35, 3, 710, 0.5, 20)
    paint(img, puddle, sludge[1])
    puddle_rim = c.mask()
    c.blob(puddle_rim, 48, 88, 31, 2, 711, 0.6, 18)
    paint(img, puddle_rim, sludge[2])
    for i, (bx, by, br) in enumerate(((29, 86, 2.2), (44, 88, 1.6), (67, 86, 2.0), (78, 87, 1.4))):
        bubble = c.mask()
        c.blob(bubble, bx, by, br, br, 712 + i, 0.2, 8)
        paint(img, bubble, sludge[0])
        dot = c.mask()
        c.blob(dot, bx, by, br * 0.4, br * 0.35, 720 + i, 0.1, 6)
        paint(img, dot, sludge[2])
    paint(img, shoe_l, metal[1])
    paint(img, shoe_r, metal[1])
    shoe_hi = c.mask()
    c.line(shoe_hi, [(29, 84 - up_l), (37, 82.4 - up_l), (44, 84 - up_l)], 1)
    c.line(shoe_hi, [(51, 84 - up_r), (59, 82.4 - up_r), (66, 84 - up_r)], 1)
    paint(img, shoe_hi, metal[0])

    eyeball = c.mask()
    c.blob(eyeball, 48, 28, 11.5, 11.5, 731, 0.2, 18)
    veins = c.mask()
    for ax, ay in ((39, 18), (34, 28), (40, 38), (55, 41), (61, 30), (57, 17), (37, 34)):
        c.line(veins, [(48 + (ax - 48) * 0.42, 28 + (ay - 28) * 0.42), (ax, ay)], 1)
    paint(img, inter(veins, eyeball), (196, 30, 50))
    ring = c.mask()
    c.blob(ring, 48, 28, 15.5, 15.5, 730, 0.3, 20)
    inner = c.mask()
    c.blob(inner, 48, 28, 12.8, 12.8, 731, 0.2, 18)
    ring = minus(ring, inner)
    paint(img, ring, metal[1])
    for i in range(6):
        a = 0.52 + i * 1.0
        bx = 48 + math.cos(a) * 14.2
        by = 28 + math.sin(a) * 14.2
        rivet = c.mask()
        c.blob(rivet, bx, by, 1.7, 1.7, 740 + i, 0.2, 6)
        paint(img, rivet, metal[2])
    glint = c.mask()
    c.line(glint, [(38, 20), (43, 15)], 1)
    paint(img, glint, WHITE)

    mth = c.mask()
    if mouth <= 0:
        c.line(mth, [(26, 46), (36, 49), (48, 50), (60, 49), (70, 46)], 2)
    else:
        drop = 3 + 10 * mouth
        c.poly(mth, [(26, 45), (48, 48), (70, 45), (66, 47 + drop * 0.75), (48, 50 + drop), (30, 47 + drop * 0.75)])
    paint(img, mth, BLACK)
    if mouth > 0.4:
        tongue = c.mask()
        c.blob(tongue, 48, 48 + 8 * mouth, 9, 2.2, 750, 0.3, 12)
        paint(img, inter(tongue, mth), gore[1])
    for i in range(7):
        tx = 28 + i * 6.4
        ty = 46 + abs(i - 3) * 1.4
        ln = 2.2 + 2.2 * mouth
        tooth = c.mask()
        c.poly(tooth, [(tx, ty), (tx + 4.6, ty + 0.6), (tx + 2.3, ty + ln)])
        paint(img, tooth, WHITE)
    for i in range(5):
        tx = 32 + i * 7.4
        ty = 48 + 2 + 8.5 * mouth
        ln = 1.2 + 1.8 * mouth
        tooth = c.mask()
        c.poly(tooth, [(tx, ty), (tx + 3.4, ty - 0.5), (tx + 1.7, ty - ln)])
        paint(img, tooth, (214, 206, 186))

    for i in range(4):
        fx = 24 + i * 15
        fy = 53 + (i % 2) * 2
        foam = c.mask()
        c.blob(foam, fx, fy, 2.6, 2.0, 760 + i, 0.3, 8)
        c.blob(foam, fx + 1, fy + 2.4, 1.6, 1.4, 770 + i, 0.2, 6)
        paint(img, inter(foam, union(sil, mth)), WHITE)
    drop = c.mask()
    c.line(drop, [(36, 58), (37, 66)], 1)
    c.blob(drop, 37, 67, 1.4, 1.8, 780, 0.2, 6)
    paint(img, drop, WHITE)

    for i, (sx0, sy0, sx1, sy1) in enumerate(((24, 20, 30, 24), (26, 26, 32, 22), (64, 20, 70, 24), (66, 25, 72, 21))):
        stitch = c.mask()
        c.line(stitch, [(sx0, sy0), (sx1, sy1)], 1)
        paint(img, stitch, BLACK)
    scar = c.mask()
    c.line(scar, [(60, 36), (70, 40)], 1)
    paint(img, scar, (176, 112, 70))
    for i in range(3):
        cl = c.mask()
        c.line(cl, [(58 + i * 5, 68), (58 + i * 5, 75)], 1)
        paint(img, cl, denim[2])
    band = c.mask()
    c.poly(band, [(22, 34), (32, 30), (35, 38), (25, 42)])
    paint(img, inter(band, sil), leather[0])
    for i in range(3):
        dot = c.mask()
        c.blob(dot, 26 + i * 3, 35 - i * 0.8, 0.9, 0.9, 790 + i, 0.1, 6)
        paint(img, dot, leather[2])
    for bx, by in ((24, 42 + legs), (72, 42 + legs)):
        btn = c.mask()
        c.blob(btn, bx, by, 2, 2, 800 + bx, 0.2, 8)
        paint(img, btn, metal[2])
        sh = c.mask()
        c.blob(sh, bx - 0.6, by - 0.6, 0.9, 0.9, 810 + bx, 0.1, 6)
        paint(img, sh, metal[0])

    if squint:
        lid = c.mask()
        c.line(lid, [(36, 25), (48, 30), (60, 25)], 3)
        paint(img, lid, BLACK)
        brow = c.mask()
        c.line(brow, [(34, 15), (44, 19), (52, 18)], 2)
        paint(img, brow, yellow[2])

    return img


def frames(K):
    recipe_enemies._xform = _xform_pad
    try:
        rows = boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, (112, 66, 30), (62, 34, 14), ACTS, round(0.35 * OLD_W))
    finally:
        recipe_enemies._xform = _ORIG_XFORM
    target = round(OLD_W * K) + PAD * 2
    return [(n, [f if f.width >= target else _pad(f) for f in fr]) for n, fr in rows]
