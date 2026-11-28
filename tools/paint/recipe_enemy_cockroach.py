"""Враг cockroach: мелкий быстрый таракан на задних лапах, глянцевый коричневый панцирь,
длинные шевелящиеся усы, крошечное человеческое лицо с усиками, шесть волосатых лап,
в лапах горбушка хлеба, раздавленное крыло с жёлтым гноем.
Ряды: walk 8, attack 6, hurt 3, death 8. frames(K) -> [(имя_ряда, [Image])]."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, paint, px, union
from layers import KCanvas, ramp3, render
from recipe_enemies import _attack, _death, _hurt, _walk

OLD_W = 44
OLD_H = 32
FOOT = 28

RIM_ENEMY = (235, 90, 210)

SHELL = ramp3((218, 156, 82), (162, 96, 38), (80, 40, 10))
FACE = ramp3((246, 214, 176), (204, 162, 112), (120, 80, 42))
LEG = ramp3((176, 118, 58), (128, 72, 26), (62, 30, 8))
CRUMB = ramp3((255, 250, 208), (242, 210, 134), (178, 126, 58))
WING = ramp3((180, 168, 152), (126, 114, 98), (70, 62, 52))
GOO = (255, 232, 60)


def _legs(c, shell, legs):
    out = c.mask()
    for j, y in enumerate((14.5, 18.4, 22.2)):
        for s in (-1, 1):
            lift = 1 if (legs + j) % 2 else 0
            base_x = 22 + s * 7.6
            knee_x = 22 + s * 11.6
            foot_x = 22 + s * 12.8
            t = c.mask()
            c.line(t, [(base_x, y), (knee_x, y - 2.4 + lift * 1.4), (foot_x, y + 4.6 - lift * 1.2)], 2)
            c.line(t, [(foot_x, y + 4.6 - lift * 1.2), (foot_x + s * 1.2, y + 5.4 - lift * 1.2)], 2)
            out = union(out, t)
    return out


def _cockroach(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 22
    shell = c.mask()
    c.blob(shell, cx, 17.4, 9.4, 9.0, 491, 0.6, 18)
    belly = c.mask()
    c.blob(belly, cx, 21.6, 7.8, 4.6, 492, 0.5, 14)
    head = c.mask()
    c.blob(head, cx, 10.4, 5.6, 4.4, 493, 0.5, 14)
    legs_m = _legs(c, shell, legs)
    feet = c.mask()
    for x, y in ((9.2, 27.0), (22, 27.4), (34.8, 27.0)):
        c.blob(feet, x, y, 1.6, 1.1, 494 + int(x), 0.3, 8)
    ant = c.mask()
    c.line(ant, [(19.4, 7.4), (15.2, 6.2), (11.0, 8.4), (9.6, 10.6)], 2)
    c.line(ant, [(24.8, 7.4), (29.0, 6.4), (33.0, 8.8)], 2)
    crumb = c.mask()
    c.poly(crumb, [(17.6, 22.4), (18.0, 19.6), (20.4, 18.0), (24.0, 18.2), (26.2, 19.8), (26.4, 22.6),
                   (24.0, 24.2), (19.6, 24.0)])
    lobe = c.mask()
    c.blob(lobe, 20.0, 20.2, 2.6, 1.8, 495, 0.4, 10)
    c.blob(lobe, 24.2, 20.4, 2.2, 1.6, 496, 0.4, 10)
    grip = c.mask()
    c.line(grip, [(18.4, 21.8), (16.8, 23.2), (16.2, 25.4)], 1)
    c.line(grip, [(25.8, 21.8), (27.4, 23.2), (27.8, 25.4)], 1)
    wing = c.mask()
    c.poly(wing, [(15.4, 12.0), (11.2, 13.4), (9.4, 17.6), (11.6, 20.4), (14.8, 18.4), (16.6, 14.0)])
    parts = [(shell, SHELL), (belly, SHELL), (head, FACE), (legs_m, LEG), (feet, LEG), (ant, LEG),
             (wing, WING), (crumb, CRUMB), (lobe, CRUMB), (grip, LEG)]
    body = union(shell, belly, head, legs_m, feet, ant, wing, crumb, lobe, grip)
    eyes = [(20.0, 9.6, 2.1, 1.4, 1, 0), (24.4, 10.0, 1.4, 0.9, -1, 0)]
    img = render(c, body, parts, RIM_ENEMY, eyes, [], random.Random(44), SHELL[1])
    _shell_shine(c, img, shell)
    _hairs(c, img)
    _wing_tear(c, img, wing)
    _goo(c, img)
    _face(c, img, mouth)
    _crumb_bits(c, img)
    _bite(c, img)
    if squint:
        for ex, ey, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(ex - r - 0.5, ey + 0.4), (ex + r + 0.5, ey)], 1)
            paint(img, lid, BLACK)
    _flies(c, img)
    return img


def _shell_shine(c, img, shell):
    shine = c.mask()
    c.line(shine, [(17.4, 13.2), (20.0, 11.6)], 1)
    paint(img, inter(shine, shell), (255, 216, 158))
    shine2 = c.mask()
    c.line(shine2, [(24.6, 12.4), (27.2, 15.2)], 1)
    paint(img, inter(shine2, shell), (240, 190, 124))
    for y in (16.0, 19.0, 22.0):
        seg = c.mask()
        c.line(seg, [(15.0, y), (29.0, y - 0.4)], 1)
        paint(img, inter(seg, shell), SHELL[2])


def _hairs(c, img):
    for x, y in [(9.6, 12.0), (8.4, 16.2), (8.6, 20.4), (34.4, 12.0), (35.6, 16.2), (35.4, 20.4),
                 (12.4, 7.2), (31.6, 7.2), (15.0, 6.4), (29.0, 6.4)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), BLACK)
    for x0, y0 in [(10.4, 12.4), (9.2, 16.6), (9.4, 20.8), (33.6, 12.4), (34.8, 16.6), (34.6, 20.8)]:
        h = c.mask()
        c.line(h, [(x0, y0), (x0 - 1.2 if x0 < 22 else x0 + 1.2, y0 - 1.6)], 1)
        paint(img, h, BLACK)


def _wing_tear(c, img, wing):
    for pts in ([(11.4, 13.6), (12.8, 16.0)], [(10.0, 17.2), (12.2, 18.6)], [(12.4, 19.6), (14.4, 20.0)]):
        rib = c.mask()
        c.line(rib, pts, 1)
        paint(img, inter(rib, wing), WING[2])
    tear = c.mask()
    c.poly(tear, [(11.6, 20.2), (13.4, 19.0), (14.8, 18.6), (13.0, 20.4)])
    paint(img, tear, (36, 28, 22))


def _goo(c, img):
    d = c.mask()
    c.line(d, [(11.4, 20.2), (11.0, 23.8)], 1)
    drop = c.mask()
    c.blob(drop, 11.0, 24.8, 1.0, 1.2, 497, 0.3, 8)
    paint(img, d, GOO)
    paint(img, drop, GOO)
    pool = c.mask()
    c.blob(pool, 11.2, 26.2, 1.8, 0.9, 498, 0.4, 10)
    paint(img, pool, GOO)
    px(img, int(round(11.0 * c.k)), int(round(24.8 * c.k)), (255, 252, 180))
    for x, y in [(17.0, 19.2), (28.4, 18.6)]:
        gl = c.mask()
        c.blob(gl, x, y, 0.8, 0.8, 499 + int(x), 0.2, 6)
        paint(img, gl, GOO)


def _face(c, img, mouth):
    nose = c.mask()
    c.blob(nose, 22.1, 11.4, 0.9, 0.8, 501, 0.2, 6)
    paint(img, nose, FACE[2])
    for x0, x1 in [(20.6, 21.6), (22.6, 23.6)]:
        mus = c.mask()
        c.line(mus, [(x0, 11.9), (x1, 11.4)], 1)
        paint(img, mus, (72, 44, 18))
    brow_l = c.mask()
    c.line(brow_l, [(18.8, 7.6), (21.2, 7.2)], 1)
    brow_r = c.mask()
    c.line(brow_r, [(23.2, 7.2), (25.6, 7.8)], 1)
    paint(img, brow_l, (86, 52, 22))
    paint(img, brow_r, (86, 52, 22))
    m = c.mask()
    c.poly(m, [(20.4, 12.4), (23.6, 12.4), (23.2, 13.2 + 1.6 * mouth), (20.8, 13.2 + 1.6 * mouth)])
    paint(img, m, (52, 20, 14))
    if mouth:
        for x in (21.0, 22.6):
            tooth = c.mask()
            c.poly(tooth, [(x, 12.4), (x + 0.9, 12.4), (x + 0.45, 13.1)])
            paint(img, tooth, WHITE)


def _crumb_bits(c, img):
    edge = c.mask()
    c.line(edge, [(18.2, 23.6), (22.0, 24.6), (25.8, 22.6)], 1)
    c.line(edge, [(17.8, 19.8), (17.4, 22.4)], 1)
    paint(img, edge, (120, 72, 28))
    for x, y in [(18.8, 19.0), (22.4, 18.6), (25.4, 19.4), (20.4, 22.8), (23.8, 22.4)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), CRUMB[2])
    for x, y in [(16.4, 26.4), (28.2, 26.0)]:
        bit = c.mask()
        c.blob(bit, x, y, 0.7, 0.5, 503 + int(x), 0.2, 6)
        paint(img, bit, CRUMB[1])


def _bite(c, img):
    b = c.mask()
    c.blob(b, 24.6, 18.8, 1.8, 1.4, 505, 0.4, 8)
    paint(img, b, (108, 66, 26))
    shine = c.mask()
    c.line(shine, [(19.0, 19.6), (21.2, 19.0)], 1)
    paint(img, shine, (255, 250, 214))


def _flies(c, img):
    for x, y in [(32.2, 11.4), (11.8, 9.0)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), BLACK)
        px(img, int(round((x + 1) * c.k)), int(round((y - 0.8) * c.k)), BLACK)


def cockroach_rows(k):
    color = (162, 96, 38)
    dark = (80, 40, 10)
    return [("walk", _walk(_cockroach, 8, k, "hop")),
            ("attack", _attack(_cockroach, 6, k)),
            ("hurt", _hurt(_cockroach, 3, k)),
            ("death", _death(_cockroach, 8, k, OLD_W, OLD_H, color, dark, 13))]


def frames(K):
    return cockroach_rows(K)
