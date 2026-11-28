"""Враг thief: мелкий вороватый мужичок в кепке на глаза, длинном распахнутом пальто,
с мешком коричневых монет-какашек за плечом, длинными тонкими пальцами и кошельками
за пазухой. Ряды: walk 8, attack 6, hurt 3, death 8. frames(K) -> [(имя_ряда, [Image])]."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, inter, paint, px, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 44
OLD_H = 52
FOOT = 40

COAT = ramp3((238, 202, 100), (196, 152, 56), (120, 84, 24))
CAP = ramp3((244, 108, 100), (192, 50, 58), (100, 14, 28))
SKIN = ramp3((218, 230, 180), (170, 188, 132), (108, 128, 82))
DARK = ramp3((100, 88, 80), (60, 50, 46), (24, 20, 20))
SACK = ramp3((176, 132, 86), (124, 88, 54), (70, 46, 26))
TURD = ramp3((186, 122, 70), (128, 78, 40), (72, 42, 22))
TEETH = (248, 234, 176)
PINK = (250, 92, 142)
TEAL = (104, 238, 176)
GOLD = (255, 214, 64)
GOLDD = (194, 144, 22)
MOLD = (150, 236, 70)
BLOOD = (158, 20, 46)
SHADE = ramp3((118, 96, 74), (82, 64, 50), (48, 38, 30))

EYES = ((18.6, 16.4, 1.5), (25.2, 16.6, 1.0))


def _thief(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    lift_l = legs * 1.2
    lift_r = (1 - legs) * 1.2

    sack = c.mask()
    c.blob(sack, 10.6, 12.8, 4.9, 6.4, 201, 0.6, 18)
    sack_neck = c.mask()
    c.poly(sack_neck, [(7.6, 8.2), (10.8, 6.6), (12.4, 7.8), (9.8, 10.0)])
    knot = c.mask()
    c.blob(knot, 8.2, 7.4, 1.5, 1.2, 202, 0.3, 10)

    shoe_l = c.mask()
    c.poly(shoe_l, [(15.0, 36.2 - lift_l), (19.8, 37.0 - lift_l), (20.2, 38.2 - lift_l),
                    (19.0, 39.9 - lift_l), (16.2, 39.6 - lift_l), (14.8, 38.2 - lift_l)])
    shoe_r = c.mask()
    c.poly(shoe_r, [(24.4, 37.0 - lift_r), (29.2, 36.2 - lift_r), (29.6, 38.2 - lift_r),
                    (28.0, 39.9 - lift_r), (25.2, 39.6 - lift_r), (23.8, 38.2 - lift_r)])
    leg_l = c.mask()
    c.rect(leg_l, 16.2, 29.0, 19.6, 37.2 - lift_l)
    leg_r = c.mask()
    c.rect(leg_r, 24.0, 29.0, 27.4, 37.2 - lift_r)

    hump = c.mask()
    c.blob(hump, 21.8, 19.8, 9.2, 3.6, 211, 0.6, 18)
    coat = c.mask()
    c.poly(coat, [(12.6, 20.6), (31.2, 20.6), (33.0, 24.8), (36.6, 29.6), (33.0, 31.8),
                  (29.6, 30.2), (26.2, 31.8), (21.8, 30.6), (17.4, 31.8), (14.0, 30.2),
                  (10.6, 31.8), (6.4, 29.6), (8.6, 24.8)])

    hand_l = c.mask()
    c.blob(hand_l, 10.4, 30.6, 2.2, 1.8, 212, 0.4, 10)
    hand_r = c.mask()
    c.blob(hand_r, 33.8, 30.4, 2.2, 1.8, 213, 0.4, 10)

    neck = c.mask()
    c.blob(neck, 21.8, 21.4, 3.8, 2.8, 214, 0.4, 12)
    head = c.mask()
    c.blob(head, 21.8, 15.6, 6.8, 6.0, 215, 0.6, 18)
    jaw = c.mask()
    c.blob(jaw, 21.8, 21.0, 4.8, 3.2, 216, 0.4, 12)
    shade = c.mask()
    c.poly(shade, [(14.8, 15.0), (28.8, 14.8), (28.6, 17.4), (15.0, 17.6)])
    nose = c.mask()
    c.poly(nose, [(21.0, 17.4), (23.2, 17.6), (22.6, 20.2), (21.6, 19.6)])
    cap = c.mask()
    c.blob(cap, 21.8, 11.8, 7.6, 3.2, 217, 0.6, 16)
    brim = c.mask()
    c.poly(brim, [(14.0, 12.6), (29.6, 12.3), (29.0, 14.8), (14.4, 15.1)])

    parts = [
        (sack, SACK), (sack_neck, SACK),
        (shoe_l, DARK), (shoe_r, DARK), (leg_l, DARK), (leg_r, DARK),
        (coat, COAT), (hump, COAT),
        (hand_l, SKIN), (hand_r, SKIN),
        (neck, SKIN), (head, SKIN), (jaw, SKIN), (shade, SHADE), (nose, SKIN),
        (cap, CAP), (brim, CAP),
    ]
    body = union(sack, sack_neck, knot, shoe_l, shoe_r, leg_l, leg_r, hump, coat,
                 hand_l, hand_r, neck, head, jaw, shade, nose, cap, brim)
    items = [(knot, (228, 208, 152))]
    eyes = [(18.6, 16.4, 1.5, 1.0, 1, 1), (25.2, 16.6, 1.0, 0.7, -1, 0)]
    img = render(c, body, parts, RIM_ENEMY, eyes, items, random.Random(91), COAT[1])
    _sack_details(c, img, sack, sack_neck)
    _cap_details(c, img)
    _spill(c, img)
    _coat_details(c, img, coat)
    _stash(c, img)
    _grin(c, img, mouth)
    _fingers(c, img)
    _flies(c, img)
    if squint:
        for ex, ey, er in EYES:
            lid = c.mask()
            c.line(lid, [(ex - er - 0.5, ey + 0.3), (ex + er + 0.5, ey - 0.3)], 1.2)
            paint(img, lid, BLACK)
    return img


def _sack_details(c, img, sack, sack_neck):
    rope = c.mask()
    c.poly(rope, [(5.8, 8.6), (12.0, 6.0), (12.4, 7.6), (6.2, 10.2)])
    paint(img, inter(rope, union(sack, sack_neck)), (208, 182, 122))
    for x0, y0, col in ((8.2, 11.6, PINK), (8.8, 15.8, SACK[2])):
        patch = c.mask()
        c.poly(patch, [(x0, y0), (x0 + 3.2, y0 - 0.4), (x0 + 3.0, y0 + 2.8), (x0 - 0.2, y0 + 3.0)])
        paint(img, inter(patch, sack), col)
        for j in range(4):
            stitch = c.mask()
            c.rect(stitch, x0 + 0.3 + j * 0.75, y0 + 0.2, x0 + 0.75 + j * 0.75, y0 + 0.65)
            paint(img, stitch, (252, 242, 208))
    seam = c.mask()
    c.line(seam, [(11.6, 7.4), (9.4, 18.6)], 1)
    paint(img, inter(seam, sack), SACK[2])
    for mx, my, mr in ((12.8, 9.8, 1.4), (8.2, 15.0, 1.1), (10.6, 18.2, 0.9)):
        spot = c.mask()
        c.blob(spot, mx, my, mr, mr * 0.8, 220 + int(mx), 0.4, 8)
        paint(img, inter(spot, sack), MOLD)
    hole = c.mask()
    c.blob(hole, 7.6, 18.2, 1.5, 1.2, 226, 0.5, 8)
    paint(img, inter(hole, sack), (54, 34, 20))


def _cap_details(c, img):
    seam = c.mask()
    c.line(seam, [(15.4, 11.4), (21.8, 10.4), (28.4, 11.2)], 1)
    paint(img, seam, (154, 34, 48))
    shade = c.mask()
    c.line(shade, [(14.6, 14.8), (29.0, 14.5)], 1)
    paint(img, shade, (58, 10, 20))
    for x, y, dx in ((13.6, 12.6, -1.2), (30.0, 12.4, 1.2)):
        tail = c.mask()
        c.line(tail, [(x, y), (x + dx, y + 1.0)], 1)
        paint(img, tail, CAP[2])


def _spill(c, img):
    _turd(c, img, 6.4, 20.6, 0.9)
    _turd(c, img, 5.6, 23.8, 0.8)
    _turd(c, img, 6.4, 38.2, 0.9)
    _turd(c, img, 36.4, 38.6, 0.8)


def _turd(c, img, x, y, s):
    low = c.mask()
    c.blob(low, x, y + 1.7 * s, 2.0 * s, 0.9 * s, 230 + int(x * 3), 0.3, 10)
    mid = c.mask()
    c.blob(mid, x, y + 0.7 * s, 1.5 * s, 0.8 * s, 240 + int(x * 3), 0.3, 10)
    top = c.mask()
    c.blob(top, x + 0.2 * s, y - 0.1 * s, 1.0 * s, 0.6 * s, 250 + int(x * 3), 0.3, 8)
    paint(img, low, TURD[2])
    paint(img, mid, TURD[1])
    paint(img, top, TURD[0])
    px(img, int(round((x + 0.1) * c.k)), int(round((y - 0.5) * c.k)), GOLD)
    px(img, int(round((x + 0.9) * c.k)), int(round((y + 0.9) * c.k)), TURD[2])


def _coat_details(c, img, coat):
    opening = c.mask()
    c.poly(opening, [(17.6, 24.0), (26.0, 24.0), (25.0, 30.6), (18.6, 30.6)])
    paint(img, inter(opening, coat), (46, 34, 30))
    sleeve = c.mask()
    c.line(sleeve, [(12.4, 21.6), (10.4, 26.0), (10.2, 29.2)], 1.4)
    c.line(sleeve, [(31.4, 21.6), (33.6, 25.8), (33.8, 29.0)], 1.4)
    paint(img, inter(sleeve, coat), COAT[2])
    lapel = c.mask()
    c.line(lapel, [(17.6, 23.4), (15.8, 26.4), (13.4, 29.0)], 1.2)
    c.line(lapel, [(26.0, 23.4), (27.8, 26.2), (29.6, 28.8)], 1.2)
    paint(img, inter(lapel, coat), COAT[0])
    lining = c.mask()
    c.line(lining, [(17.6, 23.8), (18.8, 30.0)], 1)
    c.line(lining, [(26.0, 23.8), (24.8, 30.0)], 1)
    paint(img, inter(lining, coat), COAT[2])
    pocket = c.mask()
    c.line(pocket, [(10.4, 27.0), (14.4, 27.8)], 1.2)
    c.line(pocket, [(29.4, 27.6), (33.2, 26.8)], 1.2)
    paint(img, inter(pocket, coat), COAT[2])
    for sx, sy, dx, dy in ((13.0, 23.6, -0.4, 2.2), (30.6, 23.0, 0.4, 2.0), (31.4, 30.4, 0.3, 1.4)):
        stain = c.mask()
        c.line(stain, [(sx, sy), (sx + dx, sy + dy)], 1)
        paint(img, inter(stain, coat), (152, 108, 42))
    blood = c.mask()
    c.blob(blood, 14.6, 29.2, 1.5, 1.0, 260, 0.5, 8)
    paint(img, inter(blood, coat), BLOOD)
    drip = c.mask()
    c.line(drip, [(14.8, 30.0), (15.0, 31.6)], 1)
    paint(img, inter(drip, coat), BLOOD)


def _stash(c, img):
    wallet_a = c.mask()
    c.poly(wallet_a, [(18.6, 24.8), (21.0, 24.5), (21.2, 27.6), (18.8, 27.9)])
    paint(img, wallet_a, PINK)
    fold = c.mask()
    c.line(fold, [(18.8, 26.2), (21.1, 25.8)], 1)
    paint(img, fold, (168, 24, 74))
    tab = c.mask()
    c.line(tab, [(19.8, 24.6), (19.7, 23.8)], 1)
    paint(img, tab, (168, 24, 74))
    chain = c.mask()
    c.line(chain, [(22.2, 24.4), (22.0, 26.6), (21.9, 27.6)], 1)
    paint(img, chain, GOLDD)
    watch = c.mask()
    c.blob(watch, 21.9, 28.8, 1.25, 1.25, 263, 0.2, 12)
    paint(img, watch, GOLD)
    face = c.mask()
    c.blob(face, 21.9, 28.8, 0.7, 0.7, 264, 0.2, 8)
    paint(img, face, (250, 246, 210))
    px(img, int(round(21.3 * c.k)), int(round(28.3 * c.k)), (255, 250, 190))
    wallet_b = c.mask()
    c.poly(wallet_b, [(23.2, 27.8), (25.2, 27.5), (25.4, 30.0), (23.4, 30.3)])
    paint(img, wallet_b, TEAL)
    clasp = c.mask()
    c.blob(clasp, 24.3, 28.9, 0.6, 0.6, 262, 0.2, 6)
    paint(img, clasp, GOLD)
    for wx, wy, wr in ((23.0, 24.6, 0.7), (20.0, 29.6, 0.65), (24.6, 24.8, 0.6)):
        coin = c.mask()
        c.blob(coin, wx, wy, wr, wr * 0.9, 266 + int(wx), 0.2, 8)
        paint(img, coin, GOLD)


def _grin(c, img, mouth):
    nose_shade = c.mask()
    c.line(nose_shade, [(21.1, 17.7), (21.7, 19.9)], 1)
    paint(img, nose_shade, SKIN[2])
    px(img, int(round(22.0 * c.k)), int(round(19.6 * c.k)), (86, 96, 62))
    top = 20.6
    bot = 21.5 + mouth * 2.0
    m = c.mask()
    c.poly(m, [(18.6, top - 0.3), (25.0, top - 0.5), (24.3, bot - 0.3),
               (21.8, bot + 0.4), (19.3, bot - 0.3)])
    paint(img, m, (54, 16, 26))
    for j, (tx, tw) in enumerate(((19.2, 1.3), (20.8, 1.5), (22.6, 1.3))):
        t = c.mask()
        c.poly(t, [(tx, top - 0.1), (tx + tw, top - 0.2), (tx + tw * 0.5, top + 1.2)])
        paint(img, t, GOLD if j == 1 else TEETH)
    if mouth:
        for tx, tw in ((19.8, 1.1), (21.6, 1.3), (23.2, 1.0)):
            t = c.mask()
            c.poly(t, [(tx, bot - 0.2), (tx + tw, bot - 0.3), (tx + tw * 0.5, bot - 1.4)])
            paint(img, t, TEETH)
    for sx, sy, dx in ((18.4, top - 0.3, 0.8), (25.2, top - 0.5, -0.8)):
        cut = c.mask()
        c.line(cut, [(sx, sy), (sx + dx, sy + 1.3)], 1)
        paint(img, cut, (54, 16, 26))
    for sx, sy in ((18.4, 22.6), (19.8, 23.2), (24.8, 22.4), (23.2, 23.4), (21.4, 23.6)):
        px(img, int(round(sx * c.k)), int(round((sy + mouth * 1.1) * c.k)), SKIN[2])


def _fingers(c, img):
    for j in range(4):
        f = c.mask()
        c.line(f, [(9.4 + j * 0.8, 31.6), (8.4 + j * 1.3, 34.8 + (j % 2) * 0.5)], 1)
        paint(img, f, SKIN[1])
    for j in range(4):
        f = c.mask()
        c.line(f, [(34.8 - j * 0.8, 31.4), (35.8 - j * 1.3, 34.6 + (j % 2) * 0.5)], 1)
        paint(img, f, SKIN[1])
    ring = c.mask()
    c.line(ring, [(7.6, 33.2), (8.2, 33.2)], 1)
    paint(img, ring, GOLD)


def _flies(c, img):
    for x, y in ((14.6, 6.0), (13.8, 17.8)):
        px(img, int(round(x * c.k)), int(round(y * c.k)), BLACK)
        px(img, int(round((x + 0.9) * c.k)), int(round((y - 0.4) * c.k)), BLACK)
        px(img, int(round((x - 0.7) * c.k)), int(round((y - 0.5) * c.k)), (70, 60, 50))


def thief_rows(k):
    return [("walk", _walk(_thief, 8, k, "sneak")),
            ("attack", _attack(_thief, 6, k)),
            ("hurt", _hurt(_thief, 3, k)),
            ("death", _death(_thief, 8, k, OLD_W, OLD_H, COAT[1], COAT[2], 13))]


def frames(K):
    return thief_rows(K)
