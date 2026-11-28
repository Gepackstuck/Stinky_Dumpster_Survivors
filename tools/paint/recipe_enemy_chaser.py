import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, dither, inter, minus, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _xform

OLD_W = 48
OLD_H = 44
FOOT = 32


def _chaser(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx, cy = 24, 23
    wing_l = c.mask()
    c.poly(wing_l, [(cx - 7, 14), (cx - 20, 6), (cx - 16, 17), (cx - 5, 21)])
    wing_r = c.mask()
    c.poly(wing_r, [(cx + 7, 14), (cx + 20, 7), (cx + 17, 18), (cx + 5, 21)])
    body = c.mask()
    c.blob(body, cx, cy, 13, 10, 201, 0.7, 18)
    head = c.mask()
    c.blob(head, cx, 15, 12, 6, 202, 0.5, 14)
    eye_l = c.mask()
    c.blob(eye_l, cx - 8, 14, 6.5, 6, 203, 0.25, 14)
    eye_r = c.mask()
    c.blob(eye_r, cx + 8, 15, 5, 5, 204, 0.25, 14)
    lgs = c.mask()
    for j, (lx, ly, ex, ey) in enumerate(((13, 22, 6, 29), (14, 26, 8, 32), (16, 30, 12, 34), (35, 22, 42, 29), (34, 26, 40, 32), (32, 30, 36, 34))):
        wob = 1 if (legs + j) % 2 else 0
        c.line(lgs, [(lx, ly), (ex, ey - 3 + wob), (ex + (-2 if ex < cx else 2), ey)], 1)
    sting = c.mask()
    c.poly(sting, [(cx - 1, 32), (cx + 2, 32), (cx + 1, 36)])
    hair = c.mask()
    for j in range(12):
        a = math.tau * (j + 0.5) / 12
        x0 = cx + math.cos(a) * 12.5
        y0 = cy - 1 + math.sin(a) * 9.5
        c.line(hair, [(x0, y0), (x0 + math.cos(a) * 3.4, y0 + math.sin(a) * 3.4)], 1)
    black = ramp3((96, 88, 112), (48, 44, 60), (16, 14, 22))
    bristle = ramp3((152, 144, 166), (94, 86, 110), (44, 38, 54))
    red = ramp3((255, 104, 92), (196, 28, 44), (98, 8, 22))
    wing = ramp3((212, 220, 232), (158, 168, 186), (98, 106, 128))
    parts = [(wing_l, wing), (wing_r, wing), (body, black), (head, black), (eye_l, red), (eye_r, red), (lgs, black), (sting, black), (hair, bristle)]
    sil = union(wing_l, wing_r, body, head, eye_l, eye_r, lgs, sting, hair)
    eyes = [(cx - 8, 14, 3, 2, 1, 1), (cx + 8, 15, 2.2, 1.5, 1, 1)]
    img = render(c, sil, parts, RIM_ENEMY, eyes, [], random.Random(201), black[1])
    dither(img, inter(union(wing_l, wing_r), minus(sil, union(body, head, eye_l, eye_r))), (236, 242, 250), "dots")
    for j in range(3):
        vein = c.mask()
        c.line(vein, [(cx - 6, 18), (cx - 19 + j * 2, 7 + j * 4)], 1)
        paint(img, inter(vein, wing_l), wing[2])
        c.line(vein, [(cx + 6, 18), (cx + 19 - j * 2, 8 + j * 4)], 1)
        paint(img, inter(vein, wing_r), wing[2])
    for dome, ex, ey, er in ((eye_l, cx - 8, 14, 6.5), (eye_r, cx + 8, 15, 5)):
        orb = c.mask()
        c.blob(orb, ex, ey, 3.4, 3.4, 205, 0.2, 10)
        for j in range(4):
            facet = c.mask()
            c.line(facet, [(ex - er, ey - er + j * er * 0.55), (ex + er, ey - er + j * er * 0.55)], 1)
            paint(img, inter(inter(facet, dome), minus(dome, orb)), (120, 14, 30))
    mw = 5.0 + 1.6 * mouth
    mh = 1.9 + 2.2 * mouth
    lips = c.mask()
    c.blob(lips, cx, 27, mw + 0.8, mh + 0.7, 206, 0.3, 12)
    paint(img, lips, (182, 120, 132))
    mth = c.mask()
    c.blob(mth, cx, 27, mw, mh, 206, 0.25, 12)
    paint(img, mth, (42, 6, 16))
    for j in range(4):
        tooth = c.mask()
        c.poly(tooth, [(cx - 4 + j * 2.8, 27 - mh), (cx - 2.6 + j * 2.8, 27 - mh), (cx - 3.3 + j * 2.8, 27 - mh + 2.2)])
        paint(img, tooth, (250, 226, 96))
    for j in range(3):
        tooth = c.mask()
        c.poly(tooth, [(cx - 3 + j * 2.8, 27 + mh), (cx - 1.6 + j * 2.8, 27 + mh), (cx - 2.3 + j * 2.8, 27 + mh - 1.8)])
        paint(img, tooth, (226, 198, 82))
    tl = 3.0 + 5.0 * mouth
    tongue = c.mask()
    c.line(tongue, [(cx, 27), (cx + 1.5, 27 + tl * 0.6), (cx - 1.5, 28 + tl)], 2)
    c.blob(tongue, cx - 1.5, 28 + tl, 2.2, 1.8, 207, 0.3, 10)
    paint(img, tongue, (236, 92, 130))
    drop = c.mask()
    c.blob(drop, cx + 1, 37, 1.6, 1.8, 208, 0.3, 8)
    paint(img, drop, (168, 255, 86))
    for j, (lx, ly) in enumerate(((7, 27), (9, 30), (41, 27), (39, 30))):
        dung = c.mask()
        c.blob(dung, lx, ly, 1.5, 1.2, 209 + j, 0.4, 8)
        paint(img, dung, (132, 80, 46))
    if squint:
        for ex, ey, er in ((cx - 8, 14, 4), (cx + 8, 15, 3)):
            lid = c.mask()
            c.line(lid, [(ex - er, ey - 1), (ex + er, ey - 1)], 1)
            paint(img, lid, (60, 4, 14))
    return img


def chaser_rows(k):
    color = (48, 44, 60)
    dark = (16, 14, 22)
    walk = []
    for i in range(8):
        walk.append(_xform(_chaser(k, legs=i % 2), 1.0, 1.0, 0, 0, round(math.sin(math.tau * i / 8) * 3)))
    return [("walk", walk), ("attack", _attack(_chaser, 6, k)), ("hurt", _hurt(_chaser, 3, k)), ("death", _death(_chaser, 8, k, OLD_W, OLD_H, color, dark, 15))]


def frames(K):
    return chaser_rows(K)
