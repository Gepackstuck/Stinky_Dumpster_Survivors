"""Герой Squid: гопник-сквид, раздутая синяя голова со щупальцами вместо бороды,
кепка набок, бычок в клюве, чёрный спортивный костюм с белыми полосками,
золотая цепь, бутылка пива в щупальце, слизь капает, шелуха от семечек. Босой.
Ряды: side/back/front + idle_*, по 8 кадров.
frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, blob, inter, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11
FOOT = 51

SUIT = ramp3((84, 84, 100), (40, 40, 54), (10, 10, 18))
STRIPE = (226, 226, 236)
STRIPE_RAMP = ramp3((248, 248, 252), (226, 226, 236), (168, 168, 180))
SKIN = ramp3((218, 218, 228), (176, 176, 194), (104, 104, 126))
HEAD = ramp3((158, 226, 255), (74, 150, 234), (22, 58, 146))
TENT = ramp3((206, 244, 255), (126, 198, 250), (44, 104, 188))
SLIME = ramp3((198, 255, 176), (104, 216, 118), (34, 128, 58))
CAP = ramp3((255, 86, 104), (198, 22, 52), (104, 6, 28))
GOLD = (255, 214, 60)
BEER = ramp3((186, 246, 160), (58, 158, 56), (16, 70, 34))
ASH = ramp3((226, 222, 210), (176, 172, 160), (98, 94, 88))
FOAM = ramp3((255, 255, 250), (238, 238, 230), (186, 186, 176))
RIM = (80, 255, 60)


def _tentacles(c, bob, hx):
    specs = [
        [(OX + 10.5, OY + 15 + bob), (OX + 8, OY + 19 + bob), (OX + 10, OY + 23.5 + bob)],
        [(OX + 13.8, OY + 16.6 + bob), (OX + 12.4, OY + 21 + bob), (OX + 13.6, OY + 26 + bob)],
        [(OX + 17 + hx * 0.6, OY + 17 + bob), (OX + 18.2, OY + 21.5 + bob), (OX + 16.4, OY + 26.5 + bob)],
        [(OX + 20.4, OY + 16.6 + bob), (OX + 23, OY + 21 + bob), (OX + 21.4, OY + 25.5 + bob)],
        [(OX + 23.8, OY + 15 + bob), (OX + 27, OY + 19 + bob), (OX + 25.8, OY + 23.5 + bob)],
    ]
    out = c.mask()
    for pts in specs:
        t = c.mask()
        c.line(t, pts, 2)
        out = union(out, t)
    return out


def _drips(c, bob):
    out = c.mask()
    for x0, y0, x1, y1 in [(10, 23.5, 10, 27), (13.6, 26, 13.6, 29), (16.4, 26.5, 16, 30), (25.8, 23.5, 26, 27)]:
        d = c.mask()
        c.line(d, [(OX + x0, OY + y0 + bob), (OX + x1, OY + y1 + bob)], 1)
        drop = c.mask()
        c.blob(drop, OX + x1, OY + y1 + 0.6 + bob, 1, 1.2, 260 + int(x0), 0.4, 8)
        out = union(out, d, drop)
    return out


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 10, OY + 30 - ll), (OX + 15, OY + 30 - ll), (OX + 14.5, OY + 38 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(legs, [(OX + 23, OY + 30 - lr), (OX + 18, OY + 30 - lr), (OX + 18.5, OY + 38 - lr), (OX + 22.5, OY + 38 - lr)])
    feet = c.mask()
    c.blob(feet, OX + 12, OY + 38.6 - ll, 3.2, 1.8, 261, 0.4, 10)
    c.blob(feet, OX + 22, OY + 38.6 - lr, 3.2, 1.8, 262, 0.4, 10)
    suit = c.mask()
    c.poly(suit, [(OX + 6, OY + 18), (OX + 28, OY + 18), (OX + 31, OY + 28), (OX + 31, OY + 33), (OX + 3, OY + 33), (OX + 3, OY + 28)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 7, OY + 19.5), (OX + 4, OY + 30)], 5)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 27, OY + 19.5), (OX + 30, OY + 29.5)], 5)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4, OY + 30.6, 2, 2, 263, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30.6, OY + 30, 2.1, 2, 264, 0.3, 8)
    collar = c.mask()
    c.poly(collar, [(OX + 13, OY + 18), (OX + 17, OY + 18), (OX + 15, OY + 20.4)])
    collar_b = c.mask()
    c.poly(collar_b, [(OX + 17, OY + 18), (OX + 21, OY + 18), (OX + 19, OY + 20.4)])
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 11 + bob, 7.6, 7, 265, 0.8, 14)
    jaw = c.mask()
    c.blob(jaw, OX + 17 + hx, OY + 15.4 + bob, 6.2, 3, 266, 0.6, 12)
    tent = _tentacles(c, bob, hx)
    drip = _drips(c, bob)
    cap = c.mask()
    c.blob(cap, OX + 16 + hx, OY + 4.2 + bob, 7.6, 3.2, 267, 0.5, 12)
    visor = c.mask()
    c.poly(visor, [(OX + 7 + hx, OY + 5.4 + bob), (OX + 16 + hx, OY + 6.4 + bob), (OX + 16 + hx, OY + 8 + bob), (OX + 6 + hx, OY + 7.2 + bob)])
    beak = c.mask()
    c.poly(beak, [(OX + 16.6, OY + 15 + bob), (OX + 19.6, OY + 15 + bob), (OX + 18.1, OY + 17.2 + bob)])
    chain = c.mask()
    c.line(chain, [(OX + 9.5, OY + 19.4), (OX + 17, OY + 22.6), (OX + 24.5, OY + 19.4)], 1)
    bottle = c.mask()
    c.rect(bottle, OX + 30.5, OY + 23, OX + 33, OY + 31)
    c.rect(bottle, OX + 31.3, OY + 20.6, OX + 32.2, OY + 23)
    foam = c.mask()
    c.blob(foam, OX + 31.7, OY + 20.3, 1.5, 1.1, 268, 0.5, 8)
    parts = [(legs, SUIT), (feet, SKIN), (suit, SUIT), (sl_l, SUIT), (sl_r, SUIT), (hand_l, SKIN), (hand_r, SKIN),
             (collar, STRIPE_RAMP), (collar_b, STRIPE_RAMP),
             (head, HEAD), (jaw, HEAD), (tent, TENT), (drip, SLIME), (cap, CAP), (visor, CAP), (beak, ASH),
             (bottle, BEER), (foam, FOAM)]
    body = union(legs, feet, suit, sl_l, sl_r, hand_l, hand_r, collar, collar_b, head, jaw, tent, drip, cap, visor,
                 beak, bottle, foam)
    items = [(beak, (36, 26, 46)), (chain, GOLD), (foam, FOAM[1]), (bottle, BEER[1])]
    eyes = [(OX + 13 + hx, OY + 10.4 + bob, 2, 1, 1 + look, 0), (OX + 21.5 + hx, OY + 10 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(21), SUIT[1])
    _suit_stripes(c, img, suit, sl_l, sl_r, legs, bob)
    _cap_seam(c, img, cap, visor, bob, hx)
    _suckers(c, img, tent, bob)
    _husks(c, img, bob)
    _cigarette(c, img, bob, 1)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 15, OY + 18.2, OX + 21, OY + 19.2 + mouth)
        paint(img, mth, BLACK)
    _smoke(c, img, bob, 1)
    _fly_squid(c, img, bob)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 10, OY + 30 - ll), (OX + 15, OY + 30 - ll), (OX + 14.5, OY + 38 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(legs, [(OX + 23, OY + 30 - lr), (OX + 18, OY + 30 - lr), (OX + 18.5, OY + 38 - lr), (OX + 22.5, OY + 38 - lr)])
    feet = c.mask()
    c.blob(feet, OX + 12, OY + 38.6 - ll, 3.2, 1.8, 271, 0.4, 10)
    c.blob(feet, OX + 22, OY + 38.6 - lr, 3.2, 1.8, 272, 0.4, 10)
    suit = c.mask()
    c.poly(suit, [(OX + 6, OY + 18), (OX + 28, OY + 18), (OX + 31, OY + 28), (OX + 31, OY + 33), (OX + 3, OY + 33), (OX + 3, OY + 28)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 7, OY + 19.5), (OX + 4, OY + 30)], 5)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 27, OY + 19.5), (OX + 30, OY + 29.5)], 5)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4, OY + 30.6, 2, 2, 273, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 30.6, OY + 30, 2.1, 2, 274, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 11 + bob, 7.6, 7.2, 275, 0.8, 14)
    tent_l = c.mask()
    c.line(tent_l, [(OX + 10.5, OY + 13 + bob), (OX + 7.6, OY + 18 + bob), (OX + 9.4, OY + 22 + bob)], 2)
    tent_r = c.mask()
    c.line(tent_r, [(OX + 23.5, OY + 13 + bob), (OX + 26.4, OY + 18 + bob), (OX + 24.6, OY + 22 + bob)], 2)
    drip_l = c.mask()
    c.line(drip_l, [(OX + 9.4, OY + 22 + bob), (OX + 9.4, OY + 25.5 + bob)], 1)
    cap = c.mask()
    c.blob(cap, OX + 17 + hx, OY + 5 + bob, 7.4, 4.6, 276, 0.6, 14)
    band = c.mask()
    c.rect(band, OX + 10.4 + hx, OY + 7 + bob, OX + 23.6 + hx, OY + 8.4 + bob)
    bottle = c.mask()
    c.rect(bottle, OX + 1.5, OY + 23, OX + 4, OY + 31)
    c.rect(bottle, OX + 2.3, OY + 20.6, OX + 3.2, OY + 23)
    foam = c.mask()
    c.blob(foam, OX + 2.7, OY + 20.3, 1.5, 1.1, 277, 0.5, 8)
    parts = [(legs, SUIT), (feet, SKIN), (suit, SUIT), (sl_l, SUIT), (sl_r, SUIT), (hand_l, SKIN), (hand_r, SKIN),
             (head, HEAD), (tent_l, TENT), (tent_r, TENT), (drip_l, SLIME), (cap, CAP), (band, CAP),
             (bottle, BEER), (foam, FOAM)]
    body = union(legs, feet, suit, sl_l, sl_r, hand_l, hand_r, head, tent_l, tent_r, drip_l, cap, band, bottle, foam)
    items = [(band, CAP[2]), (foam, FOAM[1]), (bottle, BEER[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(22), SUIT[1])
    _suit_stripes(c, img, suit, sl_l, sl_r, legs, bob)
    _cap_seam(c, img, cap, band, bob, hx)
    _fly_squid(c, img, bob)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 31 - la), (OX + 18, OY + 31 - la), (OX + 18 + sa, OY + 38 - la), (OX + 14 + sa, OY + 38 - la)])
    foot_a = c.mask()
    c.blob(foot_a, OX + 12 + sa, OY + 38.6 - la, 3.6, 1.8, 281, 0.4, 10)
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 31 - lb), (OX + 18, OY + 31 - lb), (OX + 18 + sb, OY + 38 - lb), (OX + 14 + sb, OY + 38 - lb)])
    foot_b = c.mask()
    c.blob(foot_b, OX + 12 + sb, OY + 38.6 - lb, 3.6, 1.8, 282, 0.4, 10)
    suit = c.mask()
    c.poly(suit, [(OX + 9, OY + 18), (OX + 26, OY + 18), (OX + 27, OY + 28), (OX + 27, OY + 33), (OX + 8, OY + 33), (OX + 8, OY + 28)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 20, OY + 20), (OX + 20 - arm, OY + 31)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 18, OY + 20), (OX + 11 + arm, OY + 31)], 5)
    hand = c.mask()
    c.blob(hand, OX + 10.4 + arm, OY + 31, 2, 2, 283, 0.3, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 11 + bob, 7.2, 7, 284, 0.8, 14)
    jaw = c.mask()
    c.blob(jaw, OX + 14.6 + hx, OY + 14.4 + bob, 4.8, 3.2, 285, 0.6, 12)
    tent_a = c.mask()
    c.line(tent_a, [(OX + 12, OY + 15 + bob), (OX + 7.6, OY + 19 + bob), (OX + 9.4, OY + 23 + bob)], 2)
    tent_b = c.mask()
    c.line(tent_b, [(OX + 13, OY + 16.6 + bob), (OX + 7, OY + 21 + bob), (OX + 9.2, OY + 25 + bob)], 2)
    tent_c = c.mask()
    c.line(tent_c, [(OX + 14, OY + 18 + bob), (OX + 11.6, OY + 22.5 + bob), (OX + 9.6, OY + 26.5 + bob)], 2)
    drip_a = c.mask()
    c.line(drip_a, [(OX + 9.4, OY + 23 + bob), (OX + 9.4, OY + 27 + bob)], 1)
    drop = c.mask()
    c.blob(drop, OX + 9.4, OY + 27.6 + bob, 1, 1.2, 286, 0.4, 8)
    drip_b = c.mask()
    c.line(drip_b, [(OX + 9.6, OY + 26.5 + bob), (OX + 9.2, OY + 30 + bob)], 1)
    cap = c.mask()
    c.blob(cap, OX + 18 + hx, OY + 4.2 + bob, 7.4, 3.2, 287, 0.5, 12)
    visor = c.mask()
    c.poly(visor, [(OX + 9 + hx, OY + 5.2 + bob), (OX + 18 + hx, OY + 5.6 + bob), (OX + 18 + hx, OY + 7.4 + bob), (OX + 8 + hx, OY + 6.6 + bob)])
    beak = c.mask()
    c.poly(beak, [(OX + 10.6, OY + 15 + bob), (OX + 13.4, OY + 14.8 + bob), (OX + 11.6, OY + 17 + bob)])
    chain = c.mask()
    c.line(chain, [(OX + 10, OY + 19.6), (OX + 16.5, OY + 22.6), (OX + 23, OY + 20)], 1)
    bottle = c.mask()
    c.rect(bottle, OX + 4.6, OY + 26, OX + 7, OY + 34)
    c.rect(bottle, OX + 5.3, OY + 23, OX + 6.1, OY + 26)
    foam = c.mask()
    c.blob(foam, OX + 5.7, OY + 22.7, 1.4, 1.1, 288, 0.5, 8)
    parts = [(leg_a, SUIT), (leg_b, SUIT), (foot_a, SKIN), (foot_b, SKIN), (suit, SUIT), (arm_far, SUIT), (arm_near, SUIT), (hand, SKIN),
             (head, HEAD), (jaw, HEAD), (tent_a, TENT), (tent_b, TENT), (tent_c, TENT),
             (drip_a, SLIME), (drop, SLIME), (drip_b, SLIME), (cap, CAP), (visor, CAP), (beak, ASH),
             (bottle, BEER), (foam, FOAM)]
    body = union(leg_a, leg_b, foot_a, foot_b, suit, arm_far, arm_near, hand, head, jaw, tent_a, tent_b, tent_c, drip_a, drop, drip_b,
                 cap, visor, beak, bottle, foam)
    items = [(beak, (36, 26, 46)), (chain, GOLD), (foam, FOAM[1]), (bottle, BEER[1])]
    eyes = [(OX + 13.4 + hx, OY + 10.6 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(23), SUIT[1])
    _suit_stripes(c, img, suit, arm_far, arm_near, leg_a, bob)
    _cap_seam(c, img, cap, visor, bob, hx)
    _suckers(c, img, tent_a, bob)
    _husks(c, img, bob)
    _cigarette(c, img, bob, -1)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 13, OY + 18.2, OX + 18, OY + 19.2 + mouth)
        paint(img, mth, BLACK)
    _smoke(c, img, bob, -1)
    _fly_squid(c, img, bob)
    return img


def _suit_stripes(c, img, suit, sleeve_a, sleeve_b, leg, bob):
    for dx in (0, 2, 4):
        a = c.mask()
        c.line(a, [(OX + 6 + dx, OY + 21), (OX + 3 + dx, OY + 30)], 1)
        paint(img, inter(a, suit), STRIPE)
    for dx in (0, 2, 4):
        b = c.mask()
        c.line(b, [(OX + 26.5 + dx, OY + 21), (OX + 29.5 + dx, OY + 29.5)], 1)
        paint(img, inter(b, suit), STRIPE)
    for dx in (0, 2, 4):
        l = c.mask()
        c.line(l, [(OX + 20.5 + dx, OY + 32), (OX + 21.5 + dx, OY + 38)], 1)
        paint(img, inter(l, leg), STRIPE)
    seam = c.mask()
    c.line(seam, [(OX + 17, OY + 19), (OX + 17, OY + 32)], 1)
    paint(img, inter(seam, suit), SUIT[2])


def _cap_seam(c, img, cap, visor, bob, hx):
    for dx in range(-5, 6, 3):
        seam = c.mask()
        c.line(seam, [(OX + 16 + hx + dx, OY + 2.6 + bob), (OX + 17 + hx + dx, OY + 5.4 + bob)], 1)
        paint(img, inter(seam, cap), CAP[2])
    band = c.mask()
    c.line(band, [(OX + 8 + hx, OY + 5.8 + bob), (OX + 24 + hx, OY + 5.2 + bob)], 1)
    paint(img, inter(band, cap), CAP[2])
    shine = c.mask()
    c.line(shine, [(OX + 12 + hx, OY + 3.4 + bob), (OX + 18 + hx, OY + 3 + bob)], 1)
    paint(img, inter(shine, cap), (255, 160, 170))
    dent = c.mask()
    c.line(dent, [(OX + 20 + hx, OY + 4 + bob), (OX + 22 + hx, OY + 5.6 + bob)], 1)
    paint(img, inter(dent, visor), CAP[2])


def _suckers(c, img, tent, bob):
    for x, y in [(8.6, 20), (12.8, 23), (17.4, 24), (22.6, 23), (26.4, 20)]:
        dot = c.mask()
        c.blob(dot, OX + x, OY + y + bob, 0.6, 0.6, 290 + int(x), 0.2, 6)
        paint(img, inter(dot, tent), TENT[2])


def _husks(c, img, bob):
    for x, y in [(11.4, 21), (13, 25), (19, 22), (24, 21), (26.6, 19)]:
        px(img, int(round((OX + x) * c.k)), int(round((OY + y + bob) * c.k)), (208, 176, 92))
    for x, y in [(12, 19), (21, 23), (25, 17)]:
        px(img, int(round((OX + x) * c.k)), int(round((OY + y + bob) * c.k)), (140, 106, 44))


def _cigarette(c, img, bob, s):
    body = c.mask()
    c.line(body, [(OX + 19.4, OY + 16.2 + bob), (OX + 19.4 + 7 * s, OY + 14.4 + bob)], 1)
    paint(img, body, (238, 234, 220))
    tip = c.mask()
    c.rect(tip, OX + 22.6 + (0 if s > 0 else 1.4), OY + 15.2 + bob, OX + 23.6 + (0 if s > 0 else 1.4), OY + 15.8 + bob)
    paint(img, tip, (176, 120, 60))
    ex = OX + 19.4 + 7 * s
    ey = OY + 14.4 + bob
    px(img, int(round((ex - s * 0.4) * c.k)), int(round(ey * c.k)), (255, 120, 30))
    px(img, int(round((ex - s * 1.2) * c.k)), int(round((ey + 0.4) * c.k)), (255, 226, 120))


def _smoke(c, img, bob, s):
    for x, y in [(27.5, 12.4), (29.4, 10), (30.4, 6.6), (28.6, 4)]:
        puff = c.mask()
        c.blob(puff, OX + x, OY + y + bob, 1.4, 1.2, 300 + int(x), 0.5, 8)
        paint(img, puff, (176, 176, 186))
    for x, y in [(28.4, 11.2), (30, 7.6)]:
        px(img, int(round((OX + x) * c.k)), int(round((OY + y + bob) * c.k)), (230, 230, 236))


def _fly_squid(c, img, bob):
    for x, y in [(31.6, 8), (5.4, 15)]:
        px(img, int(round((OX + x) * c.k)), int(round((OY + y + bob) * c.k)), BLACK)
        px(img, int(round((OX + x - 1) * c.k)), int(round((OY + y - 1 + bob) * c.k)), BLACK)


def _frame(view, i, n, k, walk):
    c = KCanvas(HW, HH, k)
    p = math.tau * i / n
    s = math.sin(p)
    if walk:
        bob = -round(abs(s) * 1.4)
        ll = round(max(0, s) * 3)
        lr = round(max(0, -s) * 3)
        hx = round(math.sin(p - 0.6) * 0.8)
        blink = False
        mouth = 0
        look = round(math.sin(p) * 0.6)
        sa = round(s * 4)
        sb = -round(s * 4)
        la = round(max(0, math.cos(p)) * 2)
        lb = round(max(0, -math.cos(p)) * 2)
        arm = round(s * 3)
    else:
        bob = -1 if 2 <= i <= 4 else 0
        ll = lr = 0
        hx = 1 if i in (3, 4) else 0
        blink = i == 6
        mouth = 1 if i in (3, 4) else 0
        look = -1 if i in (5, 6) else 0
        sa = sb = la = lb = arm = 0
    if view == "side":
        return _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth)
    if view == "back":
        return _back(c, bob, ll, lr, hx, blink, mouth)
    return _front(c, bob, ll, lr, hx, blink, mouth, look)


def frames(K):
    rows = []
    for v in ("side", "back", "front"):
        rows.append((v, [_frame(v, i, 8, K, True) for i in range(8)]))
    for v in ("side", "back", "front"):
        rows.append(("idle_" + v, [_frame(v, i, 8, K, False) for i in range(8)]))
    return rows
