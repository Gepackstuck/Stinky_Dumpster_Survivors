"""Mega Hamster: giant enraged hamster grown on rotten shawarma, cheeks stuffed with garbage and
bones, kebab skewer through the ear, greasy fur with bald patches, cracked belly leaking slime
and microbes. Canvas 112x104, feet on FOOT=98."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import boss_anim
from gen_art import BLACK, WHITE, blob, dilate4, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_BOSS

OLD_W = 112
OLD_H = 104
FOOT = 98
ACTS = ["attack", "act2", "act3", "act4"]

FUR = ramp3((252, 172, 76), (216, 122, 40), (122, 56, 16))
BELLY = ramp3((252, 226, 164), (228, 188, 118), (156, 112, 58))
PAW = ramp3((252, 168, 172), (214, 110, 126), (132, 48, 66))
MAW = ramp3((138, 24, 36), (86, 10, 22), (38, 4, 10))
TEETH = (250, 236, 170)
BONE = (238, 228, 204)
EYE = (240, 34, 40)
PALE = (236, 242, 236)
METAL = (208, 212, 222)
RUST = (166, 96, 44)
SLIME = (144, 226, 94)
GREASE = (110, 62, 24)
BALD = (232, 158, 132)


def _paw(c, cx, cy, rx, ry, seed, flip=1):
    m = c.mask()
    c.blob(m, cx, cy, rx, ry, seed, 0.4, 12)
    for j in range(3):
        c.line(m, [(cx + flip * (j - 1) * rx * 0.45, cy - ry * 0.4), (cx + flip * (j - 1) * rx * 0.55, cy + ry * 0.8)], 1.2)
    return m


def _microbe(c, x, y, seed):
    body = c.mask()
    c.blob(body, x, y, 2.1, 1.8, seed, 0.5, 8)
    c.line(body, [(x - 1.6, y + 1.4), (x - 3.0, y + 3.0)], 1)
    c.line(body, [(x, y + 1.6), (x + 0.4, y + 3.4)], 1)
    c.line(body, [(x + 1.6, y + 1.2), (x + 3.0, y + 2.6)], 1)
    return body


def _draw(k, legs=0, mouth=0, squint=False, arm=0):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 56.0
    foot_l = c.mask()
    c.blob(foot_l, 38.0, 94.5 - 1.5 * legs, 10.0, 3.5, 601, 0.4, 12)
    foot_r = c.mask()
    c.blob(foot_r, 74.0, 94.5 - 1.5 * (1 - legs), 10.0, 3.5, 602, 0.4, 12)
    shin_l = c.mask()
    c.rect(shin_l, 31.0, 87.0, 45.0, 95.0 - 1.5 * legs)
    shin_r = c.mask()
    c.rect(shin_r, 67.0, 87.0, 81.0, 95.0 - 1.5 * (1 - legs))
    body = c.mask()
    c.blob(body, cx, 62.0, 43.0, 30.0, 603, 0.95, 26)
    chest = c.mask()
    c.blob(chest, cx, 46.0, 38.0, 24.0, 604, 0.85, 24)
    head = c.mask()
    c.blob(head, cx, 40.0, 29.0, 22.0, 605, 0.8, 22)
    ear_l = c.mask()
    c.blob(ear_l, 25.0, 22.0 + 2.0 * legs, 9.0, 9.0, 606, 0.7, 14)
    ear_r = c.mask()
    c.blob(ear_r, 87.0, 20.0 + 2.0 * (1 - legs), 8.5, 8.5, 607, 0.7, 14)
    ear_in_l = c.mask()
    c.blob(ear_in_l, 25.0, 22.0 + 2.0 * legs, 5.0, 5.0, 608, 0.4, 10)
    ear_in_r = c.mask()
    c.blob(ear_in_r, 87.0, 20.0 + 2.0 * (1 - legs), 4.6, 4.6, 609, 0.4, 10)
    cheek_l = c.mask()
    c.blob(cheek_l, 26.0 + 1.5 * legs, 55.0, 13.0, 12.0, 610, 0.6, 18)
    cheek_r = c.mask()
    c.blob(cheek_r, 86.0 - 1.5 * (1 - legs), 53.0, 14.0, 12.0, 611, 0.6, 18)
    belly = c.mask()
    c.blob(belly, cx, 76.0, 25.0, 16.0, 612, 0.7, 22)
    arm_l = c.mask()
    c.line(arm_l, [(24.0, 62.0), (19.0, 72.0), (17.0, 77.0)], 7.5)
    paw_l = _paw(c, 17.0, 79.0, 6.5, 5.5, 613, -1)
    maw = c.mask()
    top = 50.0
    lip = 4.0 + 11.0 * mouth
    c.poly(maw, [(cx - 15.0, top), (cx + 15.0, top), (cx + 11.0, top + lip), (cx - 11.0, top + lip)])
    tongue = c.mask()
    c.blob(tongue, cx, top + lip - 1.2, 6.0 + 2.0 * mouth, 1.4 + 1.6 * mouth, 615, 0.3, 10)
    nose = c.mask()
    c.blob(nose, cx, 46.5, 4.6, 3.2, 616, 0.3, 10)
    brow_l = c.mask()
    c.poly(brow_l, [(32.0, 31.0), (49.0, 33.0), (49.0, 36.0), (33.0, 35.0)])
    brow_r = c.mask()
    c.poly(brow_r, [(63.0, 33.0), (79.0, 30.0), (79.0, 34.0), (63.0, 36.0)])
    tufts = c.mask()
    for j, (bx, by, tx, ty) in enumerate(((15.0, 52.0, 9.5, 49.0), (13.0, 62.0, 7.5, 61.0),
                                          (15.0, 72.0, 9.0, 75.0), (20.0, 82.0, 15.0, 87.0),
                                          (97.0, 50.0, 102.5, 47.0), (99.0, 60.0, 104.0, 59.0),
                                          (97.5, 70.0, 103.0, 73.0), (92.0, 80.0, 97.0, 85.0),
                                          (36.0, 22.0, 34.0, 15.0), (56.0, 19.0, 56.0, 11.0),
                                          (76.0, 22.0, 78.0, 15.0))):
        w = 3.0
        c.poly(tufts, [(bx - w, by), (tx, ty), (bx + w, by)])
    parts = [
        (foot_l, PAW),
        (foot_r, PAW),
        (shin_l, FUR),
        (shin_r, FUR),
        (body, FUR),
        (chest, FUR),
        (head, FUR),
        (ear_l, FUR),
        (ear_r, FUR),
        (ear_in_l, PAW),
        (ear_in_r, PAW),
        (cheek_l, FUR),
        (cheek_r, FUR),
        (belly, BELLY),
        (arm_l, FUR),
        (paw_l, PAW),
        (maw, MAW),
        (tongue, PAW),
        (brow_l, FUR),
        (brow_r, FUR),
        (tufts, FUR),
    ]
    sil = union(foot_l, foot_r, shin_l, shin_r, body, chest, head, ear_l, ear_r, ear_in_l, ear_in_r,
                cheek_l, cheek_r, belly, arm_l, paw_l, maw, tongue, brow_l, brow_r, tufts)
    eyes = [(40.0, 40.0, 7.5, 2, 1, 0), (72.0, 38.0, 5.5, 2, -1, 0), (29.0, 47.0, 3.6, 1, 1, 1)]
    img = render(c, sil, parts, RIM_BOSS, eyes, [(nose, PAW[1])], random.Random(7001), FUR[1])
    for nx in (-1.6, 1.6):
        nostril = c.mask()
        c.blob(nostril, cx + nx, 47.6, 1.0, 0.9, 617, 0.2, 6)
        paint(img, nostril, (132, 40, 60))
    _face(c, img, cx, top, lip, mouth, squint)
    _arm(c, img, arm)
    _skewer(c, img)
    _ears(c, img, legs)
    _garbage(c, img, legs)
    _fur_rot(c, img)
    _belly_crack(c, img)
    _drool(c, img, mouth)
    _flies(c, img, legs)
    return img


def _face(c, img, cx, top, lip, mouth, squint):
    for ex, ey, r, d in ((40.0, 40.0, 7.5, 1), (72.0, 38.0, 5.5, -1), (29.0, 47.0, 3.6, 1)):
        iris = c.mask()
        c.blob(iris, ex, ey, r * 0.84, r * 0.84, 620 + int(r), 0.2, 12)
        paint(img, iris, EYE)
        pupil = c.mask()
        c.rect(pupil, ex - 1.2, ey - r * 0.75, ex + 1.2, ey + r * 0.75)
        paint(img, pupil, (14, 2, 6))
        glint = c.mask()
        c.blob(glint, ex - r * 0.4, ey - r * 0.5, 1.4, 1.2, 630 + int(r), 0.2, 6)
        paint(img, glint, WHITE)
        if d < 0:
            film = c.mask()
            c.blob(film, ex - 0.6, ey - 1.4, r * 0.7, r * 0.55, 640, 0.5, 10)
            paint(img, film, PALE)
            vein = c.mask()
            c.line(vein, [(ex - r * 0.6, ey - 1.0), (ex + r * 0.5, ey + 0.2)], 1)
            paint(img, inter(vein, film), (196, 96, 96))
        if squint:
            lid = c.mask()
            c.poly(lid, [(ex - r - 1.0, ey - r * 0.5), (ex + r + 1.0, ey - r * 0.6), (ex + r, ey + 1.6), (ex - r, ey + 1.6)])
            paint(img, lid, FUR[2])
            c.line(lid, [(ex - r - 1.0, ey - r * 0.5), (ex + r + 1.0, ey - r * 0.6)], 1)
            paint(img, lid, BLACK)
    scar = c.mask()
    c.line(scar, [(33.0, 31.0), (40.0, 38.0), (48.0, 45.0)], 1.4)
    paint(img, scar, (190, 62, 60))
    for j in range(4):
        st = c.mask()
        x = 35.0 + j * 3.4
        y = 32.8 + j * 3.2
        c.line(st, [(x - 1.4, y + 1.4), (x + 1.4, y - 1.4)], 1)
        paint(img, st, PALE)
    teeth = c.mask()
    h = min(7.0, 4.0 + 6.0 * mouth)
    c.poly(teeth, [(cx - 5.0, top), (cx - 1.2, top), (cx - 1.6, top + h), (cx - 4.6, top + h - 0.6)])
    c.poly(teeth, [(cx + 1.2, top), (cx + 5.0, top), (cx + 4.6, top + h - 0.6), (cx + 1.6, top + h)])
    c.poly(teeth, [(cx - 9.0, top + 1.0), (cx - 6.6, top + 1.0), (cx - 7.4, top + 4.4 * mouth + 1.0)])
    c.poly(teeth, [(cx + 6.6, top + 1.0), (cx + 9.0, top + 1.0), (cx + 7.4, top + 4.4 * mouth + 1.0)])
    paint(img, teeth, TEETH)
    if mouth > 0.35:
        fang = c.mask()
        c.poly(fang, [(cx - 8.0, top + lip), (cx - 5.4, top + lip), (cx - 6.8, top + lip - 2.6)])
        c.poly(fang, [(cx + 5.4, top + lip), (cx + 8.0, top + lip), (cx + 6.8, top + lip - 2.6)])
        paint(img, fang, TEETH)


def _arm(c, img, arm):
    limb = c.mask()
    c.line(limb, [(90.0, 65.0), (88.5, 66.0 - 0.5 * arm), (86.0, 60.0 - 0.9 * arm), (83.0, 56.0 - 1.0 * arm)], 7.0)
    paw = c.mask()
    c.blob(paw, 83.0, 55.4 - 1.0 * arm, 6.2, 5.6, 618, 0.4, 12)
    limb = union(limb, paw)
    paint(img, union(dilate4(limb), dilate4(dilate4(limb))), BLACK)
    paint(img, limb, FUR[1])
    paint(img, paw, PAW[1])
    hi = c.mask()
    c.line(hi, [(88.5, 62.0), (86.6, 57.0 - 0.9 * arm), (83.6, 53.0 - 1.0 * arm)], 2.2)
    paint(img, inter(hi, limb), FUR[0])
    for j in range(3):
        fing = c.mask()
        c.line(fing, [(80.4 + j * 2.4, 52.0 - 1.0 * arm), (79.8 + j * 2.6, 49.0 - 1.0 * arm)], 1.4)
        paint(img, inter(fing, paw), PAW[2])
    thumb = c.mask()
    c.blob(thumb, 87.6, 54.0 - 1.0 * arm, 2.0, 2.6, 619, 0.4, 8)
    paint(img, thumb, PAW[1])
    wrist = c.mask()
    c.line(wrist, [(80.5, 57.5 - 1.0 * arm), (86.0, 59.5 - 1.0 * arm)], 1)
    paint(img, wrist, FUR[2])


def _ears(c, img, legs):
    for ex, ey, r, s in ((25.0, 22.0 + 2.0 * legs, 9.0, 1), (87.0, 20.0 + 2.0 * (1 - legs), 8.5, -1)):
        notch = c.mask()
        c.poly(notch, [(ex - 1.4, ey - r), (ex + 1.8, ey - r), (ex + 0.4, ey - r * 0.42)])
        paint(img, notch, FUR[2])
        bol = c.mask()
        c.blob(bol, ex + s * 1.2, ey + 2.4, 1.6, 1.4, 650 + int(r), 0.3, 8)
        paint(img, bol, (206, 120, 70))
    blood = c.mask()
    c.line(blood, [(86.0, 24.0 + 2.0 * (1 - legs)), (85.0, 30.0), (86.5, 35.0)], 1)
    paint(img, blood, (172, 18, 34))
    drip = c.mask()
    c.blob(drip, 86.5, 36.0, 1.6, 1.8, 660, 0.3, 8)
    paint(img, drip, (172, 18, 34))


def _skewer(c, img):
    shaft = c.mask()
    c.line(shaft, [(73.0, 33.0), (101.0, 12.0)], 3.0)
    paint(img, shaft, (78, 62, 30))
    rod = c.mask()
    c.line(rod, [(73.5, 32.4), (100.4, 12.2)], 1.6)
    paint(img, rod, METAL)
    shine = c.mask()
    c.line(shine, [(76.5, 30.6), (98.0, 14.6)], 1)
    paint(img, shine, WHITE)
    for j, (mx, my) in enumerate(((94.0, 17.8), (99.0, 13.2))):
        meat = c.mask()
        c.blob(meat, mx, my, 4.2 - j, 3.2 - j * 0.6, 670 + j, 0.7, 10)
        paint(img, meat, RUST)
        char = c.mask()
        c.blob(char, mx - 0.8, my - 0.6, 2.3 - j * 0.6, 1.5 - j * 0.4, 672 + j, 0.4, 8)
        paint(img, char, (62, 30, 12))
    fat = c.mask()
    c.line(fat, [(95.0, 20.6), (95.0, 24.0)], 1)
    paint(img, fat, (240, 214, 132))
    drip = c.mask()
    c.blob(drip, 95.0, 25.2, 1.2, 1.6, 680, 0.3, 8)
    paint(img, drip, (240, 214, 132))


def _garbage(c, img, legs):
    skew = c.mask()
    c.line(skew, [(10.0, 64.0), (25.0, 59.0)], 2.2)
    paint(img, skew, BONE)
    for j, (bx, by) in enumerate(((8.8, 65.2), (26.2, 58.0))):
        k1 = c.mask()
        c.blob(k1, bx, by, 2.0, 2.0, 690 + j, 0.3, 8)
        paint(img, k1, BONE)
        k2 = c.mask()
        c.blob(k2, bx + 0.8, by + 1.8, 1.7, 1.7, 692 + j, 0.3, 8)
        paint(img, k2, (218, 206, 178))
    can = c.mask()
    c.poly(can, [(93.0, 64.0 + 1.5 * (1 - legs)), (101.0, 62.0 + 1.5 * (1 - legs)), (102.0, 70.0 + 1.5 * (1 - legs)), (94.0, 72.0 + 1.5 * (1 - legs))])
    paint(img, can, METAL)
    band = c.mask()
    c.line(band, [(93.6, 67.4 + 1.5 * (1 - legs)), (101.4, 65.6 + 1.5 * (1 - legs))], 1.4)
    paint(img, band, (188, 60, 52))
    hole = c.mask()
    c.blob(hole, 98.0, 68.6 + 1.5 * (1 - legs), 1.4, 1.2, 694, 0.4, 8)
    paint(img, hole, (40, 20, 14))
    apple = c.mask()
    c.blob(apple, 14.0, 54.0, 4.0, 4.4, 695, 0.5, 10)
    paint(img, apple, (218, 74, 62))
    core = c.mask()
    c.blob(core, 14.0, 53.0, 1.6, 2.6, 696, 0.4, 8)
    paint(img, core, (250, 236, 212))
    stem = c.mask()
    c.line(stem, [(14.0, 50.0), (15.6, 47.0)], 1.2)
    paint(img, stem, (92, 60, 34))


def _fur_rot(c, img):
    for j, (bx, by, br) in enumerate(((23.0, 32.0, 5.0), (85.0, 32.0, 4.4), (76.0, 62.0, 3.4), (20.0, 70.0, 3.2))):
        patch = c.mask()
        c.blob(patch, bx, by, br, br * 0.8, 700 + j, 0.9, 12)
        paint(img, patch, BALD)
        riml = c.mask()
        c.line(riml, [(bx - br, by - br * 0.4), (bx - br * 0.2, by - br * 0.9), (bx + br * 0.8, by - br * 0.5)], 1)
        paint(img, riml, (150, 78, 60))
        for q in range(2):
            p = c.mask()
            c.blob(p, bx - br * 0.3 + q * br * 0.7, by + br * 0.2, 0.9, 0.9, 720 + j * 2 + q, 0.3, 6)
            paint(img, p, (196, 108, 88))
    for j in range(9):
        gx = 16.0 + (j * 11.3) % 78.0
        gy = 34.0 + (j * 17.7) % 52.0
        st = c.mask()
        c.blob(st, gx, gy, 3.4 + (j % 3), 1.6, 740 + j, 0.6, 8)
        paint(img, st, GREASE)


def _belly_crack(c, img):
    flesh = c.mask()
    c.line(flesh, [(40.0, 89.0), (45.0, 82.0), (41.0, 75.0), (48.0, 69.0)], 3.4)
    c.line(flesh, [(45.0, 82.0), (53.0, 79.0)], 2.2)
    c.line(flesh, [(41.0, 75.0), (35.0, 72.0)], 2.0)
    paint(img, flesh, (196, 40, 46))
    crack = c.mask()
    c.line(crack, [(40.0, 89.0), (45.0, 82.0), (41.0, 75.0), (48.0, 69.0)], 1.6)
    c.line(crack, [(45.0, 82.0), (53.0, 79.0)], 1)
    c.line(crack, [(41.0, 75.0), (35.0, 72.0)], 1)
    paint(img, crack, (86, 12, 18))
    slime = c.mask()
    c.line(slime, [(40.8, 88.0), (45.8, 81.6), (41.8, 74.8)], 1)
    paint(img, slime, SLIME)
    for j, (mx, my) in enumerate(((38.0, 89.0), (47.0, 87.0), (53.0, 81.0), (58.0, 70.0))):
        mb = _microbe(c, mx, my, 760 + j)
        paint(img, mb, SLIME)
        eye = c.mask()
        c.rect(eye, mx + 0.6, my - 0.8, mx + 1.4, my)
        paint(img, eye, BLACK)
    goo = c.mask()
    c.blob(goo, 51.0, 89.0, 3.0, 1.6, 770, 0.6, 10)
    paint(img, goo, (168, 240, 120))
    drip = c.mask()
    c.line(drip, [(46.0, 86.0), (46.6, 90.0)], 1)
    paint(img, drip, SLIME)


def _drool(c, img, mouth):
    dy = 50.0 + 4.0 + 11.0 * mouth + 1.0
    for j, dx in enumerate((-9.0, 9.0)):
        drop = c.mask()
        c.line(drop, [(56.0 + dx, dy), (56.0 + dx * 1.2, dy + 4.0 + 3.0 * mouth)], 1)
        paint(img, drop, (208, 226, 240))
        tip = c.mask()
        c.blob(tip, 56.0 + dx * 1.2, dy + 5.0 + 3.0 * mouth, 1.4, 1.8, 780 + j, 0.4, 8)
        paint(img, tip, (200, 222, 236))


def _flies(c, img, legs):
    for j, (fx, fy) in enumerate(((11.0, 38.0), (100.0, 44.0 + 1.5 * legs), (64.0, 17.0))):
        body = c.mask()
        c.blob(body, fx, fy, 1.2, 0.9, 790 + j, 0.3, 6)
        paint(img, body, (26, 20, 24))
        wing = c.mask()
        c.line(wing, [(fx - 1.0, fy - 1.0), (fx - 3.0, fy - 2.4)], 1)
        c.line(wing, [(fx + 1.0, fy - 1.0), (fx + 3.0, fy - 2.2)], 1)
        paint(img, wing, (216, 224, 232))


def frames(K):
    return boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, (206, 150, 52), (128, 70, 20), ACTS, 39)
