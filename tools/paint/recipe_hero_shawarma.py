"""Герой-шаурма: жирный рулет лаваша с вывалившейся начинкой, поварской колпак в пятнах, чёрные усы,
красный нос, вертел с мясом в руке и мухи над ним, жир и пот текут, из рулета торчат волос и крысиный
хвост, мясной хвост шевелится и косится глазом. Босой. Ряды: side/back/front + idle_*, по 8 кадров.
frames(K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, inter, paint, px, union
from layers import KCanvas, ramp3, render

HW, HH = 48, 56
OX, OY = 7, 11
FOOT = 51

LAVASH = ramp3((246, 214, 156), (208, 168, 100), (146, 104, 50))
MEAT = ramp3((192, 92, 66), (146, 56, 42), (92, 30, 22))
CABBAGE = ramp3((210, 242, 154), (158, 208, 96), (90, 138, 52))
HAT = ramp3((248, 248, 240), (202, 202, 194), (136, 136, 130))
SKIN = ramp3((244, 200, 170), (218, 168, 136), (150, 102, 78))
MOUST = ramp3((66, 56, 52), (42, 34, 32), (22, 18, 18))
SAUCE = ramp3((160, 96, 36), (116, 62, 20), (68, 32, 8))
SPIT = ramp3((200, 202, 210), (148, 150, 158), (88, 90, 100))
RATTAIL = ramp3((236, 172, 172), (196, 120, 120), (126, 62, 62))
RIM = (80, 255, 60)


def _front(c, bob, ll, lr, hx, blink, mouth, look):
    leg_l = c.mask()
    c.poly(leg_l, [(OX + 13.5, OY + 31 - ll), (OX + 17.5, OY + 31 - ll), (OX + 17, OY + 37 - ll), (OX + 14, OY + 37 - ll)])
    leg_r = c.mask()
    c.poly(leg_r, [(OX + 24.5, OY + 31 - lr), (OX + 20.5, OY + 31 - lr), (OX + 21, OY + 37 - lr), (OX + 24, OY + 37 - lr)])
    foot_l = c.mask()
    c.poly(foot_l, [(OX + 14, OY + 37 - ll), (OX + 16, OY + 37 - ll), (OX + 17, OY + 38 - ll), (OX + 17, OY + 40 - ll), (OX + 13, OY + 40 - ll), (OX + 13, OY + 38 - ll)])
    foot_r = c.mask()
    c.poly(foot_r, [(OX + 24, OY + 37 - lr), (OX + 22, OY + 37 - lr), (OX + 21, OY + 38 - lr), (OX + 21, OY + 40 - lr), (OX + 25, OY + 40 - lr), (OX + 25, OY + 38 - lr)])
    wrap = c.mask()
    c.poly(wrap, [(OX + 6, OY + 19), (OX + 28, OY + 19), (OX + 26, OY + 24), (OX + 22, OY + 29), (OX + 17, OY + 34), (OX + 13, OY + 29), (OX + 8, OY + 24)])
    filling = c.mask()
    c.poly(filling, [(OX + 14, OY + 19), (OX + 24, OY + 19), (OX + 24, OY + 25), (OX + 19, OY + 29), (OX + 14, OY + 26)])
    cabbage = c.mask()
    c.poly(cabbage, [(OX + 11, OY + 20), (OX + 14, OY + 19), (OX + 14, OY + 26), (OX + 11, OY + 25)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 9, OY + 20), (OX + 5, OY + 29)], 3)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 25, OY + 20), (OX + 29, OY + 29)], 3)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 14 + bob, 7, 7, 141, 0.5, 14)
    moust_a = c.mask()
    c.blob(moust_a, OX + 13.5 + hx, OY + 17.4 + bob, 2.6, 1.7, 142, 0.5, 8)
    moust_b = c.mask()
    c.blob(moust_b, OX + 20.5 + hx, OY + 17.4 + bob, 2.6, 1.7, 143, 0.5, 8)
    nose = c.mask()
    c.blob(nose, OX + 17 + hx, OY + 15.8 + bob, 2.3, 2.0, 144, 0.3, 8)
    hat = c.mask()
    c.poly(hat, [(OX + 12, OY + 5.5), (OX + 22, OY + 5.5), (OX + 23, OY + 1), (OX + 20, OY + 0.5), (OX + 13, OY + 0.5), (OX + 11, OY + 1)])
    band = c.mask()
    c.rect(band, OX + 11.5, OY + 5.5, OX + 22.5, OY + 7.5)
    spit = c.mask()
    c.rect(spit, OX + 2.5, OY + 12, OX + 3.5, OY + 34)
    stack_a = c.mask()
    c.blob(stack_a, OX + 3, OY + 20, 3, 2.2, 145, 0.5, 10)
    stack_b = c.mask()
    c.blob(stack_b, OX + 3, OY + 24, 3.4, 2.4, 146, 0.5, 10)
    stack_c = c.mask()
    c.blob(stack_c, OX + 3, OY + 28.5, 3.0, 2.4, 147, 0.5, 10)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4.5, OY + 31, 2, 2, 148, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 29, OY + 30, 2, 2, 149, 0.3, 8)
    meat_tail = c.mask()
    c.line(meat_tail, [(OX + 17, OY + 33), (OX + 15, OY + 35.5), (OX + 12.5, OY + 37)], 2)
    rat_tail = c.mask()
    c.line(rat_tail, [(OX + 24, OY + 26), (OX + 29, OY + 29), (OX + 31, OY + 34)], 1)
    parts = [(leg_l, SKIN), (leg_r, SKIN), (foot_l, SKIN), (foot_r, SKIN), (spit, SPIT), (stack_a, MEAT), (stack_b, MEAT), (stack_c, MEAT), (wrap, LAVASH), (filling, MEAT), (cabbage, CABBAGE), (arm_l, SKIN), (arm_r, SKIN), (head, SKIN), (moust_a, MOUST), (moust_b, MOUST), (nose, SAUCE), (hat, HAT), (band, HAT), (meat_tail, MEAT), (rat_tail, RATTAIL)]
    body = union(leg_l, leg_r, foot_l, foot_r, spit, stack_a, stack_b, stack_c, wrap, filling, cabbage, arm_l, arm_r, head, moust_a, moust_b, nose, hat, band, hand_l, hand_r, meat_tail, rat_tail)
    items = [(hand_l, SKIN[1]), (hand_r, SKIN[1])]
    eyes = [(OX + 14 + hx, OY + 13 + bob, 2, 1, 1 + look, 0), (OX + 20.5 + hx, OY + 12.5 + bob, 3, 2, -1 + look, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(41), LAVASH[1])
    _wrap_seams(c, img, wrap, bob)
    _sauce_runs(c, img, wrap, filling, bob)
    _grease(c, img, wrap, head, bob, hx)
    _hat_stains(c, img, hat, band, bob)
    _meat_eye(c, img, bob)
    _hair(c, img, bob)
    _flies(c, img, bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _mouth_slit(c, img, bob, mouth, hx)
    return img


def _back(c, bob, ll, lr, hx, blink, mouth):
    leg_l = c.mask()
    c.poly(leg_l, [(OX + 13.5, OY + 31 - ll), (OX + 17.5, OY + 31 - ll), (OX + 17, OY + 37 - ll), (OX + 14, OY + 37 - ll)])
    leg_r = c.mask()
    c.poly(leg_r, [(OX + 24.5, OY + 31 - lr), (OX + 20.5, OY + 31 - lr), (OX + 21, OY + 37 - lr), (OX + 24, OY + 37 - lr)])
    foot_l = c.mask()
    c.poly(foot_l, [(OX + 14, OY + 37 - ll), (OX + 16, OY + 37 - ll), (OX + 17, OY + 38 - ll), (OX + 17, OY + 40 - ll), (OX + 13, OY + 40 - ll), (OX + 13, OY + 38 - ll)])
    foot_r = c.mask()
    c.poly(foot_r, [(OX + 24, OY + 37 - lr), (OX + 22, OY + 37 - lr), (OX + 21, OY + 38 - lr), (OX + 21, OY + 40 - lr), (OX + 25, OY + 40 - lr), (OX + 25, OY + 38 - lr)])
    wrap = c.mask()
    c.poly(wrap, [(OX + 6, OY + 19), (OX + 28, OY + 19), (OX + 26, OY + 24), (OX + 22, OY + 29), (OX + 17, OY + 34), (OX + 13, OY + 29), (OX + 8, OY + 24)])
    arm_l = c.mask()
    c.line(arm_l, [(OX + 9, OY + 20), (OX + 5, OY + 29)], 3)
    arm_r = c.mask()
    c.line(arm_r, [(OX + 25, OY + 20), (OX + 29, OY + 29)], 3)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 14 + bob, 7, 7, 150, 0.5, 14)
    hat = c.mask()
    c.poly(hat, [(OX + 12, OY + 5.5), (OX + 22, OY + 5.5), (OX + 23, OY + 1), (OX + 20, OY + 0.5), (OX + 13, OY + 0.5), (OX + 11, OY + 1)])
    band = c.mask()
    c.rect(band, OX + 11.5, OY + 5.5, OX + 22.5, OY + 7.5)
    spit = c.mask()
    c.rect(spit, OX + 2.5, OY + 12, OX + 3.5, OY + 34)
    stack_a = c.mask()
    c.blob(stack_a, OX + 3, OY + 20, 3, 2.2, 151, 0.5, 10)
    stack_b = c.mask()
    c.blob(stack_b, OX + 3, OY + 24, 3.4, 2.4, 152, 0.5, 10)
    stack_c = c.mask()
    c.blob(stack_c, OX + 3, OY + 28.5, 3.0, 2.4, 153, 0.5, 10)
    hand_l = c.mask()
    c.blob(hand_l, OX + 4.5, OY + 31, 2, 2, 154, 0.3, 8)
    hand_r = c.mask()
    c.blob(hand_r, OX + 29, OY + 30, 2, 2, 155, 0.3, 8)
    meat_tail = c.mask()
    c.line(meat_tail, [(OX + 17, OY + 33), (OX + 16, OY + 35.5), (OX + 13.5, OY + 37)], 2)
    rat_tail = c.mask()
    c.line(rat_tail, [(OX + 25, OY + 26), (OX + 30, OY + 29), (OX + 32, OY + 34)], 1)
    parts = [(leg_l, SKIN), (leg_r, SKIN), (foot_l, SKIN), (foot_r, SKIN), (spit, SPIT), (stack_a, MEAT), (stack_b, MEAT), (stack_c, MEAT), (wrap, LAVASH), (arm_l, SKIN), (arm_r, SKIN), (head, SKIN), (hat, HAT), (band, HAT), (meat_tail, MEAT), (rat_tail, RATTAIL)]
    body = union(leg_l, leg_r, foot_l, foot_r, spit, stack_a, stack_b, stack_c, wrap, arm_l, arm_r, head, hat, band, hand_l, hand_r, meat_tail, rat_tail)
    items = [(hand_l, SKIN[1]), (hand_r, SKIN[1])]
    img = render(c, body, parts, RIM, [], items, random.Random(42), LAVASH[1])
    _wrap_seams(c, img, wrap, bob)
    _grease(c, img, wrap, head, bob, hx)
    _hat_stains(c, img, hat, band, bob)
    _meat_eye(c, img, bob)
    _hair(c, img, bob)
    _flies(c, img, bob)
    return img


def _side(c, bob, sa, sb, la, lb, arm, hx, blink, mouth):
    leg_a = c.mask()
    c.poly(leg_a, [(OX + 14, OY + 31 - la), (OX + 18, OY + 31 - la), (OX + 18 + sa, OY + 37 - la), (OX + 14 + sa, OY + 37 - la)])
    c.poly(leg_a, [(OX + 14 + sa, OY + 37 - la), (OX + 18 + sa, OY + 37 - la), (OX + 18 + sa, OY + 40 - la), (OX + 11 + sa, OY + 40 - la), (OX + 11 + sa, OY + 38 - la), (OX + 12 + sa, OY + 37 - la)])
    leg_b = c.mask()
    c.poly(leg_b, [(OX + 14, OY + 31 - lb), (OX + 18, OY + 31 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 14 + sb, OY + 37 - lb)])
    c.poly(leg_b, [(OX + 14 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 37 - lb), (OX + 18 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 40 - lb), (OX + 11 + sb, OY + 38 - lb), (OX + 12 + sb, OY + 37 - lb)])
    wrap = c.mask()
    c.poly(wrap, [(OX + 7, OY + 19), (OX + 26, OY + 19), (OX + 25, OY + 24), (OX + 21, OY + 29), (OX + 17, OY + 34), (OX + 13, OY + 29), (OX + 9, OY + 24)])
    filling = c.mask()
    c.poly(filling, [(OX + 8, OY + 21), (OX + 13, OY + 19), (OX + 14, OY + 27), (OX + 9, OY + 26)])
    arm_far = c.mask()
    c.line(arm_far, [(OX + 20, OY + 20), (OX + 25, OY + 29)], 3)
    arm_near = c.mask()
    c.line(arm_near, [(OX + 12, OY + 20), (OX + 7 + arm, OY + 29)], 3)
    head = c.mask()
    c.blob(head, OX + 17 + hx, OY + 14 + bob, 6.8, 7, 156, 0.5, 14)
    moust = c.mask()
    c.blob(moust, OX + 12 + hx, OY + 17.2 + bob, 3.2, 1.7, 157, 0.5, 8)
    nose = c.mask()
    c.blob(nose, OX + 11 + hx, OY + 15 + bob, 2.2, 2.0, 158, 0.3, 8)
    hat = c.mask()
    c.poly(hat, [(OX + 12, OY + 5.5), (OX + 23, OY + 5.5), (OX + 24, OY + 1), (OX + 21, OY + 0.5), (OX + 13, OY + 0.5), (OX + 11, OY + 1)])
    band = c.mask()
    c.rect(band, OX + 11.5, OY + 5.5, OX + 23.5, OY + 7.5)
    spit = c.mask()
    c.rect(spit, OX + 3, OY + 12, OX + 4, OY + 34)
    stack_a = c.mask()
    c.blob(stack_a, OX + 3.5, OY + 20, 3, 2.2, 159, 0.5, 10)
    stack_b = c.mask()
    c.blob(stack_b, OX + 3.5, OY + 24, 3.4, 2.4, 160, 0.5, 10)
    stack_c = c.mask()
    c.blob(stack_c, OX + 3.5, OY + 28.5, 3.0, 2.4, 161, 0.5, 10)
    hand_near = c.mask()
    c.blob(hand_near, OX + 5, OY + 31, 2, 2, 162, 0.3, 8)
    hand_far = c.mask()
    c.blob(hand_far, OX + 25, OY + 30, 2, 2, 163, 0.3, 8)
    meat_tail = c.mask()
    c.line(meat_tail, [(OX + 16, OY + 33), (OX + 14, OY + 35.5), (OX + 11.5, OY + 37)], 2)
    rat_tail = c.mask()
    c.line(rat_tail, [(OX + 23, OY + 26), (OX + 29, OY + 28), (OX + 32, OY + 33)], 1)
    parts = [(leg_a, SKIN), (leg_b, SKIN), (spit, SPIT), (stack_a, MEAT), (stack_b, MEAT), (stack_c, MEAT), (wrap, LAVASH), (filling, MEAT), (arm_far, SKIN), (arm_near, SKIN), (head, SKIN), (moust, MOUST), (nose, SAUCE), (hat, HAT), (band, HAT), (meat_tail, MEAT), (rat_tail, RATTAIL)]
    body = union(leg_a, leg_b, spit, stack_a, stack_b, stack_c, wrap, filling, arm_far, arm_near, head, moust, nose, hat, band, hand_near, hand_far, meat_tail, rat_tail)
    items = [(hand_near, SKIN[1]), (hand_far, SKIN[1])]
    eyes = [(OX + 14 + hx, OY + 13.2 + bob, 3, 2, -1, 1)]
    img = render(c, body, parts, RIM, eyes, items, random.Random(43), LAVASH[1])
    _wrap_seams(c, img, wrap, bob)
    _sauce_runs(c, img, wrap, filling, bob)
    _grease(c, img, wrap, head, bob, hx)
    _hat_stains(c, img, hat, band, bob)
    _meat_eye(c, img, bob)
    _hair(c, img, bob)
    _flies(c, img, bob)
    if blink:
        for cx, cy, r, _p, _x, _y in eyes:
            lid = c.mask()
            c.line(lid, [(cx - r, cy), (cx + r, cy)], 1)
            paint(img, lid, BLACK)
    _mouth_slit_side(c, img, bob, mouth, hx)
    return img


def _wrap_seams(c, img, wrap, bob):
    for pts in (((8, 22), (16, 26)), ((16, 26), (12, 31)), ((12, 31), (17, 33)), ((24, 21), (19, 25))):
        seam = c.mask()
        c.line(seam, [(OX + pts[0][0], OY + pts[0][1] + bob), (OX + pts[1][0], OY + pts[1][1] + bob)], 1)
        paint(img, inter(seam, wrap), (120, 80, 36))
    edge = c.mask()
    c.line(edge, [(OX + 10, OY + 19 + bob), (OX + 24, OY + 19 + bob)], 1)
    paint(img, inter(edge, wrap), (150, 108, 54))


def _sauce_runs(c, img, wrap, filling, bob):
    for x, y0, y1 in ((15, 26, 31), (18.5, 27, 33), (13, 24, 28)):
        run = c.mask()
        c.line(run, [(OX + x, OY + y0 + bob), (OX + x, OY + y1 + bob)], 1)
        paint(img, inter(run, wrap), SAUCE[1])
    for x, y in ((16.4, 20.5), (18, 23.5), (15.2, 22.8)):
        bit = c.mask()
        c.rect(bit, OX + x, OY + y + bob, OX + x + 1.6, OY + y + 1.4 + bob)
        paint(img, inter(bit, union(wrap, filling)), CABBAGE[0])


def _grease(c, img, wrap, head, bob, hx):
    for x, y in ((13, 31), (22, 30), (24.5, 27)):
        drip = c.mask()
        c.line(drip, [(OX + x, OY + y + bob), (OX + x, OY + y + 2.6 + bob)], 1)
        paint(img, inter(drip, wrap), (238, 214, 92))
    for x, y in ((17.5, 34.5), (19.5, 36), (26.5, 33)):
        px(img, int(round((OX + x) * c.k)), int(round((OY + y + bob) * c.k)), (238, 214, 92))
    for x, y in ((12.5, 15.5), (22, 15)):
        sweat = c.mask()
        c.rect(sweat, OX + x + hx, OY + y + bob, OX + x + 1 + hx, OY + y + 2 + bob)
        paint(img, inter(sweat, head), (150, 232, 120))


def _hat_stains(c, img, hat, band, bob):
    for x, y, rx, ry in ((14, 2.6, 1.8, 1.3), (20, 2, 1.4, 1.1), (18.5, 6, 2.0, 0.9)):
        stain = c.mask()
        c.blob(stain, OX + x, OY + y + bob, rx, ry, 170 + x, 0.4, 8)
        paint(img, inter(stain, union(hat, band)), (176, 138, 74))
    fold = c.mask()
    c.line(fold, [(OX + 12, OY + 3.6 + bob), (OX + 22, OY + 2.6 + bob)], 1)
    paint(img, inter(fold, hat), HAT[2])


def _hair(c, img, bob):
    for pts in (((9, 22), (6, 17)), ((10, 23), (5.5, 20)), ((21.5, 19), (24, 15.5))):
        strand = c.mask()
        c.line(strand, [(OX + pts[0][0], OY + pts[0][1] + bob), (OX + pts[1][0], OY + pts[1][1] + bob)], 1)
        paint(img, strand, MOUST[1])


def _meat_eye(c, img, bob):
    eye = c.mask()
    c.blob(eye, OX + 13, OY + 36 + bob, 1.2, 1.0, 180, 0.2, 8)
    paint(img, eye, WHITE)
    px(img, int(round((OX + 13) * c.k)), int(round((OY + 36 + bob) * c.k)), BLACK)


def _mouth_slit(c, img, bob, mouth, hx):
    mth = c.mask()
    c.rect(mth, OX + 15.2 + hx, OY + 18.6 + bob, OX + 19 + hx, OY + 19.2 + mouth + bob)
    paint(img, mth, BLACK)


def _mouth_slit_side(c, img, bob, mouth, hx):
    mth = c.mask()
    c.line(mth, [(OX + 8.5 + hx, OY + 18.2 + bob), (OX + 13.2 + hx, OY + 18.6 + mouth + bob)], 1)
    paint(img, mth, BLACK)


def _flies(c, img, bob):
    for dx, dy in ((6, 14), (1, 17), (7, 10)):
        fx = OX + dx
        fy = OY + dy + bob
        px(img, int(fx * c.k), int(fy * c.k), BLACK)
        px(img, int((fx - 1) * c.k), int((fy - 1) * c.k), BLACK)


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
