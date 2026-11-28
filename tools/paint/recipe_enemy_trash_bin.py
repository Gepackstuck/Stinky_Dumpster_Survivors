"""Враг trash_bin: обычная ржавая цинковая урна с кривой приоткрытой крышкой, набитая
мусорными пакетами, рыбьим скелетом, сапогом, бутылками и золотой монетой, бурый
потёк и мухи сверху; без лица, глаз и рта. Ряды: walk 8, attack 6, hurt 3, death 8."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, blob, minus, paint, px, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 44
OLD_H = 56
FOOT = 44

ZINC = ramp3((240, 244, 248), (168, 176, 190), (92, 100, 116))
RUST = ramp3((232, 142, 62), (182, 88, 26), (104, 44, 10))
GRN = ramp3((176, 212, 114), (112, 150, 66), (58, 86, 38))
MAG = ramp3((252, 122, 198), (206, 56, 148), (116, 20, 84))
DRK = ramp3((150, 154, 164), (92, 96, 108), (46, 48, 58))
BOTG = ramp3((188, 252, 158), (96, 214, 116), (32, 116, 60))
BOTA = ramp3((252, 214, 130), (216, 144, 50), (122, 66, 14))
BONE = (250, 246, 226)
BONE_R = ramp3((252, 250, 236), (228, 216, 178), (146, 134, 100))
GOLD = (255, 214, 66)
GOLD_D = (194, 140, 20)
SLUDGE = ramp3((158, 108, 52), (104, 64, 24), (54, 30, 8))
INSIDE = ramp3((52, 48, 58), (28, 26, 32), (14, 13, 16))


def _ellipse(c, cx, cy, rx, ry, ang, n=24):
    m = c.mask()
    ca, sa = math.cos(ang), math.sin(ang)
    c.poly(m, [(cx + rx * math.cos(math.tau * j / n) * ca - ry * math.sin(math.tau * j / n) * sa,
                cy + rx * math.cos(math.tau * j / n) * sa + ry * math.sin(math.tau * j / n) * ca)
               for j in range(n)])
    return m


def _trash_bin(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    inside = c.mask()
    c.blob(inside, 23.0, 17.4, 13.4, 3.9, 401, 0.5, 18)
    shell = c.mask()
    c.poly(shell, [(6.6, 16.6), (39.4, 16.6), (35.6, 41.4), (10.4, 41.4)])
    bottom = c.mask()
    c.blob(bottom, 23.0, 41.2, 12.6, 2.8, 402, 0.4, 14)
    rim_o = c.mask()
    c.blob(rim_o, 23.0, 17.2, 16.6, 4.6, 403, 0.4, 20)
    rim_i = c.mask()
    c.blob(rim_i, 23.0, 17.4, 13.2, 3.2, 403, 0.4, 20)
    rim = minus(rim_o, rim_i)
    lid = _ellipse(c, 13.8, 10.4, 9.4, 3.0, -0.44)
    knob = c.mask()
    c.blob(knob, 13.6, 8.4, 2.4, 1.4, 404, 0.4, 10)
    bag_g = c.mask()
    c.blob(bag_g, 31.6, 14.4, 5.4, 3.6, 405, 0.8, 16)
    bag_g_knot = c.mask()
    c.blob(bag_g_knot, 34.8, 11.6, 1.7, 1.5, 406, 0.4, 8)
    bag_m = c.mask()
    c.blob(bag_m, 21.2, 15.0, 4.4, 3.0, 407, 0.7, 14)
    bag_d = c.mask()
    c.blob(bag_d, 35.4, 16.0, 2.7, 2.3, 408, 0.7, 12)
    fish = c.mask()
    c.line(fish, [(29.0, 16.0), (31.4, 11.6), (35.0, 6.8)], 1.3)
    c.poly(fish, [(33.8, 8.0), (36.4, 5.6), (36.6, 8.6)])
    c.poly(fish, [(28.4, 15.4), (26.6, 18.4), (30.2, 17.4)])
    boot = c.mask()
    c.poly(boot, [(34.8, 16.2), (35.0, 9.6), (36.4, 8.2), (38.4, 8.8), (38.6, 11.4), (37.6, 12.6), (37.8, 16.4)])
    toe = c.mask()
    c.blob(toe, 37.8, 10.2, 1.5, 1.6, 409, 0.4, 10)
    bottle_g = c.mask()
    c.poly(bottle_g, [(24.4, 15.4), (24.6, 12.4), (25.4, 11.8), (25.6, 8.8), (26.8, 8.8), (27.0, 11.8), (27.4, 12.6), (27.2, 15.4)])
    bottle_a = c.mask()
    c.line(bottle_a, [(28.4, 15.2), (29.6, 11.4), (31.2, 9.4)], 2.0)

    parts = [
        (inside, INSIDE),
        (bottom, ZINC), (shell, ZINC), (rim, ZINC),
        (lid, ZINC), (knob, ZINC),
        (bag_d, DRK), (bag_m, MAG), (bag_g, GRN), (bag_g_knot, GRN),
        (fish, BONE_R), (boot, RUST), (toe, RUST),
        (bottle_g, BOTG), (bottle_a, BOTA),
    ]
    body_sil = union(shell, bottom, rim, lid, knob, bag_g, bag_g_knot, bag_m, bag_d,
                     fish, boot, toe, bottle_g, bottle_a)
    img = render(c, body_sil, parts, RIM_ENEMY, [], [], random.Random(42), ZINC[1])

    _ridges(c, img)
    _dents(c, img)
    _rust(c, img)
    _lid(c, img)
    _garbage(c, img)
    _sludge(c, img)
    _coin(c, img)
    _flies(c, img)
    return img


def _ridges(c, img):
    for t in (0.14, 0.3, 0.46, 0.62, 0.78):
        xt = 6.6 + 32.8 * t
        xb = 10.4 + 25.2 * t
        dark = c.mask()
        c.line(dark, [(xt, 18.4), (xb, 40.4)], 1)
        paint(img, dark, ZINC[2])
        light = c.mask()
        c.line(light, [(xt + 0.9, 18.4), (xb + 0.7, 40.4)], 1)
        paint(img, light, ZINC[0])


def _dents(c, img):
    for dx, dy, dw in ((12.8, 26.0, 4.4), (30.0, 32.6, 3.6), (11.8, 37.4, 3.0), (26.0, 22.4, 3.2)):
        dark = c.mask()
        c.line(dark, [(dx, dy), (dx + dw, dy + 1.2)], 1)
        paint(img, dark, ZINC[2])
        light = c.mask()
        c.line(light, [(dx + 0.4, dy - 1.0), (dx + dw - 0.4, dy + 0.2)], 1)
        paint(img, light, ZINC[0])
    notch = c.mask()
    c.poly(notch, [(18.6, 13.4), (20.2, 14.2), (19.4, 15.4)])
    paint(img, notch, ZINC[2])


def _rust(c, img):
    for rx0, ry0, rr in ((11.2, 35.8, 2.4), (33.2, 29.6, 2.1), (9.6, 23.6, 1.6),
                         (30.2, 39.6, 2.2), (17.4, 40.2, 1.8), (24.6, 9.4, 1.5)):
        m = c.mask()
        c.blob(m, rx0, ry0, rr, rr * 0.8, 411 + int(rx0), 0.6, 10)
        paint(img, m, RUST[1])
        m2 = c.mask()
        c.blob(m2, rx0 + 0.6, ry0 + 0.4, rr * 0.5, rr * 0.4, 421 + int(ry0), 0.5, 8)
        paint(img, m2, RUST[2])
    edge = c.mask()
    c.line(edge, [(11.0, 40.8), (23.0, 41.6), (35.0, 40.8)], 1)
    paint(img, edge, RUST[1])


def _lid(c, img):
    handle = c.mask()
    c.line(handle, [(11.2, 8.8), (16.2, 8.2)], 1)
    paint(img, handle, ZINC[2])
    shine = c.mask()
    c.line(shine, [(6.2, 9.4), (11.0, 7.4), (16.8, 7.6)], 1)
    paint(img, shine, ZINC[0])
    lip = c.mask()
    c.line(lip, [(5.4, 12.0), (13.4, 13.6), (21.4, 13.6)], 1)
    paint(img, lip, ZINC[2])
    rust = c.mask()
    c.line(rust, [(18.0, 13.0), (21.4, 13.6)], 1)
    paint(img, rust, RUST[1])
    hole = c.mask()
    c.blob(hole, 8.6, 10.0, 1.1, 0.9, 431, 0.4, 6)
    paint(img, hole, RUST[2])


def _garbage(c, img):
    for bx, by in ((29.4, 13.4), (33.4, 15.8), (23.2, 13.8), (19.2, 15.8)):
        m = c.mask()
        c.line(m, [(bx, by), (bx + 1.4, by + 1.6)], 1)
        paint(img, m, BLACK)
    tie = c.mask()
    c.line(tie, [(33.6, 11.6), (35.6, 10.4)], 1)
    paint(img, tie, GRN[2])
    spout = c.mask()
    c.line(spout, [(31.6, 12.2), (32.6, 10.2)], 1)
    paint(img, spout, GRN[0])
    for j in range(4):
        fx0 = 29.6 + j * 1.4
        fy0 = 14.6 - j * 2.2
        rib = c.mask()
        c.line(rib, [(fx0, fy0), (fx0 - 1.9, fy0 - 1.6)], 1)
        paint(img, rib, BONE)
    head = c.mask()
    c.blob(head, 35.2, 7.0, 0.9, 0.9, 441, 0.3, 6)
    paint(img, head, (58, 52, 44))
    laces = c.mask()
    for j in range(3):
        c.line(laces, [(35.4, 10.0 + j * 1.7), (36.9, 10.6 + j * 1.7)], 1)
    paint(img, laces, (250, 236, 196))
    sole = c.mask()
    c.line(sole, [(36.6, 12.6), (38.6, 12.0)], 1)
    paint(img, sole, RUST[2])
    glow = c.mask()
    c.line(glow, [(25.2, 12.0), (25.6, 9.6)], 1)
    paint(img, glow, BOTG[0])
    lit = c.mask()
    c.line(lit, [(30.2, 10.4), (31.0, 9.6)], 1)
    paint(img, lit, BOTA[0])


def _sludge(c, img):
    pud = c.mask()
    c.blob(pud, 22.6, 42.9, 15.0, 1.5, 451, 0.7, 18)
    paint(img, pud, SLUDGE[1])
    core = c.mask()
    c.blob(core, 22.0, 42.9, 8.6, 0.9, 452, 0.4, 12)
    paint(img, core, SLUDGE[2])
    for x0, y0, ln, wd in ((10.8, 20.6, 12.4, 1.6), (14.6, 20.8, 17.0, 1.2),
                           (33.0, 20.4, 9.4, 1.4), (36.2, 19.8, 5.6, 1.0)):
        m = c.mask()
        c.line(m, [(x0, y0), (x0 - 0.5, y0 + ln * 0.6), (x0 + 0.2, y0 + ln)], wd)
        paint(img, m, SLUDGE[1])
        drop = c.mask()
        c.blob(drop, x0 + 0.2, y0 + ln + 0.4, 0.9, 1.3, 461 + int(x0), 0.3, 6)
        paint(img, drop, SLUDGE[1])
    thin = c.mask()
    c.line(thin, [(9.0, 21.4), (8.4, 34.0)], 1)
    paint(img, thin, SLUDGE[0])


def _coin(c, img):
    m = c.mask()
    c.blob(m, 26.6, 15.6, 2.1, 1.3, 471, 0.3, 10)
    paint(img, m, GOLD)
    rim = c.mask()
    c.line(rim, [(24.8, 16.2), (27.2, 16.0)], 1)
    paint(img, rim, GOLD_D)
    px(img, int(round(26.0 * c.k)), int(round(15.2 * c.k)), (255, 252, 198))


def _flies(c, img):
    for fx0, fy0, a in ((7.0, 5.6, 0.4), (36.8, 5.2, -0.5), (27.6, 4.6, 0.1)):
        body = c.mask()
        c.blob(body, fx0, fy0, 1.3, 1.0, 481 + int(fx0), 0.4, 8)
        paint(img, body, (32, 30, 36))
        wing_l = c.mask()
        c.line(wing_l, [(fx0 - 0.4, fy0 - 0.6), (fx0 - 2.2, fy0 - 1.8 - a)], 1)
        paint(img, wing_l, (198, 204, 214))
        wing_r = c.mask()
        c.line(wing_r, [(fx0 + 0.4, fy0 - 0.6), (fx0 + 2.2, fy0 - 1.6 + a)], 1)
        paint(img, wing_r, (198, 204, 214))
    for fx0, fy0 in ((9.4, 3.4), (34.4, 9.6)):
        px(img, int(round(fx0 * c.k)), int(round(fy0 * c.k)), (18, 16, 20))


def frames(K):
    return [
        ("walk", _walk(_trash_bin, 8, K, "waddle")),
        ("attack", _attack(_trash_bin, 6, K)),
        ("hurt", _hurt(_trash_bin, 3, K)),
        ("death", _death(_trash_bin, 8, K, OLD_W, OLD_H, SLUDGE[1], SLUDGE[2], 14)),
    ]
