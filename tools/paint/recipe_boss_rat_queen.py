"""Крысиная королева: жирная крыса на троне из мусора, корона из пивных крышек,
мантия из чёрного мусорного пакета, скипетр из кости с консервной банкой,
длинный сальный хвост, крысята из-под мантии. Ряды как у босса (`boss_anim`)."""
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_BOSS
import recipe_enemies

import boss_anim

OLD_W = 112
OLD_H = 104
FOOT = 98
ACTS = ["attack", "act2", "act3", "act4"]
PAD = 14

FUR = ramp3((228, 176, 124), (182, 118, 70), (106, 62, 32))
SNOUT = ramp3((250, 206, 160), (208, 154, 110), (134, 88, 54))
FLESH = ramp3((242, 170, 172), (206, 118, 130), (128, 56, 70))
TRASH = ramp3((150, 116, 86), (100, 74, 52), (52, 36, 24))
BAG = ramp3((124, 120, 142), (74, 70, 94), (28, 28, 44))
GOLD = ramp3((255, 226, 98), (222, 164, 34), (136, 90, 10))
BONE = ramp3((250, 244, 222), (212, 202, 174), (138, 126, 98))
TIN = ramp3((218, 136, 76), (168, 88, 36), (92, 44, 16))
CAP_RED = (248, 66, 58)
CAP_BLUE = (74, 142, 246)
CAP_WHITE = (238, 238, 230)
TOOTH = (246, 224, 120)
TONGUE = (232, 96, 132)
MILK = (238, 242, 246)
SLIME = (150, 230, 90)

CAPS = ((44, 18), (50, 16.4), (56, 15.4), (62, 16.4), (68, 18))


def _maw(c, img, mouth):
    half = 7.6 + 2.0 * mouth
    top = 46.6
    hgt = 1.2 + 6.4 * mouth
    mth = c.mask()
    c.poly(mth, [(56 - half, top), (56 + half, top), (56 + half - 1.2, top + hgt - 1.2), (56, top + hgt + 1.4), (56 - half + 1.2, top + hgt - 1.2)])
    paint(img, mth, BLACK)
    if mouth > 0.05:
        tongue = c.mask()
        c.blob(tongue, 56, top + hgt - 0.8, half - 3.8, max(0.9, hgt * 0.34), 609, 0.4, 10)
        paint(img, inter(tongue, mth), TONGUE)
        for j in range(4):
            x = 56 - half + 2.6 + j * (2 * half - 5.2) / 3.0
            tooth = c.mask()
            c.poly(tooth, [(x - 1.3, top + 0.2), (x + 1.3, top + 0.2), (x, top + 2.4 + mouth * 0.8)])
            paint(img, inter(tooth, mth), TOOTH)
    for x0 in (53.2, 57.2):
        fang = c.mask()
        c.poly(fang, [(x0 - 1.7, 43.8), (x0 + 1.7, 43.8), (x0 + 0.4, 52.6)])
        paint(img, fang, TOOTH)
        shade = c.mask()
        c.line(shade, [(x0 + 0.8, 44.8), (x0 + 0.4, 51.6)], 1)
        paint(img, inter(shade, fang), (196, 160, 70))
    lip = c.mask()
    c.line(lip, [(56 - half - 1, top - 0.6), (56 - 2, top - 1.4), (56 + 2, top - 1.4), (56 + half + 1, top - 0.6)], 1)
    paint(img, lip, (110, 52, 46))


def _belly(c, img, body):
    belly = c.mask()
    c.blob(belly, 56, 70, 19, 16, 401, 0.6, 16)
    paint(img, inter(belly, body), FUR[0])
    edge = c.mask()
    c.blob(edge, 56, 73, 16, 13, 402, 0.9, 16)
    paint(img, inter(edge, body), FUR[1])
    for i in range(5):
        hair = c.mask()
        c.line(hair, [(46 + i * 5, 62), (44 + i * 5, 72), (46 + i * 5, 80)], 1)
        paint(img, inter(hair, body), FUR[2])
    for i in range(3):
        c.px(50 + i * 6, 70, FUR[2])
        c.px(51 + i * 6, 75, FUR[2])
        c.px(49 + i * 6, 79, FUR[2])
    navel = c.mask()
    c.blob(navel, 56, 82, 2.4, 2.2, 403, 0.4, 8)
    paint(img, inter(navel, body), (150, 90, 60))


def _cape(c, img, cape):
    for i in range(5):
        fold = c.mask()
        c.line(fold, [(34 + i * 2, 44 + i), (30 + i * 3, 66), (32 + i * 3, 84)], 1)
        paint(img, inter(fold, cape), BAG[2])
        hi = c.mask()
        c.line(hi, [(36 + i * 2, 45 + i), (32 + i * 3, 66)], 1)
        paint(img, inter(hi, cape), BAG[0])
        foldr = c.mask()
        c.line(foldr, [(78 - i * 2, 44 + i), (82 - i * 3, 66), (80 - i * 3, 84)], 1)
        paint(img, inter(foldr, cape), BAG[2])
        hir = c.mask()
        c.line(hir, [(76 - i * 2, 45 + i), (80 - i * 3, 66)], 1)
        paint(img, inter(hir, cape), BAG[0])
    patch = c.mask()
    c.poly(patch, [(66, 58), (80, 55), (82, 68), (68, 71)])
    paint(img, inter(patch, cape), TRASH[1])
    plaid = c.mask()
    for i in range(3):
        c.line(plaid, [(66 + i * 6, 56), (68 + i * 6, 71)], 1)
    for i in range(2):
        c.line(plaid, [(67, 61 + i * 6), (81, 58 + i * 6)], 1)
    paint(img, inter(plaid, patch), TRASH[2])
    for i in range(4):
        y = 52 + i * 8
        st = c.mask()
        c.line(st, [(33, y), (39, y + 2)], 1)
        c.line(st, [(79, y), (73, y + 2)], 1)
        paint(img, inter(st, cape), (236, 228, 190))
    torn = c.mask()
    c.poly(torn, [(27, 80), (33, 78), (32, 86), (26, 87)])
    paint(img, inter(torn, cape), (14, 14, 22))


def _caps(c, img, caps):
    cols = (CAP_RED, CAP_BLUE, CAP_WHITE, CAP_RED, CAP_BLUE)
    for i, (bx, by) in enumerate(CAPS):
        cap = c.mask()
        c.blob(cap, bx, by, 4.4, 3.6, 330 + i, 0.25, 12)
        paint(img, inter(cap, caps), cols[i])
        rim = c.mask()
        c.line(rim, [(bx - 4.0, by + 2.2), (bx + 4.0, by + 2.0)], 1)
        paint(img, inter(rim, caps), BAG[2])
        hi = c.mask()
        c.blob(hi, bx - 1.4, by - 1.1, 1.7, 1.1, 340 + i, 0.3, 8)
        paint(img, inter(hi, caps), WHITE)
    sep = c.mask()
    for x in (47, 53, 59, 65):
        c.line(sep, [(x, 12.5), (x, 22)], 1)
    paint(img, inter(sep, caps), (30, 16, 26))


def _scepter(c, img, gy, ty, shaft, can):
    label = c.mask()
    c.line(label, [(89, ty + 1), (101, ty)], 3)
    paint(img, inter(label, can), TIN[0])
    rust = c.mask()
    for i in range(4):
        c.blob(rust, 90 + (i % 2) * 6 + (i // 2), ty + 2 + (i // 2) * 4, 1.5, 1.2, 510 + i, 0.4, 8)
    paint(img, inter(rust, can), TIN[2])
    lid = c.mask()
    c.line(lid, [(89, ty - 5), (101, ty - 6)], 2)
    paint(img, inter(lid, can), TIN[2])
    knob = c.mask()
    c.blob(knob, 88, gy - 1, 3.4, 3.2, 520, 0.3, 10)
    paint(img, inter(knob, shaft), BONE[0])
    crack = c.mask()
    c.line(crack, [(90, gy - 8), (92, gy - 14), (91, gy - 19)], 1)
    paint(img, inter(crack, shaft), BONE[2])
    claw = c.mask()
    c.line(claw, [(84, gy + 1), (88, gy + 4)], 1)
    c.line(claw, [(85, gy - 2), (89, gy + 2)], 1)
    c.line(claw, [(86, gy - 4), (90, gy)], 1)
    paint(img, claw, BLACK)


def _rats(c, img, wob):
    for i, (rx, ry, rr) in enumerate(((25, 86, 6.0), (56, 92, 5.0), (87, 86, 6.0))):
        dx = wob * (1 if i % 2 == 0 else -1)
        b = c.mask()
        c.blob(b, rx + dx, ry, rr, rr * 0.72, 530 + i, 0.5, 12)
        paint(img, b, TRASH[0])
        ears = c.mask()
        c.blob(ears, rx + dx - rr * 0.55, ry - rr * 0.6, rr * 0.38, rr * 0.34, 540 + i, 0.4, 8)
        c.blob(ears, rx + dx + rr * 0.55, ry - rr * 0.6, rr * 0.38, rr * 0.34, 550 + i, 0.4, 8)
        paint(img, ears, TRASH[1])
        sn = c.mask()
        c.blob(sn, rx + dx, ry + rr * 0.25, rr * 0.45, rr * 0.32, 560 + i, 0.4, 8)
        paint(img, sn, TRASH[1])
        c.px(rx + dx - 2, ry - 1.2, (255, 236, 96))
        c.px(rx + dx + 2, ry - 1.2, (255, 236, 96))
        c.px(rx + dx, ry + rr * 0.5, BLACK)
        tail = c.mask()
        side = 1 if i != 2 else -1
        c.line(tail, [(rx + dx + side * rr * 0.8, ry + 1), (rx + dx + side * rr * 1.5, ry + 2.4)], 1)
        paint(img, tail, FLESH[1])


def _flies(c, img):
    for fx, fy in ((13, 26), (101, 40), (8, 58)):
        c.px(fx, fy, BLACK)
        c.px(fx + 1, fy - 1, BLACK)
        c.px(fx - 1, fy - 1, (212, 212, 222))
        c.px(fx + 1, fy - 2, (212, 212, 222))


def _whiskers(c, img):
    w = c.mask()
    c.line(w, [(46, 44), (31, 39)], 1)
    c.line(w, [(46, 46), (29, 46)], 1)
    c.line(w, [(46, 48), (32, 52)], 1)
    c.line(w, [(66, 44), (81, 39)], 1)
    c.line(w, [(66, 46), (83, 46)], 1)
    c.line(w, [(66, 48), (80, 52)], 1)
    paint(img, w, (250, 240, 230))


def _drool(c, img):
    d = c.mask()
    c.line(d, [(51, 53), (49, 59), (50, 63)], 1)
    c.blob(d, 50, 65, 1.6, 2.2, 570, 0.4, 8)
    c.line(d, [(59, 52), (60, 56)], 1)
    c.blob(d, 60, 58, 1.3, 1.8, 571, 0.4, 8)
    paint(img, d, SLIME)


def _ear_notch(c, img):
    notch = c.mask()
    c.poly(notch, [(33, 13), (39, 16), (36, 21), (32, 18)])
    paint(img, notch, TRASH[2])
    st = c.mask()
    for i in range(3):
        c.line(st, [(33 + i, 14 + i * 2.2), (36 + i, 15 + i * 2.2)], 1)
    paint(img, st, (232, 214, 176))


def _garbage(c, img):
    fish = c.mask()
    c.line(fish, [(16, 49), (26, 46), (32, 49)], 1)
    for i in range(4):
        c.line(fish, [(19 + i * 3, 47.6 - i * 0.4), (18 + i * 3, 43.6 - i * 0.4)], 1)
    c.blob(fish, 15, 48, 2.6, 2.2, 580, 0.3, 8)
    paint(img, fish, BONE[1])
    can = c.mask()
    c.poly(can, [(92, 72), (101, 71), (102, 84), (93, 85)])
    paint(img, can, TIN[1])
    band = c.mask()
    c.line(band, [(92.6, 76), (101.6, 75)], 2)
    paint(img, band, TIN[2])
    dent = c.mask()
    c.line(dent, [(93, 80), (97, 82), (101, 79)], 1)
    paint(img, dent, TIN[0])


def _belmo(c, img):
    milk = c.mask()
    c.blob(milk, 48.2, 34.4, 3.1, 2.9, 590, 0.35, 10)
    paint(img, milk, MILK)
    vein = c.mask()
    c.line(vein, [(46, 32), (48, 35), (50, 32.6)], 1)
    c.line(vein, [(47, 36.6), (49, 35)], 1)
    paint(img, vein, (216, 88, 108))
    pup = c.mask()
    c.blob(pup, 48.6, 34.6, 1.2, 1.2, 591, 0.3, 6)
    paint(img, pup, (150, 160, 172))


def _draw(k, legs=0, mouth=0, squint=False, arm=0):
    c = KCanvas(OLD_W, OLD_H, k)
    wob = 1.5 if legs else -1.5
    gy = 70 - arm * 0.5
    ty = 32 - arm

    back = c.mask()
    c.blob(back, 56, 68, 32, 24, 301, 0.9, 18)
    bag_l = c.mask()
    c.blob(bag_l, 20, 62, 9, 13, 302, 0.7, 14)
    bag_r = c.mask()
    c.blob(bag_r, 92, 62, 9, 13, 303, 0.7, 14)
    bag_ll = c.mask()
    c.blob(bag_ll, 24, 80, 7, 9, 304, 0.7, 12)
    bag_rr = c.mask()
    c.blob(bag_rr, 88, 80, 7, 9, 305, 0.7, 12)
    tail = c.mask()
    c.line(tail, [(30, 84), (20, 92), (12, 88), (10, 78), (14, 72)], 5)
    c.line(tail, [(13, 73), (18 + wob, 68), (22, 74 + wob)], 3)
    cape = c.mask()
    c.poly(cape, [(34, 42), (56, 34), (78, 42), (86, 76), (72, 88), (56, 90), (40, 88), (26, 76)])
    body = c.mask()
    c.blob(body, 56, 68, 27, 23, 310, 0.9, 20)
    chest = c.mask()
    c.blob(chest, 56, 54, 21, 13, 311, 0.8, 16)
    ear_l = c.mask()
    c.blob(ear_l, 39, 20, 10, 9, 312, 0.5, 14)
    ear_r = c.mask()
    c.blob(ear_r, 73, 20, 10, 9, 313, 0.5, 14)
    head = c.mask()
    c.blob(head, 56, 36, 16, 14, 314, 0.7, 18)
    snout = c.mask()
    c.blob(snout, 56, 44, 9.5, 6.5, 315, 0.5, 14)
    arm_l = c.mask()
    c.line(arm_l, [(34, 58), (24, 76)], 8)
    paw_l = c.mask()
    c.blob(paw_l, 22, 80, 7, 6, 316, 0.4, 10)
    arm_r = c.mask()
    c.line(arm_r, [(80, 56), (86, gy + 4)], 8)
    paw_r = c.mask()
    c.blob(paw_r, 88, gy, 7, 6, 317, 0.4, 10)
    feet = c.mask()
    c.blob(feet, 42, 92 - legs * 2, 9, 5, 318, 0.4, 12)
    c.blob(feet, 70, 92 - (1 - legs) * 2, 9, 5, 320, 0.4, 12)
    collar = c.mask()
    c.blob(collar, 56, 58, 24, 7, 321, 0.7, 16)
    drape_l = c.mask()
    c.poly(drape_l, [(28, 62), (38, 60), (36, 88), (26, 88)])
    drape_r = c.mask()
    c.poly(drape_r, [(74, 60), (84, 62), (86, 88), (76, 88)])
    caps = c.mask()
    for i, (bx, by) in enumerate(CAPS):
        c.blob(caps, bx, by, 4.4, 3.6, 330 + i, 0.25, 12)
    shaft = c.mask()
    c.line(shaft, [(88, gy), (94, ty + 6)], 4)
    can = c.mask()
    c.blob(can, 95, ty, 7, 8, 342, 0.3, 14)

    parts = [
        (back, TRASH),
        (bag_l, TRASH),
        (bag_r, TRASH),
        (bag_ll, TRASH),
        (bag_rr, TRASH),
        (tail, FLESH),
        (cape, BAG),
        (body, FUR),
        (chest, FUR),
        (ear_l, FUR),
        (ear_r, FUR),
        (head, FUR),
        (snout, SNOUT),
        (arm_l, FUR),
        (paw_l, FLESH),
        (arm_r, FUR),
        (paw_r, FLESH),
        (feet, FLESH),
        (collar, BAG),
        (drape_l, BAG),
        (drape_r, BAG),
        (caps, GOLD),
        (shaft, BONE),
        (can, TIN),
    ]
    sil = union(back, bag_l, bag_r, bag_ll, bag_rr, tail, cape, body, chest, ear_l, ear_r, head, snout, arm_l, paw_l, arm_r, paw_r, feet, collar, drape_l, drape_r, caps, shaft, can)
    eyes = [(48, 34, 4.4, 2, 1, 1), (64, 33, 3.6, 1.6, -1, 1)]
    img = render(c, sil, parts, RIM_BOSS, eyes, [], random.Random(347), FUR[1])

    _belly(c, img, body)
    _cape(c, img, cape)
    _caps(c, img, caps)
    _scepter(c, img, gy, ty, shaft, can)
    _belmo(c, img)
    _ear_notch(c, img)
    _whiskers(c, img)
    _maw(c, img, mouth)
    _drool(c, img)
    _rats(c, img, wob)
    _garbage(c, img)
    _flies(c, img)
    if squint:
        for ex, ey, er in ((48, 34.4, 3.4), (64, 33, 2.8)):
            lid = c.mask()
            c.line(lid, [(ex - er, ey + 0.4), (ex + er, ey - 0.4)], 2)
            paint(img, lid, BLACK)
    else:
        brow = c.mask()
        c.line(brow, [(43, 28), (51, 30)], 1)
        c.line(brow, [(59, 30), (68, 27)], 1)
        paint(img, brow, (90, 50, 30))
    return img


def _padded_draw(k, legs=0, mouth=0, squint=False, arm=0):
    raw = _draw(k, legs, mouth, squint, arm)
    out = Image.new("RGBA", (raw.width + 2 * PAD, raw.height + 2 * PAD), (0, 0, 0, 0))
    out.alpha_composite(raw, (PAD, PAD))
    return out


def _harness_pads():
    probe = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    return recipe_enemies._xform(probe, 1.0, 1.0, 0.0, 0, 0, (4.0, 4.0)).width > 8


def frames(K):
    if _harness_pads():
        return boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, FUR[1], FUR[2], ACTS, round(0.35 * OLD_W))
    off = 2.0 * PAD / K
    return boss_anim.rows(_padded_draw, K, OLD_W + off, OLD_H + off, FOOT + PAD / K, FUR[1], FUR[2], ACTS, round(0.35 * OLD_W + PAD / K))
