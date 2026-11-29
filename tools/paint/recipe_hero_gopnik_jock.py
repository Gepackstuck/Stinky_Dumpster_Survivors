"""Гопник-качок (синяя олимпийка с белыми полосками, восьмиклинка, золотая цепь, золотой зуб,
крошечная голова, огромные жилистые руки с наколками, тонкие ноги, череп-гиря, семечки из кармана). Босой.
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

TRACK = ramp3((96, 144, 255), (40, 82, 198), (12, 32, 96))
STRIPE = ramp3((248, 248, 244), (206, 206, 202), (146, 146, 144))
SKIN = ramp3((252, 202, 168), (230, 170, 134), (158, 102, 72))
CAP = ramp3((86, 86, 102), (56, 56, 70), (28, 28, 38))
GOLD = ramp3((255, 222, 96), (226, 170, 24), (138, 94, 8))
BONE = ramp3((242, 238, 220), (206, 200, 176), (144, 138, 116))
SEEDS = ramp3((96, 82, 60), (62, 50, 38), (32, 24, 18))
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 14, OY + 32 - ll), (OX + 18, OY + 32 - ll), (OX + 17.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 20, OY + 32 - lr), (OX + 24, OY + 32 - lr), (OX + 23.5, OY + 37 - lr), (OX + 20.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 14.5, OY + 37 - ll), (OX + 17.5, OY + 37 - ll), (OX + 17.5, OY + 40 - ll), (OX + 13.5, OY + 40 - ll), (OX + 13.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 20.5, OY + 37 - lr), (OX + 23.5, OY + 37 - lr), (OX + 24.5, OY + 38 - lr), (OX + 24.5, OY + 40 - lr), (OX + 20.5, OY + 40 - lr)])
    torso = c.mask()
    c.poly(torso, [(OX + 9, OY + 18), (OX + 25, OY + 18), (OX + 26, OY + 33), (OX + 8, OY + 33)])
    arm_l = c.mask()
    c.blob(arm_l, OX + 7.5, OY + 21 + bob, 5, 4.4, 61, 0.7, 14)
    c.blob(arm_l, OX + 3.6, OY + 24 + bob, 5.2, 6, 62, 0.7, 14)
    c.blob(arm_l, OX + 4, OY + 28 + bob, 4, 4, 65, 0.7, 12)
    arm_r = c.mask()
    c.blob(arm_r, OX + 26.5, OY + 21 + bob, 5, 4.4, 66, 0.7, 14)
    c.blob(arm_r, OX + 30.4, OY + 24 + bob, 5.2, 6, 67, 0.7, 14)
    c.blob(arm_r, OX + 30, OY + 28 + bob, 4, 4, 68, 0.7, 12)
    fist_l = c.mask()
    c.blob(fist_l, OX + 4.4, OY + 31.5 + bob, 3.6, 3.4, 63, 0.6, 12)
    fist_r = c.mask()
    c.blob(fist_r, OX + 29.6, OY + 31.5 + bob, 3.6, 3.4, 64, 0.6, 12)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 13 + bob, 6, 5.8, 71, 0.6, 14)
    ear_l = c.mask()
    c.blob(ear_l, OX + 11.5 + hx, OY + 13.5 + bob, 1.4, 1.8, 72, 0.4, 8)
    ear_r = c.mask()
    c.blob(ear_r, OX + 22.5 + hx, OY + 13.5 + bob, 1.4, 1.8, 73, 0.4, 8)
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 15 + bob, 1.8, 1.4, 74, 0.3, 8)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 8 + bob, 8, 2.6, 75, 0.5, 16)
    cap_top = c.mask()
    c.blob(cap_top, OX + 17 + hx, OY + 6.4 + bob, 6, 2.4, 76, 0.5, 14)
    button = c.mask()
    c.blob(button, OX + 17 + hx, OY + 5.4 + bob, 1.2, 1, 77, 0.3, 6)
    collar = c.mask()
    c.poly(collar, [(OX + 12, OY + 19), (OX + 22, OY + 19), (OX + 20, OY + 21.5), (OX + 14, OY + 21.5)])
    chain = c.mask()
    c.line(chain, [(OX + 11, OY + 20), (OX + 17, OY + 25), (OX + 23, OY + 20)], 1)
    pendant = c.mask()
    c.rect(pendant, OX + 16.6, OY + 25, OX + 17.6, OY + 27)
    pocket = c.mask()
    c.rect(pocket, OX + 20, OY + 29, OX + 25, OY + 32)
    skull = c.mask()
    c.blob(skull, OX + 33, OY + 36.4 + bob, 4, 3.8, 78, 0.6, 14)
    jaw = c.mask()
    c.rect(jaw, OX + 29.9, OY + 37.4 + bob, OX + 36.1, OY + 39.8 + bob)
    handle = c.mask()
    c.line(handle, [(OX + 29.8, OY + 32.6 + bob), (OX + 31.6, OY + 34.4 + bob), (OX + 31.8, OY + 36 + bob)], 1.6)
    parts = [(legs, SKIN), (feet, SKIN), (torso, TRACK), (arm_l, TRACK), (arm_r, TRACK), (fist_l, SKIN), (fist_r, SKIN),
             (head, SKIN), (ear_l, SKIN), (ear_r, SKIN), (nose, SKIN), (cap, CAP), (cap_top, CAP),
             (button, CAP), (collar, STRIPE), (chain, GOLD), (pendant, GOLD), (pocket, TRACK), (skull, BONE), (jaw, BONE),
             (handle, BONE)]
    body = union(legs, feet, torso, arm_l, arm_r, fist_l, fist_r, head, ear_l, ear_r, nose, cap, cap_top, button,
                 collar, chain, pendant, pocket, skull, jaw, handle)
    items = [(chain, GOLD[1]), (pendant, GOLD[1]), (button, CAP[2])]
    eyes = [(OX + 14.6 + hx, OY + 13 + bob, 2, 1, 1 + look, 0), (OX + 20 + hx, OY + 13 + bob, 3, 2, -1 + look, 0)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(66), TRACK[1])
    _stripes(c, img, torso, arm_l, arm_r, bob)
    _arm_veins(c, img, OX + 3.6, OY + 24 + bob)
    _arm_veins(c, img, OX + 30.4, OY + 24 + bob)
    _tattoo(c, img, OX + 3.4, OY + 22 + bob)
    _cap_panels(c, img, cap, cap_top, bob, hx)
    _seeds(c, img, OX + 21, OY + 33 + bob)
    _skull_face(c, img, OX + 33, OY + 36.4 + bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _tooth(c, img, hx, bob, mouth)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 14, OY + 32 - ll), (OX + 18, OY + 32 - ll), (OX + 17.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 20, OY + 32 - lr), (OX + 24, OY + 32 - lr), (OX + 23.5, OY + 37 - lr), (OX + 20.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 14.5, OY + 37 - ll), (OX + 17.5, OY + 37 - ll), (OX + 17.5, OY + 40 - ll), (OX + 13.5, OY + 40 - ll), (OX + 13.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 20.5, OY + 37 - lr), (OX + 23.5, OY + 37 - lr), (OX + 24.5, OY + 38 - lr), (OX + 24.5, OY + 40 - lr), (OX + 20.5, OY + 40 - lr)])
    torso = c.mask()
    c.poly(torso, [(OX + 9, OY + 18), (OX + 25, OY + 18), (OX + 26, OY + 33), (OX + 8, OY + 33)])
    arm_l = c.mask()
    c.blob(arm_l, OX + 7.5, OY + 21 + bob, 5, 4.4, 81, 0.7, 14)
    c.blob(arm_l, OX + 3.6, OY + 24 + bob, 5.2, 6, 82, 0.7, 14)
    c.blob(arm_l, OX + 4, OY + 28 + bob, 4, 4, 93, 0.7, 12)
    arm_r = c.mask()
    c.blob(arm_r, OX + 26.5, OY + 21 + bob, 5, 4.4, 94, 0.7, 14)
    c.blob(arm_r, OX + 30.4, OY + 24 + bob, 5.2, 6, 95, 0.7, 14)
    c.blob(arm_r, OX + 30, OY + 28 + bob, 4, 4, 96, 0.7, 12)
    fist_l = c.mask()
    c.blob(fist_l, OX + 4.4, OY + 31.5 + bob, 3.6, 3.4, 83, 0.6, 12)
    fist_r = c.mask()
    c.blob(fist_r, OX + 29.6, OY + 31.5 + bob, 3.6, 3.4, 84, 0.6, 12)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 13 + bob, 6, 5.8, 85, 0.6, 14)
    ear_l = c.mask()
    c.blob(ear_l, OX + 11.5 + hx, OY + 13.5 + bob, 1.4, 1.8, 86, 0.4, 8)
    ear_r = c.mask()
    c.blob(ear_r, OX + 22.5 + hx, OY + 13.5 + bob, 1.4, 1.8, 87, 0.4, 8)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 11.5 + bob, 5.6, 3.4, 88, 0.8, 12)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 8 + bob, 8, 2.6, 89, 0.5, 16)
    cap_top = c.mask()
    c.blob(cap_top, OX + 17 + hx, OY + 6.4 + bob, 6, 2.4, 90, 0.5, 14)
    button = c.mask()
    c.blob(button, OX + 17 + hx, OY + 5.4 + bob, 1.2, 1, 91, 0.3, 6)
    chain = c.mask()
    c.line(chain, [(OX + 12, OY + 19.5), (OX + 17, OY + 21), (OX + 22, OY + 19.5)], 1)
    collar = c.mask()
    c.poly(collar, [(OX + 12, OY + 19), (OX + 22, OY + 19), (OX + 20, OY + 21), (OX + 14, OY + 21)])
    skull = c.mask()
    c.blob(skull, OX + 33, OY + 36.4 + bob, 4, 3.8, 92, 0.6, 14)
    jaw = c.mask()
    c.rect(jaw, OX + 29.9, OY + 37.4 + bob, OX + 36.1, OY + 39.8 + bob)
    handle = c.mask()
    c.line(handle, [(OX + 29.8, OY + 32.6 + bob), (OX + 31.6, OY + 34.4 + bob), (OX + 31.8, OY + 36 + bob)], 1.6)
    parts = [(legs, SKIN), (feet, SKIN), (torso, TRACK), (arm_l, TRACK), (arm_r, TRACK), (fist_l, SKIN), (fist_r, SKIN),
             (head, SKIN), (ear_l, SKIN), (ear_r, SKIN), (hair, CAP), (cap, CAP), (cap_top, CAP),
             (button, CAP), (collar, STRIPE), (chain, GOLD), (skull, BONE), (jaw, BONE), (handle, BONE)]
    body = union(legs, feet, torso, arm_l, arm_r, fist_l, fist_r, head, ear_l, ear_r, hair, cap, cap_top, button,
                 collar, chain, skull, jaw, handle)
    items = [(chain, GOLD[1]), (button, CAP[2])]
    img = render(c, body, parts, RIM, [], items, random.Random(52), TRACK[1])
    _stripes(c, img, torso, arm_l, arm_r, bob)
    _arm_veins(c, img, OX + 3.6, OY + 24 + bob)
    _arm_veins(c, img, OX + 30.4, OY + 24 + bob)
    _tattoo(c, img, OX + 3.4, OY + 22 + bob)
    _cap_panels(c, img, cap, cap_top, bob, hx)
    _skull_face(c, img, OX + 33, OY + 36.4 + bob)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 15, OY + 33 - la), (OX + 19, OY + 33 - la), (OX + 19 + sa, OY + 37 - la), (OX + 15 + sa, OY + 37 - la)])
    c.poly(leg_a, [(OX + 15 + sa, OY + 37 - la), (OX + 19 + sa, OY + 37 - la), (OX + 19 + sa, OY + 40 - la), (OX + 12 + sa, OY + 40 - la), (OX + 12 + sa, OY + 38 - la), (OX + 13 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 15, OY + 33 - lb), (OX + 19, OY + 33 - lb), (OX + 19 + sb, OY + 37 - lb), (OX + 15 + sb, OY + 37 - lb)])
    c.poly(leg_b, [(OX + 15 + sb, OY + 37 - lb), (OX + 19 + sb, OY + 37 - lb), (OX + 19 + sb, OY + 40 - lb), (OX + 12 + sb, OY + 40 - lb), (OX + 12 + sb, OY + 38 - lb), (OX + 13 + sb, OY + 37 - lb)])
    torso = c.mask()
    c.poly(torso, [(OX + 10, OY + 18), (OX + 24, OY + 18), (OX + 25, OY + 33), (OX + 9, OY + 33)])
    arm_far = c.mask()
    c.blob(arm_far, OX + 22, OY + 21 + bob, 4.6, 4.2, 61, 0.7, 14)
    c.blob(arm_far, OX + 24, OY + 25 + bob, 4, 4.6, 64, 0.7, 12)
    arm_near = c.mask()
    c.blob(arm_near, OX + 11 + arm, OY + 21 + bob, 5.2, 4.6, 62, 0.7, 14)
    c.blob(arm_near, OX + 10 + arm, OY + 24.5 + bob, 5.4, 6, 65, 0.7, 14)
    c.blob(arm_near, OX + 10 + arm, OY + 28.5 + bob, 4.2, 4.2, 66, 0.7, 12)
    fist = c.mask()
    c.blob(fist, OX + 9.5 + arm, OY + 31.5 + bob, 3.8, 3.6, 63, 0.6, 12)
    head = c.mask()
    c.blob(head, OX + 15 + hx, OY + 13 + bob, 6, 5.8, 71, 0.6, 14)
    ear = c.mask()
    c.blob(ear, OX + 16.5 + hx, OY + 13.5 + bob, 1.4, 1.8, 72, 0.4, 8)
    nose = c.mask()
    c.blob(nose, OX + 9.6 + hx, OY + 14 + bob, 1.7, 1.4, 73, 0.3, 8)
    cap = c.mask()
    c.blob(cap, OX + 15 + hx, OY + 8 + bob, 8, 2.6, 74, 0.5, 16)
    cap_top = c.mask()
    c.blob(cap_top, OX + 14.5 + hx, OY + 6.4 + bob, 6, 2.4, 75, 0.5, 14)
    button = c.mask()
    c.blob(button, OX + 14 + hx, OY + 5.4 + bob, 1.2, 1, 76, 0.3, 6)
    chain = c.mask()
    c.line(chain, [(OX + 12, OY + 20), (OX + 14, OY + 24), (OX + 17, OY + 20)], 1)
    pendant = c.mask()
    c.rect(pendant, OX + 13.6, OY + 24, OX + 14.6, OY + 26)
    pocket = c.mask()
    c.rect(pocket, OX + 17, OY + 29, OX + 21, OY + 31.5)
    skull = c.mask()
    c.blob(skull, OX + 8 + arm, OY + 36.6 + bob, 4, 3.8, 77, 0.6, 14)
    jaw = c.mask()
    c.rect(jaw, OX + 4.8 + arm, OY + 37.6 + bob, OX + 11.2 + arm, OY + 40 + bob)
    handle = c.mask()
    c.line(handle, [(OX + 10 + arm, OY + 33 + bob), (OX + 9 + arm, OY + 34.8 + bob), (OX + 8.6 + arm, OY + 36.2 + bob)], 1.6)
    parts = [(leg_a, SKIN), (leg_b, SKIN), (torso, TRACK), (arm_far, TRACK), (arm_near, TRACK), (fist, SKIN), (head, SKIN),
             (ear, SKIN), (nose, SKIN), (cap, CAP), (cap_top, CAP), (button, CAP), (chain, GOLD),
             (pendant, GOLD), (pocket, TRACK), (skull, BONE), (jaw, BONE), (handle, BONE)]
    body = union(leg_a, leg_b, torso, arm_far, arm_near, fist, head, ear, nose, cap, cap_top, button, chain, pendant,
                 pocket, skull, jaw, handle)
    items = [(chain, GOLD[1]), (pendant, GOLD[1]), (button, CAP[2])]
    eyes = [(OX + 12 + hx, OY + 13 + bob, 3, 2, -1, 0)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(53), TRACK[1])
    _stripes(c, img, torso, arm_near, arm_far, bob)
    _arm_veins(c, img, OX + 10 + arm, OY + 24.5 + bob)
    _tattoo(c, img, OX + 9.5 + arm, OY + 22 + bob)
    _cap_panels(c, img, cap, cap_top, bob, hx)
    _seeds(c, img, OX + 19, OY + 33 + bob)
    _skull_face(c, img, OX + 8 + arm, OY + 36.6 + bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _tooth(c, img, hx, bob, mouth)
    return img


def _stripes(c, img, torso, arm_l, arm_r, bob):
    for sx in (OX + 10, OX + 24):
        stripe = c.mask()
        c.line(stripe, [(sx, OY + 20), (sx, OY + 32)], 1)
        paint(img, inter(stripe, torso), STRIPE[1])
    for pts in ([(OX + 6.5, OY + 19), (OX + 3.4, OY + 27.5)], [(OX + 8.4, OY + 19.4), (OX + 5.6, OY + 26)]):
        stripe = c.mask()
        c.line(stripe, [(px_, py_ + bob) for px_, py_ in pts], 1)
        paint(img, inter(stripe, arm_l), STRIPE[1])
    for pts in ([(OX + 25.5, OY + 19), (OX + 28.6, OY + 27.5)], [(OX + 23.6, OY + 19.4), (OX + 26.4, OY + 26)]):
        stripe = c.mask()
        c.line(stripe, [(px_, py_ + bob) for px_, py_ in pts], 1)
        paint(img, inter(stripe, arm_r), STRIPE[1])


def _arm_veins(c, img, cx, cy):
    for dx, dy in ((-2, -3), (1, -1), (-1, 2), (2, 3)):
        vein = c.mask()
        c.line(vein, [(cx + dx, cy + dy), (cx + dx + 1.4, cy + dy + 2.4), (cx + dx + 0.6, cy + dy + 4.6)], 1)
        paint(img, vein, TRACK[0])


def _tattoo(c, img, cx, cy):
    for dx, dy in ((0, -1.4), (-1.4, 0), (1.4, 0), (-0.7, 1.2), (0.7, 1.2)):
        px(img, int(round((cx + dx) * c.k)), int(round((cy + dy) * c.k)), CAP[2])
    for dy in (2.4, 3.4):
        line = c.mask()
        c.line(line, [(cx - 1.4, cy + dy), (cx + 1.4, cy + dy)], 1)
        paint(img, line, CAP[2])


def _cap_panels(c, img, cap, cap_top, bob, hx):
    for dx in (-4, -1.5, 1.5, 4):
        seam = c.mask()
        c.line(seam, [(OX + 17 + hx + dx, OY + 5.4 + bob), (OX + 17 + hx + dx * 1.7, OY + 9.4 + bob)], 1)
        paint(img, inter(seam, cap), CAP[2])
        paint(img, inter(seam, cap_top), CAP[0])
    edge = c.mask()
    c.line(edge, [(OX + 9.2 + hx, OY + 8.8 + bob), (OX + 24.8 + hx, OY + 8.8 + bob)], 1)
    paint(img, inter(edge, cap), CAP[2])


def _seeds(c, img, cx, cy):
    for i, (dx, dy) in enumerate(((0, 0.6), (-1.2, 1.8), (1.4, 2.4), (-0.4, 3.4), (2.2, 4.2))):
        px(img, int(round((cx + dx) * c.k)), int(round((cy + dy) * c.k)), SEEDS[2])
        if i % 2 == 0:
            px(img, int(round((cx + dx + 0.7) * c.k)), int(round((cy + dy) * c.k)), SEEDS[1])


def _skull_face(c, img, cx, cy):
    for dx in (-1.6, 1.4):
        eye = c.mask()
        c.rect(eye, cx + dx, cy - 1, cx + dx + 1.6, cy + 0.4)
        paint(img, eye, BLACK)
    nose = c.mask()
    c.poly(nose, [(cx - 0.4, cy + 0.8), (cx + 0.6, cy + 0.8), (cx + 0.1, cy + 1.8)])
    paint(img, nose, BLACK)
    for dx in (-2, -0.6, 0.8, 2.2):
        tooth = c.mask()
        c.line(tooth, [(cx + dx, cy + 2.2), (cx + dx, cy + 3.2)], 1)
        paint(img, tooth, BONE[2])
    crack = c.mask()
    c.line(crack, [(cx + 1.4, cy - 2.6), (cx + 2.2, cy - 1.2), (cx + 1.6, cy - 0.4)], 1)
    paint(img, crack, BONE[2])


def _tooth(c, img, hx, bob, mouth):
    mth = c.mask()
    c.rect(mth, OX + 14.6 + hx, OY + 16.2 + bob, OX + 20.4 + hx, OY + 18.2 + bob + mouth)
    paint(img, mth, BLACK)
    px(img, int(round((OX + 16 + hx) * c.k)), int(round((OY + 16.6 + bob) * c.k)), GOLD[1])
    px(img, int(round((OX + 18.8 + hx) * c.k)), int(round((OY + 16.6 + bob) * c.k)), BONE[0])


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
