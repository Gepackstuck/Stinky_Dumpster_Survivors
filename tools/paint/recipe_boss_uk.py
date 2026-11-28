"""The Management Company: обшарпанная будка ЖЭКа на двух гигантских
чешуйчатых куриных лапах. В окошке злая чиновница в бигудях орёт и швыряет
бумажки и печати, на крыше табличка, ржавые трубы текут бурой жижей, красный
дисковый телефон висит на шнуре, в трубе-руке занесена огромная печать.
Ряды: walk 12, attack/act2..act4 8, hurt 4, death 14."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from PIL import Image

from gen_art import BLACK, dilate4, inter, minus, paint, union
from layers import KCanvas, ramp3, render

import boss_anim
import recipe_enemies
from recipe_enemies import RIM_BOSS

OLD_W = 112
OLD_H = 128
FOOT = 122
ACTS = ["attack", "act2", "act3", "act4"]

PAD = 10.5

BOOTH = ramp3((232, 184, 122), (192, 138, 72), (112, 72, 28))
RUST = ramp3((226, 118, 54), (166, 70, 28), (92, 34, 12))
SIGN = ramp3((234, 64, 58), (176, 32, 38), (96, 14, 22))
SCALE = ramp3((252, 210, 104), (214, 154, 46), (138, 86, 20))
CLAW = ramp3((250, 244, 222), (210, 194, 158), (138, 118, 82))
PAPER = ramp3((255, 248, 216), (226, 210, 166), (156, 140, 104))
PHONE = ramp3((234, 58, 54), (178, 28, 30), (104, 10, 14))
SLUDGE = ramp3((168, 106, 46), (120, 68, 24), (72, 38, 12))
SKIN = ramp3((250, 198, 168), (222, 152, 124), (150, 94, 70))
HAIR = ramp3((228, 208, 242), (184, 160, 212), (114, 96, 146))
INK = (86, 52, 132)
INK_R = ramp3((122, 84, 182), (86, 52, 132), (46, 24, 78))
CORD = ramp3((74, 62, 70), (44, 34, 42), (14, 10, 14))
HOLE = ramp3((58, 36, 56), (30, 16, 30), (12, 6, 14))


class _Pad:
    def __init__(self, canvas, pad):
        self._c = canvas
        self.pad = pad
        self.k = canvas.k
        self.w = canvas.w
        self.h = canvas.h
        self.img = canvas.img

    def mask(self):
        return self._c.mask()

    def blob(self, m, cx, cy, rx, ry, seed, jitter=0.8, n=16):
        self._c.blob(m, cx + self.pad, cy + self.pad, rx, ry, seed, jitter, n)

    def rect(self, m, x0, y0, x1, y1):
        self._c.rect(m, x0 + self.pad, y0 + self.pad, x1 + self.pad, y1 + self.pad)

    def poly(self, m, pts):
        self._c.poly(m, [(x + self.pad, y + self.pad) for x, y in pts])

    def line(self, m, pts, width=1):
        self._c.line(m, [(x + self.pad, y + self.pad) for x, y in pts], width)

    def px(self, x, y, color):
        self._c.px(x + self.pad, y + self.pad, color)


def _letter(c, m, x0, y0, w, h, kind):
    if kind == "zh":
        c.line(m, [(x0 + w * 0.5, y0), (x0 + w * 0.5, y0 + h)], 1.6)
        c.line(m, [(x0, y0), (x0 + w, y0 + h)], 1.6)
        c.line(m, [(x0 + w, y0), (x0, y0 + h)], 1.6)
    elif kind == "e":
        c.line(m, [(x0 + w, y0), (x0, y0 + h * 0.5), (x0 + w, y0 + h)], 1.6)
        c.line(m, [(x0 + w * 0.9, y0 + h * 0.5), (x0 + w * 0.4, y0 + h * 0.5)], 1.6)
    else:
        c.line(m, [(x0 + 0.9, y0), (x0 + 0.9, y0 + h)], 1.6)
        c.line(m, [(x0 + w, y0), (x0 + 1.2, y0 + h * 0.52), (x0 + w, y0 + h)], 1.6)


def _leg(c, thigh, knee, ankle, foot, toes, legup, fluff_seed):
    thigh_m = c.mask()
    c.line(thigh_m, [thigh, knee], 11)
    shin = c.mask()
    c.line(shin, [knee, ankle], 7)
    foot_m = c.mask()
    c.blob(foot_m, foot[0], foot[1] - legup, 8, 4, toes[0] + 700, 0.3, 12)
    claw = c.mask()
    for tx, ty, tdx in toes[1]:
        c.line(claw, [(tx - tdx * 0.4, ty - 5 - legup), (tx, ty - 2 - legup), (tx + tdx, ty - legup)], 2.8)
    fluff = c.mask()
    for j in range(4):
        c.blob(fluff, thigh[0] - 7 + j * 4.6, thigh[1] + 1.4 - j * 0.6, 4.2, 3.2, fluff_seed + j, 0.4, 8)
    return thigh_m, shin, foot_m, claw, fluff


def _draw_impl(k, pad, legs=0, mouth=0, squint=False, arm=0):
    a = KCanvas(OLD_W + 2 * pad, OLD_H + 2 * pad, k)
    c = _Pad(a, pad)

    side = c.mask()
    c.poly(side, [(13, 50), (28, 42), (28, 92), (13, 86)])
    front = c.mask()
    c.poly(front, [(28, 42), (96, 38), (96, 90), (28, 92)])

    roof = c.mask()
    c.poly(roof, [(23, 33), (94, 27), (99, 40), (26, 46)])
    sign = c.mask()
    c.poly(sign, [(32, 8), (86, 6), (88, 26), (34, 28)])
    post_l = c.mask()
    c.rect(post_l, 38, 26, 41, 34)
    post_r = c.mask()
    c.rect(post_r, 77, 25, 80, 33)

    plinth = c.mask()
    c.poly(plinth, [(26, 88), (97, 85), (97, 93), (26, 95)])

    win = c.mask()
    c.poly(win, [(34, 46), (66, 44), (66, 73), (34, 75)])

    hair = c.mask()
    c.blob(hair, 50, 50, 16, 8, 501, 0.4, 14)
    curls = c.mask()
    curlers = []
    for i, (x0, y0) in enumerate(((36, 40), (43, 38), (50, 37), (57, 38), (63, 41))):
        dy = -1 if (i + legs) % 2 else 0
        curlers.append((x0, y0 + dy))
        c.rect(curls, x0 - 2.8, y0 + dy, x0 + 2.8, y0 + 8 + dy)
        c.blob(curls, x0, y0 + dy, 2.8, 1.8, 511 + i, 0.25, 10)
        c.blob(curls, x0, y0 + 8 + dy, 2.8, 1.8, 521 + i, 0.25, 10)

    face = c.mask()
    c.blob(face, 50, 60, 15, 13, 502, 0.35, 16)
    chin = c.mask()
    c.blob(chin, 50, 68, 10, 6, 503, 0.35, 12)

    sill = c.mask()
    c.poly(sill, [(31, 73), (68, 71), (69, 79), (32, 81)])

    thigh_l, shin_l, foot_l, claw_l, fluff_l = _leg(c, (45, 88), (41, 102), (38, 111 - 3 * legs), (37, 113), (37, ((29, 120, -3), (38, 121, 0), (47, 120, 3))), 3 * legs, 530)
    thigh_r, shin_r, foot_r, claw_r, fluff_r = _leg(c, (72, 88), (77, 102), (81, 111 - 3 * (1 - legs)), (82, 113), (82, ((74, 120, -3), (83, 121, 0), (92, 120, 3))), 3 * (1 - legs), 540)

    pipe = c.mask()
    c.poly(pipe, [(91, 40), (96, 40), (96, 104), (91, 104)])
    flanges = c.mask()
    for fy in (48, 70, 92):
        c.rect(flanges, 90, fy, 97, fy + 3)
    valve = c.mask()
    c.line(valve, [(93.5, 60), (99, 56)], 2)
    c.line(valve, [(93.5, 60), (99, 64)], 2)
    c.line(valve, [(93.5, 60), (91, 56)], 2)
    c.line(valve, [(93.5, 60), (91, 64)], 2)
    c.blob(valve, 93.5, 60, 2.6, 2.6, 508, 0.2, 8)

    cord = c.mask()
    c.line(cord, [(28, 36), (23, 44), (19, 50), (18, 56)], 1.6)
    phone = c.mask()
    c.blob(phone, 18, 63, 7, 8, 506, 0.3, 12)
    handset = c.mask()
    c.line(handset, [(13, 57), (23, 56)], 2.4)
    c.blob(handset, 12.6, 57.4, 2.4, 2, 509, 0.2, 8)
    c.blob(handset, 23.4, 56.6, 2.4, 2, 510, 0.2, 8)
    dial = c.mask()
    c.blob(dial, 18, 64.4, 4, 4, 507, 0.25, 10)

    stamp_arm = c.mask()
    c.line(stamp_arm, [(33, 77), (26, 79 - arm), (18, 80 - arm)], 4.6)
    stamp = c.mask()
    c.poly(stamp, [(4, 79 - arm), (27, 76 - arm), (27, 86 - arm), (4, 89 - arm)])
    stamp_pad = c.mask()
    c.poly(stamp_pad, [(4, 86 - arm), (27, 83 - arm), (27, 92 - arm), (4, 95 - arm)])
    stamp_grip = c.mask()
    c.line(stamp_grip, [(14, 78 - arm), (17, 70 - arm)], 3.4)
    c.blob(stamp_grip, 18, 69 - arm, 4, 3, 660, 0.2, 8)

    parts = [
        (side, BOOTH),
        (front, BOOTH),
        (roof, RUST),
        (plinth, BOOTH),
        (post_l, RUST),
        (post_r, RUST),
        (sign, SIGN),
        (win, HOLE),
        (thigh_l, SCALE),
        (shin_l, SCALE),
        (foot_l, SCALE),
        (claw_l, CLAW),
        (fluff_l, PAPER),
        (thigh_r, SCALE),
        (shin_r, SCALE),
        (foot_r, SCALE),
        (claw_r, CLAW),
        (fluff_r, PAPER),
        (pipe, RUST),
        (flanges, RUST),
        (valve, RUST),
        (hair, HAIR),
        (curls, HAIR),
        (face, SKIN),
        (chin, SKIN),
        (sill, BOOTH),
        (cord, CORD),
        (phone, PHONE),
        (handset, PHONE),
        (stamp_arm, RUST),
        (stamp, RUST),
        (stamp_pad, INK_R),
        (stamp_grip, RUST),
    ]
    body_sil = union(side, front, roof, plinth, post_l, post_r, sign, win, thigh_l, shin_l, foot_l, claw_l, fluff_l, thigh_r, shin_r, foot_r, claw_r, fluff_r, pipe, flanges, valve, hair, curls, face, chin, sill, cord, phone, handset, stamp_arm, stamp, stamp_pad, stamp_grip)
    front_sil = union(front, plinth)
    eyes = [(44 + pad, 57 + pad, 4.2, 3.2, 1, 1), (58 + pad, 56 + pad, 2.8, 2, -1, 1)]
    img = render(a, body_sil, parts, RIM_BOSS, eyes, [], random.Random(902), BOOTH[1])

    face_sil = union(face, chin)
    for px0, py0, kind in ((38, 12, "zh"), (49, 11.6, "e"), (61, 11.2, "k")):
        g = c.mask()
        _letter(c, g, px0, py0, 8, 9, kind)
        paint(img, inter(minus(dilate4(g), g), sign), SIGN[2])
        paint(img, inter(g, sign), PAPER[0])

    bolts = c.mask()
    for bx, by in ((35, 23), (60, 21), (85, 20), (30, 40), (93, 34), (30, 80), (94, 74), (30, 52), (94, 56)):
        c.blob(bolts, bx, by, 1.2, 1.2, 550 + int(bx), 0.2, 6)
    paint(img, bolts, RUST[2])

    frame = c.mask()
    c.line(frame, [(33, 44.5), (67, 42.5)], 2)
    c.line(frame, [(33, 45), (32, 76)], 2)
    c.line(frame, [(67, 43), (67, 73.5)], 2)
    c.line(frame, [(32.6, 74.6), (67, 72.6)], 1.4)
    paint(img, frame, RUST[2])
    shine = c.mask()
    c.line(shine, [(37, 50), (42, 46), (46, 45)], 1)
    c.line(shine, [(38, 53), (45, 47.6)], 1)
    paint(img, inter(shine, win), (196, 226, 240))
    crack = c.mask()
    c.line(crack, [(60, 45), (58, 50), (61, 54), (59, 59)], 1)
    c.line(crack, [(58, 50), (54, 52)], 1)
    paint(img, inter(crack, win), (150, 190, 200))
    web = c.mask()
    c.line(web, [(35, 45), (40, 45.6), (37, 48.4), (35, 45)], 1)
    c.line(web, [(37.6, 45.4), (38.6, 47.6)], 1)
    paint(img, web, (180, 190, 200))

    for cx_, cy_ in curlers:
        band = c.mask()
        c.line(band, [(cx_ - 2.6, cy_ + 2.6), (cx_ + 2.6, cy_ + 2.6)], 1)
        paint(img, inter(band, curls), HAIR[2])
        shine_c = c.mask()
        c.line(shine_c, [(cx_ - 1.4, cy_ + 0.8), (cx_ + 1.6, cy_ + 0.8)], 1)
        paint(img, inter(shine_c, curls), HAIR[0])

    brow = c.mask()
    c.line(brow, [(36.4, 51.4), (41.4, 53.4), (46, 52.2)], 2.2)
    c.line(brow, [(54, 51.6), (58.6, 49.8), (63, 50.8)], 2.2)
    paint(img, inter(brow, face_sil), HAIR[2])
    fore = c.mask()
    c.line(fore, [(41, 46.4), (47, 45.8), (53, 46.2)], 1)
    paint(img, inter(fore, face), SKIN[2])

    film = c.mask()
    c.blob(film, 58.4, 55.6, 2.6, 1.9, 560, 0.2, 8)
    paint(img, inter(film, face), (226, 230, 208))
    pupil = c.mask()
    c.rect(pupil, 60, 56, 61, 57)
    paint(img, inter(pupil, face), BLACK)
    bag = c.mask()
    c.line(bag, [(41, 61.4), (45, 62.2)], 1)
    c.line(bag, [(55, 61.8), (59, 60.8)], 1)
    paint(img, inter(bag, face), SKIN[2])

    nose = c.mask()
    c.blob(nose, 50, 60, 3.4, 3.6, 564, 0.3, 10)
    paint(img, inter(nose, face), SKIN[1])
    for nx in (48.6, 51.4):
        c.px(nx, 62.6, SKIN[2])

    wart = c.mask()
    c.blob(wart, 38, 68, 2.6, 2.4, 563, 0.4, 8)
    paint(img, inter(wart, face_sil), (176, 150, 118))
    for wx, wy in ((37, 65.4), (39.4, 65), (40, 67)):
        c.rect(wart, wx, wy, wx + 0.6, wy + 2.2)
    paint(img, inter(wart, face_sil), HAIR[2])

    mrx = 3.6 + 6 * mouth
    mry = 1.6 + 5.4 * mouth
    mcy = 65 + 1.4 * mouth
    mth = c.mask()
    c.blob(mth, 50, mcy, mrx, mry, 561, 0.25, 14)
    mth = inter(mth, face_sil)
    paint(img, mth, (46, 8, 18))
    for j in range(3):
        x = 50 - mrx + 1.4 + j * (2 * mrx - 2.8) / 2.0
        tooth = c.mask()
        c.poly(tooth, [(x - 1.2, mcy - mry - 0.4), (x + 1.2, mcy - mry - 0.4), (x + 0.5, mcy - mry + 2.2)])
        paint(img, inter(tooth, mth), (236, 222, 180))
    for j in range(3):
        x = 50 - mrx + 2.2 + j * (2 * mrx - 4.4) / 2.0
        tooth = c.mask()
        c.poly(tooth, [(x - 1.1, mcy + mry + 0.3), (x + 1.1, mcy + mry + 0.3), (x + 0.4, mcy + mry - 2.2)])
        paint(img, inter(tooth, mth), (226, 208, 164))
    rum = c.mask()
    c.blob(rum, 40, 61, 3.4, 2.4, 566, 0.4, 8)
    c.blob(rum, 60, 60, 3, 2.2, 567, 0.4, 8)
    paint(img, inter(rum, face_sil), (232, 132, 118))
    tongue = c.mask()
    c.blob(tongue, 50, mcy + mry * 0.52, mrx * 0.5, mry * 0.26, 562, 0.3, 10)
    paint(img, inter(tongue, mth), (206, 74, 118))

    if mouth > 0.05:
        lift = 4 * mouth
        for pj, (bx, by, bw, bh) in enumerate(((71, 78, 8, 10), (83, 88, 7, 9), (60, 91, 6, 7), (85, 70, 6, 7))):
            ox = bx + 5 * mouth
            oy = by + lift + (pj % 2) * 2
            paper = c.mask()
            c.poly(paper, [(ox, oy), (ox + bw, oy - 1.4), (ox + bw + 1.2, oy + bh), (ox + 1, oy + bh + 1.2)])
            paint(img, paper, PAPER[1])
            ink = c.mask()
            c.line(ink, [(ox + 1.6, oy + 2.4), (ox + bw - 1.2, oy + 1.6)], 1)
            c.line(ink, [(ox + 1.6, oy + 4.2), (ox + bw - 2.2, oy + 3.6)], 1)
            c.line(ink, [(ox + 1.6, oy + 5.8), (ox + bw - 3.2, oy + 5.2)], 1)
            paint(img, inter(ink, paper), INK)
        fx = 92 + 4 * mouth
        fly = c.mask()
        c.poly(fly, [(fx, 62 + lift), (fx + 8, 60 + lift), (fx + 8, 66 + lift), (fx, 68 + lift)])
        paint(img, fly, PHONE[1])
        fpad = c.mask()
        c.poly(fpad, [(fx, 66 + lift), (fx + 8, 64 + lift), (fx + 8, 66 + lift), (fx, 68 + lift)])
        paint(img, fpad, INK)

    poster = c.mask()
    c.poly(poster, [(72, 50), (90, 48), (91, 68), (73, 70)])
    paint(img, poster, PAPER[1])
    torn = c.mask()
    c.poly(torn, [(83, 48.4), (91, 48), (91, 54), (85, 56), (86, 51)])
    paint(img, inter(torn, poster), BOOTH[1])
    ink_lines = c.mask()
    for j in range(5):
        c.line(ink_lines, [(74, 53 + j * 3.2), (87 - j, 52.4 + j * 3.2)], 1)
    paint(img, inter(ink_lines, poster), INK)
    logo = c.mask()
    c.blob(logo, 78, 64, 3.4, 3.4, 565, 0.3, 8)
    paint(img, inter(logo, poster), PHONE[1])

    for vy in (42, 58, 74, 88):
        streak = c.mask()
        c.line(streak, [(91, vy), (92, vy + 6), (91.4, vy + 11)], 1)
        paint(img, inter(streak, front_sil), RUST[1])
    for vy in (56, 74):
        streak = c.mask()
        c.line(streak, [(30, vy), (29.4, vy + 7), (30, vy + 12)], 1)
        paint(img, inter(streak, side), RUST[1])

    peel = c.mask()
    for bx, by in ((62, 82), (78, 82), (44, 88), (92, 80), (20, 70)):
        c.blob(peel, bx, by, 3.4, 2.4, 570 + int(bx), 0.6, 8)
    paint(img, peel, (60, 34, 20))
    peel_hi = c.mask()
    for bx, by in ((63, 81), (79, 81), (45, 87), (93, 79), (21, 69)):
        c.blob(peel_hi, bx, by, 2.2, 1.4, 580 + int(bx), 0.5, 8)
    paint(img, peel_hi, (206, 168, 120))

    for sx in range(5):
        plate = c.mask()
        c.line(plate, [(41 - sx * 0.3, 93 + sx * 1.6), (48 + sx * 0.3, 92.6 + sx * 1.6)], 1)
        c.line(plate, [(69 + sx * 0.3, 93 + sx * 1.6), (76 - sx * 0.3, 92.6 + sx * 1.6)], 1)
        paint(img, plate, SCALE[2])
    for sx in range(3):
        plate = c.mask()
        c.line(plate, [(37 - sx, 105 + sx * 1.4), (41 - sx, 104.6 + sx * 1.4)], 1)
        c.line(plate, [(78 + sx, 105 + sx * 1.2), (82 + sx, 104.6 + sx * 1.2)], 1)
        paint(img, plate, SCALE[2])

    claws = c.mask()
    for tx, ty in ((29, 120), (38, 121), (47, 120), (74, 120), (83, 121), (92, 120)):
        c.blob(claws, tx, ty - 0.6, 1.8, 1.6, 590 + tx, 0.2, 6)
    paint(img, claws, CLAW[0])

    dial_face = c.mask()
    c.blob(dial_face, 18, 64.4, 2.6, 2.6, 610, 0.2, 8)
    paint(img, dial_face, PHONE[0])
    for ang in range(0, 360, 60):
        hx = 18 + math.cos(math.radians(ang)) * 1.5
        hy = 64.4 + math.sin(math.radians(ang)) * 1.5
        c.px(hx, hy, PHONE[2])

    for dx, dy in ((94.6, 52), (95, 68), (94.6, 84), (93, 98)):
        drip = c.mask()
        c.blob(drip, dx, dy, 1.4, 2.6, 620 + int(dy), 0.4, 8)
        paint(img, inter(drip, body_sil), SLUDGE[1])
    puddle = c.mask()
    c.blob(puddle, 56, 118, 24, 4, 621, 0.6, 16)
    paint(img, puddle, SLUDGE[1])
    pud_hi = c.mask()
    c.blob(pud_hi, 50, 117, 12, 2, 622, 0.5, 12)
    paint(img, pud_hi, SLUDGE[0])

    plate = c.mask()
    c.poly(plate, [(36, 76), (62, 75), (62, 79), (36, 80)])
    paint(img, inter(plate, sill), PAPER[2])
    for j in range(5):
        c.px(38 + j * 4.4, 77.6, INK)

    if squint:
        for ex, ey, er in ((44, 57, 4.6), (58, 56, 3.2)):
            lid = c.mask()
            c.blob(lid, ex, ey - 0.6, er + 0.6, er * 0.74, 480 + ex, 0.2, 10)
            paint(img, inter(lid, face), SKIN[1])
            crease = c.mask()
            c.line(crease, [(ex - er + 0.6, ey + 1), (ex + er - 0.6, ey - 0.6)], 1)
            paint(img, inter(crease, face), SKIN[2])
        for ex, ey, er in ((44, 57, 4.2), (58, 56, 3)):
            lash = c.mask()
            c.line(lash, [(ex - er, ey + 0.6), (ex + er, ey - 0.4)], 1.5)
            c.line(lash, [(ex - 1.6, ey - 0.2), (ex - 3, ey - 2)], 1)
            paint(img, lash, BLACK)
    return img


def _draw(k, legs=0, mouth=0, squint=False, arm=0):
    return _draw_impl(k, PAD, legs, mouth, squint, arm)


def _harness_pads():
    probe = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    return recipe_enemies._xform(probe, 1.0, 1.0, 0.0, 0, 0, (4.0, 4.0)).width > 8


def _bare(k, legs=0, mouth=0, squint=False, arm=0):
    return _draw_impl(k, 0, legs, mouth, squint, arm)


def frames(K):
    if _harness_pads():
        return boss_anim.rows(_bare, K, OLD_W, OLD_H, FOOT, SLUDGE[1], SLUDGE[2], ACTS, round(OLD_W * 0.35))
    return boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, SLUDGE[1], SLUDGE[2], ACTS, round(OLD_W * 0.35))
