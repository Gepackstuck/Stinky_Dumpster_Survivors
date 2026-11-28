"""Враг npc_bot: бездушный манекен-офисник, гладкое пустое лицо с наклеенной бумажной
улыбкой, ключ завода в спине, жёлтый восклицательный знак над головой, дешёвый костюм,
руки тянутся вперёд как у лунатика, трещины в пластиковой коже с чёрным маслом.
Ряды: walk 8, attack 6, hurt 3, death 8. frames(K) -> [(имя_ряда, [Image])]."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, paint, px, union
from layers import KCanvas, ramp3, render
from recipe_enemies import _attack, _death, _hurt, _walk

OLD_W = 40
OLD_H = 60
FOOT = 54

RIM_ENEMY = (235, 90, 210)

SUIT = ramp3((182, 184, 200), (118, 120, 140), (54, 56, 76))
SHIRT = ramp3((248, 248, 242), (216, 216, 208), (150, 150, 144))
TIE = ramp3((214, 74, 94), (152, 26, 50), (82, 8, 26))
PLASTIC = ramp3((212, 218, 228), (158, 164, 178), (94, 100, 116))
PAPER = (252, 250, 240)
YELLOW = ramp3((255, 240, 96), (244, 208, 40), (172, 128, 8))
METAL = ramp3((216, 220, 230), (158, 162, 176), (86, 90, 108))
OIL = (26, 22, 20)
SHOE = ramp3((94, 92, 100), (48, 46, 56), (16, 14, 22))


def _cracks(c, img, sil):
    for pts in ([(15.4, 18.6), (17.0, 21.2), (16.2, 24.0), (17.6, 26.2)],
                [(24.4, 31.8), (23.2, 35.2), (24.8, 37.8), (23.6, 41.0)],
                [(17.6, 39.2), (16.2, 42.0), (17.2, 44.6)]):
        cr = c.mask()
        c.line(cr, pts, 1)
        paint(img, inter(cr, sil), OIL)
    for x, y, h in [(16.2, 24.4, 2.8), (23.6, 41.4, 3.0), (17.2, 45.0, 2.0)]:
        dr = c.mask()
        c.line(dr, [(x, y), (x + 0.4, y + h)], 1)
        drop = c.mask()
        c.blob(drop, x + 0.4, y + h + 0.6, 0.9, 1.1, 470 + int(x), 0.3, 8)
        paint(img, dr, OIL)
        paint(img, drop, OIL)
    for x, y in [(16.6, 21.4), (24.4, 36.8)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), (110, 104, 84))


def _paper_smile(c, img, mouth):
    sheet = c.mask()
    c.poly(sheet, [(14.2, 21.4), (24.8, 22.2), (24.2, 26.8), (13.8, 26.0)])
    paint(img, sheet, PAPER)
    edge = c.mask()
    c.poly(edge, [(14.2, 21.4), (24.8, 22.2), (24.7, 22.9), (14.2, 22.1)])
    paint(img, edge, (198, 194, 178))
    c.line(edge, [(24.6, 22.4), (24.2, 26.8)], 1)
    c.line(edge, [(14.0, 26.0), (24.2, 26.8)], 1)
    paint(img, edge, (198, 194, 178))
    curl = c.mask()
    c.poly(curl, [(14.2, 24.8), (16.0, 26.4), (14.0, 26.0)])
    paint(img, curl, (214, 210, 194))
    smile = c.mask()
    c.line(smile, [(16.0, 23.8), (17.6, 25.0), (20.4, 25.2), (22.4, 24.4), (23.2, 23.6)], 1)
    paint(img, smile, (58, 44, 40))
    if mouth:
        gape = c.mask()
        c.poly(gape, [(16.4, 24.4), (22.4, 24.6), (22.0, 25.6 + 1.6 * mouth), (16.8, 25.4 + 1.6 * mouth)])
        paint(img, gape, (62, 30, 30))
        for j in range(4):
            x = 17.0 + j * 1.5
            tooth = c.mask()
            c.poly(tooth, [(x, 24.6), (x + 1.0, 24.6), (x + 0.5, 25.4)])
            paint(img, tooth, PAPER)
    px(img, int(round(24.6 * c.k)), int(round(26.6 * c.k)), (186, 182, 166))


def _key(c, img, legs):
    shift = legs * 0.6
    shaft = c.mask()
    c.rect(shaft, 28.8, 24.8 + shift, 31.4, 26.4 + shift)
    paint(img, shaft, METAL[1])
    for cx0 in (31.8, 34.8):
        loop = c.mask()
        c.blob(loop, cx0, 25.2 + shift, 2.4, 2.4, 472 + int(cx0), 0.2, 12)
        paint(img, loop, METAL[1])
        inner = c.mask()
        c.blob(inner, cx0, 25.2 + shift, 1.1, 1.1, 476 + int(cx0), 0.2, 8)
        paint(img, inner, METAL[2])
    px(img, int(round(31.8 * c.k)), int(round(24.2 * c.k)), METAL[0])


def _npc_bot(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 20
    lift_l = legs
    lift_r = 1 - legs
    legs_m = c.mask()
    c.rect(legs_m, cx - 5, 45.4, cx - 1, 52.2 - lift_l)
    c.rect(legs_m, cx + 1, 45.4, cx + 5, 52.2 - lift_r)
    shoe = c.mask()
    c.blob(shoe, cx - 3.2, 52.6 - lift_l, 3.0, 1.5, 481, 0.4, 10)
    c.blob(shoe, cx + 3.2, 52.6 - lift_r, 3.0, 1.5, 482, 0.4, 10)
    torso = c.mask()
    c.poly(torso, [(13.4, 29.6), (26.6, 29.6), (28.2, 38), (26.8, 46), (13.2, 46), (11.8, 38)])
    arm_l = c.mask()
    c.line(arm_l, [(13.2, 32.0), (10.6, 36.4), (9.6, 38.0)], 4)
    arm_r = c.mask()
    c.line(arm_r, [(26.8, 32.0), (29.4, 36.4), (30.4, 38.0)], 4)
    hand_l = c.mask()
    c.blob(hand_l, 9.0, 39.6, 2.3, 2.5, 483, 0.4, 10)
    hand_r = c.mask()
    c.blob(hand_r, 31.0, 39.6, 2.3, 2.5, 484, 0.4, 10)
    neck = c.mask()
    c.rect(neck, 18.2, 26.0, 21.8, 30.2)
    head = c.mask()
    c.poly(head, [(14.6, 19.8), (15.2, 17.4), (18, 16.2), (22, 16.2), (24.8, 17.4), (25.4, 19.8),
                  (25.0, 24.4), (23.0, 27.2), (17.0, 27.2), (15.0, 24.4)])
    jaw = c.mask()
    c.blob(jaw, cx, 25.2, 4.6, 2.6, 485, 0.3, 12)
    keys = c.mask()
    c.rect(keys, 28.8, 24.6, 31.4, 26.6)
    for cx0 in (31.8, 34.8):
        c.blob(keys, cx0, 25.2, 2.4, 2.4, 486 + int(cx0), 0.2, 12)
    shirt = c.mask()
    c.poly(shirt, [(18.0, 29.8), (22.0, 29.8), (22.8, 38.4), (17.2, 38.4)])
    tie = c.mask()
    c.poly(tie, [(19.0, 30.2), (21.0, 30.2), (21.6, 34.4), (20.0, 37.0), (18.4, 34.4)])
    mark = c.mask()
    c.rect(mark, 18.2, 8.4, 21.0, 12.4)
    c.blob(mark, 19.6, 14.0, 1.4, 1.4, 487, 0.2, 8)
    parts = [(legs_m, SUIT), (shoe, SHOE), (torso, SUIT), (arm_l, SUIT), (arm_r, SUIT),
             (hand_l, PLASTIC), (hand_r, PLASTIC), (neck, PLASTIC), (head, PLASTIC), (jaw, PLASTIC),
             (keys, METAL), (shirt, SHIRT), (tie, TIE), (mark, YELLOW)]
    body = union(legs_m, shoe, torso, arm_l, arm_r, hand_l, hand_r, neck, head, jaw, keys, shirt, tie, mark)
    eyes = [(17.2, 20.0, 2.2, 1.4, -1, 0), (22.8, 20.4, 1.3, 0.8, 0, 1)]
    img = render(c, body, parts, RIM_ENEMY, eyes, [], random.Random(43), SUIT[1])
    _paper_smile(c, img, mouth)
    _key(c, img, legs)
    _cracks(c, img, body)
    _suit_lines(c, img, torso, arm_l, arm_r, legs_m)
    _fingers(c, img)
    _mark_edge(c, img)
    if squint:
        for ex, ey, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(ex - r - 0.5, ey + 0.3), (ex + r + 0.5, ey - 0.2)], 1)
            paint(img, lid, (58, 58, 64))
    _fly(c, img)
    return img


def _suit_lines(c, img, torso, arm_l, arm_r, legs_m):
    lapel = c.mask()
    c.line(lapel, [(17.8, 30.0), (19.4, 38.2)], 1)
    c.line(lapel, [(22.2, 30.0), (20.6, 38.2)], 1)
    paint(img, inter(lapel, torso), SUIT[2])
    belt = c.mask()
    c.rect(belt, 12.6, 44.2, 27.4, 45.4)
    paint(img, inter(belt, torso), (42, 34, 30))
    for x0 in (13.0, 26.6):
        pocket = c.mask()
        c.line(pocket, [(x0, 40.0), (x0 + (2.2 if x0 < 20 else -2.2), 41.4)], 1)
        paint(img, inter(pocket, torso), SUIT[2])
    crease = c.mask()
    c.line(crease, [(16.4, 45.6), (16.4, 51.4)], 1)
    paint(img, inter(crease, legs_m), SUIT[2])
    crease2 = c.mask()
    c.line(crease2, [(23.6, 45.6), (23.6, 51.2)], 1)
    paint(img, inter(crease2, legs_m), SUIT[2])
    cuff_l = c.mask()
    c.line(cuff_l, [(10.2, 36.0), (9.4, 38.2)], 1)
    paint(img, inter(cuff_l, arm_l), SHIRT[2])
    cuff_r = c.mask()
    c.line(cuff_r, [(30.6, 38.2), (29.8, 36.0)], 1)
    paint(img, inter(cuff_r, arm_r), SHIRT[2])


def _fingers(c, img):
    for x0, s in ((7.4, -1), (32.6, 1)):
        for j in range(3):
            f = c.mask()
            c.line(f, [(x0, 39.2 + j * 1.3), (x0 + 1.6 * s, 39.4 + j * 1.4)], 1)
            paint(img, f, PLASTIC[2])


def _mark_edge(c, img):
    edge = c.mask()
    c.line(edge, [(18.2, 8.4), (21.0, 8.4)], 1)
    c.line(edge, [(21.0, 8.4), (21.0, 12.4)], 1)
    paint(img, edge, (255, 252, 190))
    glow = c.mask()
    c.line(glow, [(18.2, 12.4), (21.0, 12.4)], 1)
    paint(img, glow, YELLOW[2])


def _fly(c, img):
    for x, y in [(12.0, 16.6), (28.2, 33.4)]:
        px(img, int(round(x * c.k)), int(round(y * c.k)), BLACK)


def npc_bot_rows(k):
    color = (196, 198, 204)
    dark = (128, 130, 140)
    return [("walk", _walk(_npc_bot, 8, k, "waddle")),
            ("attack", _attack(_npc_bot, 6, k)),
            ("hurt", _hurt(_npc_bot, 3, k)),
            ("death", _death(_npc_bot, 8, k, OLD_W, OLD_H, color, dark, 13))]


def frames(K):
    return npc_bot_rows(K)
