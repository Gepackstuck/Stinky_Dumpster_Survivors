"""Mamka: огромная матка-женщина в заляпанной ночнушке, бигудях, с гигантским
животом, из которого лезут маленькие руки и лица, личинки на ней, скалка в руке.
Ряды: walk 8, attack 6, hurt 3, death 8. frames(K) -> [(имя_ряда, [Image])]."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 60
OLD_H = 64
FOOT = 52

SKIN = ramp3((246, 192, 172), (216, 140, 120), (142, 76, 64))
GOWN = ramp3((255, 216, 236), (226, 130, 180), (140, 50, 100))
BELLY = ramp3((255, 242, 246), (246, 182, 212), (166, 96, 142))
HAIR = ramp3((122, 82, 142), (82, 48, 102), (44, 24, 60))
WOOD = ramp3((234, 182, 112), (192, 130, 62), (112, 68, 26))
LARVA = ramp3((188, 255, 122), (132, 216, 62), (70, 132, 28))
GUNGE = (120, 178, 48)
BROWN = (150, 96, 38)
ACHE = (222, 54, 100)

CURLER_COLORS = [(132, 255, 60), (255, 72, 190), (92, 220, 255), (250, 236, 72), (255, 140, 40), (170, 120, 255)]
CURLER_POS = [(20.4, 10.4), (24.6, 7.6), (30, 6.8), (35.4, 7.6), (39.6, 10.4), (29.2, 6.4)]


def _mamka(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 30
    hem = 49.8

    floor = c.mask()
    c.rect(floor, -2, -2, OLD_W + 2, hem)

    hair = c.mask()
    c.blob(hair, cx, 13.4, 10.4, 8.8, 101, 0.9, 16)
    side_a = c.mask()
    c.blob(side_a, 20.4, 17, 3.6, 4.6, 102, 0.7, 10)
    side_b = c.mask()
    c.blob(side_b, 39.6, 17, 3.6, 4.6, 103, 0.7, 10)
    hair = union(hair, side_a, side_b)
    face = c.mask()
    c.blob(face, cx, 12.6, 7.6, 7.2, 104, 0.6, 14)

    shoulders = c.mask()
    c.blob(shoulders, cx, 25, 12.4, 6, 105, 0.7, 16)
    torso = c.mask()
    c.blob(torso, cx, 35, 15.5, 12, 106, 0.7, 18)
    skirt = c.mask()
    c.blob(skirt, cx, 43, 18.6, 7.2, 107, 0.8, 18)
    gown = inter(union(shoulders, torso, skirt), floor)

    belly = c.mask()
    c.blob(belly, cx, 36.6, 11.6, 9.6, 108, 0.6, 18)
    belly = inter(belly, gown)

    foot_l = c.mask()
    c.blob(foot_l, 25.4, 50.6 - legs * 0.6, 3.4, 1.9, 109, 0.3, 10)
    foot_r = c.mask()
    c.blob(foot_r, 34.8, 50.6 - (1 - legs) * 0.6, 3.4, 1.9, 110, 0.3, 10)

    arm_l = c.mask()
    c.line(arm_l, [(19, 26), (13, 32), (10, 36)], 5.5)
    hand_l = c.mask()
    c.blob(hand_l, 8.2, 37.8, 3.4, 3.4, 109, 0.4, 10)
    arm_r = c.mask()
    c.line(arm_r, [(41, 26), (45, 28), (47, 29.6)], 5.5)
    hand_r = c.mask()
    c.blob(hand_r, 48, 30.2, 3.4, 3.4, 110, 0.4, 10)

    pin = c.mask()
    c.blob(pin, 49, 23, 3, 8, 113, 0.25, 12)
    c.line(pin, [(49, 15.2), (49, 10.6)], 2.2)
    c.line(pin, [(49, 30.8), (49, 34.6)], 2.2)

    larva_a = c.mask()
    c.blob(larva_a, 14.6, 24, 3.6, 3.4, 111, 0.5, 10)
    larva_b = c.mask()
    c.blob(larva_b, 39.4, 22.6, 3, 2.8, 112, 0.5, 10)
    larva_c = c.mask()
    c.blob(larva_c, 45, 45.6, 3.4, 3, 113, 0.5, 10)

    curlers = []
    for j, (ppx, ppy) in enumerate(CURLER_POS):
        m = c.mask()
        c.blob(m, ppx, ppy, 1.9, 2.4, 114 + j, 0.35, 8)
        curlers.append(m)

    parts = [
        (hair, HAIR),
        (face, SKIN),
        (gown, GOWN),
        (belly, BELLY),
        (arm_l, SKIN),
        (hand_l, SKIN),
        (arm_r, SKIN),
        (pin, WOOD),
        (hand_r, SKIN),
        (foot_l, SKIN),
        (foot_r, SKIN),
        (larva_a, LARVA),
        (larva_b, LARVA),
        (larva_c, LARVA),
    ]
    body = union(hair, face, gown, belly, arm_l, hand_l, arm_r, hand_r, pin, foot_l, foot_r, larva_a, larva_b, larva_c, *curlers)
    items = [(curlers[j], CURLER_COLORS[j]) for j in range(len(curlers))]
    eyes = [(27, 11.8, 3.4, 2.4, 1, 1), (33.8, 12.8, 2.3, 2, -1, 0)]
    img = render(c, body, parts, RIM_ENEMY, eyes, items, random.Random(41), GOWN[1])

    for j, (ppx, ppy) in enumerate(CURLER_POS):
        band = c.mask()
        c.line(band, [(ppx - 2.3, ppy + 0.3), (ppx + 2.3, ppy + 0.8)], 1)
        paint(img, inter(band, curlers[j]), (44, 36, 48))

    pin_ring = c.mask()
    c.line(pin_ring, [(46.6, 16.4), (51.4, 16.2)], 1)
    c.line(pin_ring, [(46.6, 29.6), (51.4, 29.8)], 1)
    paint(img, inter(pin_ring, pin), WOOD[2])
    pin_hi = c.mask()
    c.line(pin_hi, [(47.5, 18), (47.5, 28)], 1)
    paint(img, inter(pin_hi, pin), WOOD[0])

    hand_lines = c.mask()
    c.line(hand_lines, [(6.4, 36.6), (9.6, 38.8)], 1)
    c.line(hand_lines, [(46.4, 31.8), (49.8, 29.2)], 1)
    paint(img, hand_lines, SKIN[2])

    brows = c.mask()
    c.line(brows, [(23, 8.8), (26.4, 9.9)], 1)
    c.line(brows, [(36.6, 9.7), (33.4, 9)], 1)
    paint(img, brows, HAIR[2])
    bags = c.mask()
    c.line(bags, [(23.6, 15), (26.6, 15.4)], 1)
    c.line(bags, [(33, 15.8), (35.8, 15.4)], 1)
    paint(img, bags, (104, 62, 54))

    mw = 4.4
    top = 16
    mh = 0.7 + mouth * 2.6
    mth = c.mask()
    c.poly(mth, [(cx - mw, top), (cx + mw, top - 0.3), (cx + mw - 0.5, top + mh), (cx, top + mh + 0.9), (cx - mw + 0.5, top + mh)])
    paint(img, mth, BLACK)
    if mouth:
        for j in range(3):
            x = cx - 3.2 + j * 2.5
            tooth = c.mask()
            c.poly(tooth, [(x, top), (x + 1.6, top - 0.2), (x + 0.9, top + 1.3)])
            paint(img, tooth, WHITE)

    for sx, sy, rr, col, sd in ((21.4, 31, 3.4, GUNGE, 121), (38.4, 33.6, 2.8, BROWN, 122), (34, 45.6, 2.6, ACHE, 123), (16.6, 44, 2.6, GUNGE, 124), (27, 46.6, 2.2, BROWN, 125)):
        spot = c.mask()
        c.blob(spot, sx, sy, rr, rr * 0.8, sd, 0.5, 8)
        paint(img, inter(spot, gown), col)

    veins = c.mask()
    c.line(veins, [(24, 41), (27.4, 37.4), (26.6, 33.6)], 1)
    c.line(veins, [(35.4, 43), (34, 39.4), (36, 36)], 1)
    c.line(veins, [(28.4, 45), (30.6, 42), (33.4, 44.6)], 1)
    paint(img, inter(veins, belly), (176, 98, 142))

    arc = c.mask()
    c.line(arc, [(20, 40), (25, 44.6), (30, 45.6), (35, 44.6), (40, 40)], 1)
    paint(img, inter(arc, belly), (188, 116, 156))

    for bx, by, sxx, syy, sd in ((23.4, 39.8, 4.6, 4, 130), (35.8, 37.4, 3.8, 3.3, 131)):
        nub = c.mask()
        c.blob(nub, bx, by, sxx, syy, sd, 0.5, 10)
        paint(img, nub, SKIN[1])
        hi = c.mask()
        c.blob(hi, bx - 1.2, by - 1.3, 2.5, 1.9, sd + 1, 0.3, 8)
        paint(img, hi, SKIN[0])
        for ex, ey in ((bx - 1.9, by - 0.3), (bx + 1.2, by - 0.1)):
            eye = c.mask()
            c.blob(eye, ex, ey, 0.9, 0.9, sd + int(ex), 0.2, 6)
            paint(img, eye, BLACK)
        scr = c.mask()
        c.line(scr, [(bx - 1.3, by + 1.8), (bx + 1.3, by + 2.1)], 1)
        paint(img, scr, (96, 44, 38))
        rimn = c.mask()
        c.line(rimn, [(bx - sxx + 0.4, by + 1.2), (bx, by + syy - 0.6), (bx + sxx - 0.4, by + 1.4)], 1)
        paint(img, rimn, SKIN[2])

    fingers = c.mask()
    for dx in (-1.3, 0.1, 1.5):
        c.line(fingers, [(29 + dx, 46.4), (28.2 + dx, 43.4)], 1)
    paint(img, fingers, SKIN[0])
    knuckle = c.mask()
    c.blob(knuckle, 29.2, 46.8, 2.8, 1.7, 132, 0.3, 8)
    paint(img, knuckle, SKIN[1])
    knuckle_line = c.mask()
    c.line(knuckle_line, [(27.4, 46.2), (31, 46.4)], 1)
    paint(img, knuckle_line, SKIN[2])

    for lx, ly in ((14.6, 24), (39.4, 22.6), (45, 45.6)):
        c.px(lx - 0.9, ly - 0.5, BLACK)
        c.px(lx + 1, ly - 0.3, BLACK)
        c.px(lx + 0.1, ly + 1.2, BLACK)

    hem_line = c.mask()
    c.line(hem_line, [(13, hem - 1.2), (20, hem - 0.4), (30, hem - 1.4), (40, hem - 0.4), (48, hem - 1.2)], 1)
    paint(img, inter(hem_line, gown), GOWN[2])

    toes = c.mask()
    c.line(toes, [(23.4, 51.6), (27.4, 51.6)], 1)
    c.line(toes, [(32.8, 51.6), (36.8, 51.6)], 1)
    paint(img, toes, (150, 70, 70))

    if squint:
        for ex, ey in ((27, 11.8), (33.8, 12.8)):
            lid = c.mask()
            c.line(lid, [(ex - 3.2, ey + 0.2), (ex + 3.2, ey - 0.2)], 2)
            paint(img, lid, BLACK)
    return img


def frames(K):
    return [
        ("walk", _walk(_mamka, 8, K, "waddle")),
        ("attack", _attack(_mamka, 6, K)),
        ("hurt", _hurt(_mamka, 3, K)),
        ("death", _death(_mamka, 8, K, OLD_W, OLD_H, GOWN[1], GOWN[2], 20)),
    ]
