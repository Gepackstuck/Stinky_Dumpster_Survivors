"""Враг looter: жирная хитрая крыса на задних лапах, чёрная маска налётчика, мешок
с монетами и награбленным за плечом, жёлтые зубы в ухмылке, длинный сальный хвост,
золотые монеты сыплются из мешка. Ряды: walk 8, attack 6, hurt 3, death 8."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, blob, inter, minus, paint, px, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 48
OLD_H = 52
FOOT = 40

FUR = ramp3((198, 200, 216), (142, 144, 168), (78, 80, 106))
BELLY = ramp3((248, 214, 218), (202, 156, 170), (134, 96, 112))
MASK = ramp3((78, 68, 96), (44, 38, 60), (18, 14, 26))
SACK = ramp3((236, 186, 118), (182, 130, 72), (104, 68, 32))
ROPE = ramp3((222, 196, 140), (174, 144, 92), (104, 82, 44))
TAIL = ramp3((226, 174, 176), (180, 126, 132), (112, 74, 80))
TEETH = (250, 228, 96)
NOSE = (255, 138, 168)
GOLD = (255, 216, 64)
GOLDD = (204, 154, 26)
PATCH = (238, 78, 102)
PATCH2 = (146, 238, 92)
WHISK = (242, 246, 252)
EARIN = ramp3((252, 196, 210), (236, 160, 180), (168, 96, 120))


def _looter(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 21.5
    foot_l = c.mask()
    c.blob(foot_l, 16.5, 38.4, 4.2, 2.0, 101, 0.3, 8)
    foot_r = c.mask()
    c.blob(foot_r, 27.5, 38.4, 4.2, 2.0, 102, 0.3, 8)
    leg_l = c.mask()
    c.rect(leg_l, 13.8, 30.0, 19.0, 39.0 - legs)
    leg_r = c.mask()
    c.rect(leg_r, 25.0, 30.0, 30.2, 39.0 - (1 - legs))
    body = c.mask()
    c.blob(body, cx, 26.5, 12.0, 10.0, 103, 0.8, 20)
    neck = c.mask()
    c.blob(neck, cx, 20.0, 7.4, 4.0, 104, 0.6, 12)
    head = c.mask()
    c.blob(head, cx, 15.4, 7.0, 6.4, 105, 0.6, 16)
    ear_l = c.mask()
    c.blob(ear_l, 13.8, 11.0, 3.4, 3.4, 106, 0.5, 12)
    ear_r = c.mask()
    c.blob(ear_r, 29.2, 11.2, 3.4, 3.4, 107, 0.5, 12)
    ear_in_l = c.mask()
    c.blob(ear_in_l, 13.8, 11.2, 2.1, 2.1, 108, 0.4, 8)
    ear_in_r = c.mask()
    c.blob(ear_in_r, 29.2, 11.4, 2.1, 2.1, 109, 0.4, 8)
    muzzle = c.mask()
    c.poly(muzzle, [(17.2, 17.0), (25.8, 17.0), (24.8, 22.6), (18.2, 22.6)])
    nose = c.mask()
    c.blob(nose, cx, 21.4, 1.8, 1.4, 110, 0.3, 8)
    tail = c.mask()
    c.line(tail, [(14.4, 31.2), (11.6, 36.8), (10.8, 33.4)], 2.4)
    arm_l = c.mask()
    c.line(arm_l, [(13.8, 21.2), (10.8, 25.6), (11.0, 29.4)], 4.4)
    paw_l = c.mask()
    c.blob(paw_l, 11.2, 30.6, 2.4, 2.2, 111, 0.4, 8)
    arm_r = c.mask()
    c.line(arm_r, [(30.6, 21.8), (33.6, 25.2)], 4.4)
    paw_r = c.mask()
    c.blob(paw_r, 34.0, 26.2, 2.5, 2.3, 112, 0.4, 8)
    sack = c.mask()
    c.blob(sack, 35.2, 21.2, 5.8, 8.2, 113, 0.7, 16)
    sack_top = c.mask()
    c.poly(sack_top, [(32.2, 13.4), (37.8, 12.8), (38.6, 16.2), (31.6, 16.8)])
    band = c.mask()
    c.poly(band, [(31.0, 15.6), (39.0, 15.0), (39.4, 17.2), (30.6, 17.8)])
    blind = c.mask()
    c.poly(blind, [(14.6, 12.8), (28.2, 12.4), (27.6, 17.2), (15.2, 17.0)])

    parts = [
        (tail, TAIL), (foot_l, FUR), (foot_r, FUR),
        (leg_l, FUR), (leg_r, FUR),
        (body, FUR), (neck, FUR), (head, FUR),
        (ear_l, FUR), (ear_r, FUR), (ear_in_l, EARIN), (ear_in_r, EARIN),
        (muzzle, BELLY), (blind, MASK),
        (arm_l, FUR), (paw_l, FUR), (arm_r, FUR), (paw_r, FUR),
        (sack, SACK), (sack_top, SACK),
    ]
    body_sil = union(tail, foot_l, foot_r, leg_l, leg_r, body, neck, head, ear_l, ear_r,
                     ear_in_l, ear_in_r, muzzle, nose, arm_l, paw_l, arm_r, paw_r,
                     sack, sack_top, band, blind)
    items = [(band, ROPE[1]), (nose, NOSE)]
    eyes = [(18.4, 15.0, 2.2, 1.5, 1, 1), (24.9, 15.4, 1.6, 1, -1, 1)]
    img = render(c, body_sil, parts, RIM_ENEMY, eyes, items, random.Random(71), FUR[1])
    _mask_band(c, img, cx)
    _eye_rims(c, img)
    _belly(c, img, body)
    _grin(c, img, mouth, cx)
    _whiskers(c, img, cx)
    _sack(c, img, sack, sack_top, band)
    _coins(c, img)
    _fur(c, img)
    if squint:
        for ex, ey, er in ((18.4, 15.0, 2.2), (24.9, 15.4, 1.6)):
            lid = c.mask()
            c.line(lid, [(ex - er - 0.4, ey + 0.2), (ex + er + 0.4, ey - 0.2)], 1.2)
            paint(img, lid, BLACK)
    return img


def _eye_rims(c, img):
    for ex, ey, er in ((18.4, 15.0, 2.2), (24.9, 15.4, 1.6)):
        outer = c.mask()
        c.blob(outer, ex, ey, er + 1.0, er + 1.0, 181, 0.2, 10)
        inner = c.mask()
        c.blob(inner, ex, ey, er + 0.3, er + 0.3, 182, 0.2, 10)
        paint(img, minus(outer, inner), MASK[1])


def _mask_band(c, img, cx):
    shine = c.mask()
    c.line(shine, [(15.6, 13.6), (27.2, 13.2)], 1)
    paint(img, shine, MASK[0])
    for sx in (13.6, 29.4):
        strap = c.mask()
        c.line(strap, [(sx < cx and 14.8 or 28.2, 14.4), (sx, 13.2)], 1)
        paint(img, strap, MASK[2])
    knot = c.mask()
    c.poly(knot, [(27.6, 13.4), (29.6, 13.0), (29.4, 15.4), (27.4, 15.6)])
    paint(img, knot, MASK[1])


def _belly(c, img, body):
    patch = c.mask()
    c.blob(patch, 21.0, 29.6, 7.4, 5.6, 122, 0.6, 14)
    paint(img, inter(patch, body), BELLY[1])
    light = c.mask()
    c.blob(light, 18.4, 27.6, 4.0, 2.4, 123, 0.5, 12)
    paint(img, inter(light, body), BELLY[0])
    shade = c.mask()
    c.blob(shade, 26.4, 32.4, 3.6, 2.6, 124, 0.6, 10)
    paint(img, inter(shade, body), BELLY[2])
    chin = c.mask()
    c.line(chin, [(15.6, 19.4), (21.5, 20.6), (27.4, 19.6)], 1.4)
    paint(img, chin, FUR[2])
    for sx, sy, sr in ((16.4, 24.4, 1.0), (25.6, 22.0, 0.8), (20.0, 33.6, 0.9)):
        tuft = c.mask()
        c.line(tuft, [(sx, sy), (sx - 0.8, sy + 1.8)], 1)
        paint(img, inter(tuft, body), FUR[2])
    navel = c.mask()
    c.blob(navel, 21.0, 32.6, 1.1, 0.8, 125, 0.3, 6)
    paint(img, inter(navel, body), BELLY[2])
    for tx in (14.8, 17.0, 19.2):
        toe = c.mask()
        c.line(toe, [(tx, 39.4), (tx + 0.6, 40.4)], 1)
        paint(img, toe, FUR[2])
    for tx in (25.8, 28.0, 30.2):
        toe = c.mask()
        c.line(toe, [(tx, 39.4), (tx + 0.6, 40.4)], 1)
        paint(img, toe, FUR[2])


def _grin(c, img, mouth, cx):
    m = c.mask()
    top = 19.2
    bot = 21.0 + mouth * 1.6
    c.poly(m, [(17.4, top), (25.8, top - 0.2), (24.6, bot), (18.6, bot)])
    paint(img, m, (46, 12, 22))
    for tx in (18.2, 20.6, 23.0):
        t = c.mask()
        c.poly(t, [(tx, top + 0.4), (tx + 1.7, top + 0.3), (tx + 0.85, top + 1.9)])
        paint(img, t, TEETH)
    if mouth:
        for tx in (19.2, 21.8):
            t = c.mask()
            c.poly(t, [(tx, bot - 0.3), (tx + 1.5, bot - 0.3), (tx + 0.75, bot - 1.9)])
            paint(img, t, TEETH)
    for sx in (17.0, 26.0):
        cut = c.mask()
        c.line(cut, [(sx, top - 0.2), (sx + (1.2 if sx < cx else -1.2), top + 1.6)], 1)
        paint(img, cut, (46, 12, 22))


def _whiskers(c, img, cx):
    for dx, dy in ((-7.6, -2.4), (-8.2, -0.6), (-7.4, 1.2)):
        w = c.mask()
        c.line(w, [(cx - 3.4, 20.4), (cx + dx, 20.4 + dy)], 1)
        paint(img, w, WHISK)
    for dx, dy in ((7.6, -2.4), (8.2, -0.6), (7.4, 1.2)):
        w = c.mask()
        c.line(w, [(cx + 3.4, 20.4), (cx + dx, 20.4 + dy)], 1)
        paint(img, w, WHISK)
    for sx, sy in ((14.8, 19.4), (28.2, 19.6)):
        dot = c.mask()
        c.blob(dot, sx, sy, 0.6, 0.6, 131 + int(sx), 0.2, 6)
        paint(img, dot, (150, 118, 128))


def _sack(c, img, sack, sack_top, band):
    for px0, py0, col in ((33.0, 19.0, PATCH), (36.4, 25.0, PATCH2)):
        patch = c.mask()
        c.poly(patch, [(px0, py0), (px0 + 3.6, py0 - 0.4), (px0 + 3.4, py0 + 3.0), (px0 - 0.2, py0 + 3.2)])
        paint(img, inter(patch, sack), col)
        for k in range(4):
            stitch = c.mask()
            c.rect(stitch, px0 + 0.2 + k * 0.9, py0 + 0.1, px0 + 0.7 + k * 0.9, py0 + 0.6)
            paint(img, stitch, (250, 240, 214))
    seam = c.mask()
    c.line(seam, [(32.8, 17.4), (32.4, 27.4)], 1)
    paint(img, inter(seam, sack), SACK[2])
    knot = c.mask()
    c.blob(knot, 37.6, 13.6, 1.6, 1.3, 133, 0.4, 8)
    paint(img, inter(knot, sack_top), ROPE[1])
    tail_rope = c.mask()
    c.line(tail_rope, [(38.0, 14.2), (39.8, 16.6)], 1)
    paint(img, tail_rope, ROPE[2])


def _coins(c, img):
    for gx, gy, gr in ((32.4, 30.2, 1.7), (35.4, 33.0, 1.5), (30.8, 35.6, 1.4), (34.0, 36.8, 1.2)):
        coin = c.mask()
        c.blob(coin, gx, gy, gr, gr * 0.9, 141 + int(gx), 0.3, 8)
        paint(img, coin, GOLD)
        rim = c.mask()
        c.line(rim, [(gx - gr + 0.4, gy + gr * 0.5), (gx + gr - 0.4, gy + gr * 0.5)], 1)
        paint(img, rim, GOLDD)
    for gx, gy in ((32.0, 29.6), (35.0, 32.4)):
        glint = c.mask()
        c.rect(glint, gx, gy, gx + 0.7, gy + 0.7)
        paint(img, glint, (255, 250, 190))


def _fur(c, img):
    for sx, sy, dx, dy in ((12.0, 30.0, -0.8, 1.6), (30.6, 31.4, 0.9, 1.5), (10.6, 24.0, -0.6, 1.4),
                           (31.8, 22.6, 0.6, 1.4), (15.2, 9.4, -0.4, 1.2), (28.2, 9.6, 0.4, 1.2)):
        tuft = c.mask()
        c.line(tuft, [(sx, sy), (sx + dx, sy + dy)], 1)
        paint(img, tuft, FUR[2])


def frames(K):
    color = FUR[1]
    dark = FUR[2]
    return [
        ("walk", _walk(_looter, 8, K, "waddle")),
        ("attack", _attack(_looter, 6, K)),
        ("hurt", _hurt(_looter, 3, K)),
        ("death", _death(_looter, 8, K, OLD_W, OLD_H, color, dark, 13)),
    ]
