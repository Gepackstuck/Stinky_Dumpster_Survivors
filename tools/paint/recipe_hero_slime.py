"""Герой Slime: Гриша, зелёный комок канализационной слизи с глазами на стеблях,
длинным языком и мелкими коричневыми ножками. Внутри плавает мусор: ботинок, кости,
ёршик и резиновая утка. Коричневая жижа капает, мухи, довольная тупая ухмылка. Босой.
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

SLIME = ramp3((190, 255, 162), (108, 220, 112), (40, 138, 64))
SLIME2 = ramp3((222, 255, 204), (156, 240, 168), (82, 178, 96))
TONGUE = ramp3((255, 158, 194), (232, 90, 148), (152, 30, 92))
LEG = ramp3((166, 124, 78), (122, 86, 48), (66, 42, 22))
SLUDGE = ramp3((182, 138, 76), (126, 88, 44), (64, 40, 18))
BOOT = ramp3((154, 106, 68), (108, 70, 40), (56, 34, 18))
BONE = ramp3((250, 246, 226), (216, 208, 184), (152, 146, 122))
DUCK = ramp3((255, 234, 122), (248, 198, 44), (176, 122, 16))
BRUSH = ramp3((156, 210, 244), (54, 146, 206), (20, 72, 124))
EYEBALL = ramp3((250, 250, 244), (226, 226, 216), (162, 162, 156))
RIM = (80, 255, 60)


def _body(c, bob):
    low = c.mask()
    c.blob(low, OX + 17, OY + 27.4 + bob, 13.6, 10.6, 501, 1.4, 18)
    top = c.mask()
    c.blob(top, OX + 17, OY + 16.6 + bob, 9.4, 8, 502, 1.2, 16)
    lump = c.mask()
    c.blob(lump, OX + 26, OY + 30 + bob, 4.4, 4, 503, 1.0, 12)
    return union(low, top, lump)


def _legs(c, ll, lr):
    legs = c.mask()
    c.poly(legs, [(OX + 11, OY + 36 - ll), (OX + 14.4, OY + 36 - ll), (OX + 14.4, OY + 39.4 - ll), (OX + 11, OY + 39.4 - ll), (OX + 12, OY + 38.4 - ll)])
    c.poly(legs, [(OX + 23, OY + 36 - lr), (OX + 19.6, OY + 36 - lr), (OX + 19.6, OY + 39.4 - lr), (OX + 23, OY + 39.4 - lr), (OX + 22, OY + 38.4 - lr)])
    c.blob(legs, OX + 12, OY + 39.6 - ll, 2.6, 1.5, 504, 0.4, 10)
    c.blob(legs, OX + 21, OY + 39.6 - lr, 2.6, 1.5, 505, 0.4, 10)
    return legs


def _stalks(c, bob, hx, far):
    st_a = c.mask()
    c.line(st_a, [(OX + 12 + hx, OY + 13 + bob), (OX + 11 + hx, OY + 9 + bob), (OX + 10 + hx, OY + 5.4 + bob)], 2)
    st_b = c.mask()
    c.line(st_b, [(OX + 22 + hx, OY + 13.4 + bob), (OX + 24 + hx, OY + 9 + bob), (OX + 25.4 + hx, OY + 5 + bob)], 2)
    if far:
        st_a = c.mask()
        c.line(st_a, [(OX + 12 + hx, OY + 13 + bob), (OX + 12.6 + hx, OY + 9 + bob), (OX + 13.6 + hx, OY + 6 + bob)], 2)
    return st_a, st_b


def _garbage_front(c, bob):
    boot = c.mask()
    c.poly(boot, [(OX + 6.6, OY + 28.6 + bob), (OX + 10.4, OY + 28 + bob), (OX + 10.8, OY + 31.4 + bob), (OX + 12.4, OY + 31.6 + bob), (OX + 12.2, OY + 33.4 + bob), (OX + 6.8, OY + 33.6 + bob)])
    bone_a = c.mask()
    c.line(bone_a, [(OX + 18, OY + 31.4 + bob), (OX + 23, OY + 34.6 + bob)], 1)
    bone_b = c.mask()
    c.line(bone_b, [(OX + 18.4, OY + 34.8 + bob), (OX + 23.4, OY + 31.6 + bob)], 1)
    brush = c.mask()
    c.line(brush, [(OX + 20.6, OY + 24.4 + bob), (OX + 26.6, OY + 23 + bob)], 1)
    bristle = c.mask()
    for dy in (-1.2, 0, 1.2):
        c.line(bristle, [(OX + 26.6, OY + 23 + bob), (OX + 28, OY + 23 + dy + bob)], 1)
    duck = c.mask()
    c.blob(duck, OX + 11.4, OY + 22.4 + bob, 2.2, 1.9, 506, 0.3, 10)
    duck_head = c.mask()
    c.blob(duck_head, OX + 12.8, OY + 20.8 + bob, 1.3, 1.3, 507, 0.2, 8)
    duck_beak = c.mask()
    c.poly(duck_beak, [(OX + 13.8, OY + 20.8 + bob), (OX + 15, OY + 21.2 + bob), (OX + 13.8, OY + 21.8 + bob)])
    return boot, union(bone_a, bone_b), union(brush, bristle), duck, union(duck_head, duck_beak)


def _garbage_back(c, bob):
    boot = c.mask()
    c.poly(boot, [(OX + 7.6, OY + 28 + bob), (OX + 11.2, OY + 27.6 + bob), (OX + 11.6, OY + 31 + bob), (OX + 7.8, OY + 31.2 + bob)])
    bone = c.mask()
    c.line(bone, [(OX + 18.4, OY + 31.4 + bob), (OX + 23, OY + 34.4 + bob)], 1)
    c.line(bone, [(OX + 22.6, OY + 31.2 + bob), (OX + 18.8, OY + 34.6 + bob)], 1)
    brush = c.mask()
    c.line(brush, [(OX + 21, OY + 25 + bob), (OX + 26.6, OY + 23.6 + bob)], 1)
    duck = c.mask()
    c.blob(duck, OX + 13, OY + 22.6 + bob, 2.2, 1.9, 508, 0.3, 10)
    return boot, bone, brush, duck


def _tongue(c, bob):
    t = c.mask()
    c.line(t, [(OX + 19.4, OY + 19.6 + bob), (OX + 20.6, OY + 23 + bob), (OX + 18.8, OY + 27 + bob), (OX + 20.2, OY + 30.4 + bob)], 3)
    tip = c.mask()
    c.blob(tip, OX + 20.4, OY + 30.8 + bob, 1.9, 1.6, 509, 0.3, 8)
    return union(t, tip)


def _drips(c, bob):
    out = c.mask()
    for x0, y0, y1 in [(5.6, 34.4, 38), (23, 36.4, 39), (29.6, 33, 36)]:
        d = c.mask()
        c.line(d, [(OX + x0, OY + y0 + bob), (OX + x0, OY + y1 + bob)], 1)
        drop = c.mask()
        c.blob(drop, OX + x0, OY + y1 + 0.6 + bob, 0.9, 1.1, 510 + int(x0), 0.4, 8)
        out = union(out, d, drop)
    return out


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    legs = _legs(c, ll, lr)
    body = _body(c, bob)
    st_a, st_b = _stalks(c, bob, hx, False)
    tongue = _tongue(c, bob)
    drip = _drips(c, bob)
    boot, bone, brush, duck, duck_beak = _garbage_front(c, bob)
    parts = [(legs, LEG), (body, SLIME), (st_a, SLIME2), (st_b, SLIME2), (drip, SLUDGE),
             (boot, BOOT), (bone, BONE), (brush, BRUSH), (duck, DUCK), (duck_beak, DUCK),
             (tongue, TONGUE)]
    sil = union(legs, body, st_a, st_b, drip, tongue)
    items = [(boot, BOOT[1]), (bone, BONE[1]), (brush, BRUSH[1]), (duck, DUCK[1]), (duck_beak, (246, 150, 40))]
    eyes = [(OX + 10 + hx, OY + 4.6 + bob, 2, 1, 1 + look, 0), (OX + 25.4 + hx, OY + 4 + bob, 3, 2, -1 + look, 1)]
    img = render(c, sil, parts, RIM, eyes, items, random.Random(41), SLIME[1])
    _duck_eye(c, img, bob)
    _bubbles(c, img, bob)
    _mouth_grin(c, img, bob, hx)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    else:
        _veins(c, img, eyes[1])
    if mouth:
        jaw = c.mask()
        c.rect(jaw, OX + 14, OY + 20.6, OX + 20, OY + 21.8 + mouth)
        paint(img, jaw, BLACK)
    _gloss(c, img, bob)
    _flies(c, img, bob)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    legs = _legs(c, ll, lr)
    body = _body(c, bob)
    st_a, st_b = _stalks(c, bob, hx, True)
    tip_a = c.mask()
    c.blob(tip_a, OX + 13.6 + hx, OY + 5.4 + bob, 1.7, 1.7, 511, 0.3, 8)
    tip_b = c.mask()
    c.blob(tip_b, OX + 25.4 + hx, OY + 5 + bob, 2.3, 2.3, 512, 0.3, 8)
    drip = _drips(c, bob)
    boot, bone, brush, duck = _garbage_back(c, bob)
    parts = [(legs, LEG), (body, SLIME), (st_a, SLIME2), (st_b, SLIME2), (tip_a, EYEBALL), (tip_b, EYEBALL),
             (drip, SLUDGE), (boot, BOOT), (bone, BONE), (brush, BRUSH), (duck, DUCK)]
    sil = union(legs, body, st_a, st_b, tip_a, tip_b, drip)
    items = [(boot, BOOT[2]), (bone, BONE[2]), (brush, BRUSH[2]), (duck, DUCK[2])]
    img = render(c, sil, parts, RIM, [], items, random.Random(42), SLIME[1])
    _bubbles(c, img, bob)
    _gloss(c, img, bob)
    _flies(c, img, bob)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    legs = c.mask()
    c.poly(legs, [(OX + 14 + sa, OY + 36 - la), (OX + 17.4 + sa, OY + 36 - la), (OX + 17.4 + sa, OY + 39.4 - la), (OX + 14 + sa, OY + 39.4 - la), (OX + 15 + sa, OY + 38.4 - la)])
    c.poly(legs, [(OX + 19 + sb, OY + 36 - lb), (OX + 22.4 + sb, OY + 36 - lb), (OX + 22.4 + sb, OY + 39.4 - lb), (OX + 19 + sb, OY + 39.4 - lb), (OX + 20 + sb, OY + 38.4 - lb)])
    c.blob(legs, OX + 14.6 + sa, OY + 39.6 - la, 2.8, 1.5, 513, 0.4, 10)
    c.blob(legs, OX + 20 + sb, OY + 39.6 - lb, 2.8, 1.5, 514, 0.4, 10)
    low = c.mask()
    c.blob(low, OX + 17, OY + 27.4 + bob, 13.4, 10.6, 521, 1.4, 18)
    top = c.mask()
    c.blob(top, OX + 15, OY + 16.6 + bob, 9.2, 8, 522, 1.2, 16)
    body = union(low, top)
    st_near = c.mask()
    c.line(st_near, [(OX + 11 + hx, OY + 13 + bob), (OX + 8.6 + hx, OY + 9 + bob), (OX + 8 + hx, OY + 5.6 + bob)], 2)
    st_far = c.mask()
    c.line(st_far, [(OX + 18 + hx, OY + 13 + bob), (OX + 19.6 + hx, OY + 9.4 + bob), (OX + 19.8 + hx, OY + 6.4 + bob)], 2)
    tip_far = c.mask()
    c.blob(tip_far, OX + 19.8 + hx, OY + 6 + bob, 1.7, 1.7, 523, 0.3, 8)
    tongue = c.mask()
    c.line(tongue, [(OX + 9.8, OY + 19.2 + bob), (OX + 5.6, OY + 22.4 + bob), (OX + 5, OY + 27.2 + bob)], 3)
    tip = c.mask()
    c.blob(tip, OX + 5, OY + 27.8 + bob, 2, 1.7, 524, 0.3, 8)
    tongue = union(tongue, tip)
    drip = _drips(c, bob)
    boot = c.mask()
    c.poly(boot, [(OX + 15.4, OY + 31 + bob), (OX + 19.6, OY + 30.6 + bob), (OX + 20.4, OY + 33.6 + bob), (OX + 15.8, OY + 34 + bob)])
    bone = c.mask()
    c.line(bone, [(OX + 18.4, OY + 25.6 + bob), (OX + 22.6, OY + 28.4 + bob)], 1)
    c.line(bone, [(OX + 22.4, OY + 25.2 + bob), (OX + 18.6, OY + 28.6 + bob)], 1)
    brush = c.mask()
    c.line(brush, [(OX + 11, OY + 30 + bob), (OX + 16, OY + 28.6 + bob)], 1)
    for dy in (-1.2, 0, 1.2):
        c.line(brush, [(OX + 11, OY + 30 + bob), (OX + 9.6, OY + 30 + dy + bob)], 1)
    duck = c.mask()
    c.blob(duck, OX + 12.4, OY + 24 + bob, 2.2, 1.9, 525, 0.3, 10)
    duck_head = c.mask()
    c.blob(duck_head, OX + 10.8, OY + 22.4 + bob, 1.3, 1.3, 526, 0.2, 8)
    duck_beak = c.mask()
    c.poly(duck_beak, [(OX + 9.6, OY + 22.4 + bob), (OX + 8.4, OY + 22.8 + bob), (OX + 9.6, OY + 23.4 + bob)])
    parts = [(legs, LEG), (body, SLIME), (st_near, SLIME2), (st_far, SLIME2), (tip_far, SLIME2), (drip, SLUDGE),
             (boot, BOOT), (bone, BONE), (brush, BRUSH), (duck, DUCK), (duck_beak, DUCK), (tongue, TONGUE)]
    sil = union(legs, body, st_near, st_far, tip_far, drip, tongue)
    items = [(boot, BOOT[1]), (bone, BONE[1]), (brush, BRUSH[1]), (duck, DUCK[1]), (duck_beak, (246, 150, 40))]
    eyes = [(OX + 8 + hx, OY + 5 + bob, 3, 2, -1, 1)]
    img = render(c, sil, parts, RIM, eyes, items, random.Random(43), SLIME[1])
    _duck_eye(c, img, bob)
    _bubbles(c, img, bob)
    _mouth_grin_side(c, img, bob, hx)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    else:
        _veins(c, img, eyes[0])
    if mouth:
        jaw = c.mask()
        c.rect(jaw, OX + 8, OY + 21, OX + 13, OY + 22.2 + mouth)
        paint(img, jaw, BLACK)
    _gloss(c, img, bob)
    _flies(c, img, bob)
    return img


def _duck_eye(c, img, bob):
    dex = int(round((OX + 13.2) * c.k))
    dey = int(round((OY + 20.4 + bob) * c.k))
    px(img, dex, dey, BLACK)
    px(img, int(round((OX + 14) * c.k)), int(round((OY + 21.4 + bob) * c.k)), (250, 174, 40))


def _bubbles(c, img, bob):
    for x, y, r in [(9, 26, 1.5), (17, 34.6, 1.2), (24, 28.4, 1.7), (13, 18.4, 1.1), (27, 32.6, 1.3)]:
        b = c.mask()
        c.blob(b, OX + x, OY + y + bob, r, r, 530 + int(x), 0.3, 8)
        paint(img, b, SLIME2[0])
    for x, y in [(9, 25.4), (24, 27.4)]:
        px(img, int(round((OX + x) * c.k)), int(round((OY + y + bob) * c.k)), (240, 255, 226))


def _mouth_grin(c, img, bob, hx):
    mth = c.mask()
    c.line(mth, [(OX + 12.4 + hx, OY + 18.8 + bob), (OX + 16.6 + hx, OY + 20.4 + bob), (OX + 20.6 + hx, OY + 18.6 + bob)], 1)
    paint(img, mth, BLACK)
    for x, y in [(13.6, 19.8), (19.6, 19.6)]:
        px(img, int(round((OX + x + hx) * c.k)), int(round((OY + y + bob) * c.k)), (246, 244, 220))


def _mouth_grin_side(c, img, bob, hx):
    mth = c.mask()
    c.line(mth, [(OX + 6.2 + hx, OY + 18.4 + bob), (OX + 10 + hx, OY + 20 + bob), (OX + 13.6 + hx, OY + 18.8 + bob)], 1)
    paint(img, mth, BLACK)
    px(img, int(round((OX + 10 + hx) * c.k)), int(round((OY + 20.2 + bob) * c.k)), (246, 244, 220))


def _veins(c, img, eye):
    cx, cy, r, _p, _x, _y = eye
    for dx, dy in [(-0.6, 0.7), (0.7, 0.5), (0.4, -0.7)]:
        px(img, int(round((cx + dx * r) * c.k)), int(round((cy + dy * r) * c.k)), (200, 60, 90))


def _gloss(c, img, bob):
    for x, y in [(9, 15), (13, 19), (21, 13.6), (26, 25)]:
        g = c.mask()
        c.blob(g, OX + x, OY + y + bob, 1.2, 0.9, 540 + int(x), 0.3, 8)
        paint(img, g, (232, 255, 214))
    for x, y in [(4.6, 30), (30, 28), (16, 37.4)]:
        px(img, int(round((OX + x) * c.k)), int(round((OY + y + bob) * c.k)), SLIME[2])


def _flies(c, img, bob):
    for x, y in [(7, 1.6), (28.6, 2.4)]:
        px(img, int(round((OX + x) * c.k)), int(round((OY + y + bob) * c.k)), BLACK)
        px(img, int(round((OX + x + 1) * c.k)), int(round((OY + y - 1 + bob) * c.k)), BLACK)
        px(img, int(round((OX + x - 1) * c.k)), int(round((OY + y - 1.4 + bob) * c.k)), (150, 150, 160))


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
