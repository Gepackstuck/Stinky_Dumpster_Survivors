"""Pigeon Papa: жирный голубь-мафиози в чёрном котелке, радужная фиолетово-
зелёная шея, монокль на золотой цепочке, сигара в клюве, развёрнутое крыло с
ножами вместо перьев, на брюхе привязаны бомбы из помёта, чешуйчатые лапы в
кольцах, красные безумные глаза.
Ряды: walk 12, attack/act2..act4 8, hurt 4, death 14."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import boss_anim
import recipe_enemies
from PIL import Image

from gen_art import BLACK, WHITE, minus, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_BOSS

OLD_W = 112
OLD_H = 124
FOOT = 118
ACTS = ["attack", "act2", "act3", "act4"]

GROUND = (226, 222, 206)
GROUND_DARK = (150, 146, 130)

BODY = ramp3((208, 214, 232), (150, 156, 190), (84, 86, 122))
LIGHT = ramp3((238, 240, 248), (184, 190, 214), (116, 120, 150))
NECK = ramp3((190, 124, 236), (128, 52, 180), (58, 18, 94))
HAT = ramp3((96, 96, 116), (52, 52, 70), (16, 16, 24))
FEATHER = ramp3((242, 244, 252), (198, 202, 216), (126, 130, 152))
PINK = ramp3((252, 182, 134), (212, 122, 68), (130, 58, 22))
BEK = ramp3((252, 198, 74), (212, 142, 34), (138, 74, 12))
GOLD = (247, 202, 62)
GOLD_D = (156, 106, 16)
STEEL = (152, 166, 192)
STEEL_D = (56, 62, 82)
POO = ramp3((250, 250, 244), (214, 212, 198), (150, 148, 134))
CIG = ramp3((180, 126, 68), (126, 80, 36), (68, 38, 12))
RED = (206, 26, 34)
IRED = (120, 232, 152)
SMOKE = (196, 198, 208)
MAW = (26, 8, 12)


def _neck_sheen(img, c):
    for j, (x0, x1, y) in enumerate([(44, 68, 49), (43, 67, 54), (45, 66, 59), (47, 65, 64)]):
        band = c.mask()
        c.line(band, [(x0, y + 2), ((x0 + x1) / 2.0, y), (x1, y + 2)], 1)
        paint(img, band, IRED if j % 2 == 0 else (222, 150, 246))
    for j in range(3):
        spot = c.mask()
        c.blob(spot, 49 + j * 7, 57 + (j % 2) * 4, 1.8, 1.3, 700 + j, 0.3, 8)
        paint(img, spot, IRED)


def _monocle(img, c):
    ring = c.mask()
    c.blob(ring, 60, 42, 5.8, 5.8, 710, 0.2, 14)
    inner = c.mask()
    c.blob(inner, 60, 42, 3.9, 3.9, 711, 0.2, 14)
    paint(img, minus(ring, inner), GOLD)
    glint = c.mask()
    c.line(glint, [(56, 38), (57, 37)], 1)
    paint(img, glint, (255, 244, 190))
    chain = c.mask()
    c.line(chain, [(63, 47), (69, 56), (66, 64), (71, 72)], 1)
    paint(img, chain, GOLD_D)
    for j in range(4):
        link = c.mask()
        c.rect(link, 67 + j, 50 + j * 5, 68 + j, 51 + j * 5)
        paint(img, link, GOLD)


def _cigar(img, c, mouth):
    stick = c.mask()
    c.line(stick, [(73, 43 - mouth), (91, 35 - mouth)], 4)
    paint(img, stick, CIG[1])
    lit = c.mask()
    c.blob(lit, 91, 35 - mouth, 2.4, 2.2, 720, 0.3, 8)
    paint(img, lit, (255, 146, 40))
    glow = c.mask()
    c.blob(glow, 91, 35 - mouth, 1.2, 1.2, 721, 0.2, 8)
    paint(img, glow, (255, 236, 150))
    ash = c.mask()
    c.line(ash, [(87, 37 - mouth), (89, 36 - mouth)], 1)
    paint(img, ash, (120, 116, 112))
    for j, (x, y, r) in enumerate([(93, 28, 3.6), (97, 21, 3.0), (93, 14, 2.4)]):
        puff = c.mask()
        c.blob(puff, x, y - mouth, r, r, 722 + j, 0.5, 10)
        paint(img, puff, SMOKE)
        top = c.mask()
        c.blob(top, x - 1, y - r * 0.6 - mouth, r * 0.6, r * 0.5, 726 + j, 0.3, 8)
        paint(img, top, (232, 234, 242))


def _bombs(img, c):
    straps = c.mask()
    c.line(straps, [(27, 73), (85, 69)], 4)
    c.line(straps, [(27, 96), (85, 92)], 5)
    paint(img, straps, (40, 38, 44))
    for i, (x, y, rx, ry) in enumerate([(37, 84, 8, 6), (55, 93, 9, 7), (72, 82, 7, 5.5)]):
        rim = c.mask()
        c.blob(rim, x, y, rx + 1.4, ry + 1.4, 730 + i, 0.5, 14)
        paint(img, rim, (86, 84, 76))
        bomb = c.mask()
        c.blob(bomb, x, y, rx, ry, 730 + i, 0.5, 14)
        paint(img, bomb, POO[1])
        shine = c.mask()
        c.blob(shine, x - rx * 0.35, y - ry * 0.4, rx * 0.45, ry * 0.4, 734 + i, 0.3, 10)
        paint(img, shine, POO[0])
        shade = c.mask()
        c.blob(shade, x + rx * 0.4, y + ry * 0.45, rx * 0.4, ry * 0.35, 738 + i, 0.3, 10)
        paint(img, shade, POO[2])
        drip = c.mask()
        c.line(drip, [(x + rx * 0.4, y + ry), (x + rx * 0.5, y + ry + 4)], 2)
        paint(img, drip, POO[1])
        fuse = c.mask()
        c.line(fuse, [(x, y - ry), (x + 3, y - ry - 5), (x + 1, y - ry - 8)], 1)
        paint(img, fuse, (60, 50, 42))
        spark = c.mask()
        c.blob(spark, x + 1, y - ry - 9, 1.6, 1.6, 742 + i, 0.4, 8)
        paint(img, spark, (255, 210, 70))
    for j, (x, y) in enumerate([(50, 70), (64, 89)]):
        buckle = c.mask()
        c.rect(buckle, x, y, x + 3, y + 3)
        paint(img, buckle, GOLD)
        hole = c.mask()
        c.rect(hole, x + 1, y + 1, x + 2, y + 2)
        paint(img, hole, (40, 38, 44))


def _knives(img, c, arm):
    for j in range(5):
        a = 0.34 + j * 0.15 - arm * 0.045
        ln = 13 + j * 1.7
        ca = math.cos(a)
        sa = math.sin(a)
        tipx = 80 + ln * ca
        tipy = 67 + ln * sa - arm * 0.9
        bx = tipx - ln * 0.6 * ca
        by = tipy - ln * 0.6 * sa
        nx = -sa * 2.3
        ny = ca * 2.3
        blade = c.mask()
        c.poly(blade, [(bx + nx, by + ny), (tipx, tipy), (bx - nx, by - ny)])
        paint(img, blade, STEEL)
        edge = c.mask()
        c.line(edge, [(bx - nx, by - ny), (tipx, tipy)], 1)
        paint(img, edge, STEEL_D)
        glint = c.mask()
        c.line(glint, [(bx + nx * 0.5 + ca, by + ny * 0.5 - sa), (tipx - 2 * ca, tipy - 2 * sa)], 1)
        paint(img, glint, (255, 255, 255))
        blood = c.mask()
        c.blob(blood, tipx - ln * 0.25 * ca, tipy - ln * 0.25 * sa, 1.4, 1.2, 790 + j, 0.4, 8)
        paint(img, blood, (176, 22, 38))


def _fold_lines(img, c):
    for j in range(3):
        line = c.mask()
        c.line(line, [(19 + j * 3, 66 + j * 4), (29 + j * 3, 74 + j * 4), (20 + j * 3, 90 + j * 2)], 1)
        paint(img, line, FEATHER[2])


def _feet_rings(img, c, legs):
    ldy = legs * 2
    rdy = (1 - legs) * 2
    for j, (x, y) in enumerate([(38, 117 - ldy), (72, 116 - rdy), (46, 115 - ldy)]):
        ring = c.mask()
        c.blob(ring, x, y, 2.6, 1.5, 750 + j, 0.2, 8)
        paint(img, ring, GOLD)
        cut = c.mask()
        c.blob(cut, x, y, 1.2, 0.7, 754 + j, 0.2, 6)
        paint(img, cut, GOLD_D)
    for j in range(3):
        scale = c.mask()
        c.line(scale, [(42 + j * 3, 104 - ldy), (44 + j * 3, 105 - ldy)], 1)
        c.line(scale, [(61 + j * 3, 106 - rdy), (63 + j * 3, 107 - rdy)], 1)
        paint(img, scale, (150, 74, 34))


def _chest_scar(img, c):
    scar = c.mask()
    c.line(scar, [(34, 96), (44, 92), (52, 96)], 1)
    paint(img, scar, (150, 68, 62))
    for j in range(4):
        stitch = c.mask()
        c.line(stitch, [(35 + j * 4, 93), (36 + j * 4, 97)], 1)
        paint(img, stitch, (86, 40, 38))


def _scab(img, c):
    scab = c.mask()
    c.blob(scab, 38, 66, 5, 3.6, 760, 0.6, 10)
    paint(img, scab, (168, 34, 40))
    crust = c.mask()
    c.blob(crust, 39, 65, 3, 2, 761, 0.5, 8)
    paint(img, crust, (110, 18, 26))
    for j in range(3):
        feather = c.mask()
        c.line(feather, [(70 + j * 3, 62 + j), (76 + j * 3, 58 + j)], 1)
        paint(img, feather, FEATHER[2])


def _eyes(img, c, squint):
    for i, (x, y, r) in enumerate([(49, 42, 3.3), (60, 42, 2.6)]):
        iris = c.mask()
        c.blob(iris, x, y, r - 0.2, r - 0.2, 770 + i, 0.25, 10)
        paint(img, iris, RED)
        vein = c.mask()
        c.line(vein, [(x - r * 0.6, y - r * 0.4), (x - r * 0.2, y + r * 0.4)], 1)
        paint(img, vein, (126, 8, 20))
        if squint:
            lid = c.mask()
            c.line(lid, [(x - r - 1, y - 0.5), (x + r + 1, y + 1)], 2)
            paint(img, lid, BLACK)
        else:
            slit = c.mask()
            c.rect(slit, x - 1, y - 2, x, y + 2)
            paint(img, slit, (20, 6, 10))
            gleam = c.mask()
            c.rect(gleam, x - 2, y - 2, x - 1, y - 1)
            paint(img, gleam, (255, 250, 230))


def _hat_dents(img, c):
    for j in range(3):
        dent = c.mask()
        c.line(dent, [(48 + j * 6, 20 + j), (51 + j * 6, 18 + j)], 1)
        paint(img, dent, HAT[2])
    band = c.mask()
    c.rect(band, 48, 28, 68, 32)
    paint(img, band, (34, 34, 44))
    buckle = c.mask()
    c.rect(buckle, 56, 28, 61, 32)
    paint(img, buckle, GOLD)
    hole = c.mask()
    c.rect(hole, 58, 29, 59, 31)
    paint(img, hole, (34, 34, 44))
    shine = c.mask()
    c.line(shine, [(50, 15), (56, 14)], 1)
    paint(img, shine, (150, 150, 172))


def _maw(img, c, mouth):
    if not mouth:
        return
    drop = 7 * mouth
    maw = c.mask()
    c.poly(maw, [(68, 43), (84, 42 + drop * 0.5), (68, 50 + drop)])
    paint(img, maw, MAW)
    tongue = c.mask()
    c.blob(tongue, 74, 47 + drop * 0.6, 5, 1.5 + 1.5 * mouth, 780, 0.3, 10)
    paint(img, tongue, (214, 92, 118))
    for j in range(2):
        tooth = c.mask()
        c.poly(tooth, [(71 + j * 5, 43 + drop * 0.2), (74 + j * 5, 43 + drop * 0.2), (72 + j * 5, 46 + drop * 0.3)])
        paint(img, tooth, WHITE)
    drool = c.mask()
    c.line(drool, [(71, 50 + drop), (72, 54 + drop), (70, 56 + drop)], 1)
    paint(img, drool, (208, 226, 226))


def _draw(k, legs=0, mouth=0, squint=False, arm=0):
    c = KCanvas(OLD_W, OLD_H, k)
    ldy = legs * 2
    rdy = (1 - legs) * 2

    tail = c.mask()
    for j in range(4):
        c.poly(tail, [(35, 91 + j * 3), (12 + j, 99 + j * 2), (34, 99 + j * 2)])
    fold = c.mask()
    c.blob(fold, 24, 78, 8, 16, 601, 0.6, 14)
    body = c.mask()
    c.blob(body, 56, 80, 31, 24, 602, 0.9, 20)
    chest = c.mask()
    c.blob(chest, 57, 74, 22, 18, 603, 0.7, 18)
    leg_l = c.mask()
    c.line(leg_l, [(46, 95), (44, 105 - ldy), (45, 111 - ldy)], 5)
    leg_r = c.mask()
    c.line(leg_r, [(62, 97), (65, 107 - rdy), (64, 111 - rdy)], 5)
    foot_l = c.mask()
    y0 = 111 - ldy
    c.line(foot_l, [(45, y0), (34, y0 + 6)], 3)
    c.line(foot_l, [(45, y0), (46, y0 + 7)], 3)
    c.line(foot_l, [(45, y0), (57, y0 + 5)], 3)
    foot_r = c.mask()
    y1 = 111 - rdy
    c.line(foot_r, [(64, y1), (53, y1 + 5)], 3)
    c.line(foot_r, [(64, y1), (65, y1 + 7)], 3)
    c.line(foot_r, [(64, y1), (76, y1 + 6)], 3)
    wing = c.mask()
    c.blob(wing, 80, 70 - arm * 0.9, 10, 12, 604, 0.5, 14)
    for j in range(5):
        a = 0.34 + j * 0.15 - arm * 0.045
        ln = 13 + j * 1.7
        c.line(wing, [(80, 67 - arm * 0.9), (80 + ln * math.cos(a), 67 + ln * math.sin(a) - arm * 0.9)], 4)
    neck = c.mask()
    c.blob(neck, 56, 57, 13, 11, 605, 0.5, 16)
    head = c.mask()
    c.blob(head, 55, 43, 12, 10, 606, 0.4, 16)
    beak_u = c.mask()
    c.poly(beak_u, [(67, 36), (88, 41), (67, 45)])
    beak_d = c.mask()
    drop = 7 * mouth
    c.poly(beak_d, [(67, 45 + drop), (83 + 2 * mouth, 43 + drop), (67, 51 + drop)])
    hat = c.mask()
    c.blob(hat, 58, 33, 18, 4.5, 607, 0.35, 16)
    crown = c.mask()
    c.blob(crown, 58, 23, 11, 9.5, 608, 0.3, 16)

    parts = [
        (tail, FEATHER),
        (fold, FEATHER),
        (body, BODY),
        (chest, LIGHT),
        (leg_l, PINK),
        (leg_r, PINK),
        (foot_l, PINK),
        (foot_r, PINK),
        (wing, FEATHER),
        (neck, NECK),
        (head, BODY),
        (beak_u, BEK),
        (beak_d, BEK),
        (hat, HAT),
        (crown, HAT),
    ]
    body_sil = union(tail, fold, body, chest, leg_l, leg_r, foot_l, foot_r, wing, neck, head, beak_u, beak_d, hat, crown)
    eyes = [(49, 42, 3.5, 2, 1, 0), (60, 42, 2.8, 2, 0, 1)]
    img = render(c, body_sil, parts, RIM_BOSS, eyes, [], random.Random(44), BODY[1])

    _hat_dents(img, c)
    _neck_sheen(img, c)
    _scab(img, c)
    _chest_scar(img, c)
    _bombs(img, c)
    _knives(img, c, arm)
    _fold_lines(img, c)
    _feet_rings(img, c, legs)
    _eyes(img, c, squint)
    _maw(img, c, mouth)
    _monocle(img, c)
    _cigar(img, c, mouth)
    return img


PAD = 14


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
        return boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, GROUND, GROUND_DARK, ACTS, round(0.35 * OLD_W))
    off = 2.0 * PAD / K
    return boss_anim.rows(_padded_draw, K, OLD_W + off, OLD_H + off, FOOT + PAD / K, GROUND, GROUND_DARK, ACTS, round(0.35 * OLD_W + PAD / K))
