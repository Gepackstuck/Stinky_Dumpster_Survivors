"""Враг squid_gopnik: гопник-сквид руками в карманах, раздутая багровая голова, борода из
шевелящихся щупалец, огромная пасть с кривыми зубами, красная кепка, бычок, чёрный
спортивный костюм с тремя полосками, кастет на щупальце, слизь и кровь капают, шелуха.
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
OLD_H = 56
FOOT = 49

RIM_ENEMY = (235, 90, 210)

HEAD = ramp3((245, 118, 138), (206, 34, 76), (112, 10, 40))
TENT = ramp3((240, 150, 150), (176, 44, 64), (100, 16, 34))
CAP = ramp3((255, 138, 106), (216, 44, 36), (104, 8, 14))
SUIT = ramp3((86, 86, 104), (40, 40, 56), (12, 12, 20))
SLEEVE = ramp3((108, 108, 130), (58, 58, 78), (24, 24, 36))
STRIPE = (238, 238, 248)
SLIME = ramp3((214, 255, 176), (124, 228, 112), (42, 134, 54))
BLOOD = ramp3((255, 96, 96), (192, 16, 42), (98, 4, 26))
BRASS = (255, 210, 72)
HUSK = (226, 194, 112)
SHOE = ramp3((104, 94, 102), (54, 48, 58), (18, 14, 24))


def _beard(c, chin, wig):
    out = c.mask()
    specs = [
        [(14.6, chin - 0.4), (13.2, chin + 2.6), (13.8, chin + 5.4)],
        [(17.2, chin), (16.2, chin + 3.0), (16.6, chin + 5.6)],
        [(19.8, chin + 0.2), (19.0, chin + 3.2), (19.6, chin + 5.8)],
        [(22.2, chin + 0.2), (22.6, chin + 3.6), (22.0, chin + 6.4)],
        [(24.6, chin + 0.2), (25.4, chin + 3.0), (24.6, chin + 5.6)],
        [(27.0, chin), (28.2, chin + 2.6), (27.4, chin + 5.4)],
    ]
    for i, pts in enumerate(specs):
        t = c.mask()
        shift = wig if i % 2 else 0
        c.line(t, [(x, y + shift) for x, y in pts], 3)
        out = union(out, t)
    return out


def _squid(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 22
    lift_l = legs
    lift_r = 1 - legs
    legs_m = c.mask()
    c.rect(legs_m, 15.4, 36.6 - lift_l, 19.8, 46.2 - lift_l)
    c.rect(legs_m, 24.2, 36.6 - lift_r, 28.6, 46.2 - lift_r)
    shoe = c.mask()
    c.blob(shoe, 17.4, 47.2 - lift_l, 3.4, 1.7, 401, 0.4, 10)
    c.blob(shoe, 26.6, 47.2 - lift_r, 3.4, 1.7, 402, 0.4, 10)
    torso = c.mask()
    c.poly(torso, [(13.6, 25.8), (30.4, 25.8), (31.4, 33), (30.4, 37.2), (13.6, 37.2), (12.6, 33)])
    arm_l = c.mask()
    c.line(arm_l, [(13.8, 27.2), (10.8, 32.2), (10.0, 34.6)], 4)
    arm_r = c.mask()
    c.line(arm_r, [(30.2, 27.2), (33.2, 32.2), (34.0, 34.6)], 4)
    pocket_l = c.mask()
    c.blob(pocket_l, 10.6, 35.0, 2.9, 2.7, 403, 0.4, 10)
    pocket_r = c.mask()
    c.blob(pocket_r, 33.4, 35.0, 2.9, 2.7, 404, 0.4, 10)
    head = c.mask()
    c.blob(head, cx, 19.5, 10.0, 7.5, 405, 0.5, 18)
    jaw = c.mask()
    c.blob(jaw, cx, 24.6, 7.6, 3.0, 406, 0.4, 12)
    beard = _beard(c, 25.8, legs)
    cap = c.mask()
    c.blob(cap, cx - 0.6, 11.0, 8.4, 2.4, 407, 0.4, 14)
    visor = c.mask()
    c.poly(visor, [(13.0, 12.0), (30.2, 12.0), (30.6, 13.8), (12.6, 13.8)])
    parts = [(legs_m, SUIT), (shoe, SHOE), (torso, SUIT), (arm_l, SLEEVE), (arm_r, SLEEVE),
             (pocket_l, SLEEVE), (pocket_r, SLEEVE), (head, HEAD), (jaw, HEAD), (beard, TENT),
             (cap, CAP), (visor, CAP)]
    body = union(legs_m, shoe, torso, arm_l, arm_r, pocket_l, pocket_r, head, jaw, beard, cap, visor)
    eyes = [(cx - 5.0, 17.2, 2.6, 1.7, 1, 0), (cx + 4.0, 17.6, 1.8, 1.1, -1, 1)]
    img = render(c, body, parts, RIM_ENEMY, eyes, [], random.Random(41), SUIT[1])
    _stripes(c, img, torso, arm_l, arm_r, legs_m)
    _cap_marks(c, img, cap, visor)
    _suckers(c, img, beard)
    _maw(c, img, mouth)
    _teeth(c, img, mouth)
    _cigarette(c, img)
    _knuckles(c, img, legs)
    _drips(c, img, mouth)
    _husks(c, img)
    _pocket_slits(c, img)
    if squint:
        for ex, ey, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(ex - r - 0.6, ey + 0.5), (ex + r + 0.6, ey - 0.1)], 1)
            paint(img, lid, BLACK)
    _fly(c, img)
    return img


def _stripes(c, img, torso, arm_l, arm_r, legs_m):
    for dx in (0, 1.8, 3.6):
        a = c.mask()
        c.line(a, [(12.8 + dx, 28.6), (9.6 + dx, 34.6)], 1)
        paint(img, inter(a, arm_l), STRIPE)
    for dx in (0, 1.8, 3.6):
        b = c.mask()
        c.line(b, [(31.2 - dx, 28.6), (34.4 - dx, 34.6)], 1)
        paint(img, inter(b, arm_r), STRIPE)
    for dx in (0, 1.6, 3.2):
        p = c.mask()
        c.line(p, [(16.0 + dx, 37.6), (16.0 + dx, 45.4)], 1)
        paint(img, inter(p, legs_m), STRIPE)
        q = c.mask()
        c.line(q, [(28.0 - dx, 37.6), (28.0 - dx, 45.4)], 1)
        paint(img, inter(q, legs_m), STRIPE)
    seam = c.mask()
    c.line(seam, [(22, 26.6), (22, 33)], 1)
    paint(img, inter(seam, torso), SUIT[2])


def _cap_marks(c, img, cap, visor):
    for x in (15.6, 20.4, 25.2):
        s = c.mask()
        c.line(s, [(x, 9.2), (x + 0.4, 12.4)], 1)
        paint(img, inter(s, cap), CAP[2])
    band = c.mask()
    c.line(band, [(13.4, 11.6), (30.2, 11.6)], 1)
    paint(img, inter(band, cap), CAP[2])
    shine = c.mask()
    c.line(shine, [(15.2, 9.8), (21, 9.4)], 1)
    paint(img, inter(shine, cap), (255, 198, 158))
    dent = c.mask()
    c.line(dent, [(24.4, 12.8), (26.6, 13.4)], 1)
    paint(img, inter(dent, visor), CAP[2])


def _suckers(c, img, beard):
    for x, y in [(13.4, 26.4), (16.4, 27.4), (19.4, 27.6), (24.8, 27.6), (27.6, 27.2)]:
        dot = c.mask()
        c.blob(dot, x, y, 0.5, 0.5, 440 + int(x), 0.2, 6)
        paint(img, inter(dot, beard), TENT[0])


def _maw(c, img, mouth):
    top = 20.2
    bot = 25.0 + 2.2 * mouth
    half = 5.4 + 0.8 * mouth
    m = c.mask()
    c.poly(m, [(22 - half, top), (22 + half, top - 0.3), (22 + half - 0.7, bot - 0.8), (22 + 0.3, bot), (22 - half + 0.7, bot - 1.0)])
    paint(img, m, (36, 6, 16))
    tongue = c.mask()
    c.blob(tongue, 21.6, bot - 0.9, 2.2 + 0.4 * mouth, 0.7 + 0.3 * mouth, 442, 0.3, 8)
    paint(img, tongue, (196, 40, 78))


def _teeth(c, img, mouth):
    top = 20.4
    bot = 25.2 + 2.2 * mouth
    for j, (x, w, h) in enumerate([(17.6, 1.6, 1.9), (19.6, 1.2, 1.3), (21.2, 1.8, 2.2), (23.6, 1.3, 1.2), (25.2, 1.6, 1.8)]):
        tooth = c.mask()
        c.poly(tooth, [(x, top), (x + w, top + (0.3 if j % 2 else 0)), (x + w * 0.55, top + h + mouth * 0.7)])
        paint(img, tooth, WHITE)
    for j, (x, w, h) in enumerate([(18.0, 1.4, 1.6), (20.2, 1.7, 2.1), (22.8, 1.2, 1.4), (24.4, 1.7, 1.8)]):
        tooth = c.mask()
        c.poly(tooth, [(x, bot - 0.3), (x + w, bot - 0.1), (x + w * 0.5, bot - h - mouth * 0.6)])
        paint(img, tooth, (216, 210, 190))


def _cigarette(c, img):
    body = c.mask()
    c.line(body, [(27.8, 20.8), (32.6, 18.6)], 1)
    paint(img, body, (240, 236, 222))
    tip = c.mask()
    c.rect(tip, 32.0, 17.9, 33.2, 18.8)
    paint(img, tip, (176, 120, 60))
    px(img, int(round(33.2 * c.k)), int(round(17.8 * c.k)), (255, 130, 40))
    px(img, int(round(32.2 * c.k)), int(round(17.2 * c.k)), (255, 226, 120))


def _knuckles(c, img, legs):
    for j in range(4):
        b = c.mask()
        c.blob(b, 12.6 + j * 1.3, 25.4 - j * 0.4 + (0.6 if legs and j % 2 else 0), 0.8, 0.8, 450 + j, 0.2, 6)
        paint(img, b, BRASS)
    hole = c.mask()
    c.rect(hole, 13.4, 24.6 + legs * 0.6, 14.0, 25.2 + legs * 0.6)
    paint(img, hole, (64, 44, 10))


def _drips(c, img, mouth):
    for x0, y0, x1, col in [(17.2, 23.0, 16.6, SLIME), (26.4, 23.2, 27.0, BLOOD), (24.2, 24.0, 24.8, SLIME)]:
        d = c.mask()
        c.line(d, [(x0, y0), (x1, y0 + 2.8 + mouth)], 1)
        drop = c.mask()
        c.blob(drop, x1, y0 + 3.4 + mouth, 0.8, 1.0, 460 + int(x0), 0.3, 8)
        paint(img, d, col[1])
        paint(img, drop, col[1])
    for x, y in [(15.4, 30.4), (28.6, 31.0)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), SLIME[1])


def _husks(c, img):
    for x, y in [(19.6, 22.0), (23.0, 25.4), (26.0, 22.6)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), HUSK)
    px(img, int(round(18.0 * c.k)), int(round(20.4 * c.k)), (150, 112, 46))


def _brows(c, img):
    for x0, x1 in [(14.8, 19.4), (24.6, 29.0)]:
        b = c.mask()
        c.line(b, [(x0, 14.6), (x1, 13.8)], 1)
        paint(img, b, (74, 6, 20))


def _pocket_slits(c, img):
    for x0, x1 in [(8.2, 12.8), (31.2, 35.8)]:
        s = c.mask()
        c.line(s, [(x0, 34.0), (x1, 34.8)], 1)
        paint(img, s, (8, 8, 14))


def _fly(c, img):
    for x, y in [(13.6, 22.2), (31.0, 25.8)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), BLACK)
        px(img, int(round((x - 1) * c.k)), int(round((y - 0.8) * c.k)), BLACK)


def squid_rows(k):
    color = (206, 34, 76)
    dark = (112, 10, 40)
    return [("walk", _walk(_squid, 8, k, "waddle")),
            ("attack", _attack(_squid, 6, k)),
            ("hurt", _hurt(_squid, 3, k)),
            ("death", _death(_squid, 8, k, OLD_W, OLD_H, color, dark, 15))]


def frames(K):
    return squid_rows(K)
