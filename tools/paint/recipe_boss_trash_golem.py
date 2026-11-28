"""Trash Golem: башня из чёрных мусорных мешков, ржавый бак вместо головы со
светящимися глазами, руки из сломанной мебели и труб, из прорех течёт бурая
жижа, в мешках живут крыса и мухи, на груди ожерелье из рыбьего скелета,
в поднятой руке мешок мусора на замах.
Ряды: walk 12, attack/act2..act4 8, hurt 4, death 14."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import boss_anim
import recipe_enemies
from PIL import Image

from gen_art import BLACK, WHITE, inter, minus, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_BOSS

OLD_W = 112
OLD_H = 128
FOOT = 122
ACTS = ["attack", "act2", "act3", "act4"]

GROUND = (152, 86, 26)
GROUND_DARK = (84, 44, 10)

BAG = ramp3((116, 120, 148), (66, 68, 96), (26, 26, 42))
BAG_DK = ramp3((96, 100, 128), (52, 54, 80), (20, 20, 34))
BAG_HOLD = ramp3((134, 138, 166), (78, 80, 110), (30, 30, 50))
BIN = ramp3((232, 126, 62), (180, 80, 30), (98, 36, 10))
RUST = (122, 50, 16)
RUST_L = (206, 108, 40)
PIPE = ramp3((186, 194, 210), (128, 136, 158), (62, 68, 88))
WOOD = ramp3((192, 138, 82), (134, 86, 44), (72, 42, 16))
SLUDGE = (166, 96, 34)
SLUDGE_D = (92, 48, 12)
RAT = ramp3((158, 148, 164), (108, 98, 118), (58, 50, 66))
RAT_PINK = (236, 154, 176)
BONE = ramp3((246, 242, 222), (206, 196, 168), (132, 120, 92))
GLOW = (255, 226, 96)
MAW = (28, 8, 10)
EYE3 = (240, 228, 132)


def _folds(img, c, sil):
    for x0, x1, y in [(32, 80, 62), (28, 84, 80), (32, 80, 98)]:
        arc = c.mask()
        c.line(arc, [(x0, y + 3), ((x0 + x1) / 2.0, y), (x1, y + 3)], 1)
        paint(img, inter(arc, sil), BAG[0])
        shade = c.mask()
        c.line(shade, [(x0 + 4, y + 6), ((x0 + x1) / 2.0, y + 3), (x1 - 4, y + 6)], 1)
        paint(img, inter(shade, sil), BAG[2])


def _rust(img, c):
    for j in range(5):
        x = 44 + j * 6
        streak = c.mask()
        c.line(streak, [(x, 22 + (j % 2) * 2), (x - 1, 30 + j * 2), (x + 1, 36 + j * 3)], 1)
        paint(img, streak, RUST)
    for j in range(3):
        shine = c.mask()
        c.line(shine, [(43 + j * 9, 24), (42 + j * 9, 31 + j)], 1)
        paint(img, shine, RUST_L)
    dent = c.mask()
    c.line(dent, [(45, 44), (52, 42), (60, 44)], 1)
    c.line(dent, [(63, 38), (68, 37)], 1)
    paint(img, dent, RUST)


def _sludge(img, c):
    holes = [(30, 62, 5, 4), (74, 78, 6, 5), (48, 96, 4, 3)]
    for i, (x, y, rx, ry) in enumerate(holes):
        hole = c.mask()
        c.blob(hole, x, y, rx, ry, 420 + i, 1.0, 10)
        paint(img, hole, SLUDGE_D)
        lip = c.mask()
        c.line(lip, [(x - rx * 0.7, y - ry * 0.4), (x, y + ry * 0.5), (x + rx * 0.7, y - ry * 0.3)], 1)
        paint(img, lip, SLUDGE)
        drip = c.mask()
        c.line(drip, [(x + 1, y + ry), (x + 2, y + ry + 6), (x, y + ry + 9)], 1)
        paint(img, drip, SLUDGE)
        drop = c.mask()
        c.blob(drop, x - 1, y + ry + 11, 2, 2, 430 + i, 0.3, 8)
        paint(img, drop, SLUDGE)


def _knots(img, c):
    for i, (x, y) in enumerate([(40, 58), (68, 74), (50, 90), (76, 96), (58, 104)]):
        knot = c.mask()
        c.blob(knot, x, y, 3.2, 2.4, 460 + i, 0.4, 8)
        paint(img, knot, BAG[2])
        cross = c.mask()
        c.line(cross, [(x - 2, y - 1), (x + 2, y + 1)], 1)
        c.line(cross, [(x - 2, y + 1), (x + 2, y - 1)], 1)
        paint(img, cross, (14, 14, 24))


def _patch(img, c):
    patch = c.mask()
    c.poly(patch, [(26, 72), (40, 70), (43, 82), (28, 85)])
    paint(img, patch, (224, 214, 96))
    for j in range(4):
        stitch = c.mask()
        c.line(stitch, [(27 + j * 4, 70 + j), (28 + j * 4, 68 + j)], 1)
        paint(img, stitch, (96, 88, 40))


def _hook(img, c, arm):
    grip = c.mask()
    c.blob(grip, 89, 46 - arm * 0.7, 3.4, 3, 495, 0.4, 10)
    paint(img, grip, RUST_L)
    hook = c.mask()
    c.line(hook, [(89, 46 - arm * 0.7), (93, 43 - arm * 0.7)], 1)
    paint(img, hook, RUST)


def _plank(img, c):
    for j, (x0, y0, x1, y1) in enumerate([(12, 86, 26, 92), (13, 94, 25, 88)]):
        plank = c.mask()
        c.line(plank, [(x0, y0), (x1, y1)], 1)
        paint(img, plank, WOOD[2])
    nail = c.mask()
    c.rect(nail, 18, 90, 19, 91)
    paint(img, nail, RUST_L)


def _bone(img, c):
    shaft = c.mask()
    c.line(shaft, [(86, 94), (96, 86)], 2)
    paint(img, shaft, BONE[1])
    for j, (x, y) in enumerate([(96, 84), (99, 88)]):
        knob = c.mask()
        c.blob(knob, x, y, 2.4, 2.0, 470 + j, 0.3, 8)
        paint(img, knob, BONE[0])


def _fish(img, c, legs):
    dx = legs * 1
    spine = c.mask()
    c.line(spine, [(42, 51), (52, 58 + dx), (62, 61 - dx), (72, 56)], 1)
    paint(img, spine, BONE[1])
    for j in range(4):
        x = 47 + j * 6
        y = 54 + j + 1
        rib = c.mask()
        c.line(rib, [(x, y), (x + 1, y + 4 - j)], 1)
        paint(img, rib, BONE[0])
    skull = c.mask()
    c.blob(skull, 73, 56, 3, 2.6, 450, 0.3, 8)
    paint(img, skull, BONE[0])
    socket = c.mask()
    c.rect(socket, 74, 55, 75, 56)
    paint(img, socket, BLACK)


def _rat(img, c, legs):
    dx = legs
    body = c.mask()
    c.blob(body, 26 + dx, 30, 6, 4.5, 440, 0.5, 12)
    paint(img, body, RAT[1])
    head = c.mask()
    c.blob(head, 33 + dx, 28, 3.4, 3, 441, 0.4, 10)
    paint(img, head, RAT[0])
    ear = c.mask()
    c.blob(ear, 33 + dx, 25, 2, 2, 442, 0.3, 8)
    paint(img, ear, RAT_PINK)
    eye = c.mask()
    c.rect(eye, 34 + dx, 27, 35 + dx, 28)
    paint(img, eye, BLACK)
    snout = c.mask()
    c.line(snout, [(36 + dx, 30), (38 + dx, 31)], 1)
    paint(img, snout, RAT_PINK)
    tail = c.mask()
    c.line(tail, [(20 + dx, 31), (16 + dx, 36), (13 + dx, 34)], 1)
    paint(img, tail, RAT_PINK)


def _flies(img, c):
    for x, y in [(78, 16), (88, 23), (30, 19), (98, 24), (66, 13), (24, 42)]:
        body = c.mask()
        c.rect(body, x, y, x + 1, y + 1)
        paint(img, body, BLACK)
        wing = c.mask()
        c.line(wing, [(x, y - 1), (x + 3, y - 2)], 1)
        c.line(wing, [(x + 1, y), (x - 2, y - 2)], 1)
        paint(img, wing, (136, 138, 150))


def _glow(img, c):
    for i, (x, y, r) in enumerate([(48, 30, 3.6), (63, 31, 2.7)]):
        halo = c.mask()
        c.blob(halo, x, y, r + 1.8, r + 1.8, 480 + i, 0.25, 12)
        inner = c.mask()
        c.blob(inner, x, y, r + 0.4, r + 0.4, 481 + i, 0.2, 12)
        paint(img, minus(halo, inner), GLOW)


def _third_eye(img, c, squint):
    socket = c.mask()
    c.blob(socket, 33, 60, 4.4, 4.8, 490, 0.4, 10)
    paint(img, socket, BLACK)
    ball = c.mask()
    c.blob(ball, 33, 60, 3.3, 3.7, 491, 0.3, 10)
    paint(img, ball, EYE3)
    for j in range(2):
        vein = c.mask()
        c.line(vein, [(31 + j * 3, 58), (30 + j * 3, 61), (31 + j * 3, 62)], 1)
        paint(img, vein, (196, 60, 40))
    if squint:
        lid = c.mask()
        c.line(lid, [(28, 60), (38, 59)], 2)
        paint(img, lid, BLACK)
    else:
        slit = c.mask()
        c.rect(slit, 32, 56, 34, 64)
        paint(img, slit, (62, 24, 10))


def _mouth(img, c, mouth):
    top = 34
    bot = 34 + 2 + 10 * mouth
    maw = c.mask()
    c.poly(maw, [(47, top), (67, top), (65, bot), (49, bot)])
    paint(img, maw, MAW)
    if mouth:
        throat = c.mask()
        c.blob(throat, 57, bot - 1, 5, 1.5 + 2.5 * mouth, 500, 0.3, 8)
        paint(img, throat, (78, 30, 26))
        tongue = c.mask()
        c.blob(tongue, 56, bot - 2, 4, 1 + 2 * mouth, 501, 0.3, 8)
        paint(img, tongue, (198, 62, 70))
    for j in range(4):
        x = 48 + j * 5
        tooth = c.mask()
        c.poly(tooth, [(x, top + 1), (x + 3, top + 1), (x + 1.5, top + 4)])
        paint(img, tooth, WHITE)
    if mouth:
        for j in range(3):
            x = 50 + j * 5
            tooth = c.mask()
            c.poly(tooth, [(x, bot - 1), (x + 3, bot - 1), (x + 1.5, bot - 4)])
            paint(img, tooth, WHITE)


def _draw(k, legs=0, mouth=0, squint=False, arm=0):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 56

    leg_l = c.mask()
    c.blob(leg_l, 38, 104 - legs * 2, 15, 17, 401, 0.7, 16)
    leg_r = c.mask()
    c.blob(leg_r, 74, 104 - (1 - legs) * 2, 15, 17, 402, 0.7, 16)
    foot_l = c.mask()
    c.blob(foot_l, 36, 117.5, 16, 3.6, 403, 0.25, 14)
    foot_r = c.mask()
    c.blob(foot_r, 76, 117.5, 16, 3.6, 404, 0.25, 14)
    hips = c.mask()
    c.blob(hips, cx, 90, 26, 14, 405, 0.8, 18)
    belly = c.mask()
    c.blob(belly, cx - 1, 71, 30, 21, 406, 0.9, 18)
    chest = c.mask()
    c.blob(chest, cx + 1, 52, 25, 16, 407, 0.8, 18)
    shoulder = c.mask()
    c.blob(shoulder, cx, 42, 28, 10, 408, 0.7, 16)
    lump = c.mask()
    c.blob(lump, 84, 36, 9, 8, 409, 0.6, 12)
    arm_l = c.mask()
    c.line(arm_l, [(29, 44), (17, 63), (19, 84)], 9)
    hand_l = c.mask()
    c.blob(hand_l, 19, 90, 7, 10, 410, 0.9, 14)
    arm_r = c.mask()
    c.line(arm_r, [(79, 45), (88, 59 - arm * 0.35), (89, 46 - arm * 0.7)], 8)
    bag_hold = c.mask()
    c.blob(bag_hold, 88, 36 - arm * 0.8, 8.5, 10, 411, 0.6, 16)
    head = c.mask()
    c.poly(head, [(42, 20), (70, 20), (74, 50), (38, 50)])
    lid = c.mask()
    c.blob(lid, 56, 20, 18.5, 5, 412, 0.4, 14)
    handle = c.mask()
    c.line(handle, [(50, 18), (50, 14), (62, 14), (62, 18)], 2)

    parts = [
        (hips, BAG_DK),
        (belly, BAG),
        (chest, BAG),
        (shoulder, BAG_DK),
        (leg_l, BAG_DK),
        (leg_r, BAG_DK),
        (foot_l, BAG_DK),
        (foot_r, BAG_DK),
        (arm_l, WOOD),
        (hand_l, WOOD),
        (arm_r, PIPE),
        (bag_hold, BAG_HOLD),
        (head, BIN),
        (lid, BIN),
        (handle, PIPE),
    ]
    body_sil = union(hips, belly, chest, shoulder, leg_l, leg_r, foot_l, foot_r, arm_l, hand_l, arm_r, bag_hold, head, lid, handle)
    eyes = [(48, 30, 3.6, 2, 1, 0), (63, 31, 2.7, 2, 0, 1)]
    img = render(c, body_sil, parts, RIM_BOSS, eyes, [], random.Random(43), BAG[1])

    bag_sil = union(hips, belly, chest, shoulder, leg_l, leg_r)
    _folds(img, c, bag_sil)
    _rust(img, c)
    _sludge(img, c)
    _knots(img, c)
    _patch(img, c)
    _plank(img, c)
    _hook(img, c, arm)
    _bone(img, c)
    _fish(img, c, legs)
    _rat(img, c, legs)
    _flies(img, c)
    _glow(img, c)
    _third_eye(img, c, squint)
    if squint:
        for i, (x, y, r) in enumerate([(48, 30, 5), (63, 31, 4)]):
            lid_m = c.mask()
            c.line(lid_m, [(x - r, y - 1), (x + r, y + 1)], 2)
            paint(img, lid_m, BLACK)
    _mouth(img, c, mouth)
    return img


PAD = 14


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
        return boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, GROUND, GROUND_DARK, ACTS, round(0.35 * OLD_W))
    off = 2.0 * PAD / K
    return boss_anim.rows(_padded_draw, K, OLD_W + off, OLD_H + off, FOOT + PAD / K, GROUND, GROUND_DARK, ACTS, round(0.35 * OLD_W + PAD / K))
