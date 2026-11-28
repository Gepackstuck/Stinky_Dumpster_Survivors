import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, inter, minus, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 60
OLD_H = 48
FOOT = 36


def _charger(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    basket = c.mask()
    c.poly(basket, [(9, 16), (52, 12), (48, 28), (12, 30)])
    handle = c.mask()
    c.line(handle, [(11, 17), (7, 13), (21, 12)], 2)
    stalks = c.mask()
    c.line(stalks, [(13, 12), (13, 10.5)], 1)
    c.line(stalks, [(20, 12), (20, 9)], 1)
    wheels = c.mask()
    c.blob(wheels, 16, 31, 5, 5, 301, 0.2, 16)
    c.blob(wheels, 46, 30, 5, 5, 302, 0.2, 16)
    forks = c.mask()
    c.line(forks, [(12, 27), (16, 31)], 1.5)
    c.line(forks, [(48, 26), (46, 30)], 1.5)
    bags = c.mask()
    c.blob(bags, 27, 11, 5.2, 4, 303, 0.6, 12)
    c.blob(bags, 19, 13, 3.4, 2.8, 304, 0.6, 10)
    pigeon = c.mask()
    c.blob(pigeon, 37, 11, 4.6, 3.2, 305, 0.6, 12)
    c.blob(pigeon, 33, 9, 2.2, 2, 306, 0.4, 8)
    bottle = c.mask()
    c.rect(bottle, 43, 8, 46, 14)
    c.rect(bottle, 44, 6.4, 45, 9)
    hand = c.mask()
    c.blob(hand, 50, 13.5, 3, 3, 307, 0.5, 10)
    for j in range(4):
        c.line(hand, [(48.8 + j * 1.2, 11.5), (48.4 + j * 1.5, 8.4 + (j % 2))], 1)
    tongue = c.mask()
    for j, (tx, ty, tr) in enumerate(((29, 26, 3.2), (33, 30, 3.0), (36, 33, 2.6))):
        c.blob(tongue, tx, ty, tr, tr - 0.5, 308 + j, 0.35, 10)
    metal = ramp3((210, 216, 226), (148, 154, 168), (68, 72, 88))
    rust = ramp3((214, 126, 68), (158, 78, 38), (88, 36, 16))
    rubber = ramp3((84, 82, 92), (50, 48, 58), (18, 18, 24))
    bagr = ramp3((70, 104, 80), (40, 66, 50), (18, 30, 24))
    glass = ramp3((146, 226, 156), (76, 152, 94), (28, 70, 44))
    pidge = ramp3((192, 196, 208), (132, 136, 152), (68, 70, 86))
    skin = ramp3((238, 196, 180), (194, 148, 134), (112, 74, 66))
    meat = ramp3((230, 140, 142), (178, 78, 90), (104, 30, 44))
    parts = [(basket, metal), (handle, metal), (stalks, metal), (wheels, rubber), (forks, rubber), (bags, bagr), (pigeon, pidge), (bottle, glass), (hand, skin), (tongue, meat)]
    sil = union(basket, handle, stalks, wheels, forks, bags, pigeon, bottle, hand, tongue)
    eyes = [(13, 10.5, 3.2, 2.4, 1, 0), (20, 9, 2.5, 1.8, 1, 0)]
    img = render(c, sil, parts, RIM_ENEMY, eyes, [], random.Random(301), metal[1])
    for j in range(6):
        wire = c.mask()
        c.line(wire, [(15 + j * 6.4, 15.2 - j * 0.6), (16 + j * 6, 29.2 - j * 0.4)], 1)
        paint(img, inter(wire, basket), metal[2])
    rim = c.mask()
    c.line(rim, [(10, 15.6), (51.5, 11.8)], 1.8)
    paint(img, inter(rim, basket), metal[0])
    for j, (rx0, ry0, rr) in enumerate(((12, 18, 2.8), (43, 14.6, 2.8), (49, 23, 2.4))):
        rp = c.mask()
        c.blob(rp, rx0, ry0, rr, rr * 0.8, 311 + j, 0.7, 10)
        paint(img, inter(rp, basket), rust[1])
        core = c.mask()
        c.blob(core, rx0 - 0.6, ry0 - 0.4, rr * 0.5, rr * 0.4, 318 + j, 0.4, 8)
        paint(img, inter(core, basket), rust[2])
    gap_top = 19.6 - 1.8 * mouth
    gap_bot = 24.8 + 1.8 * mouth
    hole = c.mask()
    c.poly(hole, [(14, gap_top), (50, gap_top - 1.2), (47, gap_bot + 1), (16, gap_bot)])
    paint(img, inter(hole, basket), (26, 8, 14))
    for j in range(4):
        x = 15.5 + j * 8.6
        ty = gap_top - 0.8 - j * 0.3
        tooth = c.mask()
        c.poly(tooth, [(x, ty), (x + 4.6, ty - 0.3), (x + 2.3, ty + 3.2 + mouth * 1.4 + (j % 2) * 1.1)])
        paint(img, inter(tooth, basket), (242, 232, 200))
        root = c.mask()
        c.rect(root, x + 0.4, ty - 0.2, x + 4.2, ty + 1.0)
        paint(img, inter(root, basket), (154, 26, 38))
    for j in range(3):
        x = 20 + j * 9.6
        by = gap_bot + 0.2 + j * 0.2
        tooth = c.mask()
        c.poly(tooth, [(x, by), (x + 4.8, by + 0.2), (x + 2.4, by - 2.8 - mouth * 1.4)])
        paint(img, inter(tooth, basket), (226, 212, 178))
    for j, (tx, ty, tr) in enumerate(((29, 26, 3.2), (33, 30, 3.0))):
        tie = c.mask()
        c.line(tie, [(tx - tr, ty), (tx + tr, ty + 0.6)], 1)
        paint(img, tie, (120, 52, 58))
        link = c.mask()
        c.line(link, [(tx, ty - tr + 0.5), (tx + 2.4, ty - tr - 2.2)], 2)
        paint(img, link, (152, 62, 72))
    knot = c.mask()
    c.blob(knot, 27, 7.2, 2.2, 1.5, 320, 0.4, 8)
    paint(img, knot, bagr[2])
    label = c.mask()
    c.rect(label, 43.4, 10.6, 45.6, 12.6)
    paint(img, inter(label, bottle), (232, 224, 176))
    wing = c.mask()
    c.blob(wing, 37, 12.6, 3.4, 2, 321, 0.5, 10)
    paint(img, inter(wing, pigeon), pidge[2])
    wound = c.mask()
    c.blob(wound, 35.5, 9.4, 1.7, 1.3, 322, 0.4, 8)
    paint(img, inter(wound, pigeon), (172, 24, 40))
    peye = c.mask()
    c.rect(peye, 32.4, 8.2, 33.4, 9.2)
    paint(img, inter(peye, pigeon), BLACK)
    cut = c.mask()
    c.blob(cut, 50, 16, 2.4, 1.3, 323, 0.4, 8)
    paint(img, inter(cut, hand), (152, 22, 38))
    for j, (wx, wy) in enumerate(((16, 36.2), (46, 35.8))):
        smear = c.mask()
        c.blob(smear, wx, wy, 5.0 - j * 0.6, 2.4 - j * 0.2, 324 + j, 0.6, 12)
        paint(img, smear, (130, 16, 32))
        core = c.mask()
        c.blob(core, wx - 1, wy - 0.3, 2.8 - j * 0.4, 1.0, 326 + j, 0.4, 8)
        paint(img, core, (88, 8, 20))
    for j, (wx, wy) in enumerate(((9, 37.4), (52, 36.8))):
        splat = c.mask()
        c.blob(splat, wx, wy, 1.8, 0.9, 328 + j, 0.5, 8)
        paint(img, splat, (110, 12, 26))
    for ex, ey, er in ((13, 10.5, 3.2), (20, 9, 2.5)):
        if squint:
            lid = c.mask()
            c.line(lid, [(ex - er, ey), (ex + er, ey - 0.4)], 1)
            paint(img, lid, (14, 6, 10))
        else:
            vein = c.mask()
            c.line(vein, [(ex - 2.2, ey - 2.2), (ex - 0.5, ey - 0.7)], 1)
            c.line(vein, [(ex + 2.0, ey - 1.6), (ex + 0.6, ey)], 1)
            paint(img, vein, (176, 26, 44))
    return img


def charger_rows(k):
    color = (132, 138, 152)
    dark = (64, 68, 84)
    return [("walk", _walk(_charger, 8, k, "wobble")), ("attack", _attack(_charger, 6, k)), ("hurt", _hurt(_charger, 3, k)), ("death", _death(_charger, 8, k, OLD_W, OLD_H, color, dark, 20))]


def frames(K):
    return charger_rows(K)
