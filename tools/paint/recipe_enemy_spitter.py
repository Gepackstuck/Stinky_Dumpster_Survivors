import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 48
OLD_H = 44
FOOT = 32


def _spitter(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 24
    body = c.mask()
    c.blob(body, cx, 20, 12, 11, 401, 0.7, 18)
    belly = c.mask()
    c.blob(belly, cx, 24, 9, 7, 402, 0.6, 14)
    cheek_l = c.mask()
    c.blob(cheek_l, cx - 10, 22, 8, 7, 403, 0.5, 16)
    cheek_r = c.mask()
    c.blob(cheek_r, cx + 10, 22, 8, 7, 404, 0.5, 16)
    bump_l = c.mask()
    c.blob(bump_l, cx - 7, 11, 4.6, 4.2, 405, 0.4, 12)
    bump_r = c.mask()
    c.blob(bump_r, cx + 7, 10, 4, 3.6, 406, 0.4, 12)
    lgs = c.mask()
    for j, (x0, y0, x1, y1) in enumerate(((13, 27, 8, 31), (19, 30, 17, 32), (35, 27, 40, 31), (29, 30, 31, 32))):
        wob = 1 if (legs + j) % 2 else 0
        c.line(lgs, [(x0, y0), (x1 - 1 + wob, y1 - 1), (x1 + wob, y1)], 1)
    feet = c.mask()
    c.rect(feet, 7, 31, 10, 32)
    c.rect(feet, 16, 31, 18, 32)
    c.rect(feet, 38, 31, 41, 32)
    c.rect(feet, 30, 31, 32, 32)
    pore = c.mask()
    for j, (px0, py0) in enumerate(((14, 15), (33, 14), (18, 25), (31, 27), (12, 22), (36, 21))):
        c.blob(pore, px0, py0, 1.6, 1.6, 407 + j, 0.4, 8)
    skin = ramp3((194, 216, 122), (140, 172, 74), (76, 102, 40))
    acid = ramp3((232, 255, 142), (178, 238, 70), (104, 162, 34))
    bellyr = ramp3((228, 232, 152), (192, 200, 118), (128, 140, 66))
    claw = ramp3((208, 196, 160), (156, 142, 108), (86, 74, 52))
    parts = [(body, skin), (belly, bellyr), (cheek_l, acid), (cheek_r, acid), (bump_l, skin), (bump_r, skin), (lgs, skin), (feet, claw), (pore, skin)]
    sil = union(body, belly, cheek_l, cheek_r, bump_l, bump_r, lgs, feet, pore)
    eyes = [(cx - 7, 11, 2.6, 2, 0, -1), (cx + 7, 10, 2.1, 1.5, 0, -1)]
    img = render(c, sil, parts, RIM_ENEMY, eyes, [], random.Random(402), skin[1])
    for j, (px0, py0) in enumerate(((14, 15), (33, 14), (18, 25), (31, 27), (12, 22), (36, 21))):
        pus = c.mask()
        c.blob(pus, px0, py0, 0.9, 0.9, 407 + j, 0.3, 6)
        paint(img, pus, (248, 230, 108))
    for j, (sx0, sy0, sr) in enumerate(((15, 19, 2.4), (32, 25, 2.0), (22, 28, 1.8))):
        sore = c.mask()
        c.blob(sore, sx0, sy0, sr, sr * 0.8, 413 + j, 0.5, 8)
        paint(img, sore, (152, 28, 62))
        core = c.mask()
        c.blob(core, sx0, sy0, sr * 0.45, sr * 0.35, 416 + j, 0.3, 6)
        paint(img, core, (250, 232, 112))
    mh = 2.0 + 2.2 * mouth
    mw = 2.6 + 1.8 * mouth
    pucker = c.mask()
    c.blob(pucker, cx, 26, mw + 1.3, mh + 1.1, 419, 0.3, 12)
    paint(img, pucker, skin[2])
    mth = c.mask()
    c.blob(mth, cx, 26, mw, mh, 419, 0.3, 12)
    paint(img, mth, (44, 70, 16))
    if mouth:
        gul = c.mask()
        c.blob(gul, cx, 26 + mh * 0.2, mw * 0.55, mh * 0.55, 420, 0.3, 8)
        paint(img, gul, (228, 255, 140))
    for j, (dx0, dy0) in enumerate(((cx - 6, 29), (cx + 5, 29))):
        drip = c.mask()
        c.line(drip, [(dx0, dy0), (dx0 + (1 if j else -1), dy0 + 4 + mouth * 2)], 2)
        paint(img, drip, acid[1])
        drop = c.mask()
        c.blob(drop, dx0 + (1 if j else -1), dy0 + 5 + mouth * 2, 1.2, 1.4, 421 + j, 0.3, 6)
        paint(img, drop, acid[0])
        burn = c.mask()
        c.blob(burn, dx0 + (1 if j else -1), dy0 + 6 + mouth * 2, 1.9, 1.7, 423 + j, 0.4, 8)
        paint(img, burn, (54, 34, 18))
    pool = c.mask()
    c.blob(pool, cx, 34, 9, 2.4, 425, 0.6, 14)
    paint(img, pool, acid[1])
    sheen = c.mask()
    c.blob(sheen, cx - 3, 33.6, 4, 1.2, 426, 0.4, 10)
    paint(img, sheen, acid[0])
    if squint:
        for ex, ey in ((cx - 7, 11), (cx + 7, 10)):
            lid = c.mask()
            c.line(lid, [(ex - 2.6, ey + 0.4), (ex + 2.6, ey)], 1)
            paint(img, lid, (46, 56, 20))
    return img


def spitter_rows(k):
    color = (140, 172, 74)
    dark = (76, 102, 40)
    return [("walk", _walk(_spitter, 8, k, "hop")), ("attack", _attack(_spitter, 6, k)), ("hurt", _hurt(_spitter, 3, k)), ("death", _death(_spitter, 8, k, OLD_W, OLD_H, color, dark, 16))]


def frames(K):
    return spitter_rows(K)
