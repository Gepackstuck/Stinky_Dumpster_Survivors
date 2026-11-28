"""Враг mirror: бабушкино трёхстворчатое трюмо из дерева на мясных щупальцах вместо ног;
треснувшее стекло с искажённым кричащим лицом, осколки вокруг, кружевная салфетка и
флаконы духов на полке, кровь течёт из трещин. Ряды: walk 8, attack 6, hurt 3, death 8."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, blob, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 52
OLD_H = 64
FOOT = 51

WOOD = ramp3((236, 182, 106), (184, 118, 50), (98, 54, 18))
GLASS = ramp3((184, 230, 248), (112, 174, 218), (48, 90, 146))
FACE = ramp3((216, 228, 168), (166, 186, 102), (92, 112, 50))
FLESH = ramp3((248, 140, 154), (198, 62, 92), (110, 20, 46))
LACE = (250, 242, 228)
LACE_D = (200, 186, 168)
PINK = ramp3((255, 170, 220), (228, 68, 166), (126, 16, 90))
LIME = ramp3((198, 246, 174), (118, 202, 108), (50, 116, 56))
GOLD = (255, 216, 92)
GOLD_D = (186, 130, 22)
BLOOD = (150, 8, 34)
BLOOD_D = (86, 4, 18)
CRACK = (24, 32, 54)


def _mirror(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    tent = c.mask()
    c.line(tent, [(15.2, 42.0), (12.6, 47.4), (11.8, 50.4 - legs * 0.8)], 3.8)
    c.line(tent, [(26.0, 42.0), (25.2, 47.8), (26.6, 50.6 - (1 - legs) * 0.8)], 3.8)
    c.line(tent, [(37.0, 42.0), (40.0, 47.2), (40.6, 50.2 - legs * 0.6)], 3.4)
    suck = c.mask()
    for sx, sy in ((13.6, 46.6), (25.6, 46.8), (38.8, 46.4), (12.2, 49.0), (26.2, 49.2), (40.2, 48.8)):
        c.blob(suck, sx, sy, 0.9, 0.9, 301 + int(sx * 10), 0.2, 6)
    nail = c.mask()
    for nx, ny in ((11.6, 50.2), (26.6, 50.4), (40.6, 50.0)):
        c.blob(nail, nx, ny, 1.3, 1.0, 302 + int(nx), 0.3, 8)
    base = c.mask()
    c.poly(base, [(9.0, 40.2), (43.0, 40.2), (41.6, 45.4), (10.4, 45.4)])
    frame = c.mask()
    c.poly(frame, [(12.8, 3.2), (39.2, 2.8), (39.6, 41.4), (12.4, 41.6)])
    c.poly(frame, [(6.8, 8.6), (13.6, 3.4), (13.0, 41.4), (4.8, 44.0)])
    c.poly(frame, [(38.4, 3.2), (45.4, 8.4), (46.8, 43.8), (39.0, 41.4)])
    pane_c = c.mask()
    c.poly(pane_c, [(15.4, 6.0), (36.6, 5.6), (37.0, 38.6), (15.0, 39.0)])
    pane_l = c.mask()
    c.poly(pane_l, [(8.2, 11.8), (12.6, 7.0), (12.4, 39.0), (6.9, 41.0)])
    pane_r = c.mask()
    c.poly(pane_r, [(39.6, 6.4), (44.0, 10.8), (44.8, 41.0), (39.8, 39.0)])
    face = c.mask()
    c.blob(face, 26.0, 21.4, 7.6, 9.6, 303, 0.9, 20)
    c.blob(face, 26.0, 30.4, 4.2, 4.6, 304, 0.7, 14)
    face = inter(face, pane_c)
    bezel = c.mask()
    for pts in ([(15.4, 6.0), (36.6, 5.6), (37.0, 38.6), (15.0, 39.0), (15.4, 6.0)],
                [(8.2, 11.8), (12.6, 7.0), (12.4, 39.0), (6.9, 41.0), (8.2, 11.8)],
                [(39.6, 6.4), (44.0, 10.8), (44.8, 41.0), (39.8, 39.0), (39.6, 6.4)]):
        c.line(bezel, pts, 1.2)

    parts = [
        (tent, FLESH), (nail, FLESH), (suck, FLESH),
        (base, WOOD), (frame, WOOD),
        (pane_l, GLASS), (pane_r, GLASS), (pane_c, GLASS),
        (face, FACE),
    ]
    body_sil = union(tent, nail, suck, base, frame, pane_l, pane_c, pane_r, face, bezel)
    items = [(bezel, GOLD)]
    eyes = [(22.0, 19.8, 3.2, 2.2, 1, 0), (30.4, 22.0, 2.0, 1.3, -1, 1)]
    img = render(c, body_sil, parts, RIM_ENEMY, eyes, items, random.Random(61), WOOD[1])

    _sheen(c, img)
    _cracks(c, img)
    _blood(c, img)
    _mouth(c, img, mouth)
    _doily(c, img)
    _perfume(c, img)
    _shards(c, img)
    _grain(c, img)
    if squint:
        for ex, ey, er in ((22.0, 19.8, 3.2), (30.4, 22.0, 2.0)):
            lid = c.mask()
            c.line(lid, [(ex - er - 0.5, ey + 0.2), (ex + er + 0.5, ey - 0.2)], 1.4)
            paint(img, lid, BLACK)
    return img


def _sheen(c, img):
    for pts, col in (
        ([(18.4, 37.0), (29.6, 12.0)], (222, 246, 254)),
        ([(20.4, 37.6), (31.2, 15.0)], (172, 214, 240)),
        ([(7.4, 39.0), (11.4, 12.4)], (196, 232, 248)),
        ([(41.2, 38.6), (45.4, 13.0)], (204, 236, 250)),
    ):
        m = c.mask()
        c.line(m, pts, 1)
        paint(img, m, col)


def _cracks(c, img):
    for pts in (
        [(26.0, 6.2), (24.4, 12.4), (27.8, 18.2), (25.0, 26.4), (27.4, 33.0), (25.6, 38.6)],
        [(31.6, 10.4), (28.4, 14.6), (22.4, 16.2), (16.6, 14.4), (16.0, 9.0)],
        [(31.6, 10.4), (34.8, 15.0), (33.2, 22.0), (35.8, 27.4)],
        [(6.8, 24.0), (10.4, 27.0), (12.0, 32.2)],
        [(45.2, 22.0), (42.6, 26.6), (43.4, 33.0)],
        [(18.0, 33.8), (21.4, 36.8), (20.0, 38.8)],
    ):
        m = c.mask()
        c.line(m, pts, 1)
        paint(img, m, CRACK)
    for hx, hy in ((31.6, 10.4), (25.6, 17.6), (33.4, 22.4)):
        hole = c.mask()
        c.blob(hole, hx, hy, 1.5, 1.3, 311 + int(hy), 0.5, 8)
        paint(img, hole, CRACK)


def _blood(c, img):
    for x0, y0, ln in ((26.2, 19.0, 9.4), (34.8, 15.6, 7.0), (21.8, 33.0, 5.4),
                       (42.8, 27.0, 8.2), (11.0, 32.0, 6.0), (25.6, 37.0, 4.0)):
        m = c.mask()
        c.line(m, [(x0, y0), (x0 + 0.4, y0 + ln)], 1.2)
        paint(img, m, BLOOD)
        drop = c.mask()
        c.blob(drop, x0 + 0.4, y0 + ln + 0.5, 0.9, 1.2, 321 + int(y0), 0.3, 6)
        paint(img, drop, BLOOD)
    lip = c.mask()
    c.line(lip, [(13.6, 41.6), (17.4, 42.6), (18.2, 44.0)], 1.2)
    paint(img, lip, BLOOD_D)


def _mouth(c, img, mouth):
    top = 26.2
    half = 3.3
    bot = top + 2.2 + mouth * 3.4
    m = c.mask()
    c.poly(m, [(26.0 - half, top), (26.0 + half, top - 0.2), (26.0 + half - 0.6, bot),
               (26.0, bot + 0.9), (26.0 - half + 0.6, bot)])
    paint(img, m, (42, 8, 18))
    for j in range(3):
        x = 23.4 + j * 1.9
        t = c.mask()
        c.poly(t, [(x, top + 0.2), (x + 1.4, top + 0.2), (x + 0.7, top + 1.9)])
        paint(img, t, (238, 226, 202))
    if mouth:
        for j in range(2):
            x = 24.2 + j * 2.2
            t = c.mask()
            c.poly(t, [(x, bot - 0.4), (x + 1.4, bot - 0.4), (x + 0.7, bot - 2.0)])
            paint(img, t, (238, 226, 202))
    tongue = c.mask()
    c.blob(tongue, 26.0, bot - 0.9, 1.9, 0.9 + mouth * 0.5, 331, 0.3, 8)
    paint(img, tongue, (176, 26, 46))


def _doily(c, img):
    d = c.mask()
    c.blob(d, 17.0, 41.8, 6.6, 2.0, 341, 0.4, 14)
    paint(img, d, LACE)
    for j in range(7):
        dot = c.mask()
        c.blob(dot, 11.2 + j * 1.9, 43.4 + (0.5 if j % 2 else 0.0), 0.9, 0.9, 342 + j, 0.2, 6)
        paint(img, dot, LACE)
    for j in range(4):
        m = c.mask()
        c.line(m, [(12.6 + j * 2.6, 40.6), (13.0 + j * 2.6, 42.8)], 1)
        paint(img, m, LACE_D)


def _perfume(c, img):
    bottle = c.mask()
    c.rect(bottle, 31.4, 36.6, 36.0, 42.0)
    c.blob(bottle, 33.7, 36.8, 2.3, 1.5, 351, 0.4, 10)
    paint(img, bottle, PINK[1])
    shine = c.mask()
    c.rect(shine, 32.2, 37.8, 32.9, 41.0)
    paint(img, shine, PINK[0])
    shadow = c.mask()
    c.rect(shadow, 35.2, 38.4, 35.9, 41.4)
    paint(img, shadow, PINK[2])
    neck = c.mask()
    c.rect(neck, 32.9, 34.4, 34.5, 36.8)
    paint(img, neck, PINK[2])
    cap = c.mask()
    c.poly(cap, [(32.5, 34.6), (34.9, 34.4), (34.9, 32.9), (32.5, 33.1)])
    paint(img, cap, GOLD)
    c.px(33.2, 33.4, WHITE)

    flask = c.mask()
    c.blob(flask, 39.4, 39.8, 2.5, 2.2, 352, 0.4, 12)
    paint(img, flask, LIME[1])
    glint = c.mask()
    c.blob(glint, 38.6, 39.0, 1.0, 0.8, 353, 0.3, 6)
    paint(img, glint, LIME[0])
    stopper = c.mask()
    c.rect(stopper, 38.4, 36.8, 40.2, 38.0)
    paint(img, stopper, GOLD_D)


def _shards(c, img):
    for pts in (
        [(6.0, 15.8), (9.2, 12.4), (9.6, 18.4)],
        [(43.2, 15.2), (45.4, 12.8), (45.0, 19.2)],
        [(5.6, 31.8), (8.6, 29.0), (8.0, 35.4)],
        [(43.2, 34.0), (45.2, 31.4), (44.8, 37.6)],
    ):
        dark = c.mask()
        c.poly(dark, pts)
        paint(img, dark, CRACK)
        mx = (pts[0][0] + pts[1][0] + pts[2][0]) / 3.0
        my = (pts[0][1] + pts[1][1] + pts[2][1]) / 3.0
        inner = c.mask()
        c.poly(inner, [(mx + (x - mx) * 0.66, my + (y - my) * 0.66) for x, y in pts])
        paint(img, inner, GLASS[1])
        gl = c.mask()
        c.line(gl, [pts[0], pts[1]], 1)
        paint(img, gl, (226, 248, 254))


def _grain(c, img):
    for pts in (
        [(10.6, 42.0), (22.0, 41.4), (33.0, 42.2), (41.0, 41.6)],
        [(11.2, 44.0), (22.4, 43.4), (33.8, 44.2)],
        [(13.4, 8.0), (13.8, 22.0), (13.4, 36.0)],
        [(38.6, 7.6), (39.0, 22.0), (38.6, 36.4)],
        [(5.2, 13.0), (6.0, 24.0), (5.6, 34.0)],
    ):
        m = c.mask()
        c.line(m, pts, 1)
        paint(img, m, WOOD[2])


def frames(K):
    return [
        ("walk", _walk(_mirror, 8, K, "waddle")),
        ("attack", _attack(_mirror, 6, K)),
        ("hurt", _hurt(_mirror, 3, K)),
        ("death", _death(_mirror, 8, K, OLD_W, OLD_H, BLOOD, BLOOD_D, 15)),
    ]
