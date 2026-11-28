"""Враг healer: тощий жуткий санитар в грязном белом халате с красным крестом,
окровавленная марлевая маска, огромный шприц с зелёной жижей, пиявки на руках,
пакет таблеток, подхалимская улыбка, волочащиеся бинты. Ряды: walk 8, attack 6, hurt 3, death 8."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, blob, inter, minus, paint, px, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 48
OLD_H = 60
FOOT = 46

COAT = ramp3((250, 248, 240), (210, 206, 194), (146, 142, 130))
SKIN = ramp3((242, 206, 188), (198, 158, 142), (124, 90, 76))
MASK = ramp3((228, 244, 250), (176, 204, 218), (104, 132, 150))
BLOOD = ramp3((236, 68, 84), (176, 16, 38), (96, 4, 20))
HAIR = (58, 44, 40)
TROUSER = ramp3((92, 96, 116), (56, 60, 78), (22, 26, 38))
SHOE = ramp3((84, 70, 60), (50, 40, 34), (20, 16, 14))
GLASS = ramp3((214, 240, 250), (160, 206, 224), (92, 146, 172))
LIQUID = ramp3((190, 255, 110), (120, 232, 60), (56, 164, 30))
LEECH = ramp3((126, 74, 68), (78, 40, 38), (38, 16, 16))
PILL_A = (250, 90, 120)
PILL_B = (90, 180, 255)
PILL_C = (250, 220, 80)
BAG = ramp3((226, 244, 214), (176, 208, 160), (112, 144, 100))
METAL = ramp3((214, 220, 228), (162, 168, 180), (96, 100, 112))
TEETH = (238, 232, 208)


def _healer(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 24.0
    coat_l = c.mask()
    c.poly(coat_l, [(15.4, 16.6), (24.0, 15.8), (24.0, 30.4), (15.6, 30.4)])
    coat_r = c.mask()
    c.poly(coat_r, [(24.0, 15.8), (32.6, 16.6), (32.4, 30.4), (24.0, 30.4)])
    skirt_l = c.mask()
    c.poly(skirt_l, [(15.6, 30.4), (24.0, 30.4), (24.0, 41.2), (11.8, 41.2)])
    skirt_r = c.mask()
    c.poly(skirt_r, [(24.0, 30.4), (32.4, 30.4), (36.2, 41.2), (24.0, 41.2)])
    shoe_l = c.mask()
    c.blob(shoe_l, 18.4, 44.4, 4.6, 1.9, 101, 0.3, 10)
    shoe_r = c.mask()
    c.blob(shoe_r, 30.0, 44.4, 4.6, 1.9, 102, 0.3, 10)
    leg_l = c.mask()
    c.rect(leg_l, 17.0, 32.0 - legs, 20.4, 44.6)
    leg_r = c.mask()
    c.rect(leg_r, 27.6, 32.0 - (1 - legs), 31.0, 44.6)
    shoulder = c.mask()
    c.blob(shoulder, cx, 17.4, 11.2, 4.6, 103, 0.7, 16)
    head = c.mask()
    c.blob(head, cx, 14.8, 6.2, 5.2, 104, 0.4, 16)
    ear_l = c.mask()
    c.blob(ear_l, 18.0, 14.6, 1.5, 1.9, 105, 0.4, 8)
    ear_r = c.mask()
    c.blob(ear_r, 30.0, 14.8, 1.5, 1.9, 106, 0.4, 8)
    mask = c.mask()
    c.poly(mask, [(18.9, 16.8), (29.1, 16.4), (28.6, 21.0), (19.4, 21.2)])
    arm_l = c.mask()
    c.line(arm_l, [(15.0, 18.8), (11.2, 25.0), (11.4, 29.6)], 4.4)
    hand_l = c.mask()
    c.blob(hand_l, 11.6, 30.8, 2.2, 2.1, 107, 0.4, 8)
    arm_r = c.mask()
    c.line(arm_r, [(33.0, 18.8), (37.6, 22.6), (38.2, 25.4)], 4.6)
    hand_r = c.mask()
    c.blob(hand_r, 38.4, 26.8, 2.4, 2.2, 108, 0.4, 8)
    barrel = c.mask()
    c.poly(barrel, [(35.8, 13.9), (40.6, 14.3), (40.2, 25.4), (35.4, 25.0)])
    liquid = c.mask()
    c.poly(liquid, [(36.2, 16.9), (40.2, 17.2), (39.9, 24.6), (35.8, 24.3)])
    plunger = c.mask()
    c.rect(plunger, 36.8, 10.7, 39.6, 14.1)
    flange = c.mask()
    c.rect(flange, 35.6, 10.5, 40.8, 11.9)
    needle = c.mask()
    c.line(needle, [(37.8, 25.2), (37.4, 31.4)], 1.2)
    bag = c.mask()
    c.blob(bag, 13.6, 31.4, 3.5, 4.0, 109, 0.3, 12)
    bag_top = c.mask()
    c.poly(bag_top, [(10.8, 27.8), (16.2, 27.4), (16.4, 29.6), (10.6, 30.0)])
    bandage = c.mask()
    c.line(bandage, [(14.2, 41.6), (11.0, 44.4), (11.6, 46.0)], 2.2)
    bandage2 = c.mask()
    c.line(bandage2, [(17.6, 42.2), (14.4, 45.4), (15.6, 46.2)], 1.8)

    parts = [
        (shoe_l, SHOE), (shoe_r, SHOE),
        (leg_l, TROUSER), (leg_r, TROUSER),
        (bandage, COAT), (bandage2, COAT),
        (coat_l, COAT), (coat_r, COAT),
        (skirt_l, COAT), (skirt_r, COAT),
        (shoulder, COAT),
        (head, SKIN), (ear_l, SKIN), (ear_r, SKIN),
        (mask, MASK),
        (arm_l, COAT), (hand_l, SKIN), (arm_r, COAT), (hand_r, SKIN),
        (bag, BAG), (bag_top, BAG),
        (barrel, GLASS), (plunger, METAL), (flange, METAL),
        (needle, METAL),
    ]
    body = union(shoe_l, shoe_r, leg_l, leg_r, bandage, bandage2, coat_l, coat_r, skirt_l, skirt_r, shoulder,
                 head, ear_l, ear_r, mask, arm_l, hand_l, arm_r, hand_r, bag, bag_top,
                 barrel, plunger, flange, needle, liquid)
    items = [(liquid, LIQUID[1]), (bag_top, BAG[0])]
    eyes = [(21.2, 13.8, 2.1, 1.4, 1, 1), (26.7, 14.2, 1.5, 1, 0, 1)]
    img = render(c, body, parts, RIM_ENEMY, eyes, items, random.Random(81), COAT[1])
    _cross(c, img)
    _coat_dirt(c, img, coat_l, coat_r)
    _face(c, img, mouth, squint)
    _hair(c, img)
    _syringe(c, img, barrel, liquid)
    _leeches(c, img)
    _pills(c, img, bag)
    _bandage_marks(c, img, bandage, bandage2)
    return img


def _cross(c, img):
    arm = c.mask()
    c.rect(arm, 20.4, 21.8, 27.6, 24.4)
    paint(img, arm, BLOOD[1])
    arm2 = c.mask()
    c.rect(arm2, 22.8, 19.4, 25.2, 26.8)
    paint(img, arm2, BLOOD[1])
    shine = c.mask()
    c.line(shine, [(22.9, 20.0), (22.9, 25.4)], 1)
    paint(img, shine, BLOOD[0])
    for sx, sy, sr in ((16.4, 28.2, 1.0), (32.2, 29.4, 1.1), (28.6, 36.4, 0.9), (14.6, 37.0, 0.8), (19.6, 35.4, 0.7)):
        spot = c.mask()
        c.blob(spot, sx, sy, sr, sr * 0.9, 121 + int(sx), 0.5, 8)
        paint(img, spot, BLOOD[1])


def _coat_dirt(c, img, coat_l, coat_r):
    for pts in ([(14.0, 26.0), (14.8, 30.0)], [(34.0, 24.0), (33.4, 28.6)], [(20.4, 38.6), (21.0, 41.6)]):
        crease = c.mask()
        c.line(crease, pts, 1)
        paint(img, inter(crease, union(coat_l, coat_r)), COAT[2])
    for sx, sy in ((20.4, 21.6), (20.4, 25.6), (20.6, 29.6), (20.8, 33.6)):
        btn = c.mask()
        c.blob(btn, sx, sy, 0.7, 0.7, 123 + int(sy), 0.2, 6)
        paint(img, btn, (232, 230, 220))
    pocket = c.mask()
    c.poly(pocket, [(29.6, 28.0), (35.2, 28.4), (34.8, 32.6), (30.0, 32.2)])
    paint(img, inter(pocket, union(coat_l, coat_r)), COAT[1])
    for sx, sy in ((10.6, 39.6), (12.6, 40.4), (16.4, 39.8), (30.6, 40.6), (34.0, 39.4), (36.6, 40.2)):
        drip = c.mask()
        c.blob(drip, sx, sy, 0.9, 1.2, 131 + int(sx), 0.4, 6)
        paint(img, drip, (120, 116, 104))


def _face(c, img, mouth, squint):
    for ex, ey, er in ((21.2, 13.8, 2.1), (26.7, 14.2, 1.5)):
        outer = c.mask()
        c.blob(outer, ex, ey, er + 1.0, er + 1.0, 181, 0.2, 10)
        inner = c.mask()
        c.blob(inner, ex, ey, er + 0.3, er + 0.3, 182, 0.2, 10)
        paint(img, minus(outer, inner), SKIN[1])
    for pts in ([(19.4, 11.4), (23.0, 12.2)], [(28.8, 12.4), (25.4, 12.0)]):
        brow = c.mask()
        c.line(brow, pts, 1.1)
        paint(img, brow, HAIR)
    for ex, ey, er in ((21.2, 13.8, 2.1), (26.7, 14.2, 1.5)):
        bag_under = c.mask()
        c.line(bag_under, [(ex - er, ey + er + 0.9), (ex + er, ey + er + 0.6)], 1)
        paint(img, bag_under, (150, 112, 104))
    for ex, ey in ((23.6, 15.4), (24.6, 15.6)):
        wrinkle = c.mask()
        c.blob(wrinkle, ex, ey, 0.5, 0.5, 141 + int(ex), 0.2, 6)
        paint(img, wrinkle, (150, 112, 104))
    fold = c.mask()
    c.line(fold, [(20.4, 18.4), (27.8, 18.2)], 1)
    paint(img, fold, MASK[2])
    fold2 = c.mask()
    c.line(fold2, [(20.2, 19.8), (28.0, 19.6)], 1)
    paint(img, fold2, MASK[2])
    smear = c.mask()
    c.blob(smear, 24.0, 20.3, 3.2, 0.7, 143, 0.4, 10)
    paint(img, smear, BLOOD[2])
    for sx in (21.8, 23.4, 25.2):
        drip = c.mask()
        c.line(drip, [(sx, 20.6), (sx - 0.2, 21.3)], 1)
        paint(img, drip, BLOOD[1])
    smile = c.mask()
    c.line(smile, [(21.4, 19.4 + mouth * 0.6), (24.0, 20.0 + mouth * 1.2), (26.6, 19.2 + mouth * 0.6)], 1)
    paint(img, smile, BLOOD[2])
    if mouth:
        teeth = c.mask()
        c.poly(teeth, [(21.8, 19.4 + mouth), (26.2, 19.2 + mouth), (26.0, 20.2 + mouth * 1.4), (22.0, 20.3 + mouth * 1.4)])
        paint(img, teeth, TEETH)
    if squint:
        for ex, ey, er in ((21.2, 13.8, 2.1), (26.7, 14.2, 1.5)):
            lid = c.mask()
            c.line(lid, [(ex - er - 0.4, ey + 0.2), (ex + er + 0.4, ey - 0.2)], 1.2)
            paint(img, lid, BLACK)
    for sx in (21.2, 26.8):
        arc = c.mask()
        c.line(arc, [(sx - 1.2, 16.6), (sx, 16.0), (sx + 1.2, 16.6)], 1)
        paint(img, arc, (150, 112, 104))


def _hair(c, img):
    for pts in ([(19.4, 11.0), (19.0, 13.0)], [(21.6, 10.4), (21.4, 12.0)],
                [(26.6, 10.4), (26.8, 12.0)], [(29.2, 11.0), (29.6, 13.0)],
                [(29.8, 12.8), (30.2, 14.6)]):
        strand = c.mask()
        c.line(strand, pts, 1)
        paint(img, strand, HAIR)
    bald = c.mask()
    c.blob(bald, 21.8, 11.0, 1.6, 0.9, 151, 0.3, 8)
    paint(img, bald, (250, 222, 204))


def _syringe(c, img, barrel, liquid):
    for y in (17.4, 19.4, 21.4, 23.4):
        tick = c.mask()
        c.rect(tick, 39.4, y, 40.2, y + 0.7)
        paint(img, inter(tick, barrel), GLASS[2])
    shine = c.mask()
    c.line(shine, [(36.6, 14.9), (36.4, 24.0)], 1)
    paint(img, inter(shine, barrel), (246, 252, 255))
    bubble = c.mask()
    c.blob(bubble, 38.0, 20.2, 0.9, 0.9, 152, 0.3, 6)
    paint(img, inter(bubble, liquid), LIQUID[0])
    glow = c.mask()
    c.line(glow, [(35.4, 16.0), (39.8, 16.3)], 1)
    paint(img, inter(glow, liquid), LIQUID[0])
    hub = c.mask()
    c.rect(hub, 37.0, 24.8, 38.6, 26.2)
    paint(img, hub, METAL[2])


def _leeches(c, img):
    for i, (x0, y0) in enumerate(((12.4, 25.4), (14.4, 24.6))):
        body = c.mask()
        c.line(body, [(x0, y0), (x0 - 0.6, y0 + 3.4), (x0 + 0.4, y0 + 6.0)], 1.4)
        paint(img, body, LEECH[1])
        for k in range(3):
            ring = c.mask()
            c.rect(ring, x0 - 0.9, y0 + 1.2 + k * 1.7, x0 + 0.5, y0 + 1.7 + k * 1.7)
            paint(img, ring, LEECH[0])
        mouth = c.mask()
        c.blob(mouth, x0 + 0.4, y0 + 6.2, 0.7, 0.6, 161 + i, 0.3, 6)
        paint(img, mouth, (206, 40, 56))


def _pills(c, img, bag):
    for gx, gy, col in ((10.6, 34.4, PILL_A), (12.2, 35.8, PILL_B), (14.0, 34.6, PILL_C),
                        (11.4, 37.0, PILL_C), (14.6, 36.4, PILL_A)):
        pill = c.mask()
        c.blob(pill, gx, gy, 0.9, 0.7, 171 + int(gx), 0.3, 6)
        paint(img, pill, col)
    cross = c.mask()
    c.rect(cross, 11.6, 29.0, 13.6, 29.8)
    paint(img, cross, (206, 46, 62))
    cross2 = c.mask()
    c.rect(cross2, 12.3, 28.4, 12.9, 30.4)
    paint(img, cross2, (206, 46, 62))


def _bandage_marks(c, img, bandage, bandage2):
    for band in (bandage, bandage2):
        for k in range(3):
            mark = c.mask()
            c.line(mark, [(13.4 - 1.2 * k, 42.0 + 1.4 * k), (14.8 - 1.2 * k, 43.0 + 1.4 * k)], 1)
            paint(img, inter(mark, band), (176, 172, 158))


def frames(K):
    color = COAT[1]
    dark = COAT[2]
    return [
        ("walk", _walk(_healer, 8, K, "waddle")),
        ("attack", _attack(_healer, 6, K)),
        ("hurt", _hurt(_healer, 3, K)),
        ("death", _death(_healer, 8, K, OLD_W, OLD_H, color, dark, 14)),
    ]
