"""Враг bruiser: грузчик-амбал в грязном синем комбинезоне, огромное пузо, лысая
голова утонула в плечах, злые глазки, волосатые ручищи с ящиком кефира на плече,
бычок в зубах, грыжа на боку, потные разводы. Ряды: walk 8, attack 6, hurt 3, death 8."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, blob, inter, minus, paint, px, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 52
OLD_H = 60
FOOT = 50

SKIN = ramp3((252, 198, 156), (210, 144, 104), (132, 80, 54))
OVERALL = ramp3((96, 146, 228), (44, 86, 168), (14, 36, 94))
TROUSER = ramp3((68, 78, 104), (40, 48, 70), (16, 20, 34))
BOOT = ramp3((136, 100, 72), (88, 62, 44), (38, 26, 20))
CRATE = ramp3((244, 188, 104), (194, 136, 68), (112, 72, 28))
KEFIR = ramp3((246, 254, 255), (192, 224, 248), (120, 154, 188))
HERNIA = ramp3((240, 124, 162), (188, 64, 114), (106, 28, 68))
TEETH = (248, 228, 98)
HAIR = (44, 36, 32)
CIG = (238, 238, 230)
EMB = (250, 116, 38)
SWEAT = (152, 216, 250)
GOLD = (255, 212, 58)
CAPS = [(86, 196, 255), (132, 236, 92), (252, 214, 72)]


def _bruiser(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 26.0
    boot_l = c.mask()
    c.blob(boot_l, 16.5, 47.4, 5.4, 2.6, 101, 0.25, 10)
    boot_r = c.mask()
    c.blob(boot_r, 35.5, 47.4, 5.4, 2.6, 102, 0.25, 10)
    leg_l = c.mask()
    c.rect(leg_l, 13.6, 38.0 - legs, 20.4, 47.6)
    leg_r = c.mask()
    c.rect(leg_r, 31.6, 38.0 - (1 - legs), 38.4, 47.6)
    belly = c.mask()
    c.blob(belly, cx, 32.6, 15.2, 11.9, 103, 0.9, 22)
    chest = c.mask()
    c.blob(chest, cx, 20.8, 15.4, 7.2, 104, 0.8, 18)
    head = c.mask()
    c.blob(head, cx, 14.5, 6.0, 5.5, 105, 0.7, 16)
    ear_l = c.mask()
    c.blob(ear_l, 20.7, 15.4, 1.7, 2.0, 106, 0.4, 8)
    ear_r = c.mask()
    c.blob(ear_r, 31.3, 15.6, 1.7, 2.0, 107, 0.4, 8)
    cap_l = c.mask()
    c.blob(cap_l, 14.4, 20.0, 4.8, 4.2, 108, 0.8, 12)
    cap_r = c.mask()
    c.blob(cap_r, 38.6, 20.0, 5.2, 4.2, 109, 0.8, 12)
    sleeve_l = c.mask()
    c.line(sleeve_l, [(13.6, 21.4), (12.2, 27.0)], 6.0)
    fore_l = c.mask()
    c.line(fore_l, [(12.2, 27.0), (12.6, 32.2)], 5.2)
    hand_l = c.mask()
    c.blob(hand_l, 13.2, 33.8, 2.9, 2.8, 110, 0.4, 10)
    sleeve_r = c.mask()
    c.line(sleeve_r, [(38.2, 21.4), (41.2, 27.0)], 6.0)
    fore_r = c.mask()
    c.line(fore_r, [(41.2, 27.0), (41.2, 32.2)], 5.2)
    hand_r = c.mask()
    c.blob(hand_r, 40.4, 33.8, 2.9, 2.8, 111, 0.4, 10)
    hernia = c.mask()
    c.blob(hernia, 13.4, 38.6, 3.8, 3.4, 112, 0.6, 12)
    bib = c.mask()
    c.poly(bib, [(14.8, 18.2), (36.8, 18.2), (35.8, 24.6), (16.2, 24.6)])
    strap_l = c.mask()
    c.line(strap_l, [(18.6, 20.0), (19.0, 12.6)], 2.6)
    strap_r = c.mask()
    c.line(strap_r, [(33.2, 20.0), (32.8, 12.6)], 2.6)
    crate = c.mask()
    c.poly(crate, [(32.6, 12.6), (43.8, 11.8), (44.0, 22.0), (33.0, 22.6)])
    bottles = c.mask()
    for bx in (33.8, 37.0, 40.2):
        c.rect(bottles, bx, 9.8, bx + 2.4, 14.4)
    caps = (c.mask(), c.mask(), c.mask())
    for i, bx in enumerate((33.8, 37.0, 40.2)):
        c.rect(caps[i], bx, 9.8, bx + 2.4, 11.2)
    cig = c.mask()
    c.line(cig, [(21.6, 17.2), (16.8, 18.4)], 1.6)
    emb = c.mask()
    c.blob(emb, 16.5, 18.5, 1.1, 1.1, 113, 0.3, 6)
    buckle_l = c.mask()
    c.rect(buckle_l, 17.2, 18.4, 19.8, 20.6)
    buckle_r = c.mask()
    c.rect(buckle_r, 32.2, 18.4, 34.8, 20.6)

    parts = [
        (boot_l, BOOT), (boot_r, BOOT),
        (leg_l, TROUSER), (leg_r, TROUSER),
        (chest, OVERALL), (head, SKIN), (ear_l, SKIN), (ear_r, SKIN),
        (belly, OVERALL), (bib, OVERALL),
        (strap_l, OVERALL), (strap_r, OVERALL),
        (cap_l, OVERALL), (cap_r, OVERALL),
        (sleeve_l, OVERALL), (fore_l, SKIN), (hand_l, SKIN),
        (sleeve_r, OVERALL), (fore_r, SKIN), (hand_r, SKIN),
        (hernia, HERNIA),
        (crate, CRATE), (bottles, KEFIR),
    ]
    body = union(boot_l, boot_r, leg_l, leg_r, chest, head, ear_l, ear_r, belly, bib,
                 strap_l, strap_r, cap_l, cap_r, sleeve_l, fore_l, hand_l,
                 sleeve_r, fore_r, hand_r, hernia, crate, bottles, caps[0], caps[1], caps[2])
    items = [(caps[0], CAPS[0]), (caps[1], CAPS[1]), (caps[2], CAPS[2]),
             (cig, CIG), (emb, EMB), (buckle_l, GOLD), (buckle_r, GOLD)]
    eyes = [(22.6, 14.2, 2.1, 1.3, 1, 1), (29.4, 14.6, 1.6, 1, -1, 1)]
    img = render(c, body, parts, RIM_ENEMY, eyes, items, random.Random(61), OVERALL[1])
    _bib_lines(c, img, bib, strap_l, strap_r)
    _belly(c, img, belly)
    _hairs(c, img, union(fore_l, hand_l, fore_r, hand_r))
    _hernia_veins(c, img, hernia)
    _fingers(c, img)
    _face(c, img, mouth, squint)
    _crate_detail(c, img, crate, bottles)
    _smoke(c, img)
    return img


def _bib_lines(c, img, bib, strap_l, strap_r):
    edge = c.mask()
    c.line(edge, [(15.2, 18.6), (36.6, 18.6)], 1)
    paint(img, inter(edge, bib), OVERALL[0])
    for x in (19.6, 26.0, 32.4):
        seam = c.mask()
        c.line(seam, [(x, 19.0), (x, 24.2)], 1)
        paint(img, inter(seam, bib), OVERALL[2])
    for strap, x0 in ((strap_l, 18.2), (strap_r, 33.4)):
        light = c.mask()
        c.line(light, [(x0, 19.8), (x0 + 0.3, 13.2)], 1)
        paint(img, inter(light, strap), OVERALL[0])
    pocket = c.mask()
    c.poly(pocket, [(17.0, 19.4), (22.4, 19.4), (22.0, 22.4), (17.4, 22.4)])
    paint(img, inter(pocket, bib), OVERALL[2])
    hem = c.mask()
    c.line(hem, [(16.0, 23.8), (36.0, 23.8)], 1)
    paint(img, inter(hem, bib), OVERALL[0])


def _belly(c, img, belly):
    shade = c.mask()
    c.blob(shade, 16.4, 25.6, 5.0, 3.6, 121, 0.6, 12)
    paint(img, inter(shade, belly), OVERALL[2])
    shine = c.mask()
    c.blob(shine, 19.4, 23.8, 4.8, 1.6, 123, 0.4, 12)
    paint(img, inter(shine, belly), (150, 192, 246))
    for gx, gy, gr in ((15.8, 30.6, 2.6), (34.0, 27.4, 2.0)):
        gunk = c.mask()
        c.blob(gunk, gx, gy, gr, gr * 0.8, 124 + int(gx), 0.5, 8)
        paint(img, inter(gunk, belly), (18, 122, 60))
    grease = c.mask()
    c.blob(grease, 29.6, 37.6, 4.2, 2.8, 128, 0.6, 10)
    paint(img, inter(grease, belly), (102, 58, 22))
    navel = c.mask()
    c.blob(navel, 25.6, 36.6, 1.8, 1.4, 129, 0.3, 8)
    paint(img, inter(navel, belly), (10, 24, 66))
    hem = c.mask()
    c.line(hem, [(12.4, 42.4), (26.0, 43.6), (39.6, 42.0)], 1)
    paint(img, inter(hem, belly), OVERALL[2])
    for sx, sy in ((12.6, 22.4), (39.0, 23.4), (22.4, 21.4)):
        drop = c.mask()
        c.blob(drop, sx, sy, 0.9, 1.6, 130 + int(sx), 0.3, 6)
        paint(img, inter(drop, belly), SWEAT)
    for bx, by in ((15.4, 24.0), (37.4, 24.0)):
        crease = c.mask()
        c.line(crease, [(bx, by), (bx - 0.8, by + 5.0), (bx - 0.2, by + 9.4)], 1)
        paint(img, inter(crease, belly), (8, 20, 60))


def _hairs(c, img, arms):
    specs = [
        [(11.4, 28.2), (10.6, 29.2)],
        [(12.6, 29.6), (11.8, 30.6)],
        [(9.4, 30.2), (8.6, 31.2)],
        [(9.6, 32.6), (8.8, 33.4)],
        [(12.2, 33.6), (11.4, 34.4)],
        [(39.2, 28.2), (40.0, 29.2)],
        [(40.4, 30.2), (41.2, 30.8)],
        [(42.8, 29.6), (43.4, 30.6)],
        [(42.6, 33.0), (43.2, 33.8)],
        [(38.6, 34.2), (39.4, 35.0)],
        [(23.6, 16.2), (24.0, 17.2)],
        [(27.8, 16.6), (28.2, 17.6)],
    ]
    for pts in specs:
        hair = c.mask()
        c.line(hair, pts, 1)
        paint(img, inter(hair, arms), HAIR)


def _fingers(c, img):
    for x0, y0, dx in ((11.8, 35.4, 0.8), (13.0, 35.6, 0.9), (14.2, 35.2, 0.6)):
        line_m = c.mask()
        c.line(line_m, [(x0, y0), (x0 + dx, y0 + 1.6)], 1)
        paint(img, line_m, (176, 116, 82))
    for x0, y0, dx in ((39.0, 35.4, 0.8), (40.2, 35.6, 0.9), (41.4, 35.2, 0.6)):
        line_m = c.mask()
        c.line(line_m, [(x0, y0), (x0 + dx, y0 + 1.6)], 1)
        paint(img, line_m, (176, 116, 82))


def _hernia_veins(c, img, hernia):
    for pts in ([(11.6, 35.8), (12.2, 37.6), (11.8, 40.0)], [(15.0, 35.6), (15.4, 37.4), (15.2, 40.0)]):
        vein = c.mask()
        c.line(vein, pts, 1)
        paint(img, inter(vein, hernia), (78, 16, 48))
    tip = c.mask()
    c.blob(tip, 13.4, 40.6, 1.6, 0.9, 133, 0.4, 8)
    paint(img, inter(tip, hernia), (108, 24, 66))


def _face(c, img, mouth, squint):
    for ex, ey, er in ((22.6, 14.2, 2.1), (29.4, 14.6, 1.6)):
        outer = c.mask()
        c.blob(outer, ex, ey, er + 1.05, er + 1.05, 141, 0.2, 10)
        inner = c.mask()
        c.blob(inner, ex, ey, er + 0.3, er + 0.3, 142, 0.2, 10)
        paint(img, minus(outer, inner), SKIN[1])
    for pts in ([(21.6, 11.2), (25.4, 12.2)], [(30.4, 12.6), (26.8, 12.0)]):
        brow = c.mask()
        c.line(brow, pts, 1.3)
        paint(img, brow, HAIR)
    neck = c.mask()
    c.line(neck, [(20.6, 19.4), (26.0, 20.2), (31.4, 19.6)], 1.6)
    paint(img, neck, (150, 96, 66))
    stubble = c.mask()
    for sx in (22.2, 23.6, 25.0, 26.4, 27.8, 29.2):
        c.rect(stubble, sx, 18.8, sx + 0.7, 19.4)
    paint(img, stubble, (110, 76, 56))
    m = c.mask()
    c.poly(m, [(21.8, 16.6), (29.6, 17.0), (28.8, 18.2 + mouth * 1.6), (22.6, 18.0 + mouth * 1.6)])
    paint(img, m, (54, 12, 18))
    for tx in (22.4, 24.8, 27.2):
        t = c.mask()
        c.poly(t, [(tx, 16.8), (tx + 1.4, 16.9), (tx + 0.7, 18.0)])
        paint(img, t, TEETH)
    if mouth:
        for tx in (23.4, 25.8):
            t = c.mask()
            c.poly(t, [(tx, 18.1 + mouth * 1.4), (tx + 1.3, 18.1 + mouth * 1.4), (tx + 0.65, 17.1 + mouth)])
            paint(img, t, TEETH)
    if squint:
        for ex, ey, er in ((22.6, 14.2, 2.1), (29.4, 14.6, 1.6)):
            lid = c.mask()
            c.line(lid, [(ex - er - 0.5, ey + 0.2), (ex + er + 0.5, ey - 0.2)], 1.4)
            paint(img, lid, BLACK)
    dome = c.mask()
    c.blob(dome, 23.4, 11.4, 2.4, 1.4, 132, 0.4, 8)
    paint(img, dome, (255, 226, 196))
    for tx, ty in ((19.0, 13.0), (32.6, 13.4)):
        drop = c.mask()
        c.blob(drop, tx, ty, 0.9, 1.5, 133 + int(tx), 0.3, 6)
        paint(img, drop, SWEAT)
    for sx in (20.0, 32.0):
        hole = c.mask()
        c.blob(hole, sx, 16.2, 0.8, 1.0, 135 + int(sx), 0.3, 6)
        paint(img, hole, (78, 44, 30))


def _crate_detail(c, img, crate, bottles):
    for y in (14.8, 17.2, 19.6):
        slat = c.mask()
        c.line(slat, [(34.2, y), (45.6, y - 0.4)], 1)
        paint(img, inter(slat, crate), CRATE[2])
    for x in (34.0, 38.8, 43.2):
        rib = c.mask()
        c.line(rib, [(x, 12.2), (x, 22.2)], 1)
        paint(img, inter(rib, crate), CRATE[2])
    for i, bx in enumerate((33.8, 37.0, 40.2)):
        label = c.mask()
        c.rect(label, bx + 0.4, 12.2, bx + 2.0, 13.6)
        paint(img, inter(label, bottles), (66, 148, 232) if i != 1 else (206, 62, 92))
        neck = c.mask()
        c.rect(neck, bx + 0.5, 11.0, bx + 1.9, 12.4)
        paint(img, inter(neck, bottles), KEFIR[1])
    drip = c.mask()
    c.line(drip, [(43.2, 22.0), (43.4, 24.2)], 1)
    paint(img, inter(drip, crate), (242, 246, 250))


def _smoke(c, img):
    for i, pts in enumerate(([(16.4, 17.6), (15.6, 15.8), (16.4, 14.2)], [(16.0, 15.2), (15.2, 13.4), (16.0, 12.2)])):
        puff = c.mask()
        c.line(puff, pts, 1)
        paint(img, puff, (198, 202, 210) if i == 0 else (150, 154, 166))


def frames(K):
    color = OVERALL[1]
    dark = OVERALL[2]
    return [
        ("walk", _walk(_bruiser, 8, K, "waddle")),
        ("attack", _attack(_bruiser, 6, K)),
        ("hurt", _hurt(_bruiser, 3, K)),
        ("death", _death(_bruiser, 8, K, OLD_W, OLD_H, color, dark, 17)),
    ]
