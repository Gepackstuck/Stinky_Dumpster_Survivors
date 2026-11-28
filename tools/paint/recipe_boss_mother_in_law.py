"""Mother-in-law: огромная разъярённая тётка в цветастом халате, бигуди,
скалка занесена над головой, пасть разинута в визге - летят буквы и брызги,
на щеке волосатая бородавка, в кармане халата трясётся муж, на шее вздулись
вены, на ногах пушистые тапки. Ряды: walk 12, attack/act2..act4 8, hurt 4, death 14."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from PIL import Image

from gen_art import BLACK, WHITE, dilate4, inter, minus, paint, union
from layers import KCanvas, ramp3, render

import boss_anim
import recipe_enemies
from recipe_enemies import RIM_BOSS

OLD_W = 112
OLD_H = 120
FOOT = 114
ACTS = ["attack", "act2", "act3", "act4"]

PAD = 10.5

ROBE = ramp3((222, 100, 172), (170, 52, 126), (98, 22, 74))
SKIN = ramp3((252, 206, 172), (226, 158, 124), (154, 96, 72))
HAIR = ramp3((216, 216, 240), (172, 172, 208), (110, 110, 152))
SLIPPER = ramp3((252, 152, 172), (216, 92, 128), (138, 44, 78))
WOOD = ramp3((248, 198, 124), (208, 148, 74), (134, 86, 38))
GULLET = (58, 12, 22)
TEETH = (248, 240, 214)
FLOWER = (255, 220, 76)
PETAL = (252, 126, 84)
LETTER = (255, 244, 158)
VEIN = (156, 74, 212)
SPIT = (232, 248, 222)
HUSBAND = (238, 214, 172)
MUSTACHE = (92, 62, 44)
POCKET = ramp3((190, 74, 146), (140, 40, 104), (76, 14, 56))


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


def _glyph(c, x, y, s, kind, seed):
    m = c.mask()
    if kind == "a":
        c.line(m, [(x, y + s), (x + s * 0.5, y), (x + s, y + s)], max(1, round(s * 0.2)))
        c.line(m, [(x + s * 0.23, y + s * 0.66), (x + s * 0.78, y + s * 0.64)], max(1, round(s * 0.16)))
    elif kind == "o":
        c.blob(m, x + s * 0.5, y + s * 0.55, s * 0.5, s * 0.52, seed, 0.15, 12)
        hole = c.mask()
        c.blob(hole, x + s * 0.5, y + s * 0.55, s * 0.26, s * 0.28, seed + 1, 0.15, 10)
        m = minus(m, hole)
    elif kind == "!":
        c.rect(m, x, y, x + max(1, s * 0.2), y + s * 0.62)
        c.rect(m, x, y + s * 0.78, x + max(1, s * 0.2), y + s)
    return m


def _draw_impl(k, pad, legs=0, mouth=0, squint=False, arm=0):
    a = KCanvas(OLD_W + 2 * pad, OLD_H + 2 * pad, k)
    c = _Pad(a, pad)

    hair = c.mask()
    c.blob(hair, 56, 26, 25, 16, 301, 0.55, 16)
    c.blob(hair, 34, 34, 8, 9, 302, 0.5, 12)
    c.blob(hair, 78, 34, 8, 9, 303, 0.5, 12)

    curls = c.mask()
    curlers = []
    for i, (x0, y0) in enumerate(((39, 9), (47, 5), (56, 4), (65, 5), (73, 9))):
        dy = -1 if (i + legs) % 2 else 0
        curlers.append((x0, y0 + dy))
        c.rect(curls, x0 - 3.4, y0 + dy, x0 + 3.4, y0 + 10 + dy)
        c.blob(curls, x0, y0 + dy, 3.4, 2.2, 311 + i, 0.25, 10)
        c.blob(curls, x0, y0 + 10 + dy, 3.4, 2.2, 321 + i, 0.25, 10)

    head = c.mask()
    c.blob(head, 56, 30, 20, 18, 304, 0.35, 16)
    jaw = c.mask()
    c.blob(jaw, 56, 43, 14.5, 10.5, 305, 0.35, 14)

    neck = c.mask()
    c.poly(neck, [(51, 42), (61, 42), (63, 56), (49, 56)])
    c.blob(neck, 56, 54, 7, 4, 350, 0.4, 12)

    torso = c.mask()
    c.blob(torso, 56, 68, 25, 16, 306, 0.5, 16)
    sh_l = c.mask()
    c.blob(sh_l, 33, 58, 10, 9, 307, 0.4, 12)
    sh_r = c.mask()
    c.blob(sh_r, 79, 58, 10, 9, 308, 0.4, 12)

    skirt = c.mask()
    c.poly(skirt, [(43, 58), (69, 58), (102 - 2 * legs, 95), (10 + 2 * legs, 95)])
    hem = c.mask()
    c.blob(hem, 56 + legs, 95, 46, 5, 309, 0.5, 16)

    sleeve_l = c.mask()
    c.line(sleeve_l, [(35, 55), (25, 68), (19, 79)], 9)
    cuff_l = c.mask()
    c.poly(cuff_l, [(22, 75), (14, 77), (12, 84), (21, 82)])
    fist_l = c.mask()
    c.blob(fist_l, 16, 83, 6.5, 6.5, 310, 0.4, 12)

    elbow_y = 48 - arm * 0.4
    hand_y = 37 - arm
    sleeve_r = c.mask()
    c.line(sleeve_r, [(78, 57), (90, elbow_y), (92, hand_y + 4)], 9)
    cuff = c.mask()
    c.poly(cuff, [(86, hand_y + 4), (97, hand_y + 2), (98, hand_y + 8), (87, hand_y + 10)])
    fist_r = c.mask()
    c.blob(fist_r, 92, hand_y, 7, 6.6, 312, 0.4, 12)

    pin = c.mask()
    c.line(pin, [(80, 48 - arm), (98, 28 - arm)], 9)
    c.blob(pin, 80, 48 - arm, 4.6, 4.6, 313, 0.2, 10)
    c.blob(pin, 98, 28 - arm, 4.6, 4.6, 314, 0.2, 10)
    c.line(pin, [(74, 54 - arm), (80, 48 - arm)], 3.4)
    c.line(pin, [(98, 28 - arm), (104, 22 - arm)], 3.4)

    ankle_l = c.mask()
    c.rect(ankle_l, 32, 92, 39, 106 - 3 * legs)
    ankle_r = c.mask()
    c.rect(ankle_r, 73, 92, 80, 106 - 3 * (1 - legs))

    slip_l = c.mask()
    c.blob(slip_l, 35, 106 - 3 * legs, 15, 7, 315, 0.35, 14)
    for j in range(5):
        c.blob(slip_l, 23 + j * 6, 101 - 3 * legs + (j % 2), 3, 2.6, 331 + j, 0.3, 8)
    slip_r = c.mask()
    c.blob(slip_r, 76, 106 - 3 * (1 - legs), 15, 7, 316, 0.35, 14)
    for j in range(5):
        c.blob(slip_r, 64 + j * 6, 101 - 3 * (1 - legs) + ((j + 1) % 2), 3, 2.6, 341 + j, 0.3, 8)

    parts = [
        (hair, HAIR),
        (head, SKIN),
        (jaw, SKIN),
        (torso, ROBE),
        (sh_l, ROBE),
        (sh_r, ROBE),
        (skirt, ROBE),
        (hem, ROBE),
        (sleeve_l, ROBE),
        (cuff_l, POCKET),
        (sleeve_r, ROBE),
        (cuff, ROBE),
        (curls, HAIR),
        (neck, SKIN),
        (ankle_l, SKIN),
        (ankle_r, SKIN),
        (slip_l, SLIPPER),
        (slip_r, SLIPPER),
        (pin, WOOD),
        (fist_l, SKIN),
        (fist_r, SKIN),
    ]
    body_sil = union(hair, head, jaw, torso, sh_l, sh_r, skirt, hem, sleeve_l, sleeve_r, cuff_l, cuff, curls, neck, ankle_l, ankle_r, slip_l, slip_r, pin, fist_l, fist_r)
    robe_sil = union(torso, sh_l, sh_r, skirt, hem, sleeve_l, sleeve_r)
    eyes = [(46 + pad, 22 + pad, 5.2, 3.8, 1, 1), (66 + pad, 21 + pad, 3.6, 2.6, -1, 1)]
    img = render(a, body_sil, parts, RIM_BOSS, eyes, [], random.Random(901), ROBE[1])

    for j, (fx, fy) in enumerate(((25, 68), (40, 72), (60, 74), (80, 70), (93, 76), (18, 86), (34, 84), (56, 88), (78, 86), (94, 90))):
        petal = c.mask()
        for pj in range(4):
            ang = math.tau * pj / 4 + j * 0.4
            c.blob(petal, fx + math.cos(ang) * 3.4, fy + math.sin(ang) * 3.4, 1.5, 1.5, 360 + j * 4 + pj, 0.2, 8)
        paint(img, inter(petal, robe_sil), PETAL)
        core = c.mask()
        c.blob(core, fx, fy, 1.5, 1.5, 361 + j, 0.2, 8)
        paint(img, inter(core, robe_sil), FLOWER)

    for lx, ly in ((20, 78), (30, 82), (44, 86), (64, 84), (84, 82), (96, 86), (12, 90), (72, 94), (50, 94)):
        dot = c.mask()
        c.blob(dot, lx, ly, 1.1, 1.1, 380 + lx, 0.2, 6)
        paint(img, inter(dot, robe_sil), FLOWER)

    lapel = c.mask()
    c.line(lapel, [(50, 52), (44, 66), (41, 74)], 2)
    c.line(lapel, [(62, 52), (68, 66), (71, 74)], 2)
    paint(img, inter(lapel, robe_sil), ROBE[0])
    seam = c.mask()
    c.line(seam, [(56, 52), (56, 90)], 1)
    paint(img, inter(seam, robe_sil), ROBE[2])
    for by in (62, 71, 80):
        btn = c.mask()
        c.blob(btn, 56, by, 2.4, 2.4, 390 + by, 0.2, 8)
        paint(img, btn, ROBE[2])
        c.px(55, by - 1, ROBE[0])

    pocket = c.mask()
    c.poly(pocket, [(71, 70), (94, 70), (93, 86), (72, 86)])
    paint(img, inter(pocket, robe_sil), POCKET[2])
    pstitch = c.mask()
    c.line(pstitch, [(71.4, 70.4), (93.6, 70.4)], 1)
    for sx in range(73, 94, 3):
        c.rect(pstitch, sx, 84, sx + 1, 85)
    paint(img, inter(pstitch, robe_sil), POCKET[0])
    popen = c.mask()
    c.poly(popen, [(73.4, 70.4), (91.6, 70.4), (91.4, 72.6), (73.6, 72.6)])
    paint(img, inter(popen, robe_sil), (40, 6, 28))
    pout = c.mask()
    c.line(pout, [(71.2, 70), (72, 86), (93, 86), (93.8, 70)], 1)
    paint(img, inter(pout, robe_sil), POCKET[0])
    hus = c.mask()
    c.blob(hus, 82, 66, 7, 7, 400, 0.3, 12)
    paint(img, inter(hus, robe_sil), HUSBAND)
    bald = c.mask()
    c.blob(bald, 82, 62, 5.4, 4, 401, 0.25, 10)
    paint(img, inter(bald, hus), SKIN[0])
    for ex in (79.4, 84.2):
        eye = c.mask()
        c.rect(eye, ex, 64.6, ex + 2, 66.4)
        paint(img, inter(eye, hus), WHITE)
        c.px(ex + 0.6, 65.6, BLACK)
    br = c.mask()
    c.line(br, [(78.4, 63.4), (80.8, 64.4)], 1)
    c.line(br, [(85.6, 63.4), (83.2, 64.4)], 1)
    paint(img, br, MUSTACHE)
    mus = c.mask()
    c.line(mus, [(79, 68.6), (82, 69.2), (85, 68.6)], 1.6)
    paint(img, mus, MUSTACHE)
    mth_h = c.mask()
    c.line(mth_h, [(80.4, 70.6), (83.6, 70.6)], 1)
    paint(img, mth_h, BLACK)
    for hx in (74.4, 89.6):
        hand = c.mask()
        c.blob(hand, hx, 71, 2.4, 2, 402 + int(hx), 0.3, 8)
        paint(img, hand, SKIN[0])
    drop = c.mask()
    c.blob(drop, 88.6, 61, 1.4, 1.8, 403, 0.2, 6)
    paint(img, drop, (160, 220, 246))

    wart = c.mask()
    c.blob(wart, 71, 46, 3.4, 3, 404, 0.5, 10)
    paint(img, inter(wart, body_sil), (176, 152, 120))
    for wx, wy in ((70, 42.6), (72.6, 42.2), (73.6, 44.6)):
        c.rect(wart, wx, wy, wx + 0.6, wy + 3)
    paint(img, inter(wart, body_sil), MUSTACHE)

    for vy, x0 in ((50, 50.4), (53.4, 51), (56.4, 50.2)):
        vein = c.mask()
        c.line(vein, [(x0, vy), (x0 + 2.4, vy - 1.6), (x0 + 1.4, vy - 3.4)], 1)
        c.line(vein, [(61.6, vy), (59.2, vy - 1.6), (60.4, vy - 3.4)], 1)
        paint(img, inter(vein, neck), VEIN)
    for vx, vy in ((51, 51), (61, 51), (52.4, 54.6), (60, 55.4)):
        knot = c.mask()
        c.blob(knot, vx, vy, 1.6, 1.8, 410 + int(vx), 0.3, 8)
        paint(img, inter(knot, neck), VEIN)

    brow = c.mask()
    c.line(brow, [(40, 15.6), (45, 17.4), (50, 16.4)], 2.4)
    c.line(brow, [(62, 16.2), (67, 17.4), (72, 15.2)], 2.4)
    paint(img, inter(brow, body_sil), HAIR[2])
    fore = c.mask()
    c.line(fore, [(45, 12.4), (52, 11.6), (59, 12.2)], 1)
    c.line(fore, [(48, 14.4), (54, 13.8), (61, 14.4)], 1)
    paint(img, inter(fore, head), SKIN[2])

    nose = c.mask()
    c.blob(nose, 56, 31, 4, 4.4, 405, 0.3, 10)
    paint(img, inter(nose, head), SKIN[1])
    nosh = c.mask()
    c.blob(nosh, 54.6, 30.4, 1.6, 1.4, 406, 0.2, 6)
    paint(img, inter(nosh, nose), SKIN[0])
    for nx in (54.4, 57.6):
        c.px(nx, 34, SKIN[2])

    for ex, ey in ((46, 22), (66, 21)):
        bag = c.mask()
        c.line(bag, [(ex - 4, ey + 4.6), (ex, ey + 5.6), (ex + 4, ey + 4.6)], 1)
        paint(img, inter(bag, head), SKIN[2])

    film = c.mask()
    c.blob(film, 66.6, 20.4, 3.2, 2.4, 407, 0.2, 10)
    paint(img, film, (226, 230, 208))
    crack = c.mask()
    c.line(crack, [(64.6, 21.8), (66.4, 19.6), (68.4, 21.2)], 1)
    paint(img, crack, (166, 172, 154))
    pupil = c.mask()
    c.rect(pupil, 68, 20, 69, 22)
    paint(img, pupil, BLACK)

    mrx = 5 + 9.5 * mouth
    mry = 2.2 + 9.2 * mouth
    mcy = 44 + 2.4 * mouth
    mth = c.mask()
    c.blob(mth, 56, mcy, mrx, mry, 420, 0.25, 16)
    mth = inter(mth, body_sil)
    paint(img, mth, GULLET)
    top = mcy - mry
    bot = mcy + mry
    for j in range(4):
        x = 56 - mrx + 3 + j * (2 * mrx - 6) / 3.0
        tooth = c.mask()
        c.poly(tooth, [(x - 1.9, top - 0.6), (x + 1.9, top - 0.6), (x + 1.1, top + 4.2)])
        paint(img, inter(tooth, mth), TEETH)
    for j in range(4):
        x = 56 - mrx + 2.4 + j * (2 * mrx - 4.8) / 3.0
        tooth = c.mask()
        c.poly(tooth, [(x - 1.5, bot + 0.6), (x + 1.5, bot + 0.6), (x + 0.5, bot - 3.6)])
        paint(img, inter(tooth, mth), (232, 214, 168))
    tongue = c.mask()
    c.blob(tongue, 56, bot - mry * 0.58, mrx * 0.56, mry * 0.26, 421, 0.3, 12)
    paint(img, inter(tongue, mth), (214, 78, 124))
    gloss = c.mask()
    c.line(gloss, [(53.4, bot - mry * 0.6), (58.4, bot - mry * 0.56)], 1)
    paint(img, inter(gloss, tongue), (252, 142, 172))
    uv = c.mask()
    c.blob(uv, 56, top + 2.6, 2, 2.4, 422, 0.3, 8)
    paint(img, inter(uv, mth), (176, 40, 76))

    if mouth > 0.3:
        glyphs = (
            ("o", 33 - 22 * mouth, 24 - 16 * mouth, 6 + 4 * mouth, 431),
            ("a", 39 - 16 * mouth, 30 - 10 * mouth, 5 + 3 * mouth, 430),
            ("!", 37 - 6 * mouth, 16 - 8 * mouth, 5 + 3 * mouth, 432),
            ("a", 27 - 16 * mouth, 34 - 8 * mouth, 4 + 2 * mouth, 433),
        )
        for kind, gx, gy, gs, gsd in glyphs:
            g = _glyph(c, gx, gy, gs, kind, gsd)
            paint(img, minus(dilate4(g), g), (48, 8, 22))
            paint(img, g, LETTER)

        for sxf, syf, sr in ((56 - mrx - 1, mcy, 2.6), (56 + mrx, mcy + 1, 2.2), (56 - mrx - 6, mcy - 5, 1.8), (56 + mrx + 5, mcy + 5, 1.6)):
            sp = c.mask()
            c.blob(sp, sxf, syf, sr * (0.7 + 0.5 * mouth), sr * (0.7 + 0.5 * mouth), 440 + int(sxf), 0.25, 8)
            paint(img, sp, SPIT)
        strand = c.mask()
        c.line(strand, [(56 - mrx - 1, mcy + 1), (56 - mrx - 6 - 2 * mouth, mcy + 4 + 2 * mouth)], 1)
        c.line(strand, [(56 + mrx, mcy + 2), (56 + mrx + 6 * mouth, mcy + 7 + 3 * mouth)], 1)
        paint(img, strand, SPIT)

    pinh = c.mask()
    c.line(pinh, [(80.4, 44.5 - arm), (97.4, 24.5 - arm)], 1.4)
    paint(img, inter(pinh, pin), WOOD[0])
    knuckle = c.mask()
    for jy in (33.6, 35.8, 38):
        c.line(knuckle, [(86.6, jy - arm), (96, jy - arm - 0.6)], 1)
    paint(img, inter(knuckle, fist_r), SKIN[2])
    thumb = c.mask()
    c.blob(thumb, 87.4, 32.4 - arm, 3, 2.6, 317, 0.3, 8)
    paint(img, inter(thumb, fist_r), SKIN[0])
    fist_sh = c.mask()
    c.blob(fist_sh, 93.4, 39.4 - arm, 5.4, 3, 318, 0.3, 10)
    paint(img, inter(fist_sh, fist_r), SKIN[2])

    for cx_, cy_ in curlers:
        band = c.mask()
        c.line(band, [(cx_ - 3.2, cy_ + 3.4), (cx_ + 3.2, cy_ + 3.4)], 1)
        paint(img, inter(band, curls), HAIR[2])
        shine = c.mask()
        c.line(shine, [(cx_ - 2, cy_ + 1.4), (cx_ + 1.4, cy_ + 1.4)], 1)
        paint(img, inter(shine, curls), HAIR[0])
        end = c.mask()
        c.line(end, [(cx_ + 3.4, cy_ + 5), (cx_ + 5, cy_ + 8), (cx_ + 4, cy_ + 11)], 1)
        paint(img, end, HAIR[2])

    for hx, hy in ((33, 20), (40, 14), (72, 13), (79, 19), (28, 40), (84, 41)):
        strand = c.mask()
        c.line(strand, [(hx, hy), (hx + 1.6, hy + 4), (hx + 0.8, hy + 7)], 1)
        paint(img, inter(strand, body_sil), HAIR[2])

    fluff = c.mask()
    for j in range(4):
        c.px(23 + j * 0.6, 108 - 3 * legs, SLIPPER[0])
        c.px(64 + j * 0.6, 108 - 3 * (1 - legs), SLIPPER[0])
    paint(img, fluff, SLIPPER[0])

    if squint:
        for ex, ey, er in ((46, 22, 5.6), (66, 21, 4)):
            lid = c.mask()
            c.blob(lid, ex, ey - 0.6, er + 0.6, er * 0.72, 480 + ex, 0.2, 10)
            paint(img, lid, SKIN[1])
            crease = c.mask()
            c.line(crease, [(ex - er + 0.6, ey + 1), (ex + er - 0.6, ey - 0.6)], 1)
            paint(img, crease, SKIN[2])
        for ex, ey, er in ((46, 22, 5.2), (66, 21, 3.8)):
            lash = c.mask()
            c.line(lash, [(ex - er, ey + 0.6), (ex + er, ey - 0.4)], 1.6)
            c.line(lash, [(ex - 2, ey - 0.2), (ex - 3.6, ey - 2)], 1)
            c.line(lash, [(ex + 2, ey - 0.4), (ex + 3.6, ey - 2.2)], 1)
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
        return boss_anim.rows(_bare, K, OLD_W, OLD_H, FOOT, ROBE[1], ROBE[2], ACTS, round(OLD_W * 0.35))
    return boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, ROBE[1], ROBE[2], ACTS, round(OLD_W * 0.35))
