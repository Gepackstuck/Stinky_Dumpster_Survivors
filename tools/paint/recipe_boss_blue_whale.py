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

OLD_W = 128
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
    tl = legs * 3
    blue = ramp3((138, 202, 250), (56, 116, 202), (44, 36, 120))
    belly = ramp3((216, 236, 248), (172, 202, 228), (112, 146, 180))
    fin_r = ramp3((104, 168, 226), (44, 92, 174), (30, 28, 96))
    grey = ramp3((190, 190, 200), (142, 142, 156), (76, 76, 92))
    rubber = ramp3((78, 78, 90), (46, 46, 58), (20, 20, 26))
    rust = ramp3((196, 122, 58), (150, 82, 34), (78, 40, 16))
    water = ramp3((206, 176, 128), (150, 98, 46), (96, 58, 24))
    gore = ramp3((198, 84, 96), (150, 42, 60), (86, 16, 30))
    bone = ramp3((236, 226, 206), (196, 184, 158), (138, 124, 100))
    barn = ramp3((238, 216, 212), (206, 172, 172), (118, 72, 80))

    bags = c.mask()
    c.blob(bags, 24, 84, 14, 4.5, 901, 0.9, 14)
    c.blob(bags, 100, 84, 14, 4.0, 902, 0.8, 14)
    c.blob(bags, 62, 85, 24, 3.5, 903, 0.7, 16)
    trash = c.mask()
    c.blob(trash, 34, 86, 9, 2.5, 904, 0.6, 12)
    c.blob(trash, 84, 86, 8, 2.5, 905, 0.6, 12)
    tire = c.mask()
    c.blob(tire, 18, 84, 8, 4, 906, 0.3, 14)
    hole = c.mask()
    c.blob(hole, 18, 84, 3.0, 1.2, 907, 0.2, 10)
    tire = minus(tire, hole)
    tire2 = c.mask()
    c.blob(tire2, 111, 83, 8, 3.5, 908, 0.3, 12)
    hole2 = c.mask()
    c.blob(hole2, 111, 83, 2.8, 1.1, 909, 0.2, 8)
    tire2 = minus(tire2, hole2)

    tail = c.mask()
    c.blob(tail, 106, 52, 10, 10, 910, 0.6, 14)
    c.poly(tail, [(101, 44), (118, 12 - tl), (114, 33), (108, 22 - tl), (106, 40)])
    c.poly(tail, [(103, 58), (117, 71 + legs * 2), (110, 60)])

    body = c.mask()
    c.blob(body, 34, 50, 26, 24, 911, 0.5, 20)
    c.blob(body, 68, 48, 30, 27, 912, 0.5, 22)
    c.blob(body, 94, 53, 13, 17, 913, 0.4, 16)
    c.poly(body, [(9, 56), (22, 48), (38, 52), (48, 58), (34, 66), (10, 63)])
    c.blob(body, 28, 37, 9, 5, 916, 0.4, 10)
    bellym = c.mask()
    c.blob(bellym, 58, 70, 40, 14, 914, 0.4, 20)
    c.blob(bellym, 24, 68, 16, 10, 915, 0.4, 14)

    fin = c.mask()
    c.blob(fin, 46, 72 + legs, 7, 11, 917, 0.4, 12)
    c.poly(fin, [(40, 62), (52, 63), (48, 78 + legs), (40, 78 + legs)])

    harpoon_sh = c.mask()
    c.line(harpoon_sh, [(84, 5), (69, 27)], 2)
    harpoon_tip = c.mask()
    c.poly(harpoon_tip, [(69, 27), (61, 33), (67, 33), (73, 31)])

    parts = [(bags, grey), (trash, grey), (tire, rubber), (tire2, rubber), (tail, blue), (body, blue), (bellym, belly), (fin, fin_r), (harpoon_sh, rust), (harpoon_tip, rust)]
    sil = union(bags, trash, tire, tire2, tail, body, bellym, fin, harpoon_sh)
    eyes = [(26, 44, 5, 3, -1, 1), (38, 47, 3, 2, -1, 0)]
    img = render(c, sil, parts, RIM_BOSS, eyes, [], random.Random(940), blue[1])

    mouth_poly = c.mask()
    if mouth <= 0:
        c.line(mouth_poly, [(10, 58), (30, 61), (48, 63), (58, 65)], 2)
    else:
        drop = 5 + 9 * mouth
        c.poly(mouth_poly, [(9, 56), (58, 64), (56, 64 + drop * 0.7), (36, 66 + drop), (16, 62 + drop * 0.7)])
    paint(img, mouth_poly, BLACK)

    if mouth > 0:
        tongue = c.mask()
        c.blob(tongue, 34, 64 + 7 * mouth, 12, 3 + 2 * mouth, 921, 0.3, 12)
        paint(img, inter(tongue, mouth_poly), gore[1])
        tongue2 = c.mask()
        c.blob(tongue2, 34, 66 + 7 * mouth, 7, 1.4 + mouth, 922, 0.2, 10)
        paint(img, inter(tongue2, mouth_poly), gore[0])

    baleen = c.mask()
    for i in range(10):
        x = 12 + i * 4.8
        y = 57.5 + i * 0.88
        ln = 2.5 + 3.5 * mouth
        c.poly(baleen, [(x, y), (x + 1.6, y + 0.2), (x + 1.0, y + ln)])
    paint(img, baleen, bone[1])

    for i, (gx, gy, gr, col) in enumerate(((22, 64, 2.6, grey[0]), (30, 68, 3.0, rust[1]), (41, 66, 2.2, bone[2]))):
        can = c.mask()
        c.blob(can, gx, gy + 5 * mouth, gr, gr * 0.8, 930 + i, 0.4, 10)
        paint(img, inter(can, mouth_poly), col)
        ring = c.mask()
        c.line(ring, [(gx - gr, gy + 5 * mouth - gr * 0.5), (gx + gr, gy + 5 * mouth - gr * 0.5)], 1)
        paint(img, inter(ring, mouth_poly), BLACK)

    cart = c.mask()
    c.poly(cart, [(52, 45), (74, 40), (72, 58), (50, 61)])
    paint(img, cart, grey[0])
    wire = c.mask()
    for i in range(5):
        c.line(wire, [(53 + i * 4.4, 45 - i * 0.9), (51.5 + i * 4.4, 59 - i * 0.6)], 1)
    c.line(wire, [(52, 50), (73, 45)], 1)
    c.line(wire, [(51, 56), (72, 51)], 1)
    paint(img, inter(wire, cart), rubber[1])
    cart_edge = c.mask()
    c.line(cart_edge, [(52, 45), (74, 40), (72, 58), (50, 61), (52, 45)], 2)
    paint(img, cart_edge, BLACK)
    for wx, wy in ((56, 63), (70, 59)):
        wheel = c.mask()
        c.blob(wheel, wx, wy, 3.0, 3.0, 940 + wx, 0.2, 8)
        paint(img, wheel, BLACK)
        hub = c.mask()
        c.blob(hub, wx, wy, 1.1, 1.1, 945 + wx, 0.1, 6)
        paint(img, hub, grey[1])
    handle = c.mask()
    c.line(handle, [(76, 41), (85, 34), (87, 26)], 1)
    paint(img, handle, BLACK)

    for i in range(7):
        bx = (14, 18, 24, 86, 92, 104, 108)[i]
        by = (36, 29, 33, 28, 36, 45, 52)[i]
        br = (2.6, 2.0, 1.6, 3.0, 2.2, 2.4, 1.8)[i]
        bar = c.mask()
        c.blob(bar, bx, by, br, br, 950 + i, 0.5, 8)
        paint(img, bar, barn[1])
        shine = c.mask()
        c.blob(shine, bx - br * 0.3, by - br * 0.35, br * 0.5, br * 0.4, 955 + i, 0.2, 6)
        paint(img, shine, barn[0])
        bhole = c.mask()
        c.blob(bhole, bx, by - br * 0.1, br * 0.4, br * 0.3, 960 + i, 0.2, 6)
        paint(img, bhole, barn[2])

    for i, (px0, py0, dxb, dyb) in enumerate(((70, 26, 3 + legs, -4), (96, 34, 2 + legs, 5), (104, 32, 1 + legs, 4))):
        bag = c.mask()
        c.poly(bag, [(px0, py0 - 5), (px0 + 7, py0 - 4), (px0 + 8, py0 + 1 + dyb * 0.2), (px0 + 4, py0 + 2), (px0 + 2, py0 + 6), (px0 - 2, py0 + 3)])
        paint(img, bag, belly[0])
        crease = c.mask()
        c.line(crease, [(px0 + 1, py0 - 3), (px0 + 5, py0 + 1), (px0 + 2, py0 + 4)], 1)
        paint(img, crease, belly[2])

    rope = c.mask()
    c.line(rope, [(80, 12), (74, 17), (80, 21), (74, 24)], 1)
    paint(img, rope, water[0])
    blood = c.mask()
    c.line(blood, [(70, 29), (68, 37), (65, 42)], 1)
    paint(img, blood, gore[1])
    for i, (sx0, sy0, sx1, sy1) in enumerate(((16, 34, 30, 30), (60, 34, 74, 31), (92, 40, 101, 44), (30, 58, 44, 57))):
        scar = c.mask()
        c.line(scar, [(sx0, sy0), (sx1, sy1)], 1)
        paint(img, scar, bone[0])

    blow = c.mask()
    c.blob(blow, 51, 23, 6, 3, 970, 0.3, 10)
    paint(img, blow, BLACK)
    bh = 12 + arm * 0.6
    jet = c.mask()
    c.poly(jet, [(47, 23), (55, 23), (58, 23 - bh * 0.45), (59, 23 - bh * 0.8), (51, 23 - bh), (43, 23 - bh * 0.75), (44, 23 - bh * 0.4)])
    paint(img, jet, water[1])
    core = c.mask()
    c.line(core, [(51, 22), (51, 22 - bh * 0.7)], 2)
    paint(img, core, water[0])
    foam = c.mask()
    c.blob(foam, 51, 22 - bh, 7, 3.4, 971, 0.4, 12)
    c.blob(foam, 45, 22 - bh * 0.82, 3.4, 2.4, 972, 0.3, 10)
    c.blob(foam, 58, 22 - bh * 0.86, 3.2, 2.2, 973, 0.3, 10)
    paint(img, inter(foam, jet), water[0])
    for i in range(7):
        ax = (40, 44, 61, 63, 47, 56, 53)[i]
        ay = (23 - bh + 5, 23 - bh - 2, 23 - bh + 4, 23 - bh - 1, 23 - bh * 0.5, 23 - bh * 0.55, 22 - bh - 4)[i]
        drop = c.mask()
        c.blob(drop, ax, ay, 1.5, 1.9, 980 + i, 0.2, 8)
        paint(img, drop, water[1])

    for i, (tx, ty, tr) in enumerate(((23, 52, 2.4), (21, 58, 3.2), (24, 65, 2.6), (20, 71, 3.6))):
        tear = c.mask()
        c.poly(tear, [(tx - 1, ty - tr), (tx + tr, ty - tr * 0.2), (tx + tr * 0.6, ty + tr), (tx - tr * 0.8, ty + tr * 0.7)])
        paint(img, tear, (146, 230, 252))
        shine = c.mask()
        c.blob(shine, tx, ty + tr * 0.2, tr * 0.35, tr * 0.45, 990 + i, 0.1, 6)
        paint(img, shine, WHITE)

    if squint:
        for ex, ey, ew in ((26, 44, 6.4), (38, 47, 4.0)):
            lid = c.mask()
            c.line(lid, [(ex - ew, ey - 1), (ex - 1, ey + 1), (ex + ew, ey)], 2)
            paint(img, lid, BLACK)
        brow = c.mask()
        c.line(brow, [(17, 36), (27, 33), (37, 37)], 2)
        paint(img, brow, blue[2])

    return img


def frames(K):
    recipe_enemies._xform = _xform_pad
    try:
        rows = boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, (150, 98, 46), (96, 58, 24), ACTS, round(0.35 * OLD_W))
    finally:
        recipe_enemies._xform = _ORIG_XFORM
    target = round(OLD_W * K) + PAD * 2
    return [(n, [f if f.width >= target else _pad(f) for f in fr]) for n, fr in rows]
