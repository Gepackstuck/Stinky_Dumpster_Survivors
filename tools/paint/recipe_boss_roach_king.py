"""Король тараканов: качок-таракан во весь рост, лакированный панцирь, золотой
чемпионский пояс, корона, вздутые вены, кубики на брюшных пластинах, ведро
протеина из помойки в руке, яйцевой мешок за спиной. Ряды как у босса."""
import math
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_BOSS
import recipe_enemies

import boss_anim

OLD_W = 112
OLD_H = 120
FOOT = 114
ACTS = ["attack", "act2", "act3", "act4"]
PAD = 14

SHELL = ramp3((208, 142, 70), (152, 88, 32), (72, 40, 12))
CHITIN = ramp3((234, 182, 124), (188, 126, 74), (112, 66, 32))
DARK = ramp3((130, 80, 46), (84, 46, 22), (34, 16, 8))
GOLD = ramp3((255, 226, 96), (222, 164, 34), (136, 90, 10))
EGG = ramp3((252, 240, 214), (224, 202, 166), (152, 126, 96))
TUB = ramp3((250, 124, 76), (200, 68, 34), (110, 28, 14))
METAL = ramp3((200, 204, 218), (144, 148, 168), (78, 80, 100))
EYE = ramp3((240, 98, 62), (172, 46, 44), (78, 16, 28))
TOOTH = (248, 232, 180)
DROOL = (186, 242, 124)
GLOSS = (255, 224, 164)
JEWEL_R = (248, 66, 58)
JEWEL_B = (74, 142, 246)

PACKS = ((49.6, 70), (62.4, 70), (49.6, 77.4), (62.4, 77.4), (49.6, 84.6), (62.4, 84.6))


def _elytra(c, img, e1, e2):
    for m, cx in ((e1, 40), (e2, 72)):
        for i in range(3):
            g = c.mask()
            c.line(g, [(cx - 6 + i * 4, 46 + i), (cx - 8 + i * 4.6, 68), (cx - 5 + i * 3.4, 84 - i)], 1)
            paint(img, inter(g, m), DARK[2])
        rim = c.mask()
        c.line(rim, [(cx - 9, 48), (cx - 11, 66), (cx - 7, 82)], 1)
        paint(img, inter(rim, m), DARK[0])
        gleam = c.mask()
        c.blob(gleam, cx - 5, 54, 2.4, 7, 701 + cx, 0.4, 10)
        paint(img, inter(gleam, m), (196, 148, 96))
    seam = c.mask()
    c.line(seam, [(56, 44), (56, 66), (56, 90)], 1)
    paint(img, seam, DARK[2])


def _abs(c, img, packs):
    for i, (px, py) in enumerate(PACKS):
        m = packs[i]
        hi = c.mask()
        c.blob(hi, px - 1.4, py - 1.6, 3.6, 2.4, 710 + i, 0.3, 10)
        paint(img, inter(hi, m), CHITIN[0])
        mid = c.mask()
        c.line(mid, [(px - 5, py + 1.2), (px + 5, py + 1.2)], 1)
        paint(img, inter(mid, m), CHITIN[2])
        dot = c.mask()
        c.blob(dot, px + 1.6, py + 2.6, 1.2, 1.0, 720 + i, 0.3, 6)
        paint(img, inter(dot, m), (150, 90, 50))
    for i in range(2):
        y = 73.6 + i * 7.4
        fur = c.mask()
        c.line(fur, [(44, y), (56, y + 1.2), (68, y)], 1)
        paint(img, fur, CHITIN[2])


def _veins(c, img, arms):
    for m, side in arms:
        for i in range(3):
            v = c.mask()
            base = 30 if side < 0 else 82
            c.line(v, [(base + side * i * 2, 50 + i * 4), (base + side * (5 + i * 2), 55 + i * 4), (base + side * (3 + i * 2), 60 + i * 4)], 1)
            paint(img, inter(v, m), (176, 60, 132))
        for i in range(2):
            v2 = c.mask()
            base = 26 if side < 0 else 86
            c.line(v2, [(base, 58 + i * 6), (base + side * 5, 61 + i * 6)], 1)
            paint(img, inter(v2, m), (120, 40, 108))


def _scars(c, img, shoulders):
    for sx, sy in ((40, 46), (68, 58)):
        cut = c.mask()
        c.line(cut, [(sx - 5, sy), (sx + 3, sy + 4), (sx + 6, sy + 1)], 1)
        paint(img, inter(cut, shoulders), (72, 28, 16))
        for i in range(3):
            st = c.mask()
            c.line(st, [(sx - 4 + i * 3, sy - 2 + i * 1.2), (sx - 3 + i * 3, sy + 2 + i * 1.2)], 1)
            paint(img, inter(st, shoulders), (232, 214, 176))


def _gloss(c, img, head, chest, sh):
    for m, gx, gy, rx, ry in ((head, 49, 23, 3.2, 2.4), (chest, 40, 50, 4.4, 2.0), (sh, 56, 42, 7.0, 1.8), (chest, 70, 51, 2.6, 1.6)):
        g = c.mask()
        c.blob(g, gx, gy, rx, ry, 730 + gx + gy, 0.25, 10)
        paint(img, inter(g, m), GLOSS)
    for sx, sy in ((44, 60), (66, 66), (52, 38)):
        c.px(sx, sy, (255, 244, 214))


def _belt(c, img, belt, buckle):
    for i in range(3):
        x = 40 + i * 16
        plate = c.mask()
        c.blob(plate, x, 92, 6.4, 3.4, 740 + i, 0.3, 10)
        paint(img, inter(plate, belt), GOLD[1])
        hi = c.mask()
        c.line(hi, [(x - 5, 90.4), (x + 5, 90.2)], 1)
        paint(img, inter(hi, plate), GOLD[0])
    for i in range(4):
        x = 38 + i * 12
        c.px(x, 95.4, GOLD[2])
        c.px(x + 1, 95.4, GOLD[0])
    star = c.mask()
    pts = []
    for i in range(10):
        a = -math.pi / 2.0 + i * math.pi / 5.0
        rr = 4.6 if i % 2 == 0 else 2.0
        pts.append((56 + rr * math.cos(a), 92 + rr * 0.82 * math.sin(a)))
    c.poly(star, pts)
    paint(img, inter(star, buckle), GOLD[2])
    inner = c.mask()
    c.blob(inner, 56, 92, 3.0, 2.4, 750, 0.3, 8)
    paint(img, inter(inner, buckle), GLOSS)
    ring = c.mask()
    c.line(ring, [(48, 89), (56, 86.4), (64, 89)], 1)
    paint(img, inter(ring, buckle), GOLD[0])


def _crown(c, img, crown):
    band = c.mask()
    c.line(band, [(46, 16.6), (56, 17.2), (66, 16.6)], 1)
    paint(img, inter(band, crown), GOLD[2])
    for jx, jy, col in ((50, 16.2, JEWEL_R), (56, 16.8, JEWEL_B), (62, 16.2, JEWEL_R)):
        j = c.mask()
        c.blob(j, jx, jy, 1.5, 1.5, 760 + int(jx), 0.25, 6)
        paint(img, inter(j, crown), col)
        c.px(jx - 0.4, jy - 0.6, WHITE)


def _mandibles(c, img, mouth):
    spread = 1.6 + 3.4 * mouth
    for side in (-1, 1):
        mand = c.mask()
        c.line(mand, [(56 + side * 5.4, 39), (56 + side * (7.8 + spread), 43), (56 + side * (5.6 + spread), 47.6)], 2.6)
        paint(img, mand, SHELL[1])
        tip = c.mask()
        c.blob(tip, 56 + side * (5.6 + spread), 47.4, 1.8, 1.6, 770 + side, 0.3, 8)
        paint(img, tip, DARK[0])
    if mouth > 0.04:
        half = 4.6 + 2.2 * mouth
        hgt = 2.2 + 4.4 * mouth
        mth = c.mask()
        c.poly(mth, [(56 - half, 39.4), (56 + half, 39.4), (56 + half - 1.4, 39.4 + hgt), (56, 39.4 + hgt + 1.6), (56 - half + 1.4, 39.4 + hgt)])
        paint(img, mth, BLACK)
        gul = c.mask()
        c.blob(gul, 56, 39.4 + hgt - 1.2, half - 2.2, max(1.0, hgt * 0.32), 780, 0.4, 10)
        paint(img, inter(gul, mth), (196, 66, 96))
        for j in range(3):
            x = 56 - half + 2.2 + j * (2 * half - 4.4) / 2.0
            tooth = c.mask()
            c.poly(tooth, [(x - 1.1, 39.4 + 0.2), (x + 1.1, 39.4 + 0.2), (x, 39.4 + 2.2 + mouth)])
            paint(img, inter(tooth, mth), TOOTH)
    lip = c.mask()
    c.line(lip, [(49.4, 38.4), (56, 37.4), (62.6, 38.4)], 1)
    paint(img, lip, DARK[2])


def _drool(c, img, mouth):
    if mouth < 0.5:
        return
    d = c.mask()
    c.line(d, [(59, 45), (60.4, 50), (59.6, 53)], 1)
    c.blob(d, 59.6, 54, 1.4, 1.8, 790, 0.4, 8)
    c.line(d, [(52, 45.6), (51, 49)], 1)
    paint(img, d, DROOL)


def _eyes(c, img, squint):
    for ex, ey, er in ((47.4, 29, 5.6), (64.6, 28, 4.8)):
        ring = c.mask()
        c.blob(ring, ex, ey, er + 1.0, er + 0.8, 800 + int(ex), 0.25, 12)
        paint(img, ring, BLACK)
        ball = c.mask()
        c.blob(ball, ex, ey, er, er * 0.95, 810 + int(ex), 0.2, 12)
        paint(img, ball, EYE[1])
        for i in range(6):
            fx = ex - er + 1.2 + (i % 3) * (er * 0.66)
            fy = ey - er * 0.5 + (i // 3) * (er * 0.62)
            dot = c.mask()
            c.blob(dot, fx, fy, 1.1, 1.1, 820 + i + int(ex), 0.25, 6)
            paint(img, inter(dot, ball), EYE[2])
        shine = c.mask()
        c.blob(shine, ex - er * 0.36, ey - er * 0.42, er * 0.4, er * 0.32, 830 + int(ex), 0.3, 8)
        paint(img, inter(shine, ball), EYE[0])
        c.px(ex - er * 0.5, ey - er * 0.6, WHITE)
    milk = c.mask()
    c.blob(milk, 64.8, 28.2, 3.4, 3.0, 840, 0.3, 10)
    paint(img, milk, (236, 240, 244))
    vein = c.mask()
    c.line(vein, [(62.4, 26), (64.6, 29), (66.8, 26.6)], 1)
    c.line(vein, [(63.2, 30.6), (65.2, 28.8)], 1)
    paint(img, vein, (214, 86, 106))
    if squint:
        for ex, ey, er in ((47.4, 29, 5.2), (64.6, 28.2, 4.4)):
            lid = c.mask()
            c.line(lid, [(ex - er, ey + 1.2), (ex + er, ey - 1.2)], 2)
            paint(img, lid, BLACK)
        for ox, oy in ((52, 20.8), (56, 20.2), (60, 20.8)):
            c.px(ox, oy, BLACK)


def _egg(c, img, sac):
    for i in range(5):
        rib = c.mask()
        c.line(rib, [(20 + i * 3.2, 64 + i * 0.6), (19 + i * 3.4, 78), (21 + i * 3.2, 86 - i * 0.6)], 1)
        paint(img, inter(rib, sac), EGG[2])
        hi = c.mask()
        c.line(hi, [(21 + i * 3.2, 65), (20 + i * 3.4, 77)], 1)
        paint(img, inter(hi, sac), EGG[0])
    wet = c.mask()
    c.blob(wet, 26, 70, 2.6, 5.4, 850, 0.35, 10)
    paint(img, inter(wet, sac), (255, 250, 236))
    vein = c.mask()
    c.line(vein, [(22, 82), (27, 74), (30, 78), (33, 68)], 1)
    paint(img, inter(vein, sac), (198, 120, 138))
    for i in range(3):
        c.px(24 + i * 3, 76 + i * 2, (150, 120, 96))


def _tub(c, img, tub, lid, band, fy):
    lidl = c.mask()
    c.line(lidl, [(89, fy - 15.4), (105, fy - 15.6)], 2)
    paint(img, inter(lidl, lid), METAL[0])
    lid2 = c.mask()
    c.line(lid2, [(89, fy - 12.6), (105, fy - 12.8)], 1)
    paint(img, inter(lid2, tub), TUB[2])
    band_lab = c.mask()
    c.line(band_lab, [(89.4, fy - 6.4), (104.6, fy - 6.6)], 4)
    paint(img, inter(band_lab, band), (246, 238, 218))
    for i in range(3):
        stripe = c.mask()
        c.line(stripe, [(91 + i * 4.4, fy - 8.2), (91 + i * 4.4, fy - 4.6)], 1)
        paint(img, inter(stripe, band), TUB[1])
    rust = c.mask()
    for i in range(4):
        c.blob(rust, 90 + (i % 2) * 8 + (i // 2) * 3, fy + 2 + (i // 2) * 4, 1.8, 1.4, 860 + i, 0.4, 8)
    paint(img, inter(rust, tub), TUB[2])
    handle = c.mask()
    c.line(handle, [(88, fy - 12), (84, fy - 17)], 2)
    paint(img, handle, METAL[1])
    head = c.mask()
    c.blob(head, 83.4, fy - 18, 3.2, 2.6, 870, 0.35, 8)
    paint(img, head, METAL[1])
    scoop = c.mask()
    c.blob(scoop, 83.4, fy - 18.6, 2.0, 1.4, 871, 0.3, 8)
    paint(img, scoop, (238, 232, 216))
    shine = c.mask()
    c.line(shine, [(91, fy - 10), (92, fy - 2), (91.4, fy + 5)], 1)
    paint(img, inter(shine, tub), TUB[0])
    grip = c.mask()
    c.line(grip, [(90, fy - 13.8), (102, fy - 14)], 1)
    paint(img, inter(grip, tub), METAL[2])


def _flies(c, img):
    for fx, fy in ((88, 22), (108, 46), (34, 30)):
        c.px(fx, fy, BLACK)
        c.px(fx + 1, fy - 1, BLACK)
        c.px(fx - 1, fy - 1, (212, 212, 222))
        c.px(fx + 1, fy - 2, (212, 212, 222))


def _draw(k, legs=0, mouth=0, squint=False, arm=0):
    c = KCanvas(OLD_W, OLD_H, k)
    lo = 2 if legs else 0
    ro = 0 if legs else 2
    fy = 74 - arm * 3.2
    sway = 2 if legs else -2

    sac = c.mask()
    c.blob(sac, 28 + sway * 0.4, 74, 10, 13.5, 601, 0.6, 14)
    e1 = c.mask()
    c.blob(e1, 40, 64, 11, 20, 602, 0.5, 16)
    e2 = c.mask()
    c.blob(e2, 72, 64, 11, 20, 603, 0.5, 16)

    thigh_l = c.mask()
    c.blob(thigh_l, 44, 99 - lo, 11, 9, 604, 0.6, 12)
    thigh_r = c.mask()
    c.blob(thigh_r, 68, 99 - ro, 11, 9, 605, 0.6, 12)
    shin_l = c.mask()
    c.line(shin_l, [(41, 103 - lo), (38, 108 - lo), (37, 111 - lo)], 6)
    shin_r = c.mask()
    c.line(shin_r, [(71, 103 - ro), (74, 108 - ro), (75, 111 - ro)], 6)
    foot_l = c.mask()
    for i in range(3):
        c.line(foot_l, [(38 + i * 2, 108 - lo), (33 + i * 5, 112.6 - lo)], 1.6)
    foot_r = c.mask()
    for i in range(3):
        c.line(foot_r, [(74 - i * 2, 108 - ro), (79 - i * 5, 112.6 - ro)], 1.6)

    waist = c.mask()
    c.blob(waist, 56, 82, 15, 13, 606, 0.6, 16)
    sh = c.mask()
    c.blob(sh, 56, 52, 25, 13, 607, 0.6, 18)
    chest = c.mask()
    c.blob(chest, 56, 56, 19, 11, 608, 0.6, 16)
    packs = []
    for i, (px, py) in enumerate(PACKS):
        m = c.mask()
        c.blob(m, px, py, 5.6, 4.2, 609 + i, 0.3, 10)
        packs.append(m)

    arm_l = c.mask()
    c.line(arm_l, [(34, 54), (23, 58), (21, 46)], 8)
    bicep_l = c.mask()
    c.blob(bicep_l, 27, 54, 8, 7, 616, 0.4, 12)
    fist_l = c.mask()
    c.blob(fist_l, 20, 42, 7, 6.2, 617, 0.4, 10)
    arm_r = c.mask()
    c.line(arm_r, [(78, 54), (91, 62 - arm * 2), (95, fy)], 8)
    bicep_r = c.mask()
    c.blob(bicep_r, 85, 56 - arm * 0.6, 8, 7, 618, 0.4, 12)
    fist_r = c.mask()
    c.blob(fist_r, 95, fy, 7, 6.2, 619, 0.4, 10)

    head = c.mask()
    c.blob(head, 56, 30, 15, 13, 620, 0.5, 18)
    crown = c.mask()
    c.poly(crown, [(46, 18), (46, 12.6), (49.4, 16), (52.6, 10), (56, 14.6), (59.4, 10), (62.6, 16), (66, 12.6), (66, 18)])
    ant_l = c.mask()
    c.line(ant_l, [(47, 19), (38 + sway, 18), (30 + sway, 15), (24 + sway, 14)], 2)
    ant_r = c.mask()
    c.line(ant_r, [(65, 19), (74 + sway, 18), (82 + sway, 15), (88 + sway, 14)], 2)

    belt = c.mask()
    c.rect(belt, 36, 89, 76, 96)
    buckle = c.mask()
    c.blob(buckle, 56, 92.2, 8.4, 5.8, 621, 0.25, 12)

    tub = c.mask()
    c.blob(tub, 97, fy - 8, 9, 10, 622, 0.3, 16)
    lid = c.mask()
    c.blob(lid, 97, fy - 16.6, 9.2, 3.4, 623, 0.25, 14)
    band = c.mask()
    c.rect(band, 88, fy - 11, 106, fy - 3)

    parts = [
        (sac, EGG),
        (e1, DARK),
        (e2, DARK),
        (thigh_l, SHELL),
        (thigh_r, SHELL),
        (shin_l, DARK),
        (shin_r, DARK),
        (foot_l, DARK),
        (foot_r, DARK),
        (waist, CHITIN),
        (sh, SHELL),
        (chest, CHITIN),
    ]
    parts += [(packs[i], SHELL) for i in range(len(PACKS))]
    parts += [
        (arm_l, CHITIN),
        (bicep_l, CHITIN),
        (fist_l, CHITIN),
        (arm_r, CHITIN),
        (bicep_r, CHITIN),
        (fist_r, CHITIN),
        (head, SHELL),
        (crown, GOLD),
        (ant_l, DARK),
        (ant_r, DARK),
        (belt, GOLD),
        (buckle, GOLD),
        (tub, TUB),
        (lid, METAL),
        (band, TUB),
    ]
    sil = union(sac, e1, e2, thigh_l, thigh_r, shin_l, shin_r, foot_l, foot_r, waist, sh, chest, arm_l, bicep_l, fist_l, arm_r, bicep_r, fist_r, head, crown, ant_l, ant_r, belt, buckle, tub, lid, band, *packs)
    eyes = [(52, 20.8, 1.6, 1, 0, 0), (56, 20.2, 1.8, 1, 0, 0), (60, 20.8, 1.5, 1, 0, 0)]
    img = render(c, sil, parts, RIM_BOSS, eyes, [], random.Random(637), SHELL[1])

    _elytra(c, img, e1, e2)
    _abs(c, img, packs)
    _gloss(c, img, head, chest, sh)
    _veins(c, img, ((arm_l, -1), (bicep_l, -1), (arm_r, 1), (bicep_r, 1)))
    _scars(c, img, sh)
    _belt(c, img, belt, buckle)
    _crown(c, img, crown)
    _eyes(c, img, squint)
    _mandibles(c, img, mouth)
    _drool(c, img, mouth)
    _egg(c, img, sac)
    _tub(c, img, tub, lid, band, fy)
    _flies(c, img)
    return img


def _padded_draw(k, legs=0, mouth=0, squint=False, arm=0):
    raw = _draw(k, legs, mouth, squint, arm)
    out = Image.new("RGBA", (raw.width + 2 * PAD, raw.height + 2 * PAD), (0, 0, 0, 0))
    out.alpha_composite(raw, (PAD, PAD))
    return out


def _harness_pads():
    probe = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    return recipe_enemies._xform(probe, 1.0, 1.0, 0.0, 0, 0, (4.0, 4.0)).width > 8


def frames(K):
    if _harness_pads():
        return boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, SHELL[1], SHELL[2], ACTS, round(0.35 * OLD_W))
    off = 2.0 * PAD / K
    return boss_anim.rows(_padded_draw, K, OLD_W + off, OLD_H + off, FOOT + PAD / K, SHELL[1], SHELL[2], ACTS, round(0.35 * OLD_W + PAD / K))
