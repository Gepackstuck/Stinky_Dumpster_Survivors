import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import WHITE, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _xform

OLD_W = 48
OLD_H = 52
FOOT = 46


def _wifi_ghost(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 24
    ghost = c.mask()
    c.blob(ghost, cx, 27, 17, 14, 101, 0.6, 18)
    c.rect(ghost, cx - 17, 29, cx + 17, 39)
    for j in range(4):
        lobe = c.mask()
        c.blob(lobe, cx - 13.5 + j * 9, 42, 4.5, 4.5, 102 + j, 0.5, 12)
        ghost = union(ghost, lobe)
    router = c.mask()
    c.rect(router, cx - 13, 14, cx + 13, 33)
    c.rect(router, cx - 8, 33, cx + 8, 36)
    panel = c.mask()
    c.rect(panel, cx - 5, 8, cx + 5, 15)
    ant = c.mask()
    c.line(ant, [(cx - 12, 14), (cx - 16, 10), (cx - 18, 8)], 2)
    c.line(ant, [(cx + 12, 14), (cx + 16, 9), (cx + 18, 7)], 2)
    for ax, ay in ((cx - 18, 8), (cx + 18, 7)):
        c.blob(ant, ax, ay, 2, 2, 106, 0.3, 8)
    cable = c.mask()
    c.line(cable, [(cx + 8, 32), (cx + 15, 37), (cx + 12, 41), (cx + 16, 45)], 2)
    c.rect(cable, cx + 14, 43, cx + 18, 46)
    plate = c.mask()
    c.rect(plate, cx - 12, 17, cx + 12, 32)
    pale = ramp3((208, 244, 255), (132, 200, 235), (56, 98, 156))
    plas = ramp3((160, 192, 210), (98, 130, 160), (40, 56, 86))
    wire = ramp3((132, 126, 140), (74, 72, 88), (28, 28, 36))
    parts = [(ghost, pale), (router, plas), (panel, plas), (ant, plas), (cable, wire)]
    body = union(ghost, router, panel, ant, cable)
    items = [(inter(plate, router), (24, 34, 56)), (inter(panel, body), (18, 26, 44))]
    eyes = [(cx - 7, 23, 4, 3, 1, 0), (cx + 6, 22, 3, 2, 1, 0)]
    img = render(c, body, parts, RIM_ENEMY, eyes, items, random.Random(101), pale[1])
    for j in range(4):
        bar = c.mask()
        c.rect(bar, cx - 4 + j * 2.3, 14 - (j + 1) * 1.4, cx - 2.9 + j * 2.3, 14)
        paint(img, bar, (150, 255, 96) if j < 3 else (54, 76, 50))
    led = c.mask()
    c.rect(led, cx + 9, 30, cx + 11, 32)
    paint(img, led, (255, 170, 40))
    for ex, ey, er in ((cx - 7, 23, 4), (cx + 6, 22, 3)):
        for j in range(12):
            if j in (5, 6):
                continue
            a = math.tau * (j + legs * 0.5) / 12
            c.px(ex + math.cos(a) * (er + 2.2), ey + math.sin(a) * (er + 2.2), (86, 220, 255))
    mh = 2.0 + 2.2 * mouth
    mw = 4.6 + 1.4 * mouth
    lips = c.mask()
    c.blob(lips, cx, 30, mw + 0.9, mh + 0.8, 108, 0.3, 10)
    paint(img, lips, pale[1])
    mth = c.mask()
    c.blob(mth, cx, 30, mw, mh, 108, 0.25, 10)
    paint(img, mth, (16, 6, 26))
    if mouth:
        gul = c.mask()
        c.blob(gul, cx, 30 + mh * 0.45, mw * 0.55, mh * 0.5, 109, 0.3, 8)
        paint(img, gul, (150, 96, 190))
        for j in range(3):
            tooth = c.mask()
            c.rect(tooth, cx - 3 + j * 3, 30 - mh, cx - 2 + j * 3, 30 - mh + 1.4)
            paint(img, tooth, (246, 232, 150))
    for j in range(2):
        drip = c.mask()
        c.rect(drip, cx - 16 + j * 13, 34 + j, cx - 15 + j * 13, 37 + j * 2)
        paint(img, inter(drip, ghost), pale[0])
    glitch = [(-20, -9, (255, 92, 230)), (19, -6, (86, 240, 255)), (-19, 14, (86, 240, 255)), (17, 12, (255, 92, 230)), (-17, 3, WHITE), (16, 6, (150, 255, 96))]
    for j, (gx, gy, col) in enumerate(glitch):
        up = 1 if (legs + j) % 2 else 0
        m = c.mask()
        c.rect(m, cx + gx, 27 + gy - up, cx + gx + 1, 27 + gy + 1 - up)
        paint(img, m, col)
    if squint:
        for ex, ey in ((cx - 7, 23), (cx + 6, 22)):
            lid = c.mask()
            c.line(lid, [(ex - 3, ey), (ex + 3, ey)], 1)
            paint(img, lid, (12, 16, 40))
    return img


def wifi_ghost_rows(k):
    color = (132, 200, 235)
    dark = (56, 98, 156)
    walk = []
    for i in range(8):
        walk.append(_xform(_wifi_ghost(k, legs=i % 2), 1.0, 1.0, 0, 0, round(math.sin(math.tau * i / 8) * 3)))
    return [("walk", walk), ("attack", _attack(_wifi_ghost, 6, k)), ("hurt", _hurt(_wifi_ghost, 3, k)), ("death", _death(_wifi_ghost, 8, k, OLD_W, OLD_H, color, dark, 16))]


def frames(K):
    return wifi_ghost_rows(K)
