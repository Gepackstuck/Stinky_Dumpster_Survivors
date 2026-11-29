"""Герой Blogger: гнилой зомби-блогер с розовыми волосами, кольцом света, золотой цепью,
оторванной нижней челюстью на жиле, червём из глазницы, голым телефоном на селфи-палке
и рёбрами с сердечком-лайком в рваном худи. Босой. Ряды: side/back/front + idle_*, по 8 кадров.
frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, blob, dilate4, inter, minus, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11
FOOT = 51

SKIN = ramp3((182, 226, 152), (132, 184, 102), (72, 118, 54))
HAIR = ramp3((255, 130, 245), (224, 30, 208), (138, 8, 128))
HOOD = ramp3((196, 92, 242), (138, 42, 188), (74, 18, 112))
HOOD4 = (62, 20, 86)
PANTS = ramp3((100, 100, 114), (70, 70, 86), (42, 42, 56))
HALO = ramp3((255, 255, 242), (255, 238, 138), (206, 170, 58))
PHONE = ramp3((78, 78, 92), (36, 36, 46), (14, 14, 20))
GLOW = ramp3((205, 255, 250), (92, 240, 230), (20, 148, 158))
GOLD = ramp3((255, 232, 112), (226, 180, 40), (140, 100, 20))
BONE = ramp3((246, 240, 216), (198, 192, 160), (128, 120, 94))
HEART = ramp3((255, 150, 190), (232, 40, 110), (140, 8, 60))
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 31 - ll), (OX + 15, OY + 31 - ll), (OX + 14.5, OY + 37 - ll), (OX + 11.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 18, OY + 31 - lr), (OX + 22, OY + 31 - lr), (OX + 21.5, OY + 37 - lr), (OX + 18.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 14.5, OY + 40 - ll), (OX + 10.5, OY + 40 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 18.5, OY + 37 - lr), (OX + 21.5, OY + 37 - lr), (OX + 22.5, OY + 38 - lr), (OX + 22.5, OY + 40 - lr), (OX + 18.5, OY + 40 - lr)])
    hood = c.mask()
    c.blob(hood, OX + 17 + hx, OY + 16 + bob, 10, 5, 101, 0.7, 12)
    coat = c.mask()
    c.poly(coat, [(OX + 6, OY + 18), (OX + 28, OY + 18), (OX + 30, OY + 33), (OX + 4, OY + 33)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 7, OY + 20 + bob), (OX + 2, OY + 30)], 5)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 26, OY + 20 + bob), (OX + 31, OY + 15 + bob)], 4)
    hand = c.mask()
    c.blob(hand, OX + 31, OY + 14 + bob, 2, 2, 102, 0.2, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 7, 7, 103, 0.8, 14)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 7 + bob, 8, 3, 104, 1.0, 12)
    for sx in range(5):
        c.line(hair, [(OX + 9 + hx + sx * 4, OY + 8 + bob), (OX + 10 + hx + sx * 4, OY + 2 + bob - (sx % 2))], 2)
    jaw = c.mask()
    c.blob(jaw, OX + 13 + hx, OY + 22 + bob, 4.5, 2.5, 105, 0.4, 10)
    nose = c.mask()
    c.blob(nose, OX + 16 + hx, OY + 14 + bob, 2, 2, 106, 0.3, 8)
    stick = c.mask()
    c.line(stick, [(OX + 31, OY + 14 + bob), (OX + 32, OY + 6 + bob)], 1)
    phone = c.mask()
    c.rect(phone, OX + 29, OY + 1 + bob, OX + 35, OY + 6 + bob)
    screen = c.mask()
    c.rect(screen, OX + 30, OY + 2 + bob, OX + 34, OY + 5 + bob)
    halo_o = c.mask()
    c.blob(halo_o, OX + 17 + hx, OY - 1 + bob, 10, 3.4, 107, 0.15, 14)
    halo_i = c.mask()
    c.blob(halo_i, OX + 17 + hx, OY - 1 + bob, 7.6, 1.9, 108, 0.15, 12)
    halo = minus(halo_o, halo_i)
    neck = c.mask()
    c.rect(neck, OX + 15 + hx, OY + 18 + bob, OX + 19 + hx, OY + 20 + bob)
    chain = c.mask()
    c.line(chain, [(OX + 12 + hx, OY + 18 + bob), (OX + 17 + hx, OY + 21 + bob), (OX + 22 + hx, OY + 18 + bob)], 2)
    shade_l = c.mask()
    c.blob(shade_l, OX + 12 + hx, OY + 13 + bob, 2.4, 1.4, 109, 0.4, 8)
    shade_r = c.mask()
    c.blob(shade_r, OX + 21 + hx, OY + 12 + bob, 3.0, 1.6, 110, 0.4, 8)
    parts = [(legs, PANTS), (feet, SKIN), (coat, HOOD), (hood, HOOD), (sl_l, HOOD), (sl_r, HOOD), (neck, SKIN), (head, SKIN), (jaw, SKIN), (hair, HAIR), (hand, SKIN)]
    body = union(legs, feet, coat, hood, sl_l, sl_r, neck, head, jaw, hair, nose, hand, stick, phone, halo)
    items = [(stick, PHONE[2]), (phone, PHONE[1]), (screen, GLOW[1]), (halo, HALO[1]), (nose, (120, 168, 92)), (shade_l, (44, 74, 62)), (shade_r, (44, 74, 62))]
    eyes = [(OX + 13 + hx, OY + 11 + bob, 2, 1, 1 + look, 0), (OX + 21 + hx, OY + 10 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(21), HOOD[1])
    _torn(c, img, coat, bob)
    _holes(c, img, coat, bob)
    _ribs(c, img, bob)
    _chain(c, img, hx, bob)
    _hair_strands(c, img, hair, bob)
    _eye_bags(c, img, hx, bob)
    _halo_glow(c, img, halo, bob, bob)
    _jaw_gap(c, img, jaw, bob, hx)
    _teeth(c, img, bob, hx)
    _worm(c, img, bob, hx)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 13 + hx, OY + 17, OX + 20 + hx, OY + 18 + mouth)
        paint(img, mth, BLACK)
    _phone_glow(c, img, phone, screen, bob)
    _blood(c, img, bob, hx)
    _fly(c, img, bob, hx, 0)
    _fly(c, img, bob, hx, 1)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 31 - ll), (OX + 15, OY + 31 - ll), (OX + 14.5, OY + 37 - ll), (OX + 11.5, OY + 37 - ll)])
    c.poly(legs, [(OX + 18, OY + 31 - lr), (OX + 22, OY + 31 - lr), (OX + 21.5, OY + 37 - lr), (OX + 18.5, OY + 37 - lr)])
    feet = c.mask()
    c.poly(feet, [(OX + 11.5, OY + 37 - ll), (OX + 14.5, OY + 37 - ll), (OX + 14.5, OY + 40 - ll), (OX + 10.5, OY + 40 - ll), (OX + 10.5, OY + 38 - ll)])
    c.poly(feet, [(OX + 18.5, OY + 37 - lr), (OX + 21.5, OY + 37 - lr), (OX + 22.5, OY + 38 - lr), (OX + 22.5, OY + 40 - lr), (OX + 18.5, OY + 40 - lr)])
    hood = c.mask()
    c.blob(hood, OX + 17 + hx, OY + 17 + bob, 11, 6, 111, 0.9, 12)
    coat = c.mask()
    c.poly(coat, [(OX + 6, OY + 18), (OX + 28, OY + 18), (OX + 30, OY + 33), (OX + 4, OY + 33)])
    sl_l = c.mask()
    c.line(sl_l, [(OX + 7, OY + 19 + bob), (OX + 2, OY + 29)], 5)
    sl_r = c.mask()
    c.line(sl_r, [(OX + 26, OY + 19 + bob), (OX + 31, OY + 16 + bob)], 4)
    hand = c.mask()
    c.blob(hand, OX + 31, OY + 15 + bob, 2, 2, 112, 0.2, 8)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 12 + bob, 7, 7, 113, 0.8, 14)
    hair = c.mask()
    c.blob(hair, OX + 17 + hx, OY + 8 + bob, 8, 5, 114, 1.0, 12)
    for sx in range(5):
        c.line(hair, [(OX + 9 + hx + sx * 4, OY + 9 + bob), (OX + 10 + hx + sx * 4, OY + 2 + bob - (sx % 2))], 2)
    stick = c.mask()
    c.line(stick, [(OX + 30, OY + 14 + bob), (OX + 33, OY + 6 + bob)], 1)
    phone = c.mask()
    c.rect(phone, OX + 30, OY + 1 + bob, OX + 36, OY + 6 + bob)
    screen = c.mask()
    c.rect(screen, OX + 31, OY + 2 + bob, OX + 35, OY + 5 + bob)
    halo_o = c.mask()
    c.blob(halo_o, OX + 17 + hx, OY - 1 + bob, 10, 3.4, 115, 0.15, 14)
    halo_i = c.mask()
    c.blob(halo_i, OX + 17 + hx, OY - 1 + bob, 7.6, 1.9, 116, 0.15, 12)
    halo = minus(halo_o, halo_i)
    parts = [(legs, PANTS), (feet, SKIN), (coat, HOOD), (hood, HOOD), (sl_l, HOOD), (sl_r, HOOD), (head, SKIN), (hair, HAIR), (hand, SKIN)]
    body = union(legs, feet, coat, hood, sl_l, sl_r, head, hair, hand, stick, phone, halo)
    items = [(stick, PHONE[2]), (phone, PHONE[1]), (screen, GLOW[1]), (halo, HALO[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(22), HOOD[1])
    _torn(c, img, coat, bob)
    _holes(c, img, coat, bob)
    _hair_strands(c, img, hair, bob)
    _halo_glow(c, img, halo, bob, 0)
    _phone_glow(c, img, phone, screen, bob)
    _fly(c, img, bob, hx, 0)
    _fly(c, img, bob, hx, 1)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 31 - la), (OX + 18, OY + 31 - la), (OX + 18 + sa, OY + 37 - la), (OX + 14 + sa, OY + 37 - la)])
    c.poly(leg_a, [(OX + 14 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la), (OX + 12 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 31 - lb), (OX + 18, OY + 31 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 14 + sb, OY + 37 - lb)])
    c.poly(leg_b, [(OX + 14 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb), (OX + 12 + sb, OY + 37 - lb)])
    hood = c.mask()
    c.blob(hood, OX + 18 + hx, OY + 16 + bob, 9, 5, 121, 0.7, 12)
    coat = c.mask()
    c.poly(coat, [(OX + 9, OY + 18), (OX + 27, OY + 18), (OX + 29, OY + 33), (OX + 7, OY + 33)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 20, OY + 20), (OX + 20 - arm, OY + 30)], 4)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 14, OY + 20 + bob), (OX + 15 + arm, OY + 16 + bob)], 4)
    hand = c.mask()
    c.blob(hand, OX + 15 + arm, OY + 15 + bob, 2, 2, 122, 0.2, 8)
    head = c.mask()
    c.blob(head, OX + 15 + hx, OY + 12 + bob, 6, 7, 123, 0.8, 12)
    hair = c.mask()
    c.blob(hair, OX + 15 + hx, OY + 7 + bob, 6, 3, 124, 1.0, 12)
    for sx in range(4):
        c.line(hair, [(OX + 10 + hx + sx * 3, OY + 8 + bob), (OX + 10 + hx + sx * 3, OY + 2 + bob - (sx % 2))], 2)
    jaw = c.mask()
    c.blob(jaw, OX + 12 + hx, OY + 20 + bob, 4, 2, 125, 0.4, 10)
    nose = c.mask()
    c.poly(nose, [(OX + 9 + hx, OY + 13 + bob), (OX + 6 + hx, OY + 15 + bob), (OX + 9 + hx, OY + 16 + bob)])
    stick = c.mask()
    c.line(stick, [(OX + 13 + arm, OY + 10 + bob), (OX + 4, OY + 6 + bob)], 1)
    phone = c.mask()
    c.rect(phone, OX + 2, OY + 1 + bob, OX + 7, OY + 6 + bob)
    screen = c.mask()
    c.rect(screen, OX + 2, OY + 2 + bob, OX + 5, OY + 5 + bob)
    halo_o = c.mask()
    c.blob(halo_o, OX + 16 + hx, OY - 1 + bob, 8, 3.4, 126, 0.15, 14)
    halo_i = c.mask()
    c.blob(halo_i, OX + 16 + hx, OY - 1 + bob, 6, 1.9, 127, 0.15, 12)
    halo = minus(halo_o, halo_i)
    chain = c.mask()
    c.line(chain, [(OX + 10, OY + 18 + bob), (OX + 14, OY + 20 + bob), (OX + 18, OY + 18 + bob)], 1)
    shade = c.mask()
    c.blob(shade, OX + 12 + hx, OY + 13 + bob, 2.2, 1.4, 128, 0.4, 8)
    parts = [(leg_a, PANTS), (leg_b, PANTS), (coat, HOOD), (hood, HOOD), (arm_far, HOOD), (arm_near, HOOD), (head, SKIN), (jaw, SKIN), (hair, HAIR), (hand, SKIN)]
    body = union(leg_a, leg_b, coat, hood, arm_far, arm_near, head, jaw, hair, nose, hand, stick, phone, halo, chain)
    items = [(stick, PHONE[2]), (phone, PHONE[1]), (screen, GLOW[1]), (halo, HALO[1]), (chain, GOLD[1]), (nose, (120, 168, 92)), (shade, (44, 74, 62))]
    eyes = [(OX + 12 + hx, OY + 11 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(23), HOOD[1])
    _torn(c, img, coat, bob)
    _holes(c, img, coat, bob)
    _hair_strands(c, img, hair, bob)
    _halo_glow(c, img, halo, bob, 0)
    _jaw_gap(c, img, jaw, bob, hx)
    _worm(c, img, bob, hx)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    if mouth:
        mth = c.mask()
        c.rect(mth, OX + 8 + hx, OY + 17, OX + 14 + hx, OY + 18 + mouth)
        paint(img, mth, BLACK)
    _phone_glow(c, img, phone, screen, bob)
    _blood(c, img, bob, hx)
    _fly(c, img, bob, hx, 0)
    return img


def _torn(c, img, coat, bob):
    for cx in range(6, 31, 4):
        torn = c.mask()
        c.line(torn, [(cx, OY + 32 + bob), (cx + 1, OY + 34 + bob)], 1)
        paint(img, inter(torn, coat), HOOD4)


def _holes(c, img, coat, bob):
    for x0, y0, x1, y1, seed in [(OX + 8, OY + 24, OX + 11, OY + 27, 131), (OX + 22, OY + 22, OX + 26, OY + 25, 132)]:
        hole = c.mask()
        c.blob(hole, (x0 + x1) / 2.0, (y0 + y1) / 2.0 + bob, (x1 - x0) / 2.0, (y1 - y0) / 2.0, seed, 0.6, 8)
        paint(img, inter(hole, coat), HOOD4)
        rot = c.mask()
        c.blob(rot, x0 + 1, y0 + 2 + bob, 1, 1, seed + 3, 0.4, 6)
        paint(img, inter(rot, hole), (60, 180, 110))


def _ribs(c, img, bob):
    hole = c.mask()
    c.poly(hole, [(OX + 12, OY + 21 + bob), (OX + 24, OY + 21 + bob), (OX + 23, OY + 29 + bob), (OX + 13, OY + 29 + bob)])
    paint(img, hole, (32, 24, 40))
    for ry in (23, 25, 27):
        rib = c.mask()
        c.line(rib, [(OX + 13, OY + ry + bob), (OX + 18, OY + ry + 1 + bob)], 1)
        c.line(rib, [(OX + 19, OY + ry + 1 + bob), (OX + 23, OY + ry + bob)], 1)
        paint(img, inter(rib, hole), BONE[1])
    heart = c.mask()
    c.blob(heart, OX + 17, OY + 24 + bob, 2, 2, 133, 0.3, 8)
    c.blob(heart, OX + 20, OY + 24 + bob, 2, 2, 134, 0.3, 8)
    c.poly(heart, [(OX + 15, OY + 24 + bob), (OX + 22, OY + 24 + bob), (OX + 18.5, OY + 28 + bob)])
    paint(img, inter(heart, hole), HEART[1])
    shine = c.mask()
    c.blob(shine, OX + 16, OY + 23 + bob, 1, 1, 135, 0.2, 6)
    paint(img, inter(shine, hole), HEART[0])


def _chain(c, img, hx, bob):
    m = c.mask()
    c.line(m, [(OX + 8 + hx, OY + 19 + bob), (OX + 10 + hx, OY + 24 + bob), (OX + 12 + hx, OY + 27 + bob)], 2)
    paint(img, m, GOLD[1])
    for gx, gy in ((OX + 9, OY + 21), (OX + 10, OY + 23), (OX + 11, OY + 25), (OX + 12, OY + 27)):
        px(img, int(round((gx + hx) * c.k)), int(round((gy + bob) * c.k)), GOLD[0])


def _hair_strands(c, img, hair, bob):
    for sx in range(4):
        strand = c.mask()
        c.line(strand, [(OX + 11 + sx * 4, OY + 5 + bob), (OX + 12 + sx * 4, OY + 9 + bob)], 1)
        paint(img, inter(strand, hair), HAIR[2])


def _eye_bags(c, img, hx, bob):
    for ex, ey, rx, seed in [(OX + 13 + hx, OY + 13 + bob, 2.4, 141), (OX + 21 + hx, OY + 13 + bob, 3.2, 142)]:
        bag = c.mask()
        c.blob(bag, ex, ey, rx, 1.2, seed, 0.5, 8)
        paint(img, bag, (78, 46, 96))
        pit = c.mask()
        c.blob(pit, ex - rx * 0.4, ey, 1.0, 0.8, seed + 5, 0.4, 6)
        paint(img, pit, (44, 24, 58))


def _halo_glow(c, img, halo, bob, pulse):
    inner = c.mask()
    blob(inner, (OX + 17) * c.k, (OY - 1 + bob) * c.k, 7.0 * c.k, 1.5 * c.k, random.Random(136), 0.15, 12)
    glow = minus(halo, inner)
    paint(img, glow, HALO[0] if pulse else HALO[1])
    for gx in range(-9, 10, 3):
        s = c.mask()
        c.line(s, [(OX + 17 + gx, OY - 4 + bob), (OX + 17 + gx * 0.8, OY - 5 + bob)], 1)
        paint(img, s, HALO[0] if pulse else HALO[1])


def _jaw_gap(c, img, jaw, bob, hx):
    gap = c.mask()
    c.rect(gap, OX + 9 + hx, OY + 19 + bob, OX + 18 + hx, OY + 22 + bob)
    paint(img, inter(gap, jaw), (110, 20, 40))
    tendon = c.mask()
    c.line(tendon, [(OX + 17 + hx, OY + 22 + bob), (OX + 19 + hx, OY + 18 + bob)], 1)
    paint(img, tendon, SKIN[2])


def _teeth(c, img, bob, hx):
    for tx in (OX + 10, OX + 12, OX + 14):
        t = c.mask()
        c.rect(t, tx + hx, OY + 23 + bob, tx + 1 + hx, OY + 24 + bob)
        paint(img, t, BONE[1])


def _worm(c, img, bob, hx):
    worm = c.mask()
    c.line(worm, [(OX + 12 + hx, OY + 11 + bob), (OX + 11 + hx, OY + 8 + bob), (OX + 13 + hx, OY + 5 + bob), (OX + 11 + hx, OY + 2 + bob)], 2)
    paint(img, worm, (242, 208, 168))
    head = c.mask()
    c.blob(head, OX + 10 + hx, OY + 2 + bob, 1.2, 1.2, 137, 0.2, 6)
    paint(img, head, (190, 90, 90))
    px(img, int((OX + 9.5 + hx) * c.k), int((OY + 2 + bob) * c.k), BLACK)


def _phone_glow(c, img, phone, screen, bob):
    edge = minus(inter(dilate4(screen), phone), screen)
    paint(img, edge, GLOW[0])
    for cr in range(3):
        crack = c.mask()
        c.line(crack, [(OX + 30 + cr * 1.5, OY + 2 + bob), (OX + 31 + cr, OY + 5 + bob)], 1)
        paint(img, inter(crack, screen), PHONE[2])


def _blood(c, img, bob, hx):
    drip = c.mask()
    c.rect(drip, OX + 11 + hx, OY + 21 + bob, OX + 12 + hx, OY + 24 + bob)
    px(img, int(round((OX + 11 + hx) * c.k)), int(round((OY + 24 + bob) * c.k)), (200, 20, 50))
    paint(img, drip, (200, 20, 50))
    slime = c.mask()
    c.blob(slime, OX + 26, OY + 26 + bob, 2.5, 2.0, 138, 0.6, 8)
    paint(img, slime, (120, 200, 90))
    mold = c.mask()
    c.blob(mold, OX + 13, OY + 33 + bob, 2.0, 1.4, 139, 0.6, 8)
    paint(img, mold, (170, 210, 70))


def _fly(c, img, bob, hx, n):
    flyx = OX + 6 + round(hx * 0.5) + n * 24
    flyy = OY + 2 + bob + n * 3
    px(img, int(flyx * c.k), int(flyy * c.k), BLACK)
    px(img, int((flyx - 1) * c.k), int((flyy - 1) * c.k), BLACK)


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
