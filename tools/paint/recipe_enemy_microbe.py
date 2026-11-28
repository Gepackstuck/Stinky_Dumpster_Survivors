"""Враг microbe: гигантский слизкий микроб из старого холодильника, полупрозрачное
болезненно-зелёное тело, куча глаз разного размера, беззубый слюнявый рот, волосатые
жгутики, пузыри и плесень внутри, кусок тухлой колбасы и магнит от холодильника.
Ряды: walk 8, attack 6, hurt 3, death 8. frames(K) -> [(имя_ряда, [Image])]."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, blob, inter, paint, px, union
from layers import KCanvas, ramp3, render
from recipe_enemies import _attack, _death, _hurt, _walk

OLD_W = 44
OLD_H = 44
FOOT = 37

RIM_ENEMY = (235, 90, 210)

BODY = ramp3((206, 255, 138), (104, 208, 76), (34, 116, 52))
CILIA = ramp3((168, 216, 108), (104, 164, 56), (44, 94, 32))
MOLD = ramp3((152, 206, 176), (78, 134, 116), (36, 78, 70))
SAUS = ramp3((236, 156, 132), (178, 88, 76), (106, 44, 44))
MAGNET = (255, 226, 56)
MAGNET_RED = (214, 34, 62)
DROOL = ramp3((240, 255, 224), (204, 250, 186), (140, 214, 150))


def _cilia(c, cx, cy, k, legs):
    out = c.mask()
    n = 24
    for j in range(n):
        a = math.tau * (j + 0.5) / n + 0.04 * legs
        r0 = 12.6
        r1 = 14.4 + (1.1 if (j + legs) % 2 else 0.2)
        x0 = cx + math.cos(a) * r0 * 1.05
        y0 = cy + math.sin(a) * r0 * 0.99
        x1 = cx + math.cos(a + 0.1) * r1 * 1.05
        y1 = cy + math.sin(a + 0.1) * r1 * 0.99
        t = c.mask()
        c.line(t, [(x0, y0), (x1, y1)], 1)
        out = union(out, t)
    return out


def _microbe(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx, cy = 22, 21.4
    body = c.mask()
    c.blob(body, cx, cy, 14.0, 13.6, 421, 0.6, 22)
    bulge = c.mask()
    c.blob(bulge, cx - 2, cy + 5, 10.0, 7.4, 422, 0.5, 16)
    cilia = _cilia(c, cx, cy, k, legs)
    feet = c.mask()
    c.blob(feet, cx - 7, 35.6, 3.6, 1.6, 423, 0.4, 10)
    c.blob(feet, cx + 7, 35.6 - legs, 3.6, 1.6, 424, 0.4, 10)
    parts = [(body, BODY), (bulge, BODY), (cilia, CILIA), (feet, CILIA)]
    body_sil = union(body, bulge, cilia, feet)
    eyes = [(cx - 5.8, 16.0, 3.4, 2.4, 1, 0), (cx + 4.6, 15.4, 2.2, 1.4, -1, 1),
            (cx + 9.6, 20.6, 1.4, 1, 0, 1), (cx - 10.4, 22.0, 1.5, 1, 1, 0),
            (cx - 3.2, 11.8, 1.0, 0.7, 0, 1), (cx + 7.4, 26.2, 1.2, 0.8, 1, 0),
            (cx - 1.4, 19.4, 0.9, 0.6, 0, 1)]
    img = render(c, body_sil, parts, RIM_ENEMY, eyes, [], random.Random(42), BODY[1])
    _bubbles(c, img, body_sil)
    _mold(c, img, body_sil)
    _sausage(c, img)
    _magnet(c, img)
    _mouth(c, img, mouth)
    _drool(c, img, mouth)
    _tiny_eyes(c, img, body_sil)
    if squint:
        for ex, ey, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(ex - r - 0.6, ey + 0.4), (ex + r + 0.6, ey - 0.3)], 1)
            paint(img, lid, BLACK)
    _flies(c, img)
    return img


def _bubbles(c, img, sil):
    for x, y, r in [(17.4, 20.2, 1.8), (20.6, 23.6, 1.3), (26.4, 19.4, 1.5), (14.2, 26.6, 1.1),
                    (24.6, 30.2, 1.6), (18.8, 31.4, 1.0)]:
        b = c.mask()
        c.blob(b, x, y, r, r * 0.9, 430 + int(x), 0.3, 8)
        paint(img, inter(b, sil), (206, 255, 172))
        px(img, int(round((x - r * 0.4) * c.k)), int(round((y - r * 0.4) * c.k)), (244, 255, 232))


def _mold(c, img, sil):
    for x, y, r, col in [(12.6, 15.2, 2.4, MOLD[1]), (31.2, 17.4, 2.0, MOLD[2]), (29.4, 31.2, 2.6, MOLD[1]),
                         (13.8, 30.4, 1.8, MOLD[2]), (22.4, 34.0, 1.6, MOLD[1])]:
        m = c.mask()
        c.blob(m, x, y, r, r * 0.8, 434 + int(x), 0.6, 10)
        paint(img, inter(m, sil), col)
    for x, y in [(12.2, 14.4), (13.4, 16.2), (31.6, 16.8), (29.0, 30.2), (30.2, 32.4)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), (172, 224, 196))


def _sausage(c, img):
    s = c.mask()
    c.poly(s, [(30.2, 23.4), (38.4, 21.2), (38.8, 25.4), (30.6, 27.2)])
    paint(img, s, SAUS[1])
    top = c.mask()
    c.poly(top, [(30.2, 23.4), (38.4, 21.2), (38.6, 22.6), (30.4, 24.8)])
    paint(img, top, SAUS[0])
    tail = c.mask()
    c.poly(tail, [(30.4, 25.6), (38.7, 24.0), (38.8, 25.4), (30.6, 27.2)])
    paint(img, tail, SAUS[2])
    end = c.mask()
    c.blob(end, 38.4, 23.4, 1.0, 2.2, 445, 0.3, 8)
    paint(img, end, (210, 176, 152))
    for x, y in [(33.4, 23.4), (35.4, 22.8), (37.0, 22.2)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), (255, 220, 186))


def _magnet(c, img):
    m = c.mask()
    c.poly(m, [(8.6, 32.6), (16.4, 31.6), (16.8, 36.4), (9.0, 37.4)])
    paint(img, m, MAGNET)
    stripe = c.mask()
    c.poly(stripe, [(9.2, 34.0), (16.6, 33.0), (16.7, 34.6), (9.4, 35.6)])
    paint(img, stripe, MAGNET_RED)
    px(img, int(round(10.4 * c.k)), int(round(33.0 * c.k)), (255, 255, 210))
    px(img, int(round(15.4 * c.k)), int(round(35.8 * c.k)), (120, 80, 20))


def _mouth(c, img, mouth):
    half = 5.4 + 1.6 * mouth
    top = 24.0
    bot = 27.4 + 3.0 * mouth
    m = c.mask()
    c.poly(m, [(22 - half, top + 0.6), (22 + half, top), (22 + half - 0.8, bot - 0.8), (22, bot + 0.6), (22 - half + 0.8, bot - 1.0)])
    paint(img, m, (28, 36, 20))
    throat = c.mask()
    c.blob(throat, 22, bot - 1.4, half - 2.0, 1.2 + 1.0 * mouth, 447, 0.4, 10)
    paint(img, throat, (12, 16, 8))
    lip = c.mask()
    c.line(lip, [(22 - half + 0.8, bot - 0.6), (22, bot + 0.8), (22 + half - 0.8, bot - 0.4)], 1)
    paint(img, lip, (176, 236, 152))


def _drool(c, img, mouth):
    for x0, x1, ln in [(19.4, 18.6, 4.6), (23.0, 23.4, 5.2 + mouth * 2)]:
        d = c.mask()
        c.line(d, [(x0, 27.2 + 2.8 * mouth), (x1, 29.6 + 2.8 * mouth + ln * 0.4)], 1)
        drop = c.mask()
        c.blob(drop, x1, 30.6 + 2.8 * mouth + ln * 0.4, 1.0, 1.2, 449 + int(x0), 0.3, 8)
        paint(img, d, DROOL[1])
        paint(img, drop, DROOL[0])
    puddle = c.mask()
    c.blob(puddle, 30.4, 35.4, 2.6, 1.2, 452, 0.4, 10)
    paint(img, puddle, DROOL[0])


def _tiny_eyes(c, img, sil):
    for x, y in [(15.4, 24.6), (19.2, 29.6), (27.6, 13.2), (12.6, 19.4), (28.4, 27.8), (23.6, 10.8)]:
        dot = c.mask()
        c.blob(dot, x, y, 0.7, 0.7, 454 + int(x), 0.2, 6)
        paint(img, inter(dot, sil), BLACK)
        px(img, int(round((x + 0.3) * c.k)), int(round(y * c.k)), WHITE)


def _flies(c, img):
    for x, y in [(9.4, 12.6), (33.4, 8.8)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), BLACK)
        px(img, int(round((x + 1) * c.k)), int(round((y - 0.8) * c.k)), BLACK)


def microbe_rows(k):
    color = (104, 208, 76)
    dark = (34, 116, 52)
    return [("walk", _walk(_microbe, 8, k, "hop")),
            ("attack", _attack(_microbe, 6, k)),
            ("hurt", _hurt(_microbe, 3, k)),
            ("death", _death(_microbe, 8, k, OLD_W, OLD_H, color, dark, 15))]


def frames(K):
    return microbe_rows(K)
