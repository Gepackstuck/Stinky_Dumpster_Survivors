"""Shield bearer: гопник с крышкой от бачка вместо щита. Ржавая круглая крышка
в вмятинах и крови, из-за неё торчат злые глаза и кепка, во второй руке лом,
в зубах семечки.
Ряды: walk 8, attack 6, hurt 3, death 8. frames(K) -> [(имя_ряда, [Image])]."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, minus, paint, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 52
OLD_H = 60
FOOT = 46

TRACK = ramp3((70, 86, 158), (40, 52, 110), (18, 24, 60))
SKIN = ramp3((226, 202, 176), (188, 158, 126), (108, 84, 62))
CAP = ramp3((96, 92, 104), (64, 60, 72), (30, 28, 36))
LID = ramp3((214, 128, 66), (162, 82, 36), (84, 38, 16))
METAL = ramp3((186, 188, 200), (128, 130, 146), (62, 64, 78))
BOOT = ramp3((104, 72, 54), (70, 46, 32), (32, 20, 14))
BLOOD = (146, 22, 38)
RUST = (206, 106, 40)


def _shield_bearer(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)

    torso = c.mask()
    c.blob(torso, 26, 25, 17.5, 12, 401, 0.8, 18)
    leg_a = c.mask()
    c.rect(leg_a, 15.6, 36, 21, 45 - legs * 0.8)
    leg_b = c.mask()
    c.rect(leg_b, 30, 36, 35.4, 45 - (1 - legs) * 0.8)
    boot_a = c.mask()
    c.blob(boot_a, 18.4, 44.6 - legs * 0.8, 3.9, 2.2, 402, 0.3, 10)
    boot_b = c.mask()
    c.blob(boot_b, 32.8, 44.6 - (1 - legs) * 0.8, 3.9, 2.2, 403, 0.3, 10)

    arm_l = c.mask()
    c.line(arm_l, [(12, 24), (8.6, 31), (7.6, 35)], 5.6)
    hand_l = c.mask()
    c.blob(hand_l, 7.4, 37, 3, 2.8, 404, 0.4, 10)
    arm_r = c.mask()
    c.line(arm_r, [(39, 25), (42.4, 22.6), (44.4, 20.8)], 5.2)
    hand_r = c.mask()
    c.blob(hand_r, 44, 20, 3, 2.8, 405, 0.4, 10)

    crow = c.mask()
    c.line(crow, [(42.4, 26.4), (43.6, 20), (44.6, 14), (45, 11.6)], 3)
    c.line(crow, [(45, 11.6), (45.8, 9.8), (44.4, 9.6)], 2.4)
    c.line(crow, [(42.4, 26.4), (41.6, 29.2)], 2.4)

    head = c.mask()
    c.blob(head, 26, 12.4, 7.6, 7.2, 406, 0.6, 14)
    cap = c.mask()
    c.blob(cap, 25.6, 6.6, 8.8, 3.8, 407, 0.6, 14)
    peak = c.mask()
    c.blob(peak, 33.4, 7.8, 3.6, 1.7, 408, 0.4, 10)

    lid = c.mask()
    c.blob(lid, 26, 30, 17.5, 14, 409, 0.35, 20)

    parts = [
        (torso, TRACK),
        (leg_a, TRACK),
        (leg_b, TRACK),
        (boot_a, BOOT),
        (boot_b, BOOT),
        (arm_l, TRACK),
        (arm_r, TRACK),
        (hand_l, SKIN),
        (hand_r, SKIN),
        (head, SKIN),
        (cap, CAP),
        (peak, CAP),
        (crow, METAL),
        (lid, LID),
    ]
    body_sil = union(torso, leg_a, leg_b, boot_a, boot_b, arm_l, arm_r, hand_l, hand_r, head, cap, peak, crow, lid)
    eyes = [(23, 10.4, 2.6, 2, 1, 1), (29.6, 10.8, 2, 1.6, -1, 0)]
    img = render(c, body_sil, parts, RIM_ENEMY, eyes, [], random.Random(44), LID[1])

    stripes = c.mask()
    for j in range(3):
        c.line(stripes, [(9.4 + j * 1.6, 25), (6.6 + j * 1.6, 35)], 1)
    paint(img, inter(stripes, arm_l), (228, 226, 214))

    tabs = c.mask()
    c.line(tabs, [(40.4, 24.4), (44, 21.6)], 1)
    paint(img, inter(tabs, arm_r), (228, 226, 214))

    ring = minus(lid, c.mask())
    inner = c.mask()
    c.blob(inner, 26, 30, 15.6, 12.2, 410, 0.3, 20)
    ring = minus(lid, inner)
    paint(img, ring, LID[0])

    for j in range(10):
        a = math.tau * j / 10
        bx = 26 + math.cos(a) * 14.8
        by = 30 + math.sin(a) * 11.4
        c.px(bx, by, LID[2])
        c.px(bx + 0.4, by - 0.4, (214, 158, 96))

    for dx_, dy_, rx_, ry_ in ((21, 25.6, 3.6, 2), (31.4, 33.4, 3, 1.7), (25, 35, 2.6, 1.4)):
        dent = c.mask()
        c.line(dent, [(dx_ - rx_, dy_), (dx_, dy_ + ry_), (dx_ + rx_, dy_)], 1)
        paint(img, inter(dent, lid), LID[2])
        lip = c.mask()
        c.line(lip, [(dx_ - rx_ + 0.6, dy_ - 0.8), (dx_, dy_ - 0.2), (dx_ + rx_ - 0.6, dy_ - 0.8)], 1)
        paint(img, inter(lip, lid), LID[0])

    for rx_, ry_, rr in ((18.6, 31.6, 2.6), (33, 27.4, 2.2), (24.4, 34.4, 1.8)):
        splat = c.mask()
        c.blob(splat, rx_, ry_, rr, rr * 0.8, 411 + int(rx_), 0.6, 10)
        paint(img, inter(splat, lid), BLOOD)
        c.px(rx_ + rr * 0.4, ry_ + rr, BLOOD)
        c.px(rx_ + rr * 0.4, ry_ + rr + 1.4, BLOOD)

    for gx, gy, gr, gc, gs in ((16.6, 25.4, 2.6, (118, 178, 56), 360), (34.6, 36.4, 2.2, (86, 140, 42), 361), (22.4, 37.6, 1.8, (226, 208, 70), 362)):
        gunk = c.mask()
        c.blob(gunk, gx, gy, gr, gr * 0.8, gs, 0.6, 8)
        paint(img, inter(gunk, lid), gc)

    for sx in (14.4, 22.4, 34):
        streak = c.mask()
        c.line(streak, [(sx, 21 + (sx % 3)), (sx - 0.6, 27 + (sx % 4))], 1)
        paint(img, inter(streak, lid), RUST)

    handle = c.mask()
    c.line(handle, [(22.6, 32), (22.6, 28.2), (29.6, 28), (29.6, 32)], 1.4)
    paint(img, inter(handle, lid), METAL[2])
    bolts = c.mask()
    for bxx in (22.6, 29.6):
        c.rect(bolts, bxx - 0.8, 27.2, bxx + 0.8, 28.6)
    paint(img, inter(bolts, lid), METAL[1])

    brows = c.mask()
    c.line(brows, [(20.4, 8.6), (24, 9.8)], 1)
    c.line(brows, [(31.6, 9.4), (28.6, 8.8)], 1)
    paint(img, brows, CAP[2])

    jowl = c.mask()
    c.line(jowl, [(20.4, 12.6), (22.4, 14.6)], 1)
    c.line(jowl, [(31.6, 12.6), (29.6, 14.6)], 1)
    paint(img, inter(jowl, head), SKIN[2])

    mw = 4.6
    top = 13.6
    mh = 0.6 + mouth * 1.6
    mth = c.mask()
    c.poly(mth, [(26 - mw, top), (26 + mw, top - 0.3), (26 + mw - 0.4, top + mh), (26, top + mh + 0.7), (26 - mw + 0.4, top + mh)])
    paint(img, mth, BLACK)
    if mouth:
        for j in range(3):
            x = 23.4 + j * 2.2
            tooth = c.mask()
            c.poly(tooth, [(x, top), (x + 1.4, top - 0.2), (x + 0.8, top + 1)])
            paint(img, inter(tooth, mth), WHITE)

    for sx, sy in ((19.6, 15.2), (32.6, 14.8), (24, 15.4)):
        husk = c.mask()
        c.blob(husk, sx, sy, 1.4, 0.9, 415 + int(sx), 0.4, 6)
        paint(img, husk, (188, 176, 138))

    if squint:
        for ex, ey in ((23, 10.4), (29.6, 10.8)):
            lid_eye = c.mask()
            c.line(lid_eye, [(ex - 2.6, ey + 0.2), (ex + 2.6, ey - 0.2)], 2)
            paint(img, lid_eye, BLACK)
    return img


def frames(K):
    return [
        ("walk", _walk(_shield_bearer, 8, K, "waddle")),
        ("attack", _attack(_shield_bearer, 6, K)),
        ("hurt", _hurt(_shield_bearer, 3, K)),
        ("death", _death(_shield_bearer, 8, K, OLD_W, OLD_H, LID[1], LID[2], 16)),
    ]
