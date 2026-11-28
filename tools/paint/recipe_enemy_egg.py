"""Враг egg: огромное пульсирующее склизкое яйцо с прожилками, внутри скрученная
тварь с одним огромным глазом прижимает когтистую руку к скорлупе, трещины сочатся
зелёной слизью, гнездо из мусора и волос. Ряды: walk 8, attack 6, hurt 3, death 8."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, WHITE, blob, inter, minus, paint, px, union
from layers import KCanvas, ramp3, render
from recipe_enemies import RIM_ENEMY, _attack, _death, _hurt, _walk

OLD_W = 44
OLD_H = 52
FOOT = 46

SHELL = ramp3((234, 255, 192), (176, 232, 126), (106, 174, 78))
INNER = ramp3((76, 66, 88), (52, 44, 62), (28, 22, 36))
VEIN = ramp3((255, 154, 184), (212, 56, 108), (132, 18, 62))
SLIME = ramp3((212, 255, 142), (128, 244, 68), (70, 176, 38))
NEST = ramp3((164, 128, 86), (112, 80, 52), (62, 42, 26))
OLIVE = ramp3((154, 164, 92), (104, 116, 58), (56, 66, 30))
BONE = ramp3((246, 244, 232), (214, 210, 192), (150, 146, 128))
TIN = ramp3((206, 212, 222), (150, 158, 172), (88, 96, 110))
BANANA = ramp3((255, 246, 150), (244, 216, 84), (172, 146, 32))
GLASSB = ramp3((168, 244, 190), (96, 206, 140), (44, 138, 88))
HAIR = (46, 38, 36)
TOOTH = (238, 232, 210)


def _egg(k, legs=0, mouth=0, squint=False):
    c = KCanvas(OLD_W, OLD_H, k)
    cx = 22.0
    nest_a = c.mask()
    c.blob(nest_a, 15.8, 43.6, 6.2, 2.8, 101, 0.4, 14)
    nest_b = c.mask()
    c.blob(nest_b, 28.8, 43.8, 8.2, 3.0, 102, 0.4, 14)
    nest_c = c.mask()
    c.blob(nest_c, 21.6, 44.8, 10.4, 2.2, 103, 0.4, 14)
    peel = c.mask()
    c.poly(peel, [(9.8, 44.6), (13.2, 42.6), (14.0, 43.6), (10.8, 45.6)])
    can = c.mask()
    c.poly(can, [(32.8, 42.4), (36.8, 42.0), (37.2, 45.4), (33.2, 45.8)])
    bone = c.mask()
    c.line(bone, [(10.2, 40.6), (15.2, 41.4)], 1.4)
    bone2 = c.mask()
    c.line(bone2, [(10.4, 41.6), (14.6, 40.2)], 1.2)
    bottle = c.mask()
    c.poly(bottle, [(30.2, 38.6), (32.6, 38.6), (32.8, 45.0), (30.0, 45.0)])
    egg = c.mask()
    c.blob(egg, 22.8, 25.6, 13.4, 16.0 - legs * 0.2, 104, 0.3, 24)
    egg_top = c.mask()
    c.blob(egg_top, 22.8, 14.4, 8.0, 5.2, 105, 0.3, 16)
    socket = c.mask()
    c.blob(socket, 19.0, 30.6, 6.4, 6.4, 106, 0.4, 14)
    socket_s = c.mask()
    c.blob(socket_s, 28.0, 18.8, 3.0, 3.0, 107, 0.3, 10)

    parts = [
        (nest_a, NEST), (nest_b, NEST), (nest_c, NEST),
        (peel, BANANA), (can, TIN), (bottle, GLASSB),
        (bone, BONE), (bone2, BONE),
        (egg, SHELL), (egg_top, SHELL),
        (socket, INNER), (socket_s, INNER),
    ]
    body = union(nest_a, nest_b, nest_c, peel, can, bottle, bone, bone2, egg, egg_top)
    eyes = [(19.0, 30.6, 4.4, 2.6, 1, 1), (28.0, 18.8, 1.5, 1, 1, 0)]
    img = render(c, body, parts, RIM_ENEMY, eyes, [], random.Random(91), SHELL[1])
    _shell_light(c, img, union(egg, egg_top))
    _creature(c, img, union(egg, egg_top), legs)
    _maw(c, img, mouth)
    _veins(c, img, union(egg, egg_top))
    _cracks(c, img)
    _mold(c, img, union(egg, egg_top))
    _nest(c, img, union(nest_a, nest_b, nest_c, can, bottle, peel))
    if squint:
        for ex, ey, er in ((19.0, 30.6, 4.4), (28.0, 18.8, 1.5)):
            lid = c.mask()
            c.line(lid, [(ex - er - 0.4, ey + 0.2), (ex + er + 0.4, ey - 0.2)], 1.4)
            paint(img, lid, BLACK)
    return img


def _shell_light(c, img, egg):
    glow = c.mask()
    c.blob(glow, 16.4, 15.6, 6.6, 5.0, 111, 0.5, 14)
    paint(img, inter(glow, egg), SHELL[0])
    under = c.mask()
    c.blob(under, 29.0, 36.6, 6.0, 5.0, 112, 0.6, 12)
    paint(img, inter(under, egg), (86, 148, 62))
    rim = c.mask()
    c.line(rim, [(8.6, 22.4), (9.4, 30.0), (14.0, 38.6)], 1)
    paint(img, inter(rim, egg), SHELL[0])


def _creature(c, img, egg, legs):
    eye_zone = c.mask()
    c.blob(eye_zone, 19.0, 30.6, 6.4, 6.4, 113, 0.2, 14)
    c.blob(eye_zone, 28.0, 18.8, 3.4, 3.4, 114, 0.2, 12)
    inner = c.mask()
    c.blob(inner, 18.2, 33.4, 9.4, 8.2, 115, 0.7, 18)
    c.blob(inner, 26.4, 27.6, 6.4, 6.8, 116, 0.6, 14)
    c.blob(inner, 22.4, 35.6, 8.6, 5.4, 117, 0.6, 16)
    paint(img, inter(minus(inner, eye_zone), egg), INNER[1])
    dark = c.mask()
    c.blob(dark, 17.0, 36.0, 7.0, 5.0, 118, 0.6, 14)
    paint(img, inter(minus(dark, eye_zone), egg), INNER[2])
    claw = c.mask()
    c.blob(claw, 26.6 + legs * 0.3, 33.2, 3.0, 2.6, 119, 0.4, 10)
    for fx, fy in ((28.8, 30.6), (30.0, 32.4), (29.6, 34.8), (27.6, 36.2)):
        c.line(claw, [(26.8, 33.4), (fx, fy)], 1.2)
    paint(img, inter(claw, egg), INNER[1])
    for fx, fy in ((28.8, 30.6), (30.0, 32.4), (29.6, 34.8), (27.6, 36.2)):
        nail = c.mask()
        c.line(nail, [(fx - 0.4, fy - 0.4), (fx + 0.5, fy + 0.5)], 1)
        paint(img, inter(nail, egg), (214, 206, 190))
    shine = c.mask()
    c.line(shine, [(25.6, 32.0), (27.8, 33.2)], 1)
    paint(img, inter(shine, egg), (104, 92, 116))


def _maw(c, img, mouth):
    m = c.mask()
    top = 21.2
    bot = 22.6 + mouth * 2.2
    c.poly(m, [(13.2, top), (31.6, top - 0.5), (30.8, bot + 0.5), (14.0, bot)])
    paint(img, m, (18, 12, 22))
    if mouth:
        for tx in (14.6, 17.6, 20.6, 23.6, 26.6, 29.4):
            t = c.mask()
            c.poly(t, [(tx, top + 0.2), (tx + 1.8, top), (tx + 0.9, top + 1.8 + mouth * 0.8)])
            paint(img, t, TOOTH)
        for tx in (16.0, 19.4, 22.8, 26.2):
            t = c.mask()
            c.poly(t, [(tx, bot + 0.3), (tx + 1.8, bot + 0.1), (tx + 0.9, bot - 1.2 - mouth * 0.6)])
            paint(img, t, TOOTH)
    gum = c.mask()
    c.line(gum, [(14.0, top + 0.4), (22.0, top + 0.1), (31.0, top + 0.4)], 1)
    paint(img, gum, (150, 42, 66))
    drip = c.mask()
    for dx in (14.2, 18.4, 23.0, 28.6):
        c.line(drip, [(dx, bot), (dx - 0.3, bot + 2.0)], 1)
    paint(img, drip, SLIME[1])


def _veins(c, img, egg):
    for pts in ([(9.4, 32.0), (12.2, 34.6), (11.6, 38.4)],
                [(34.0, 20.0), (32.2, 17.6), (33.0, 14.6)],
                [(22.4, 9.8), (24.6, 12.2), (24.0, 15.4)]):
        vein = c.mask()
        c.line(vein, pts, 1)
        paint(img, inter(vein, egg), VEIN[1])
        branch = c.mask()
        c.line(branch, [(pts[1][0] + 1.6, pts[1][1] - 0.4), (pts[1][0] + 3.4, pts[1][1] - 1.8)], 1)
        paint(img, inter(branch, egg), VEIN[2])


def _cracks(c, img):
    for pts in ([(33.0, 10.6), (30.4, 13.6), (31.8, 16.4), (29.8, 19.2)],
                [(10.2, 17.4), (12.8, 19.8), (11.8, 22.8)]):
        crack = c.mask()
        c.line(crack, pts, 1)
        paint(img, crack, (58, 96, 44))
        edge = c.mask()
        c.line(edge, [(x + 0.8, y) for x, y in pts], 1)
        paint(img, edge, SHELL[0])
    for sx, sy, sr in ((30.2, 19.8, 1.3), (12.4, 23.4, 1.4)):
        ooze = c.mask()
        c.blob(ooze, sx, sy, sr, sr * 1.2, 121 + int(sx), 0.4, 8)
        paint(img, ooze, SLIME[1])
    for sx, sy in ((12.6, 25.4), (30.2, 21.2)):
        drip = c.mask()
        c.line(drip, [(sx, sy - 1.4), (sx - 0.2, sy + 2.2)], 1)
        paint(img, drip, SLIME[1])
        tip = c.mask()
        c.blob(tip, sx - 0.2, sy + 2.4, 0.7, 0.7, 131 + int(sx), 0.3, 6)
        paint(img, tip, SLIME[0])


def _mold(c, img, egg):
    for sx, sy, sr in ((15.0, 21.0, 1.6), (27.0, 33.0, 1.2)):
        spot = c.mask()
        c.blob(spot, sx, sy, sr, sr * 0.8, 141 + int(sx), 0.4, 8)
        paint(img, inter(spot, egg), (232, 226, 176))
    for sx, sy, sr in ((13.6, 18.4, 1.8),):
        spot = c.mask()
        c.blob(spot, sx, sy, sr, sr * 0.8, 145 + int(sx), 0.4, 8)
        paint(img, inter(spot, egg), (74, 132, 58))
    for sx, sy in ((18.0, 25.0), (26.8, 21.6)):
        bubble = c.mask()
        c.blob(bubble, sx, sy, 0.8, 0.8, 151 + int(sx), 0.2, 6)
        paint(img, inter(bubble, egg), (226, 252, 226))


def _nest(c, img, nest):
    for sx, sy in ((12.6, 42.0), (16.2, 43.4), (20.4, 42.4), (24.6, 43.6), (28.2, 42.2), (32.0, 44.0)):
        strand = c.mask()
        c.line(strand, [(sx, sy), (sx + 2.6, sy - 1.2), (sx + 4.4, sy + 0.2)], 1)
        paint(img, inter(strand, nest), HAIR)
    for sx, sy in ((16.0, 44.6), (26.0, 44.8)):
        glint = c.mask()
        c.blob(glint, sx, sy, 0.8, 0.6, 161 + int(sx), 0.2, 6)
        paint(img, glint, (250, 246, 220))
    label = c.mask()
    c.rect(label, 33.2, 43.4, 36.6, 44.4)
    paint(img, inter(label, nest), (206, 62, 82))
    peel_line = c.mask()
    c.line(peel_line, [(10.8, 44.2), (13.2, 43.4)], 1)
    paint(img, peel_line, (206, 168, 44))


def frames(K):
    color = SHELL[1]
    dark = SHELL[2]
    return [
        ("walk", _walk(_egg, 8, K, "wobble")),
        ("attack", _attack(_egg, 6, K)),
        ("hurt", _hurt(_egg, 3, K)),
        ("death", _death(_egg, 8, K, OLD_W, OLD_H, color, dark, 15)),
    ]
