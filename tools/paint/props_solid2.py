"""Партия декораций solid2: тележка, ведро, ящик, поддоны, телевизор, конус, почтовый ящик, скамейка, сухой куст, бочки, знак, коляска, тачка, манекен."""
import math
import os
import random
import sys

import numpy
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import inter, minus, paint, union
from layers import KCanvas, ramp3, render

RIM = (70, 66, 78)
K = 4.0 / 3.0

MET = (
    ramp3((178, 184, 166), (126, 132, 116), (74, 78, 70)),
    ramp3((198, 170, 132), (146, 116, 84), (86, 64, 42)),
    ramp3((166, 174, 184), (112, 120, 132), (62, 68, 80)),
)
RUST = ramp3((212, 142, 74), (162, 88, 32), (92, 44, 12))
RUST_D = ramp3((174, 106, 52), (124, 62, 22), (68, 30, 8))
WOOD = (
    ramp3((202, 178, 134), (152, 124, 86), (88, 68, 42)),
    ramp3((164, 154, 138), (116, 108, 92), (62, 56, 48)),
    ramp3((154, 120, 82), (106, 80, 52), (56, 40, 24)),
)
WOOD_D = ramp3((158, 130, 92), (112, 88, 58), (64, 48, 30))
DARK = ramp3((70, 64, 60), (40, 36, 36), (18, 17, 18))
HOLE = ramp3((44, 42, 44), (24, 22, 24), (10, 9, 10))
RAG = (
    ramp3((184, 172, 144), (132, 120, 98), (68, 60, 50)),
    ramp3((174, 144, 128), (124, 98, 88), (64, 48, 44)),
    ramp3((160, 164, 170), (110, 114, 122), (56, 58, 64)),
)
BONE = ramp3((226, 218, 190), (182, 172, 142), (114, 106, 86))
SKIN = ramp3((206, 174, 146), (154, 120, 96), (88, 62, 48))
SHOE = ramp3((108, 100, 94), (68, 62, 60), (30, 28, 28))
CONE = (
    ramp3((218, 130, 62), (172, 88, 30), (98, 44, 12)),
    ramp3((200, 152, 108), (150, 106, 66), (84, 56, 30)),
    ramp3((184, 100, 62), (136, 64, 32), (74, 30, 10)),
)
SIGN = (
    ramp3((182, 184, 178), (128, 130, 126), (74, 76, 76)),
    ramp3((174, 172, 156), (122, 120, 104), (68, 66, 56)),
    ramp3((166, 156, 146), (114, 104, 94), (62, 56, 50)),
)
DIRT = ramp3((142, 114, 76), (98, 76, 46), (50, 36, 22))
BLOOD = ramp3((146, 56, 52), (96, 30, 30), (48, 14, 16))
FILTH = ramp3((118, 94, 54), (76, 58, 30), (38, 28, 14))
PAPER = ramp3((218, 210, 186), (174, 164, 138), (108, 100, 80))
PLAST = (
    ramp3((228, 220, 202), (180, 170, 152), (112, 104, 92)),
    ramp3((212, 202, 180), (162, 152, 132), (100, 92, 80)),
    ramp3((216, 212, 206), (166, 162, 156), (102, 100, 96)),
)
GLASS = ramp3((106, 116, 112), (64, 72, 68), (30, 34, 32))
BUSH = (
    ramp3((176, 152, 112), (128, 104, 70), (70, 54, 34)),
    ramp3((168, 158, 138), (120, 110, 92), (64, 58, 46)),
    ramp3((156, 134, 104), (112, 94, 68), (60, 46, 30)),
)
CLOTH = (
    ramp3((176, 150, 126), (126, 104, 84), (64, 48, 38)),
    ramp3((162, 158, 138), (116, 112, 96), (58, 56, 46)),
    ramp3((150, 154, 162), (106, 110, 118), (52, 54, 62)),
)
ROT_COLORS = ((210, 30, 60), (120, 10, 40), (60, 190, 120), (240, 235, 80))

CART_CFG = (
    {
        "w": 46, "h": 40, "seed": 3001,
        "body": ((9.0, 13.0), (35.0, 9.0), (38.0, 25.0), (16.0, 31.0)),
        "wheels": ((18.0, 33.0, 2.4), (36.0, 28.0, 2.4), (27.0, 32.0, 1.7)),
        "handle": ((36.0, 12.0), (44.0, 4.0)),
        "legs": ((22.0, 13.6, 19.6, 24.0, 18.2, 31.4, 17.4, 33.2),
                 (28.0, 12.0, 30.2, 22.0, 30.6, 29.2, 31.6, 31.0)),
        "bag": (16.5, 11.6, 4.0, 2.8),
        "bottle": (24.0, 8.4),
        "grid": 3,
    },
    {
        "w": 54, "h": 47, "seed": 3011,
        "body": ((8.0, 16.0), (33.0, 11.0), (37.0, 24.0), (12.0, 30.0)),
        "wheels": ((11.0, 20.0, 2.4), (11.6, 28.0, 2.4)),
        "handle": ((9.0, 17.0), (2.6, 25.0)),
        "legs": ((29.5, 12.8, 36.5, 9.2, 39.0, 8.6, 40.6, 8.2),),
        "bag": (30.0, 18.0, 4.6, 3.6),
        "bottle": (36.0, 15.0),
        "grid": 3,
    },
    {
        "w": 64, "h": 55, "seed": 3021,
        "body": ((8.0, 13.0), (37.0, 8.0), (41.0, 28.0), (14.0, 34.0)),
        "wheels": ((17.0, 37.0, 2.8), (38.0, 30.0, 2.8), (27.0, 36.0, 1.9)),
        "handle": ((38.0, 9.4), (46.0, 2.4)),
        "legs": ((23.0, 13.4, 21.0, 25.0, 19.4, 32.6, 18.6, 34.6),
                 (30.0, 11.4, 31.6, 22.5, 31.2, 29.8, 32.0, 31.6)),
        "bag": (17.0, 9.4, 4.8, 3.6),
        "bottle": (29.0, 7.0),
        "grid": 4,
    },
)

BUCKET_CFG = (
    {"w": 24, "h": 26, "seed": 3101, "body": ((3.2, 6.2), (12.8, 6.2), (11.6, 16.0), (4.4, 16.0)),
     "handle": 0, "dent": 0},
    {"w": 31, "h": 34, "seed": 3111, "body": ((4.4, 8.4), (12.8, 5.8), (15.4, 14.6), (6.6, 17.6)),
     "handle": 1, "dent": 1},
    {"w": 40, "h": 44, "seed": 3121, "body": ((2.6, 5.0), (12.4, 5.0), (11.4, 16.4), (3.6, 16.4)),
     "handle": 2, "dent": 2},
)

CRATE_CFG = (
    {"w": 52, "h": 48, "seed": 3201,
     "front": ((4.0, 12.0), (23.0, 9.6), (24.4, 27.0), (5.2, 27.4)),
     "top": ((4.0, 12.0), (23.0, 9.6), (26.6, 12.0), (7.4, 14.6)),
     "eyes": ((13.2, 14.6, 1.4, 0.8), (17.8, 16.0, 0.85, 0.5)),
     "broken": 1, "planks": 3},
    {"w": 56, "h": 52, "seed": 3211,
     "front": ((3.4, 14.0), (31.0, 10.6), (32.6, 34.0), (5.0, 34.6)),
     "top": ((3.4, 14.0), (31.0, 10.6), (35.6, 14.0), (7.6, 17.4)),
     "eyes": ((16.6, 19.0, 1.7, 1.0), (24.0, 21.0, 1.0, 0.7)),
     "broken": 2, "planks": 4},
    {"w": 60, "h": 55, "seed": 3221,
     "front": ((4.4, 13.0), (43.0, 9.0), (45.0, 43.4), (6.4, 44.0)),
     "top": ((4.4, 13.0), (43.0, 9.0), (48.6, 13.2), (9.6, 17.2)),
     "eyes": ((21.4, 20.0, 2.1, 1.2), (31.4, 22.6, 1.2, 0.8)),
     "broken": 0, "planks": 5},
)

PALLET_CFG = (
    {"w": 64, "h": 55, "seed": 3301, "n": 2, "skew": 3.0, "broken": 0},
    {"w": 76, "h": 66, "seed": 3311, "n": 3, "skew": 5.0, "broken": 1},
    {"w": 92, "h": 80, "seed": 3321, "n": 4, "skew": 4.0, "broken": 2},
)

TV_CFG = (
    {"w": 44, "h": 35, "seed": 3401,
     "body": ((3.4, 7.0), (10.0, 4.2), (29.0, 4.2), (32.0, 7.6), (32.0, 24.4), (28.6, 27.6),
              (7.0, 27.6), (3.4, 24.0)),
     "screen": ((7.0, 8.4), (26.0, 8.4), (26.0, 21.6), (7.0, 21.6)),
     "hole": (16.6, 15.0, 3.4), "hand": 1, "wires": 3, "knobs": 2},
    {"w": 52, "h": 42, "seed": 3411,
     "body": ((2.6, 9.0), (9.0, 4.0), (37.0, 6.0), (41.0, 10.0), (40.0, 31.0), (35.4, 35.0),
              (8.0, 34.0), (3.0, 29.0)),
     "screen": ((7.0, 10.0), (33.0, 11.4), (32.0, 27.4), (6.4, 26.2)),
     "hole": (18.6, 18.4, 4.6), "hand": 1, "wires": 4, "knobs": 2},
    {"w": 60, "h": 48, "seed": 3421,
     "body": ((3.4, 10.0), (11.0, 4.0), (46.0, 4.0), (50.0, 9.0), (50.0, 38.0), (45.0, 43.0),
              (9.0, 43.0), (3.4, 37.0)),
     "screen": ((8.4, 10.6), (39.6, 10.6), (39.6, 35.0), (8.4, 35.0)),
     "hole": (25.0, 22.0, 6.4), "hand": 0, "wires": 5, "knobs": 3},
)

CONE_CFG = (
    {"w": 24, "h": 23, "seed": 3501, "mode": 0,
     "body": ((5.4, 3.4), (9.4, 3.6), (12.6, 19.4), (4.0, 19.4)),
     "base": ((4.0, 19.4), (13.8, 19.4), (14.2, 22.4), (4.2, 22.4)),
     "bands": 2, "tip": 0.0},
    {"w": 20, "h": 19, "seed": 3511, "mode": 1,
     "body": ((4.0, 12.4), (5.0, 8.6), (21.6, 6.6), (22.8, 15.4), (5.4, 15.4)),
     "base": ((21.0, 6.0), (23.4, 5.8), (23.8, 15.6), (21.4, 16.2)),
     "bands": 2, "tip": 0.0},
    {"w": 28, "h": 27, "seed": 3521, "mode": 0,
     "body": ((5.2, 4.0), (10.0, 4.4), (13.4, 21.0), (4.0, 21.0)),
     "base": ((4.0, 21.0), (14.6, 21.0), (15.0, 24.4), (4.2, 24.4)),
     "bands": 3, "tip": 1.0},
)

MAIL_CFG = (
    {"w": 36, "h": 58, "seed": 3601, "item": 0,
     "post": ((8.6, 27.6), (8.2, 15.0)),
     "box": ((3.4, 5.6), (12.6, 5.0), (13.2, 13.4), (3.8, 13.8))},
    {"w": 38, "h": 61, "seed": 3611, "item": 1,
     "post": ((10.4, 32.6), (11.4, 16.4)),
     "box": ((4.0, 6.0), (15.4, 5.0), (16.2, 14.2), (4.6, 14.8))},
    {"w": 42, "h": 68, "seed": 3621, "item": 0,
     "post": ((13.0, 39.4), (12.0, 17.0)),
     "box": ((5.0, 5.0), (20.0, 3.6), (21.0, 14.4), (5.8, 15.4))},
)

BENCH_CFG = (
    {"w": 46, "h": 33, "seed": 3701, "lean": 0.0, "x0": 4.4, "x1": 37.6,
     "seat": 12.4, "back": 4.6, "legs": (7.5, 32.5), "missing": 1, "stain": (21.0, 14.6)},
    {"w": 62, "h": 44, "seed": 3711, "lean": 2.2, "x0": 4.4, "x1": 37.6,
     "seat": 13.2, "back": 4.0, "legs": (7.5, 32.5), "missing": 2, "stain": (29.0, 15.4)},
    {"w": 82, "h": 59, "seed": 3721, "lean": -2.6, "x0": 4.4, "x1": 37.6,
     "seat": 14.0, "back": 3.6, "legs": (7.5, 32.5), "missing": 0, "stain": (15.0, 16.2)},
)

BUSH_CFG = (
    {"w": 48, "h": 39, "seed": 3801, "n": 8, "spread": 9.6, "twig": 1.5, "trash": 0},
    {"w": 56, "h": 45, "seed": 3811, "n": 11, "spread": 13.8, "twig": 1.7, "trash": 1},
    {"w": 64, "h": 52, "seed": 3821, "n": 15, "spread": 18.0, "twig": 1.9, "trash": 2},
)

DRUM_CFG = (
    {"w": 56, "h": 47, "seed": 3901, "n": 2, "tip": 0,
     "drums": ((4.0, 7.0, 11.0, 16.0, 0), (17.0, 10.0, 11.0, 13.0, 0)), "spill": (0, 0, 0)},
    {"w": 64, "h": 54, "seed": 3911, "n": 3, "tip": 1,
     "drums": ((3.0, 9.0, 12.0, 19.0, 0), (17.0, 5.0, 12.0, 17.0, 0), (14.0, 22.0, 17.0, 7.0, 1)),
     "spill": (28.0, 27.0, 6.0)},
    {"w": 72, "h": 61, "seed": 3921, "n": 3, "tip": 1,
     "drums": ((3.0, 10.0, 15.0, 24.0, 0), (21.0, 6.0, 15.0, 21.0, 0), (19.0, 28.0, 24.0, 9.0, 1)),
     "spill": (40.0, 33.0, 9.0)},
)

SIGN_CFG = (
    {"w": 36, "h": 71, "seed": 4001, "pole": ((10.0, 32.0), (10.6, 12.0)),
     "sign": (11.4, 8.0, 6.4), "bag": (10.2, 19.0, 3.8, 4.8)},
    {"w": 40, "h": 78, "seed": 4011, "pole": ((12.0, 38.0), (13.6, 14.6)),
     "sign": (15.4, 9.4, 7.6), "bag": (12.6, 23.0, 4.4, 5.6)},
    {"w": 46, "h": 90, "seed": 4021, "pole": ((15.0, 46.0), (13.0, 17.0)),
     "sign": (13.8, 10.4, 9.0), "bag": (14.6, 27.0, 5.2, 6.6)},
)

STROLLER_CFG = (
    {"w": 44, "h": 62, "seed": 4101,
     "wheels": ((6.4, 24.0, 2.8), (16.8, 24.6, 1.9)),
     "seat": ((7.6, 14.0), (16.4, 12.6), (17.0, 22.4), (8.2, 23.0)),
     "canopy": (11.4, 10.0, 5.6, 4.0), "handle": ((8.4, 13.4), (5.4, 8.6)), "dang": 1},
    {"w": 50, "h": 70, "seed": 4111,
     "wheels": ((7.0, 30.0, 3.2), (21.0, 30.6, 2.1)),
     "seat": ((8.6, 15.6), (20.4, 14.0), (21.2, 28.0), (9.4, 28.6)),
     "canopy": (13.4, 10.6, 7.2, 5.0), "handle": ((9.6, 15.0), (6.0, 8.8)), "dang": 1},
    {"w": 56, "h": 79, "seed": 4121,
     "wheels": ((8.6, 38.4, 3.8), (27.0, 39.0, 2.5)),
     "seat": ((10.4, 19.0), (26.4, 16.8), (27.4, 35.6), (11.4, 36.4)),
     "canopy": (16.6, 12.6, 9.0, 6.2), "handle": ((11.4, 18.6), (7.0, 10.0)), "dang": 0},
)

BARROW_CFG = (
    {"w": 56, "h": 47, "seed": 4201, "tray": ((4.0, 10.0), (27.0, 10.0), (23.0, 19.6), (8.0, 19.6)),
     "wheel": (15.6, 23.4, 2.8), "legs": ((9.0, 19.6, 7.6, 25.6), (21.0, 19.6, 22.4, 25.6)),
     "handle": ((26.0, 11.0), (30.6, 6.6)), "dirt": (15.2, 9.4, 8.0, 2.6)},
    {"w": 58, "h": 49, "seed": 4211, "tray": ((4.4, 11.0), (33.0, 10.0), (28.0, 23.0), (9.0, 23.4)),
     "wheel": (18.4, 28.0, 3.4), "legs": ((11.0, 23.2, 8.6, 30.4), (26.0, 22.6, 27.6, 30.2)),
     "handle": ((32.0, 11.0), (37.6, 5.4)), "dirt": (18.0, 9.6, 10.0, 3.2)},
    {"w": 64, "h": 54, "seed": 4221, "tray": ((5.0, 12.0), (41.0, 10.0), (35.0, 28.0), (11.0, 28.6)),
     "wheel": (22.0, 34.4, 4.2), "legs": ((13.0, 28.2, 10.0, 37.0), (32.0, 27.4, 34.0, 36.8)),
     "handle": ((40.0, 11.0), (46.6, 4.0)), "dirt": (22.0, 10.4, 12.0, 4.0)},
)

MAN_CFG = (
    {"w": 52, "h": 33, "seed": 4301, "torso": (16.6, 10.6, 7.2, 4.4), "head": (6.8, 9.6, 3.2),
     "legs": (((22.6, 9.6), (29.0, 10.4)), ((23.2, 12.0), (29.6, 13.2))),
     "arm": ((11.6, 12.4), (8.6, 14.6)), "hand": (7.4, 15.4),
     "det": ((18.5, 16.6), (25.0, 18.4)), "crack": 0},
    {"w": 58, "h": 37, "seed": 4311, "torso": (21.6, 13.4, 9.6, 5.8), "head": (8.4, 12.0, 4.2),
     "legs": (((30.0, 11.8), (37.4, 13.4)), ((30.4, 16.2), (37.0, 18.6))),
     "arm": ((14.6, 16.0), (11.2, 19.0)), "hand": (9.6, 20.0),
     "det": ((25.0, 22.5), (32.0, 24.0)), "crack": 1},
    {"w": 62, "h": 39, "seed": 4321, "torso": (27.4, 16.8, 12.6, 7.4), "head": (10.0, 15.0, 5.4),
     "legs": (((38.0, 14.8), (47.4, 16.4)), ((38.6, 20.2), (47.0, 23.0))),
     "arm": ((18.6, 20.0), (14.2, 24.0)), "hand": (12.0, 25.4),
     "det": ((32.0, 28.0), (41.0, 29.6)), "crack": 1},
)


def _poly(c, m, seq, sx, sy):
    c.poly(m, [(x * sx, y * sy) for x, y in seq])


def _seg(c, m, seq, sx, sy, width=1.0):
    c.line(m, [(x * sx, y * sy) for x, y in seq], width)


def _blob(c, m, x, y, rx, ry, seed, sx, sy, jit=0.6, n=16):
    c.blob(m, x * sx, y * sy, rx * sx, ry * sy, seed, jit, n)


def _arc(c, m, cx, cy, rx, ry, a0, a1, n, sx, sy, width=1.0):
    pts = []
    for j in range(n):
        a = a0 + (a1 - a0) * j / max(n - 1, 1)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    _seg(c, m, pts, sx, sy, width)


def _tube(c, img, seq, ramp, sx, sy, w=1.4, light=0.4):
    d = c.mask()
    _seg(c, d, seq, sx, sy, w + 1.3)
    paint(img, d, ramp[2])
    m = c.mask()
    _seg(c, m, seq, sx, sy, w)
    paint(img, m, ramp[1])
    l = c.mask()
    _seg(c, l, [(x, y - light) for x, y in seq], sx, sy, max(0.5, w * 0.45))
    paint(img, l, ramp[0])


def _lump(c, img, x, y, rx, ry, ramp, seed, sx, sy, jit=0.6, n=14):
    d = c.mask()
    _blob(c, d, x, y, rx * 1.14, ry * 1.16, seed, sx, sy, jit, n)
    paint(img, d, ramp[2])
    m = c.mask()
    _blob(c, m, x, y, rx, ry, seed + 1, sx, sy, jit, n)
    paint(img, m, ramp[1])
    l = c.mask()
    _blob(c, l, x - rx * 0.22, y - ry * 0.3, rx * 0.58, ry * 0.52, seed + 2, sx, sy, jit, n)
    paint(img, l, ramp[0])


def _eye(c, img, x, y, r, sx, sy, seed, pdx=0.0):
    socket = c.mask()
    _blob(c, socket, x, y, r * 1.32, r * 1.24, seed, sx, sy, 0.4, 12)
    paint(img, socket, HOLE[2])
    ball = c.mask()
    _blob(c, ball, x, y, r, r * 0.94, seed + 1, sx, sy, 0.25, 10)
    paint(img, ball, (208, 202, 180))
    pupil = c.mask()
    _blob(c, pupil, x + pdx, y, r * 0.52, r * 0.52, seed + 2, sx, sy, 0.2, 8)
    paint(img, pupil, (14, 13, 14))


def _clean_rot(img):
    a = numpy.array(img)
    m = numpy.zeros(a.shape[:2], dtype=bool)
    for src in ROT_COLORS:
        m |= (a[:, :, 0] == src[0]) & (a[:, :, 1] == src[1]) & (a[:, :, 2] == src[2])
    if not m.any():
        return img
    out = a.copy()
    left = m.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (0, 2), (-2, 0), (0, -2), (3, 0), (0, 3)):
        near = numpy.roll(numpy.roll(a, -dy, axis=0), -dx, axis=1)
        near_m = numpy.roll(numpy.roll(m, -dy, axis=0), -dx, axis=1)
        take = left & (~near_m) & (near[:, :, 3] > 0)
        out[take] = near[take]
        left &= ~take
        if not left.any():
            break
    out[left] = (0, 0, 0, 0)
    return Image.fromarray(out, "RGBA")


def _speckle(c, img, mask, colors, count, seed):
    pts = numpy.argwhere(numpy.array(mask) > 0)
    if len(pts) == 0:
        return
    rng = random.Random(seed)
    for _ in range(count):
        y, x = pts[rng.randrange(len(pts))]
        img.putpixel((int(x), int(y)), rng.choice(colors) + (255,))


def _drip(c, img, x, y0, ln, color, seed, sx=1.0, sy=1.0, w=1.4):
    m = c.mask()
    _seg(c, m, [(x, y0), (x + 0.5, y0 + ln * 0.6), (x - 0.3, y0 + ln)], sx, sy, w)
    paint(img, m, color)
    d = c.mask()
    _blob(c, d, x - 0.3, y0 + ln + 0.9, 1.0, 1.3, seed, sx, sy, 0.3, 6)
    paint(img, d, color)


def _rust(c, img, x, y, r, ramp, seed, sx=1.0, sy=1.0):
    m = c.mask()
    _blob(c, m, x, y, r, r * 0.75, seed, sx, sy, 0.6, 9)
    paint(img, m, ramp[1])
    m2 = c.mask()
    _blob(c, m2, x + r * 0.25, y + r * 0.2, r * 0.55, r * 0.45, seed + 1, sx, sy, 0.5, 8)
    paint(img, m2, ramp[2])
    m3 = c.mask()
    _blob(c, m3, x - r * 0.3, y - r * 0.3, r * 0.4, r * 0.3, seed + 2, sx, sy, 0.4, 7)
    paint(img, m3, ramp[0])


def _fly(c, img, x, y, seed, sx=1.0, sy=1.0):
    b = c.mask()
    _blob(c, b, x, y, 1.2, 0.9, seed, sx, sy, 0.3, 7)
    paint(img, b, (34, 32, 38))
    w1 = c.mask()
    _seg(c, w1, [(x - 0.4, y - 0.5), (x - 2.0, y - 1.6)], sx, sy, 1.0)
    paint(img, w1, (200, 204, 210))
    w2 = c.mask()
    _seg(c, w2, [(x + 0.4, y - 0.5), (x + 2.0, y - 1.4)], sx, sy, 1.0)
    paint(img, w2, (200, 204, 210))


def _bone(c, img, x, y, ln, ang, ramp, seed, sx=1.0, sy=1.0):
    dx, dy = math.cos(ang), math.sin(ang)
    m = c.mask()
    _seg(c, m, [(x - dx * ln, y - dy * ln), (x + dx * ln, y + dy * ln)], sx, sy, 2.0)
    paint(img, m, ramp[2])
    b = c.mask()
    _seg(c, b, [(x - dx * ln, y - dy * ln), (x + dx * ln, y + dy * ln)], sx, sy, 1.3)
    paint(img, b, ramp[1])
    for s in (-1, 1):
        _lump(c, img, x + dx * ln * s, y + dy * ln * s, 1.3, 1.1, ramp, seed + s, sx, sy, 0.3, 7)


def _contact(c, img, x, y, rx, ry, color, sx=1.0, sy=1.0):
    m = c.mask()
    pts = []
    for j in range(9):
        a0 = math.pi * 0.16 + j * 0.085
        pts.append((x + rx * math.cos(a0), y + ry * math.sin(a0)))
    _seg(c, m, pts, sx, sy, 1.2)
    paint(img, m, color)


def _shadow(c, img, x, y, rx, ry, seed, sx=1.0, sy=1.0):
    m = c.mask()
    _blob(c, m, x, y, rx, ry, seed, sx, sy, 0.35, 16)
    a = numpy.array(m) > 0
    yy, xx = numpy.mgrid[0:a.shape[0], 0:a.shape[1]]
    a = a & ((xx + yy) % 2 == 0)
    m2 = Image.fromarray((a * 255).astype("uint8"), "L")
    paint(img, m2, (52, 44, 42))


def _puddle(c, img, x, y, rx, ry, seed, sx=1.0, sy=1.0):
    m = c.mask()
    _blob(c, m, x, y, rx, ry, seed, sx, sy, 0.6, 16)
    paint(img, m, DIRT[1])
    core = c.mask()
    _blob(c, core, x - 1.0, y, rx * 0.6, ry * 0.55, seed + 1, sx, sy, 0.4, 12)
    paint(img, core, DIRT[2])
    rim = c.mask()
    _blob(c, rim, x + rx * 0.3, y - ry * 0.3, rx * 0.35, ry * 0.25, seed + 2, sx, sy, 0.3, 8)
    paint(img, rim, DIRT[0])


def _grid(c, quad, sx, sy, n):
    p0, p1, p2, p3 = quad
    g = c.mask()
    for i in range(1, n + 1):
        t = i / (n + 1.0)
        a = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
        b = (p3[0] + (p2[0] - p3[0]) * t, p3[1] + (p2[1] - p3[1]) * t)
        _seg(c, g, [a, b], sx, sy, 0.9)
    for f in (0.34, 0.7):
        a = (p0[0] + (p3[0] - p0[0]) * f, p0[1] + (p3[1] - p0[1]) * f)
        b = (p1[0] + (p2[0] - p1[0]) * f, p1[1] + (p2[1] - p1[1]) * f)
        _seg(c, g, [a, b], sx, sy, 0.9)
    return g


def _shopping_cart(v):
    cfg = CART_CFG[v]
    met = MET[v]
    rag = RAG[(v + 1) % 3]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 50.0
    sy = cfg["h"] / 43.0
    body = c.mask()
    _poly(c, body, cfg["body"], sx, sy)
    wheels = []
    for wx, wy, wr in cfg["wheels"]:
        wm = c.mask()
        _blob(c, wm, wx, wy, wr, wr * 0.94, cfg["seed"] + int(wx * 5), sx, sy, 0.3, 14)
        wheels.append(wm)
    parts = [(body, met)]
    parts += [(m, MET[2]) for m in wheels]
    sil = union(body, *wheels)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), met[1])
    img = _clean_rot(img)

    p0, p1, p2, p3 = cfg["body"]
    inset = ((p0[0] + 1.4, p0[1] + 1.6), (p1[0] - 0.8, p1[1] + 1.4),
             (p2[0] - 1.4, p2[1] - 1.6), (p3[0] + 1.4, p3[1] - 1.6))
    panel = c.mask()
    _poly(c, panel, inset, sx, sy)
    paint(img, panel, met[2])
    g = _grid(c, inset, sx, sy, cfg["grid"])
    paint(img, g, met[0])
    shade = c.mask()
    _poly(c, shade, [inset[2], inset[3], (inset[3][0] + 0.6, inset[3][1] + 2.2), (inset[2][0], inset[2][1] + 2.2)], sx, sy)
    paint(img, inter(shade, body), HOLE[1])
    tray = c.mask()
    _seg(c, tray, [p3, p2], sx, sy, 1.8)
    paint(img, tray, met[2])
    tray_l = c.mask()
    _seg(c, tray_l, [(p3[0] + 0.6, p3[1] - 0.6), (p2[0] - 0.6, p2[1] - 0.6)], sx, sy, 0.9)
    paint(img, tray_l, met[0])
    rim = c.mask()
    _seg(c, rim, [p0, p1], sx, sy, 2.4)
    paint(img, rim, met[1])
    rim_l = c.mask()
    _seg(c, rim_l, [(p0[0] + 0.4, p0[1] - 0.8), (p1[0] - 0.4, p1[1] - 0.8)], sx, sy, 1.0)
    paint(img, rim_l, met[0])
    inner = c.mask()
    _seg(c, inner, [(p0[0] + 1.6, p0[1] + 2.2), (p1[0] - 0.8, p1[1] + 1.8)], sx, sy, 2.2)
    paint(img, inner, HOLE[1])
    bar = c.mask()
    _seg(c, bar, [(p0[0] + 0.6, p0[1] + 4.6), (p1[0] - 0.6, p1[1] + 4.2)], sx, sy, 1.0)
    paint(img, bar, met[0])
    for f in (0.22, 0.52, 0.8):
        x0 = p0[0] + (p1[0] - p0[0]) * f
        y0 = p0[1] + (p1[1] - p0[1]) * f
        _drip(c, img, x0, y0 + 3.0, 3.0 + v * 1.6, RUST_D[2], cfg["seed"] + int(x0 * 3), sx, sy)
    _rust(c, img, p0[0] + 3.4, p0[1] + 6.0, 2.2, RUST, cfg["seed"] + 40, sx, sy)
    _rust(c, img, p1[0] - 4.0, p1[1] + 7.0, 1.8, RUST_D, cfg["seed"] + 41, sx, sy)
    _rust(c, img, p3[0] + 5.0, p3[1] - 4.0, 2.0, RUST, cfg["seed"] + 42, sx, sy)
    bag = c.mask()
    _blob(c, bag, cfg["bag"][0], cfg["bag"][1], cfg["bag"][2], cfg["bag"][3], cfg["seed"] + 50, sx, sy, 0.85, 16)
    paint(img, bag, rag[2])
    bagf = c.mask()
    _blob(c, bagf, cfg["bag"][0] - 0.8, cfg["bag"][1] - 0.4, cfg["bag"][2] * 0.7, cfg["bag"][3] * 0.7,
          cfg["seed"] + 51, sx, sy, 0.7, 14)
    paint(img, bagf, rag[1])
    bagl = c.mask()
    _blob(c, bagl, cfg["bag"][0] - 1.2, cfg["bag"][1] - 1.2, cfg["bag"][2] * 0.4, cfg["bag"][3] * 0.4,
          cfg["seed"] + 52, sx, sy, 0.5, 12)
    paint(img, bagl, rag[0])
    knot = c.mask()
    _blob(c, knot, cfg["bag"][0] + cfg["bag"][2] * 0.4, cfg["bag"][1] - cfg["bag"][3] * 0.85, 1.3, 1.0,
          cfg["seed"] + 53, sx, sy, 0.3, 7)
    paint(img, knot, rag[0])
    hole = c.mask()
    _blob(c, hole, cfg["bag"][0] + 0.6, cfg["bag"][1] + 0.6, 0.8, 0.6, cfg["seed"] + 54, sx, sy, 0.3, 6)
    paint(img, hole, HOLE[1])
    bot = cfg["bottle"]
    _lump(c, img, bot[0], bot[1], 1.2, 2.3, GLASS, cfg["seed"] + 60, sx, sy, 0.35, 10)
    neck = c.mask()
    _seg(c, neck, [(bot[0] - 0.2, bot[1] - 1.6), (bot[0] - 0.1, bot[1] - 3.0)], sx, sy, 1.1)
    paint(img, neck, GLASS[0])
    for wx, wy, wr in cfg["wheels"]:
        hub = c.mask()
        _blob(c, hub, wx, wy, wr * 0.42, wr * 0.4, cfg["seed"] + int(wy * 7), sx, sy, 0.25, 8)
        paint(img, hub, MET[2][1])
        axle = c.mask()
        _blob(c, axle, wx, wy, wr * 0.18, wr * 0.17, cfg["seed"] + int(wy * 7) + 1, sx, sy, 0.2, 6)
        paint(img, axle, HOLE[2])
    _tube(c, img, list(cfg["handle"]), met, sx, sy, 1.5)
    gx, gy = cfg["handle"][1]
    _lump(c, img, gx, gy, 1.6, 1.2, met, cfg["seed"] + 70, sx, sy, 0.35, 8)
    for i, (lx, ly, mx_, my_, ex_, ey_, shx, shy) in enumerate(cfg["legs"]):
        _tube(c, img, [(lx, ly), (mx_, my_), (ex_, ey_)], SKIN, sx, sy, 2.2)
        _lump(c, img, shx, shy, 2.3, 1.4, SHOE, cfg["seed"] + 80 + i, sx, sy, 0.4, 10)
        _contact(c, img, shx, shy + 1.0, 2.2, 0.6, HOLE[2], sx, sy)
    _speckle(c, img, body, (met[2], RUST[2], met[0]), 8, cfg["seed"] + 90)
    _fly(c, img, cfg["bag"][0] + 2.0, cfg["bag"][1] - cfg["bag"][3] - 2.0, cfg["seed"] + 91, sx, sy)
    gy = max(wy + wr for wx, wy, wr in cfg["wheels"]) - 0.2
    _shadow(c, img, 24.0, gy, 17.0, 1.9, cfg["seed"] + 95, sx, sy)
    return img


def _bucket(v):
    cfg = BUCKET_CFG[v]
    met = MET[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 20.0
    sy = cfg["h"] / 22.0
    body = c.mask()
    _poly(c, body, cfg["body"], sx, sy)
    parts = [(body, met)]
    img = render(c, union(body), parts, RIM, [], [], random.Random(cfg["seed"]), met[1])
    img = _clean_rot(img)

    b0, b1, b2, b3 = cfg["body"]
    cx = (b0[0] + b1[0]) / 2.0
    cy = b0[1]
    rx = (b1[0] - b0[0]) / 2.0
    inner = c.mask()
    _blob(c, inner, cx, cy + 0.6, rx * 0.88, 1.3, cfg["seed"] + 1, sx, sy, 0.4, 14)
    paint(img, inner, HOLE[2])
    filth = c.mask()
    _blob(c, filth, cx - 0.4, cy + 0.7, rx * 0.62, 1.0, cfg["seed"] + 2, sx, sy, 0.7, 12)
    paint(img, filth, FILTH[1])
    lump = c.mask()
    _blob(c, lump, cx + rx * 0.3, cy + 0.3, rx * 0.26, 0.8, cfg["seed"] + 3, sx, sy, 0.5, 8)
    paint(img, lump, FILTH[0])
    lump2 = c.mask()
    _blob(c, lump2, cx - rx * 0.4, cy + 0.9, rx * 0.2, 0.6, cfg["seed"] + 4, sx, sy, 0.5, 8)
    paint(img, lump2, FILTH[2])
    rim = c.mask()
    _arc(c, rim, cx, cy + 0.2, rx, 1.3, math.pi, 0.0, 13, sx, sy, 1.8)
    paint(img, rim, met[0])
    rim_d = c.mask()
    _arc(c, rim_d, cx, cy + 1.0, rx * 0.94, 1.1, math.pi, 0.0, 13, sx, sy, 1.0)
    paint(img, rim_d, met[2])
    for f in (0.66, 0.82):
        band = c.mask()
        xa = b0[0] + (b3[0] - b0[0]) * f + 0.3
        xb = b1[0] + (b2[0] - b1[0]) * f - 0.3
        ya = b0[1] + (b3[1] - b0[1]) * f
        yb = b1[1] + (b2[1] - b1[1]) * f
        _seg(c, band, [(xa, ya), (xb, yb)], sx, sy, 1.4)
        paint(img, inter(band, body), met[2])
        band_l = c.mask()
        _seg(c, band_l, [(xa + 0.3, ya - 0.9), (xb - 0.3, yb - 0.9)], sx, sy, 0.9)
        paint(img, inter(band_l, body), met[0])
    hl = c.mask()
    _seg(c, hl, [(b0[0] + 1.0, b0[1] + 2.2), (b3[0] + 0.9, b3[1] - 1.4)], sx, sy, 1.1)
    paint(img, inter(hl, body), met[0])
    dent = c.mask()
    _blob(c, dent, b3[0] + 1.4, b3[1] - 3.6, 1.7, 1.1, cfg["seed"] + 10, sx, sy, 0.5, 8)
    paint(img, inter(dent, body), met[2])
    dent_l = c.mask()
    _blob(c, dent_l, b3[0] + 1.0, b3[1] - 4.2, 1.1, 0.5, cfg["seed"] + 11, sx, sy, 0.4, 8)
    paint(img, inter(dent_l, body), met[0])
    for i in range(cfg["dent"] + 1):
        _rust(c, img, b3[0] + 0.8 + i * 1.2, b3[1] - 2.2 - i * 2.0, 1.4, RUST, cfg["seed"] + 20 + i, sx, sy)
    for f in (0.2, 0.46):
        x0 = b3[0] + (b2[0] - b3[0]) * f
        _drip(c, img, x0, b3[1] - 0.4, 1.0 + v * 0.4, FILTH[2], cfg["seed"] + int(x0 * 7), sx, sy, 1.3)
    hsx = cx + (rx + 0.4) * (1 if cfg["handle"] != 1 else -1)
    hy = cy + 0.4
    if cfg["handle"] == 0:
        arc = []
        for j in range(9):
            a = math.pi - math.pi * j / 8.0
            arc.append((cx + (rx + 0.5) * math.cos(a), hy - 5.2 * math.sin(a)))
        _tube(c, img, arc, MET[2], sx, sy, 1.0)
    elif cfg["handle"] == 1:
        arc = [(cx - rx - 0.2, hy), (cx - rx + 0.2, hy - 3.4), (cx + 0.4, hy - 4.6), (cx + rx * 0.8, hy - 2.4)]
        _tube(c, img, arc, MET[2], sx, sy, 0.9)
    else:
        arc = [(cx - rx - 0.4, hy + 0.6), (cx - rx + 0.6, hy - 2.0), (cx + 0.2, hy - 3.2), (cx + rx + 0.4, hy - 1.4)]
        _tube(c, img, arc, MET[2], sx, sy, 1.1)
    if v == 1:
        _puddle(c, img, cx + 4.0, b2[1] + 0.4, 3.6, 1.1, cfg["seed"] + 30, sx, sy)
    smear = c.mask()
    _seg(c, smear, [(b0[0] + 1.4, b0[1] + 3.4), (b0[0] + 2.8, b0[1] + 6.0), (b0[0] + 2.2, b0[1] + 8.6)],
         sx, sy, 1.3)
    paint(img, inter(smear, body), FILTH[1])
    _speckle(c, img, body, (met[2], RUST[2], FILTH[2]), 6, cfg["seed"] + 40)
    _fly(c, img, cx + 2.8, cy - 2.4, cfg["seed"] + 50, sx, sy)
    _shadow(c, img, cx, b2[1] + 0.4, rx + 1.8, 1.5, cfg["seed"] + 60, sx, sy)
    return img


def _crate(v):
    cfg = CRATE_CFG[v]
    wood = WOOD[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 52.0
    sy = cfg["h"] / 48.0
    front = cfg["front"]
    top = cfg["top"]
    body = c.mask()
    _poly(c, body, front, sx, sy)
    lid = c.mask()
    _poly(c, lid, top, sx, sy)
    mouth = c.mask()
    _poly(c, mouth, [(top[0][0] + 1.0, top[0][1] + 0.8), (top[1][0] - 0.8, top[1][1] + 0.8),
                     (top[2][0] - 1.4, top[2][1] - 0.8), (top[3][0] + 1.2, top[3][1] - 1.0)], sx, sy)
    parts = [(body, wood), (lid, wood), (mouth, HOLE)]
    img = render(c, union(body, lid, mouth), parts, RIM, [], [], random.Random(cfg["seed"]), wood[1])
    img = _clean_rot(img)

    gap = c.mask()
    _poly(c, gap, [(top[0][0] + 1.4, top[0][1] + 2.0), (top[1][0] - 1.4, top[1][1] + 2.0),
                   (top[2][0] - 1.8, top[2][1] + 1.0), (top[3][0] + 1.6, top[3][1] + 0.8)], sx, sy)
    paint(img, gap, HOLE[2])
    planks = cfg["planks"]
    gy0 = top[0][1] + 3.0
    gy1 = front[3][1] - 1.6
    for i in range(planks):
        y = gy0 + (gy1 - gy0) * i / planks
        f0 = (y - front[0][1]) / (front[3][1] - front[0][1])
        f1 = (y - front[1][1]) / (front[2][1] - front[1][1])
        xa = front[0][0] + (front[3][0] - front[0][0]) * f0
        xb = front[1][0] + (front[2][0] - front[1][0]) * f1
        sep = c.mask()
        _seg(c, sep, [(xa + 0.6, y), (xb - 0.6, y + 0.7)], sx, sy, 1.8)
        paint(img, inter(sep, body), wood[2])
        lit = c.mask()
        _seg(c, lit, [(xa + 0.8, y + 1.3), (xb - 0.8, y + 2.0)], sx, sy, 0.9)
        paint(img, inter(lit, body), wood[0])
        grain = c.mask()
        _seg(c, grain, [(xa + 3.0, y + 4.0), (xa + 6.0, y + 3.2), (xa + 8.4, y + 4.2)], sx, sy, 1.0)
        paint(img, inter(grain, body), wood[2])
    for f in (0.13, 0.87):
        xa = front[0][0] + (front[3][0] - front[0][0]) * f
        xb = front[1][0] + (front[2][0] - front[1][0]) * f
        post = c.mask()
        _seg(c, post, [(xa, front[0][1] + 1.0), (xb, front[1][1] + 1.0)], sx, sy, 2.2)
        paint(img, inter(post, body), wood[2])
        post_l = c.mask()
        _seg(c, post_l, [(xa + 0.9, front[0][1] + 1.4), (xb + 0.9, front[1][1] + 1.4)], sx, sy, 0.9)
        paint(img, inter(post_l, body), wood[0])
    if cfg["broken"] == 1:
        bx = front[1][0] - 3.0
        by = front[1][1] + 7.0
        shard = c.mask()
        _poly(c, shard, [(bx, by), (bx + 10.0, by + 2.0), (bx + 9.0, by + 5.0), (bx + 3.4, by + 3.6),
                         (bx - 0.6, by + 6.0)], sx, sy)
        paint(img, shard, wood[1])
        shard_l = c.mask()
        _seg(c, shard_l, [(bx + 0.6, by + 0.5), (bx + 9.2, by + 2.6)], sx, sy, 1.1)
        paint(img, shard_l, wood[0])
        shard_d = c.mask()
        _seg(c, shard_d, [(bx + 0.6, by + 4.6), (bx + 9.0, by + 4.9)], sx, sy, 1.0)
        paint(img, shard_d, wood[2])
        rip = c.mask()
        _poly(c, rip, [(bx + 2.4, by + 3.4), (bx + 9.2, by + 4.6), (bx + 7.0, by + 6.4), (bx + 0.6, by + 5.8)], sx, sy)
        paint(img, rip, HOLE[1])
    if cfg["broken"] == 2:
        bx = front[1][0] - 5.0
        by = front[1][1] + 4.0
        shard = c.mask()
        _poly(c, shard, [(bx, by), (bx + 8.0, by - 3.0), (bx + 9.4, by + 0.4), (bx + 2.0, by + 2.6)], sx, sy)
        paint(img, shard, wood[2])
        shard_l = c.mask()
        _seg(c, shard_l, [(bx + 0.8, by + 0.4), (bx + 8.4, by - 2.0)], sx, sy, 1.0)
        paint(img, shard_l, wood[0])
        hole = c.mask()
        _blob(c, hole, front[1][0] - 4.0, front[1][1] + 7.0, 2.4, 1.6, cfg["seed"] + 9, sx, sy, 0.5, 10)
        paint(img, inter(hole, body), HOLE[1])
    if cfg["broken"] == 0:
        hole = c.mask()
        _blob(c, hole, front[1][0] - 5.0, front[1][1] + 10.0, 3.2, 1.8, cfg["seed"] + 9, sx, sy, 0.5, 10)
        paint(img, inter(hole, body), HOLE[1])
    for i, (ex, ey, er, pu) in enumerate(cfg["eyes"]):
        _eye(c, img, ex, ey, er, sx, sy, cfg["seed"] + 60 + i * 5, pu * 0.7)
    nail = c.mask()
    for f in (0.13, 0.87):
        xa = front[0][0] + (front[3][0] - front[0][0]) * f
        _blob(c, nail, xa + 0.6, front[0][1] + 2.4, 0.65, 0.55, cfg["seed"] + int(f * 90), sx, sy, 0.2, 6)
        _blob(c, nail, xa + 0.9, front[3][1] - 3.0, 0.65, 0.55, cfg["seed"] + int(f * 90) + 1, sx, sy, 0.2, 6)
    paint(img, nail, MET[2][2])
    _rust(c, img, front[0][0] + 2.6, front[3][1] - 4.0, 2.0, RUST, cfg["seed"] + 20, sx, sy)
    _rust(c, img, front[1][0] - 3.4, front[1][1] + 5.0, 1.6, RUST_D, cfg["seed"] + 21, sx, sy)
    _drip(c, img, front[0][0] + 6.0, top[0][1] + 2.6, 3.8, FILTH[1], cfg["seed"] + 22, sx, sy)
    _speckle(c, img, body, (wood[2], RUST_D[2], wood[0]), 10, cfg["seed"] + 30)
    _shadow(c, img, (front[0][0] + front[1][0]) / 2.0, front[3][1] + 0.8, 11.0 + v * 3.0, 1.8, cfg["seed"] + 40, sx, sy)
    return img


def _pallet_stack(v):
    cfg = PALLET_CFG[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 60.0
    sy = cfg["h"] / 52.0
    masks = []
    parts = []
    base_y = 42.0
    for i in range(cfg["n"]):
        wood = WOOD[(v + i) % 3]
        y = base_y - i * 10.2
        sh = (i - (cfg["n"] - 1) / 2.0) * cfg["skew"]
        x0 = 13.4 + sh
        x1 = 50.6 + sh * 0.4
        top = c.mask()
        _poly(c, top, [(x0, y - 2.2), (x1, y - 4.0), (x1 - 0.8, y - 0.8), (x0 + 0.8, y + 0.6)], sx, sy)
        gap = c.mask()
        _poly(c, gap, [(x0 + 0.8, y + 0.6), (x1 - 0.8, y - 0.8), (x1 - 1.2, y + 3.0), (x0 + 1.2, y + 4.4)], sx, sy)
        blocks = c.mask()
        for f in (0.0, 0.44, 0.88):
            bx = x0 + 1.2 + (x1 - x0 - 2.4) * f
            _poly(c, blocks, [(bx, y + 0.4 - f * 1.2), (bx + 2.2, y + 0.2 - f * 1.2),
                              (bx + 2.2, y + 3.6 - f * 1.2), (bx, y + 3.8 - f * 1.2)], sx, sy)
        low = c.mask()
        _poly(c, low, [(x0 + 1.2, y + 3.4), (x1 - 1.2, y + 2.2), (x1 - 0.8, y + 5.6), (x0 + 0.8, y + 6.8)], sx, sy)
        parts += [(top, wood), (gap, DARK), (blocks, wood), (low, wood)]
        masks += [top, gap, blocks, low]
        if cfg["broken"] == 1 and i == cfg["n"] - 1:
            shard = c.mask()
            _poly(c, shard, [(x1 - 5.0, y - 1.0), (x1 + 4.6, y - 4.4), (x1 + 5.2, y - 2.2), (x1 - 4.2, y + 1.0)], sx, sy)
            parts.append((shard, WOOD[2]))
            masks.append(shard)
        if cfg["broken"] == 2 and i == 1:
            shard = c.mask()
            _poly(c, shard, [(x0 - 1.0, y + 0.2), (x0 - 7.4, y - 2.6), (x0 - 7.0, y - 5.0), (x0 - 0.2, y - 2.4)], sx, sy)
            parts.append((shard, wood))
            masks.append(shard)
    sil = union(*masks)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), WOOD[v][1])
    img = _clean_rot(img)

    for i in range(cfg["n"]):
        y = base_y - i * 10.2
        sh = (i - (cfg["n"] - 1) / 2.0) * cfg["skew"]
        x0 = 13.4 + sh
        x1 = 50.6 + sh * 0.4
        wood = WOOD[(v + i) % 3]
        sep = c.mask()
        _seg(c, sep, [(x0 + 0.6, y - 1.2), (x1 - 0.6, y - 3.0)], sx, sy, 2.0)
        paint(img, sep, wood[2])
        lit = c.mask()
        _seg(c, lit, [(x0 + 0.8, y - 3.0), (x1 - 0.8, y - 4.8)], sx, sy, 1.0)
        paint(img, lit, wood[0])
        for f in (0.12, 0.5, 0.86):
            gx = x0 + (x1 - x0) * f
            grain = c.mask()
            _seg(c, grain, [(gx, y - 1.8), (gx + 2.6, y - 2.6)], sx, sy, 1.0)
            paint(img, grain, wood[2])
        for f in (0.2, 0.72):
            nail = c.mask()
            _blob(c, nail, x0 + (x1 - x0) * f, y - 0.6, 0.6, 0.5, cfg["seed"] + i * 7 + int(f * 10), sx, sy, 0.2, 6)
            paint(img, nail, MET[2][2])
        _rust(c, img, x0 + 3.0, y + 1.6, 1.5, RUST, cfg["seed"] + i * 11, sx, sy)
        if i % 2 == 0:
            _drip(c, img, x0 + 6.4, y + 0.4, 3.0, RUST_D[2], cfg["seed"] + i * 13, sx, sy, 1.2)
    _speckle(c, img, sil, (WOOD[2][2], RUST_D[2], DARK[2]), 14, cfg["seed"] + 50)
    _fly(c, img, 12.0, base_y - cfg["n"] * 10.2 + 4.0, cfg["seed"] + 60, sx, sy)
    _shadow(c, img, 32.0, base_y + 6.6, 18.0, 2.0, cfg["seed"] + 70, sx, sy)
    return img


def _tv_wreck(v):
    cfg = TV_CFG[v]
    met = MET[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 60.0
    sy = cfg["h"] / 48.0
    body = c.mask()
    _poly(c, body, cfg["body"], sx, sy)
    screen = c.mask()
    _poly(c, screen, cfg["screen"], sx, sy)
    glass = c.mask()
    _poly(c, glass, [(cfg["screen"][0][0] + 1.6, cfg["screen"][0][1] + 1.6),
                     (cfg["screen"][1][0] - 1.6, cfg["screen"][1][1] + 1.6),
                     (cfg["screen"][2][0] - 1.6, cfg["screen"][2][1] - 1.6),
                     (cfg["screen"][3][0] + 1.6, cfg["screen"][3][1] - 1.6)], sx, sy)
    parts = [(body, met), (screen, HOLE), (glass, GLASS)]
    img = render(c, union(body, screen), parts, RIM, [], [], random.Random(cfg["seed"]), met[1])
    img = _clean_rot(img)

    edge = c.mask()
    _poly(c, edge, [cfg["screen"][0], cfg["screen"][1], (cfg["screen"][1][0], cfg["screen"][1][1] + 1.6),
                    (cfg["screen"][0][0], cfg["screen"][0][1] + 1.6)], sx, sy)
    paint(img, edge, met[0])
    side_d = c.mask()
    _seg(c, side_d, [cfg["screen"][3], cfg["screen"][2]], sx, sy, 1.2)
    paint(img, side_d, met[2])
    side_l = c.mask()
    _seg(c, side_l, [cfg["screen"][0], cfg["screen"][1]], sx, sy, 1.0)
    paint(img, side_l, met[0])
    g0 = cfg["screen"][0]
    g1 = cfg["screen"][2]
    for j in range(5):
        f = (j + 1) / 6.0
        scan = c.mask()
        _seg(c, scan, [(g0[0] + 2.0, g0[1] + (g1[1] - g0[1]) * f),
                       (cfg["screen"][1][0] - 2.0, cfg["screen"][1][1] + (cfg["screen"][2][1] - cfg["screen"][1][1]) * f)],
             sx, sy, 0.9)
        paint(img, inter(scan, glass), GLASS[2])
    hx, hy, hr = cfg["hole"]
    hole = c.mask()
    pts = []
    for j in range(11):
        a0 = math.tau * j / 11.0
        r = hr * (0.72 + 0.4 * math.sin(j * 2.3 + cfg["seed"]))
        pts.append((hx + r * math.cos(a0), hy + r * 0.82 * math.sin(a0)))
    _poly(c, hole, pts, sx, sy)
    paint(img, hole, HOLE[2])
    inner = c.mask()
    _blob(c, inner, hx - 0.6, hy + 0.4, hr * 0.5, hr * 0.4, cfg["seed"] + 2, sx, sy, 0.5, 12)
    paint(img, inner, (8, 8, 9))
    for j in range(7):
        a0 = math.tau * j / 7.0 + 0.4
        crack = c.mask()
        _seg(c, crack, [(hx + hr * 0.75 * math.cos(a0), hy + hr * 0.65 * math.sin(a0)),
                        (hx + hr * 1.5 * math.cos(a0) + 1.2, hy + hr * 1.3 * math.sin(a0))], sx, sy, 1.0)
        paint(img, crack, (172, 180, 166))
    shard = c.mask()
    _poly(c, shard, [(hx - hr * 1.3, hy + hr * 0.8), (hx - hr * 0.4, hy + hr * 1.9),
                     (hx + hr * 0.9, hy + hr * 1.4), (hx + hr * 0.2, hy + hr * 0.6)], sx, sy)
    paint(img, inter(shard, glass), GLASS[0])
    shard_d = c.mask()
    _seg(c, shard_d, [(hx - hr * 1.1, hy + hr * 0.9), (hx + hr * 0.6, hy + hr * 1.5)], sx, sy, 1.0)
    paint(img, shard_d, GLASS[2])
    if cfg["hand"]:
        px_ = cfg["screen"][0][0] + 5.4
        py_ = cfg["screen"][0][1] + 4.0
        dust = (188, 194, 178)
        palm = c.mask()
        _blob(c, palm, px_, py_, 2.2, 2.0, cfg["seed"] + 10, sx, sy, 0.4, 12)
        paint(img, palm, dust)
        for j in range(4):
            fm = c.mask()
            _seg(c, fm, [(px_ - 1.3 + j * 0.85, py_ - 1.6), (px_ - 1.1 + j * 0.9, py_ - 4.0 - (j % 2) * 0.6)],
                 sx, sy, 1.3)
            paint(img, fm, dust)
        thumb = c.mask()
        _seg(c, thumb, [(px_ + 1.6, py_ - 0.2), (px_ + 3.2, py_ - 1.4)], sx, sy, 1.2)
        paint(img, thumb, dust)
        smear = c.mask()
        _seg(c, smear, [(px_ - 0.6, py_ + 1.4), (px_ + 0.2, py_ + 5.0)], sx, sy, 1.0)
        paint(img, smear, (150, 158, 144))
    for i in range(cfg["wires"]):
        wx = cfg["body"][4][0] - 0.8
        wy = cfg["body"][1][1] + 4.0 + i * 2.2
        pts = [(wx, wy), (wx + 3.4, wy + 1.2 - i * 0.6), (wx + 4.6 + i * 0.7, wy - 0.6 + i * 1.4)]
        _tube(c, img, pts, MET[2], sx, sy, 1.0)
        _lump(c, img, pts[-1][0], pts[-1][1], 1.1, 0.9, MET[2], cfg["seed"] + 30 + i, sx, sy, 0.3, 7)
    for i in range(cfg["knobs"]):
        kx = cfg["body"][4][0] + 2.6
        ky = cfg["body"][1][1] + 4.6 + i * 3.2
        _lump(c, img, kx, ky, 1.1, 1.1, MET[2], cfg["seed"] + 40 + i, sx, sy, 0.25, 8)
    for i in range(3):
        grille = c.mask()
        _seg(c, grille, [(cfg["screen"][2][0] + 1.6, cfg["screen"][2][1] - 3.0 + i * 1.6),
                         (cfg["body"][4][0] + 0.8, cfg["screen"][2][1] - 3.4 + i * 1.6)], sx, sy, 1.2)
        paint(img, grille, met[2])
    _rust(c, img, cfg["body"][0][0] + 2.4, cfg["body"][0][1] + 2.4, 2.2, RUST, cfg["seed"] + 50, sx, sy)
    _rust(c, img, cfg["body"][6][0] + 4.0, cfg["body"][6][1] - 2.4, 2.6, RUST_D, cfg["seed"] + 51, sx, sy)
    _drip(c, img, cfg["body"][0][0] + 4.6, cfg["body"][3][1] - 2.4, 3.4, RUST_D[2], cfg["seed"] + 52, sx, sy)
    chip = c.mask()
    _poly(c, chip, [(cfg["body"][2][0] - 2.0, cfg["body"][2][1]), (cfg["body"][2][0] + 0.6, cfg["body"][2][1] + 1.0),
                    (cfg["body"][2][0] - 1.2, cfg["body"][2][1] + 2.4)], sx, sy)
    paint(img, chip, HOLE[1])
    _speckle(c, img, body, (met[2], RUST[2], met[0]), 9, cfg["seed"] + 60)
    if v > 0:
        _puddle(c, img, hx, cfg["body"][6][1] + 1.2, hr * 1.3, 1.4, cfg["seed"] + 65, sx, sy)
    _fly(c, img, hx + hr + 3.4, hy - hr - 1.4, cfg["seed"] + 70, sx, sy)
    _shadow(c, img, (cfg["body"][0][0] + cfg["body"][4][0]) / 2.0, cfg["body"][6][1] + 1.6, 15.0, 2.0,
            cfg["seed"] + 75, sx, sy)
    return img


def _traffic_cone(v):
    cfg = CONE_CFG[v]
    tone = CONE[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 28.0
    sy = cfg["h"] / 27.0
    body = c.mask()
    _poly(c, body, cfg["body"], sx, sy)
    base = c.mask()
    _poly(c, base, cfg["base"], sx, sy)
    parts = [(body, tone), (base, MET[2])]
    img = render(c, union(body, base), parts, RIM, [], [], random.Random(cfg["seed"]), tone[1])
    img = _clean_rot(img)

    if cfg["mode"] == 0:
        b0, b1, b2, b3 = cfg["body"]
        for i in range(cfg["bands"]):
            f0 = 0.34 + i * 0.24
            f1 = f0 + 0.12
            band = c.mask()
            _poly(c, band, [
                (b0[0] + (b3[0] - b0[0]) * f0, b0[1] + (b3[1] - b0[1]) * f0),
                (b1[0] + (b2[0] - b1[0]) * f0, b1[1] + (b2[1] - b1[1]) * f0),
                (b1[0] + (b2[0] - b1[0]) * f1, b1[1] + (b2[1] - b1[1]) * f1),
                (b0[0] + (b3[0] - b0[0]) * f1, b0[1] + (b3[1] - b0[1]) * f1)], sx, sy)
            paint(img, inter(band, body), MET[2][1])
            band_d = c.mask()
            _seg(c, band_d, [(b0[0] + (b3[0] - b0[0]) * f1, b0[1] + (b3[1] - b0[1]) * f1),
                             (b1[0] + (b2[0] - b1[0]) * f1, b1[1] + (b2[1] - b1[1]) * f1)], sx, sy, 1.3)
            paint(img, band_d, MET[2][2])
        hl = c.mask()
        _seg(c, hl, [(b0[0] + 0.6, b0[1] + 2.4), (b3[0] + 0.7, b3[1] - 1.6)], sx, sy, 1.2)
        paint(img, inter(hl, body), tone[0])
        tip = c.mask()
        _blob(c, tip, (b0[0] + b1[0]) / 2.0, b0[1] + 0.3, 2.3, 1.0, cfg["seed"] + 4, sx, sy, 0.4, 10)
        paint(img, inter(tip, body), tone[0])
        if cfg["tip"]:
            cut = c.mask()
            _poly(c, cut, [(b1[0] - 1.8, b1[1] + 0.4), (b1[0] + 0.4, b1[1] + 2.6),
                           (b1[0] - 2.0, b1[1] + 3.4)], sx, sy)
            paint(img, inter(cut, body), HOLE[1])
        edge = c.mask()
        _seg(c, edge, [cfg["base"][0], cfg["base"][1]], sx, sy, 1.4)
        paint(img, edge, MET[2][2])
        edge_l = c.mask()
        _seg(c, edge_l, [cfg["base"][0], cfg["base"][1]], sx, sy, 0.8)
        paint(img, edge_l, MET[2][0])
    else:
        b0, b1, b2, b3, b4 = cfg["body"]
        for i in range(cfg["bands"]):
            f0 = 0.34 + i * 0.26
            f1 = f0 + 0.13
            band = c.mask()
            _poly(c, band, [(b0[0] + (b2[0] - b0[0]) * f0, b0[1] + (b2[1] - b0[1]) * f0),
                            (b4[0] + (b2[0] - b4[0]) * f0, b4[1] + (b2[1] - b4[1]) * f0),
                            (b4[0] + (b2[0] - b4[0]) * f1, b4[1] + (b2[1] - b4[1]) * f1),
                            (b0[0] + (b2[0] - b0[0]) * f1, b0[1] + (b2[1] - b0[1]) * f1)], sx, sy)
            paint(img, inter(band, body), MET[2][1])
        rim = c.mask()
        _seg(c, rim, [cfg["base"][0], cfg["base"][3]], sx, sy, 1.4)
        paint(img, rim, MET[2][2])
        inner = c.mask()
        _blob(c, inner, cfg["base"][0][0] + 2.2, cfg["base"][0][1] + 5.0, 1.8, 4.2,
              cfg["seed"] + 6, sx, sy, 0.4, 12)
        paint(img, inner, HOLE[1])
        hl = c.mask()
        _seg(c, hl, [(b0[0] + 0.4, b0[1] - 0.4), (b2[0] + 0.2, b2[1] - 0.4)], sx, sy, 1.0)
        paint(img, inter(hl, body), tone[0])
    for i in range(3):
        bx = cfg["body"][0][0] + (cfg["body"][3][0] - cfg["body"][0][0]) * (0.3 + i * 0.2)
        by = cfg["body"][0][1] + (cfg["body"][3][1] - cfg["body"][0][1]) * (0.3 + i * 0.2)
        _rust(c, img, bx, by, 1.3, RUST, cfg["seed"] + 20 + i, sx, sy)
    _drip(c, img, cfg["body"][1][0] - 1.0, cfg["body"][1][1] + 3.0, 3.0, RUST_D[2], cfg["seed"] + 30, sx, sy, 1.1)
    _speckle(c, img, body, (tone[2], RUST[2], MET[2][2]), 6, cfg["seed"] + 35)
    if cfg["mode"] == 1:
        _puddle(c, img, 9.0, 16.6, 5.0, 1.2, cfg["seed"] + 40, sx, sy)
        _shadow(c, img, 14.0, 17.0, 11.0, 1.8, cfg["seed"] + 41, sx, sy)
    else:
        cx0 = (cfg["base"][0][0] + cfg["base"][1][0]) / 2.0
        _puddle(c, img, cx0, cfg["base"][2][1] + 0.6, 5.0, 1.2, cfg["seed"] + 42, sx, sy)
        _shadow(c, img, cx0, cfg["base"][2][1] + 0.4, 5.4, 1.4, cfg["seed"] + 43, sx, sy)
    return img


def _mailbox(v):
    cfg = MAIL_CFG[v]
    met = MET[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 26.0
    sy = cfg["h"] / 42.0
    post = c.mask()
    p0, p1 = cfg["post"]
    _poly(c, post, [(p0[0] - 1.2, p0[1]), (p0[0] + 1.2, p0[1]),
                    (p1[0] + 1.2, p1[1]), (p1[0] - 1.2, p1[1])], sx, sy)
    box = c.mask()
    b = cfg["box"]
    _poly(c, box, [b[0], b[1], b[2], b[3]], sx, sy)
    roof = c.mask()
    _poly(c, roof, [(b[0][0] - 0.5, b[0][1] + 0.6), ((b[0][0] + b[1][0]) / 2.0, b[0][1] - 2.8),
                    (b[1][0] + 0.5, b[1][1] + 0.6), (b[1][0] - 0.2, b[1][1] + 1.6),
                    ((b[0][0] + b[1][0]) / 2.0, b[0][1] - 1.2), (b[0][0] + 0.2, b[0][1] + 1.6)], sx, sy)
    parts = [(post, met), (box, met), (roof, met)]
    img = render(c, union(post, box, roof), parts, RIM, [], [], random.Random(cfg["seed"]), met[1])
    img = _clean_rot(img)

    _tube(c, img, [(p0[0], p0[1]), (p1[0] + 0.2, p1[1])], met, sx, sy, 1.7)
    ridge = c.mask()
    _seg(c, ridge, [((b[0][0] + b[1][0]) / 2.0 - 3.0, b[0][1] - 1.6),
                    ((b[0][0] + b[1][0]) / 2.0, b[0][1] - 2.4),
                    ((b[0][0] + b[1][0]) / 2.0 + 3.0, b[0][1] - 1.6)], sx, sy, 1.1)
    paint(img, ridge, met[0])
    box_l = c.mask()
    _seg(c, box_l, [(b[0][0] + 0.8, b[0][1] + 2.0), (b[1][0] - 0.8, b[1][1] + 2.0)], sx, sy, 1.0)
    paint(img, box_l, met[0])
    door = c.mask()
    _poly(c, door, [(b[0][0] + 0.8, b[0][1] + 1.6), (b[0][0] + 2.8, b[0][1] + 3.8),
                    (b[0][0] + 2.4, b[3][1] - 0.8), (b[0][0] + 0.7, b[3][1] - 0.4)], sx, sy)
    paint(img, inter(door, box), met[2])
    door_l = c.mask()
    _seg(c, door_l, [(b[0][0] + 0.9, b[0][1] + 1.8), (b[0][0] + 0.9, b[3][1] - 0.6)], sx, sy, 1.0)
    paint(img, door_l, met[0])
    slit = c.mask()
    _seg(c, slit, [(b[0][0] + 1.0, b[0][1] + 4.6), (b[0][0] + 2.2, b[3][1] - 1.4)], sx, sy, 1.1)
    paint(img, slit, HOLE[2])
    if cfg["item"] == 0:
        px0 = b[0][0] + 2.0
        py0 = b[0][1] + 5.2
        paper = c.mask()
        _poly(c, paper, [(px0, py0), (px0 + 4.2, py0 - 1.6), (px0 + 5.4, py0 + 2.4), (px0 + 1.4, py0 + 3.8)], sx, sy)
        paint(img, paper, PAPER[1])
        paper_l = c.mask()
        _seg(c, paper_l, [(px0 + 0.6, py0 + 0.4), (px0 + 4.0, py0 - 0.8), (px0 + 5.0, py0 + 1.4)], sx, sy, 1.0)
        paint(img, paper_l, PAPER[0])
        paper_d = c.mask()
        _seg(c, paper_d, [(px0 + 1.2, py0 + 2.8), (px0 + 5.0, py0 + 1.8)], sx, sy, 1.0)
        paint(img, paper_d, PAPER[2])
        stain = c.mask()
        _blob(c, stain, px0 + 3.6, py0 + 1.8, 1.0, 0.8, cfg["seed"] + 3, sx, sy, 0.4, 8)
        paint(img, stain, FILTH[1])
    else:
        _tube(c, img, [(b[0][0] + 2.4, b[0][1] + 4.2), (b[0][0] + 4.6, b[0][1] + 3.4),
                       (b[0][0] + 5.2, b[0][1] + 9.0)], SKIN, sx, sy, 1.7)
        for j in range(3):
            _tube(c, img, [(b[0][0] + 4.4 + j * 0.5, b[0][1] + 8.4),
                           (b[0][0] + 4.0 + j * 0.7, b[0][1] + 11.0 - j * 0.5)], SKIN, sx, sy, 0.9)
    dent = c.mask()
    _blob(c, dent, b[1][0] - 1.8, b[1][1] + 5.4, 2.4, 1.5, cfg["seed"] + 10, sx, sy, 0.5, 10)
    paint(img, inter(dent, box), met[2])
    dent_l = c.mask()
    _seg(c, dent_l, [(b[1][0] - 3.6, b[1][1] + 4.6), (b[1][0] - 1.2, b[1][1] + 5.6)], sx, sy, 1.0)
    paint(img, dent_l, met[0])
    _rust(c, img, b[0][0] + 1.4, b[3][1] - 2.6, 1.8, RUST, cfg["seed"] + 20, sx, sy)
    _rust(c, img, b[1][0] - 2.4, b[1][1] + 2.6, 1.5, RUST_D, cfg["seed"] + 21, sx, sy)
    _drip(c, img, b[0][0] + 3.8, b[3][1] - 1.2, 3.2, RUST_D[2], cfg["seed"] + 22, sx, sy)
    flag = c.mask()
    _poly(c, flag, [(b[1][0] - 0.4, b[1][1] + 2.4), (b[1][0] + 0.5, b[1][1] + 2.4),
                    (b[1][0] + 3.0, b[1][1] + 0.6), (b[1][0] + 0.5, b[1][1] + 1.2)], sx, sy)
    paint(img, flag, MET[2][1])
    flag_d = c.mask()
    _seg(c, flag_d, [(b[1][0] + 1.0, b[1][1] + 1.8), (b[1][0] + 2.6, b[1][1] + 1.0)], sx, sy, 0.9)
    paint(img, flag_d, MET[2][2])
    _speckle(c, img, box, (met[2], RUST[2]), 6, cfg["seed"] + 30)
    _fly(c, img, b[0][0] + 2.0, b[0][1] + 0.6, cfg["seed"] + 40, sx, sy)
    _shadow(c, img, p0[0], p0[1] + 0.4, 4.4, 1.2, cfg["seed"] + 50, sx, sy)
    return img


def _bench(v):
    cfg = BENCH_CFG[v]
    wood = WOOD[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 42.0
    sy = cfg["h"] / 30.0
    x0, x1 = cfg["x0"], cfg["x1"]
    lean = cfg["lean"]
    seat_y = cfg["seat"]
    back_y = cfg["back"]
    ground = 26.0

    masks = []
    parts = []
    for lx in cfg["legs"]:
        leg = c.mask()
        _poly(c, leg, [(lx - 1.0, seat_y + 2.0), (lx + 1.2, seat_y + 2.0), (lx + 1.6, ground), (lx - 0.6, ground)], sx, sy)
        masks.append(leg)
        parts.append((leg, WOOD_D))
        bp = c.mask()
        _poly(c, bp, [(lx + lean - 1.0, back_y + 3.0), (lx + lean + 1.0, back_y + 3.0),
                      (lx + 1.4, ground), (lx - 0.6, ground)], sx, sy)
        masks.append(bp)
        parts.append((bp, WOOD_D))
    for i in range(2):
        by = back_y + i * 4.0
        slat = c.mask()
        _poly(c, slat, [(x0 + lean, by), (x1 + lean, by - 0.7), (x1 + lean, by + 2.6),
                        (x0 + lean, by + 3.2)], sx, sy)
        if i == 0 and v == 2:
            slat = minus(slat, slat)
        masks.append(slat)
        parts.append((slat, wood if i == 0 else WOOD[(v + 1) % 3]))
    for i in range(3):
        y0 = seat_y + i * 3.0 + 0.2
        if i == cfg["missing"]:
            continue
        s = c.mask()
        _poly(c, s, [(x0, y0), (x1, y0 - 0.4), (x1, y0 + 2.2), (x0, y0 + 2.6)], sx, sy)
        masks.append(s)
        parts.append((s, wood if i % 2 == 0 else WOOD[(v + 1) % 3]))
    sil = union(*masks)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), wood[1])
    img = _clean_rot(img)

    for i in range(3):
        y0 = seat_y + i * 3.0 + 0.2
        gapm = c.mask()
        _seg(c, gapm, [(x0 + 0.6, y0 + 2.35), (x1 - 0.6, y0 + 1.95)], sx, sy, 1.4)
        paint(img, gapm, HOLE[2])
        if i == cfg["missing"]:
            gapm2 = c.mask()
            _poly(c, gapm2, [(x0 + 0.8, y0 + 0.2), (x1 - 0.8, y0 - 0.2), (x1 - 0.8, y0 + 2.2), (x0 + 0.8, y0 + 2.6)], sx, sy)
            paint(img, gapm2, HOLE[1])
            break
    for i in range(2):
        by = back_y + i * 4.0
        sl = c.mask()
        _seg(c, sl, [(x0 + lean + 0.6, by + 0.4), (x1 + lean - 0.6, by - 0.2)], sx, sy, 1.0)
        paint(img, sl, WOOD[(v + 1) % 3][0] if i else wood[0])
        sd = c.mask()
        _seg(c, sd, [(x0 + lean + 0.6, by + 2.8), (x1 + lean - 0.6, by + 2.2)], sx, sy, 1.2)
        paint(img, sd, wood[2])
    for f in (0.24, 0.56, 0.84):
        grain = c.mask()
        gx = x0 + (x1 - x0) * f
        _seg(c, grain, [(gx, seat_y + 0.8), (gx + 3.0, seat_y + 1.1), (gx + 4.4, seat_y + 0.6)], sx, sy, 1.0)
        paint(img, grain, wood[2])
    sx_, sy_ = cfg["stain"]
    _lump(c, img, sx_, sy_, 3.4, 1.6, BLOOD, cfg["seed"] + 5, sx, sy, 0.65, 14)
    _drip(c, img, sx_ - 0.6, sy_ + 1.2, 3.2, BLOOD[2], cfg["seed"] + 6, sx, sy, 1.2)
    if v == 1:
        crack = c.mask()
        _seg(c, crack, [(x0 + 6.0, seat_y + 1.6), (x0 + 7.8, seat_y + 3.0), (x0 + 9.4, seat_y + 2.6)], sx, sy, 1.1)
        paint(img, crack, HOLE[2])
    for i, lx in enumerate(cfg["legs"]):
        nail = c.mask()
        _blob(c, nail, lx + 0.2, seat_y + 1.4, 0.7, 0.6, cfg["seed"] + 20 + i, sx, sy, 0.2, 6)
        _blob(c, nail, lx + 0.4, ground - 3.0, 0.7, 0.6, cfg["seed"] + 22 + i, sx, sy, 0.2, 6)
        paint(img, nail, MET[2][2])
        _rust(c, img, lx, seat_y + 4.0, 1.4, RUST, cfg["seed"] + 24 + i, sx, sy)
    _speckle(c, img, sil, (wood[2], RUST_D[2], wood[0]), 12, cfg["seed"] + 30)
    splinter = c.mask()
    _poly(c, splinter, [(x0 + 4.0, ground - 2.0), (x0 + 8.4, ground - 4.4), (x0 + 6.2, ground - 1.2)], sx, sy)
    paint(img, splinter, WOOD[v][1])
    _shadow(c, img, (x0 + x1) / 2.0, ground + 0.4, 17.0, 1.8, cfg["seed"] + 40, sx, sy)
    return img


def _bush_dead(v):
    cfg = BUSH_CFG[v]
    wood = BUSH[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 42.0
    sy = cfg["h"] / 34.0
    base = (21.0, 28.0)
    rng = random.Random(cfg["seed"])
    mound = c.mask()
    _blob(c, mound, base[0], base[1] + 1.0, 7.6 + v * 1.8, 2.0, cfg["seed"] + 40, sx, sy, 0.7, 16)
    bags = []
    if cfg["trash"] >= 1:
        bm = c.mask()
        _blob(c, bm, base[0] - 5.0, base[1] - 3.4, 3.6, 2.8, cfg["seed"] + 50, sx, sy, 0.8, 14)
        bags.append(bm)
    if cfg["trash"] == 2:
        bm2 = c.mask()
        _blob(c, bm2, base[0] + 6.4, base[1] - 7.2, 2.8, 2.2, cfg["seed"] + 51, sx, sy, 0.8, 12)
        bags.append(bm2)
    parts = [(mound, DIRT)]
    parts += [(m, RAG[v]) for m in bags]
    sil = union(mound, *bags)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), DIRT[1])
    img = _clean_rot(img)

    branches = []
    leaves = []
    thorns = []
    for i in range(cfg["n"]):
        a = -math.pi * (0.08 + 0.84 * i / max(cfg["n"] - 1, 1)) + rng.uniform(-0.08, 0.08)
        ln = cfg["spread"] * (0.6 + 0.5 * rng.random())
        mx_ = base[0] + math.cos(a) * ln * 0.5 + rng.uniform(-1.2, 1.2)
        my_ = base[1] + math.sin(a) * ln * 0.5
        tx = base[0] + math.cos(a) * ln + rng.uniform(-1.0, 1.0)
        ty = base[1] + math.sin(a) * ln
        branches.append([(base[0], base[1]), (mx_, my_), (tx, ty)])
        if i % 2 == 0:
            branches.append([(mx_, my_), (mx_ + math.cos(a + 0.8) * ln * 0.34, my_ + math.sin(a + 0.8) * ln * 0.34)])
        for j in range(2):
            lx = mx_ + math.cos(a) * ln * (0.25 + 0.22 * j) + rng.uniform(-1.2, 1.2)
            ly = my_ + math.sin(a) * ln * (0.25 + 0.22 * j) + rng.uniform(-0.8, 0.8)
            ang = a + rng.uniform(-0.7, 0.7)
            leaves.append((lx, ly, ang, cfg["seed"] + i * 5 + j))
        for j in range(3):
            f = 0.25 + j * 0.24
            tx0 = base[0] + (tx - base[0]) * f + rng.uniform(-0.6, 0.6)
            ty0 = base[1] + (ty - base[1]) * f
            thorns.append((tx0, ty0, a + 1.9, cfg["seed"] + i * 7 + j))
    for seq in branches:
        _tube(c, img, seq, wood, sx, sy, cfg["twig"] + 0.4, 0.5)
    for tx, ty, ang, sd in thorns:
        tm = c.mask()
        _seg(c, tm, [(tx, ty), (tx + 1.5 * math.cos(ang), ty + 1.5 * math.sin(ang))], sx, sy, 1.1)
        paint(img, tm, wood[2])
        tl = c.mask()
        _seg(c, tl, [(tx, ty - 0.3), (tx + 1.2 * math.cos(ang), ty + 1.2 * math.sin(ang))], sx, sy, 0.6)
        paint(img, tl, wood[0])
    for lx, ly, ang, sd in leaves:
        ca, sa = math.cos(ang), math.sin(ang)
        lm = c.mask()
        _poly(c, lm, [(lx - ca * 1.8, ly - sa * 1.8), (lx - sa * 0.8, ly + ca * 0.8),
                      (lx + ca * 1.8, ly + sa * 1.8), (lx + sa * 0.8, ly - ca * 0.8)], sx, sy)
        paint(img, lm, BUSH[(sd + 1) % 3][1])
        lv = c.mask()
        _poly(c, lv, [(lx - ca * 1.1, ly - sa * 1.1), (lx + ca * 0.2, ly + sa * 0.2),
                      (lx + ca * 1.1, ly + sa * 1.1), (lx + ca * 0.1, ly + sa * 0.1)], sx, sy)
        paint(img, lv, wood[2])
    for bm in bags:
        knot = c.mask()
        _blob(c, knot, base[0] - 5.0, base[1] - 6.0, 1.3, 1.0, cfg["seed"] + 70, sx, sy, 0.3, 6)
        paint(img, knot, RAG[v][0])
        fold = c.mask()
        _seg(c, fold, [(base[0] - 6.8, base[1] - 4.2), (base[0] - 4.4, base[1] - 2.8), (base[0] - 2.6, base[1] - 4.0)],
             sx, sy, 1.1)
        paint(img, fold, RAG[v][2])
        _drip(c, img, base[0] - 3.4, base[1] - 2.2, 2.8, FILTH[2], cfg["seed"] + 71, sx, sy, 1.2)
    bottle = c.mask()
    _poly(c, bottle, [(base[0] + 3.4, base[1] - 0.6), (base[0] + 4.6, base[1] - 1.0), (base[0] + 5.0, base[1] - 3.4),
                      (base[0] + 4.6, base[1] - 4.6), (base[0] + 3.8, base[1] - 4.6), (base[0] + 3.6, base[1] - 3.4)], sx, sy)
    paint(img, bottle, GLASS[1])
    _lump(c, img, base[0] - 1.0, base[1] + 1.2, 2.6, 1.2, BONE, cfg["seed"] + 80, sx, sy, 0.4, 10)
    _bone(c, img, base[0] + 1.6, base[1] + 0.8, 2.4, 0.4, BONE, cfg["seed"] + 81, sx, sy)
    _speckle(c, img, mound, (DIRT[2], DIRT[0], wood[2]), 10, cfg["seed"] + 90)
    _fly(c, img, base[0] - 4.0, base[1] - 7.6, cfg["seed"] + 91, sx, sy)
    _shadow(c, img, base[0], base[1] + 2.2, 10.0 + v * 2.2, 1.8, cfg["seed"] + 95, sx, sy)
    return img


def _barrel(c, x0, y0, w, h, lying, sx, sy):
    body = c.mask()
    if not lying:
        _poly(c, body, [(x0, y0 + 1.8), (x0 + 1.8, y0), (x0 + w - 1.8, y0), (x0 + w, y0 + 1.8),
                        (x0 + w - 0.6, y0 + h - 1.0), (x0 + w - 2.0, y0 + h), (x0 + 2.0, y0 + h),
                        (x0 + 0.6, y0 + h - 1.0)], sx, sy)
        top = c.mask()
        _blob(c, top, x0 + w / 2.0, y0 + 1.0, w / 2.0 - 0.6, 1.9, 11, sx, sy, 0.3, 16)
        body = union(body, top)
    else:
        _poly(c, body, [(x0 + 1.6, y0), (x0 + w - 1.6, y0), (x0 + w, y0 + 1.6), (x0 + w, y0 + h - 1.6),
                        (x0 + w - 1.6, y0 + h), (x0 + 1.6, y0 + h), (x0, y0 + h - 1.6), (x0, y0 + 1.6)], sx, sy)
        cap = c.mask()
        _blob(c, cap, x0 + w - 1.2, y0 + h / 2.0, 1.8, h / 2.0 - 0.4, 12, sx, sy, 0.3, 14)
        body = union(body, cap)
    return body


def _drum_stack(v):
    cfg = DRUM_CFG[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 52.0
    sy = cfg["h"] / 44.0
    parts = []
    masks = []
    for i, (dx, dy, dw, dh, lying) in enumerate(cfg["drums"]):
        ramp = MET[(v + i) % 3]
        bm = _barrel(c, dx, dy, dw, dh, lying, sx, sy)
        masks.append(bm)
        parts.append((bm, ramp))
    spill = c.mask()
    if cfg["spill"][2] > 0:
        _blob(c, spill, cfg["spill"][0], cfg["spill"][1], cfg["spill"][2], cfg["spill"][2] * 0.3,
              cfg["seed"] + 40, sx, sy, 0.7, 16)
        parts.append((spill, DIRT))
        masks.append(spill)
    sil = union(*masks)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), MET[v][1])
    img = _clean_rot(img)

    for i, (dx, dy, dw, dh, lying) in enumerate(cfg["drums"]):
        ramp = MET[(v + i) % 3]
        if not lying:
            top = c.mask()
            _arc(c, top, dx + dw / 2.0, dy + 1.2, dw / 2.0 - 0.8, 1.6, 0.0, math.tau, 18, sx, sy, 1.1)
            paint(img, top, ramp[0])
            inner = c.mask()
            _blob(c, inner, dx + dw / 2.0, dy + 1.2, dw / 2.0 - 1.6, 1.0, cfg["seed"] + i * 7 + 2, sx, sy, 0.35, 12)
            paint(img, inner, HOLE[1])
            for f in (0.28, 0.58):
                ry = dy + dh * f
                rib = c.mask()
                _seg(c, rib, [(dx + 0.4, ry), (dx + dw / 2.0, ry + 1.1), (dx + dw - 0.4, ry)], sx, sy, 1.4)
                paint(img, rib, ramp[2])
                rl = c.mask()
                _seg(c, rl, [(dx + 0.6, ry - 1.3), (dx + dw / 2.0, ry - 0.2), (dx + dw - 0.6, ry - 1.3)], sx, sy, 1.0)
                paint(img, rl, ramp[0])
            cap = c.mask()
            _blob(c, cap, dx + dw * 0.72, dy + 1.4, 1.1, 0.7, cfg["seed"] + i * 7 + 3, sx, sy, 0.3, 6)
            paint(img, cap, MET[2][1])
            cap_l = c.mask()
            _blob(c, cap_l, dx + dw * 0.7, dy + 1.2, 0.6, 0.35, cfg["seed"] + i * 7 + 5, sx, sy, 0.3, 6)
            paint(img, cap_l, MET[2][0])
            _rust(c, img, dx + 2.2, dy + dh * 0.5, 2.4, RUST, cfg["seed"] + i * 11, sx, sy)
            _rust(c, img, dx + dw - 2.6, dy + dh * 0.76, 1.8, RUST_D, cfg["seed"] + i * 11 + 1, sx, sy)
            _drip(c, img, dx + 3.6, dy + dh * 0.36, 4.0, RUST_D[2], cfg["seed"] + i * 13, sx, sy, 1.5)
            _drip(c, img, dx + dw - 3.0, dy + dh * 0.62, 2.8, FILTH[2], cfg["seed"] + i * 13 + 1, sx, sy, 1.3)
        else:
            band = c.mask()
            _seg(c, band, [(dx + 1.8, dy + 1.2), (dx + dw - 1.8, dy + 1.2)], sx, sy, 1.3)
            paint(img, band, ramp[2])
            band2 = c.mask()
            _seg(c, band2, [(dx + 1.8, dy + dh - 1.2), (dx + dw - 1.8, dy + dh - 1.2)], sx, sy, 1.3)
            paint(img, band2, ramp[2])
            end = c.mask()
            _arc(c, end, dx + dw - 1.4, dy + dh / 2.0, 1.6, dh / 2.0 - 0.6, 0.0, math.tau, 16, sx, sy, 1.1)
            paint(img, end, ramp[0])
            hole = c.mask()
            _blob(c, hole, dx + dw - 1.8, dy + dh / 2.0, 1.0, dh / 3.2, cfg["seed"] + i * 7 + 4, sx, sy, 0.4, 10)
            paint(img, hole, HOLE[2])
            _rust(c, img, dx + 4.4, dy + 2.6, 1.6, RUST, cfg["seed"] + i * 11 + 2, sx, sy)
    if cfg["spill"][2] > 0:
        core = c.mask()
        _blob(c, core, cfg["spill"][0] - 1.0, cfg["spill"][1], cfg["spill"][2] * 0.55,
              cfg["spill"][2] * 0.16, cfg["seed"] + 44, sx, sy, 0.5, 12)
        paint(img, core, DIRT[2])
        _fly(c, img, cfg["spill"][0] - 2.0, cfg["spill"][1] - 4.0, cfg["seed"] + 50, sx, sy)
    _speckle(c, img, sil, (RUST[2], MET[2][2], RUST_D[2]), 12, cfg["seed"] + 60)
    _shadow(c, img, 26.0, 40.6, 14.0 + v * 1.8, 1.9, cfg["seed"] + 70, sx, sy)
    return img


def _sign_post(v):
    cfg = SIGN_CFG[v]
    met = MET[v]
    sign_ramp = SIGN[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 25.0
    sy = cfg["h"] / 49.0
    p0, p1 = cfg["pole"]
    scx, scy, sr = cfg["sign"]
    pole = c.mask()
    _poly(c, pole, [(p0[0] - 1.0, p0[1]), (p0[0] + 1.0, p0[1]), (p1[0] + 1.1, p1[1]), (p1[0] - 0.9, p1[1])], sx, sy)
    sign = c.mask()
    _blob(c, sign, scx, scy, sr, sr * 0.94, cfg["seed"], sx, sy, 0.35, 20)
    bag = c.mask()
    bx, by, brx, bry = cfg["bag"]
    _blob(c, bag, bx, by, brx, bry, cfg["seed"] + 5, sx, sy, 0.8, 16)
    parts = [(sign, sign_ramp), (pole, met), (bag, RAG[v])]
    img = render(c, union(pole, sign, bag), parts, RIM, [], [], random.Random(cfg["seed"]), sign_ramp[1])
    img = _clean_rot(img)

    _tube(c, img, [(p0[0], p0[1]), (p1[0] + 0.2, p1[1])], met, sx, sy, 1.6)
    ring = c.mask()
    _arc(c, ring, scx, scy, sr * 0.97, sr * 0.9, 0.0, math.tau, 22, sx, sy, 1.4)
    paint(img, ring, sign_ramp[2])
    ring_l = c.mask()
    _arc(c, ring_l, scx - 0.4, scy - 0.5, sr * 0.84, sr * 0.78, math.pi * 0.75, math.pi * 1.95, 10, sx, sy, 1.0)
    paint(img, ring_l, sign_ramp[0])
    hole = c.mask()
    _blob(c, hole, scx + sr * 0.26, scy + sr * 0.14, sr * 0.3, sr * 0.26, cfg["seed"] + 2, sx, sy, 0.5, 10)
    paint(img, hole, HOLE[2])
    hole_r = c.mask()
    _arc(c, hole_r, scx + sr * 0.26, scy + sr * 0.14, sr * 0.3, sr * 0.26, math.pi * 1.1, math.pi * 1.9, 7, sx, sy, 0.9)
    paint(img, hole_r, (172, 176, 166))
    for i in range(3):
        a0 = -0.7 + i * 1.1
        _rust(c, img, scx + sr * 0.85 * math.cos(a0), scy + sr * 0.85 * math.sin(a0), 1.8 + v * 0.3,
              RUST, cfg["seed"] + 10 + i, sx, sy)
    scuff = c.mask()
    _seg(c, scuff, [(scx - sr * 0.7, scy + sr * 0.42), (scx + sr * 0.5, scy + sr * 0.6)], sx, sy, 1.1)
    paint(img, inter(scuff, sign), sign_ramp[2])
    if v > 0:
        bite = c.mask()
        _blob(c, bite, scx - sr * 0.9, scy - sr * 0.3, sr * 0.35, sr * 0.3, cfg["seed"] + 4, sx, sy, 0.5, 10)
        paint(img, inter(bite, sign), HOLE[1])
    crack = c.mask()
    _seg(c, crack, [(scx - sr * 0.2, scy - sr * 0.9), (scx, scy - sr * 0.3), (scx + sr * 0.35, scy + sr * 0.05)],
         sx, sy, 1.0)
    paint(img, inter(crack, sign), sign_ramp[2])
    bracket = c.mask()
    _seg(c, bracket, [(p1[0] + 0.6, p1[1] + 1.4), (scx - sr * 0.5, scy + sr * 0.7)], sx, sy, 1.4)
    paint(img, bracket, met[2])
    bag_d = c.mask()
    _blob(c, bag_d, bx - 0.4, by + 0.8, brx * 0.7, bry * 0.7, cfg["seed"] + 6, sx, sy, 0.7, 14)
    paint(img, bag_d, RAG[v][2])
    knot = c.mask()
    _blob(c, knot, bx - brx * 0.1, by - bry * 0.9, 1.3, 1.0, cfg["seed"] + 20, sx, sy, 0.3, 6)
    paint(img, knot, RAG[v][0])
    fold = c.mask()
    _seg(c, fold, [(bx - brx * 0.7, by - bry * 0.2), (bx, by + bry * 0.2), (bx + brx * 0.6, by - bry * 0.1)], sx, sy, 1.1)
    paint(img, fold, RAG[v][0])
    _drip(c, img, bx + 0.8, by + bry * 0.5, 2.8, FILTH[2], cfg["seed"] + 21, sx, sy, 1.2)
    _rust(c, img, p0[0] + 0.2, p0[1] - 2.2, 1.5, RUST_D, cfg["seed"] + 22, sx, sy)
    _speckle(c, img, pole, (met[2], RUST[2]), 5, cfg["seed"] + 30)
    _fly(c, img, bx - brx - 1.8, by - bry - 1.2, cfg["seed"] + 40, sx, sy)
    _shadow(c, img, p0[0], p0[1] + 0.2, 4.2, 1.3, cfg["seed"] + 50, sx, sy)
    return img


def _stroller(v):
    cfg = STROLLER_CFG[v]
    met = MET[v]
    rag = RAG[v]
    cloth = CLOTH[v]
    seat_rag = RAG[(v + 1) % 3]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 32.0
    sy = cfg["h"] / 45.0
    wheels = []
    for i, (wx, wy, wr) in enumerate(cfg["wheels"]):
        wm = c.mask()
        _blob(c, wm, wx, wy, wr, wr * 0.96, cfg["seed"] + i * 5, sx, sy, 0.3, 14)
        wheels.append(wm)
    seat = c.mask()
    _poly(c, seat, cfg["seat"], sx, sy)
    canopy = c.mask()
    cx_, cy_, crx, cry = cfg["canopy"]
    _blob(c, canopy, cx_, cy_, crx, cry, cfg["seed"] + 10, sx, sy, 0.6, 16)
    parts = [(seat, seat_rag), (canopy, cloth)]
    parts += [(m, MET[2]) for m in wheels]
    sil = union(seat, canopy, *wheels)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), cloth[1])
    img = _clean_rot(img)

    s0, s1, s2, s3 = cfg["seat"]
    _tube(c, img, [(s0[0] + 0.4, s0[1] + 1.4), (s1[0] - 0.4, s1[1] + 1.2)], met, sx, sy, 1.5)
    _tube(c, img, [(s0[0] + 0.6, s3[1] - 1.0), (s1[0] - 0.4, s2[1] - 2.2)], met, sx, sy, 1.4)
    _tube(c, img, [(s0[0] + 1.0, s0[1] + 1.0), (s0[0] + 0.6, s3[1] - 1.0)], met, sx, sy, 1.4)
    _tube(c, img, [(s1[0] - 1.0, s1[1] + 1.0), (s1[0] - 0.8, s2[1] - 2.0)], met, sx, sy, 1.4)
    _tube(c, img, list(cfg["handle"]), met, sx, sy, 1.5)
    hx, hy = cfg["handle"][1]
    _lump(c, img, hx, hy, 1.6, 1.2, met, cfg["seed"] + 12, sx, sy, 0.3, 8)
    for i, (wx, wy, wr) in enumerate(cfg["wheels"]):
        tyre = c.mask()
        _arc(c, tyre, wx, wy, wr * 0.96, wr * 0.9, 0.0, math.tau, 16, sx, sy, 1.6)
        paint(img, tyre, MET[2][2])
        hub = c.mask()
        _blob(c, hub, wx, wy, wr * 0.4, wr * 0.38, cfg["seed"] + int(wx * 7), sx, sy, 0.25, 8)
        paint(img, hub, MET[2][1])
        axle = c.mask()
        _blob(c, axle, wx, wy, wr * 0.16, wr * 0.15, cfg["seed"] + int(wx * 7) + 1, sx, sy, 0.2, 6)
        paint(img, axle, HOLE[2])
    cover = c.mask()
    _blob(c, cover, cx_ - 0.4, cy_ - 0.4, crx * 0.82, cry * 0.72, cfg["seed"] + 14, sx, sy, 0.5, 14)
    paint(img, cover, cloth[0])
    edge_c = c.mask()
    _arc(c, edge_c, cx_, cy_ + cry * 0.25, crx * 0.95, cry * 0.8, math.pi * 0.1, math.pi * 0.95, 10, sx, sy, 1.6)
    paint(img, edge_c, cloth[2])
    for i in (-0.36, 0.22):
        fold = c.mask()
        _seg(c, fold, [(cx_ + crx * i, cy_ - cry * 0.66), (cx_ + crx * (i - 0.08), cy_ + cry * 0.1),
                       (cx_ + crx * (i - 0.2), cy_ + cry * 0.66)], sx, sy, 1.0)
        paint(img, inter(fold, canopy), cloth[2])
    hem = c.mask()
    _seg(c, hem, [(cx_ - crx * 0.8, cy_ + cry * 0.9), (cx_, cy_ + cry * 1.15), (cx_ + crx * 0.7, cy_ + cry * 0.85)],
         sx, sy, 1.4)
    paint(img, hem, rag[0])
    seam = c.mask()
    _seg(c, seam, [(s0[0] + 1.6, s0[1] + 2.4), (s0[0] + 2.0, s3[1] - 2.0)], sx, sy, 1.0)
    paint(img, seam, seat_rag[2])
    patch = c.mask()
    _poly(c, patch, [(cx_ - crx * 0.2, cy_ + cry * 1.4), (cx_ + crx * 0.3, cy_ + cry * 1.2),
                     (cx_ + crx * 0.35, cy_ + cry * 1.9), (cx_ - crx * 0.15, cy_ + cry * 2.1)], sx, sy)
    paint(img, patch, seat_rag[1])
    patch_d = c.mask()
    _seg(c, patch_d, [(cx_ - crx * 0.15, cy_ + cry * 1.5), (cx_ + crx * 0.3, cy_ + cry * 1.35)], sx, sy, 0.8)
    paint(img, patch_d, seat_rag[2])
    if cfg["dang"]:
        d0x, d0y = cfg["wheels"][1][0] - 2.6, cfg["wheels"][1][1] - 6.0
        _tube(c, img, [(d0x, d0y), (d0x + 0.8, d0y + 3.4), (d0x + 0.2, d0y + 5.6)], SKIN, sx, sy, 1.2)
        for j in range(3):
            _tube(c, img, [(d0x + 0.2, d0y + 5.4), (d0x - 0.6 + j * 0.7, d0y + 7.2)], SKIN, sx, sy, 0.7)
    _rust(c, img, s0[0] + 1.2, s0[1] + 3.4, 1.5, RUST, cfg["seed"] + 30, sx, sy)
    _rust(c, img, s1[0] - 1.4, s1[1] + 4.2, 1.3, RUST_D, cfg["seed"] + 31, sx, sy)
    _drip(c, img, cx_ + 0.6, cy_ + cry * 1.9, 2.6, FILTH[2], cfg["seed"] + 32, sx, sy, 1.2)
    _speckle(c, img, sil, (cloth[2], RUST[2], met[2]), 8, cfg["seed"] + 40)
    _fly(c, img, cx_ - crx - 1.6, cy_ - cry - 0.8, cfg["seed"] + 50, sx, sy)
    _shadow(c, img, (cfg["seat"][0][0] + cfg["seat"][1][0]) / 2.0,
            max(wy + wr for wx, wy, wr in cfg["wheels"]) + 0.4, 9.0 + v * 1.8, 1.6, cfg["seed"] + 60, sx, sy)
    return img


def _wheelbarrow(v):
    cfg = BARROW_CFG[v]
    met = MET[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 50.0
    sy = cfg["h"] / 42.0
    t = cfg["tray"]
    tray = c.mask()
    _poly(c, tray, t, sx, sy)
    wheel = c.mask()
    wx, wy, wr = cfg["wheel"]
    _blob(c, wheel, wx, wy, wr, wr * 0.96, cfg["seed"], sx, sy, 0.3, 14)
    parts = [(tray, met), (wheel, MET[2])]
    img = render(c, union(tray, wheel), parts, RIM, [], [], random.Random(cfg["seed"]), met[1])
    img = _clean_rot(img)

    for lx0, ly0, lx1, ly1 in cfg["legs"]:
        _tube(c, img, [(lx0, ly0), (lx1, ly1)], MET[2], sx, sy, 1.5)
    _tube(c, img, list(cfg["handle"]), MET[2], sx, sy, 1.6)
    _tube(c, img, [(t[0][0] + 2.0, t[0][1] + 2.6), (wx, wy - 2.0)], MET[2], sx, sy, 1.5)
    _tube(c, img, [(t[1][0] - 2.0, t[1][1] + 2.6), (wx, wy - 2.0)], MET[2], sx, sy, 1.5)
    rim = c.mask()
    _seg(c, rim, [t[0], t[1]], sx, sy, 1.6)
    paint(img, rim, met[0])
    rim_d = c.mask()
    _seg(c, rim_d, [(t[0][0] + 0.6, t[0][1] + 1.4), (t[1][0] - 0.6, t[1][1] + 1.4)], sx, sy, 1.0)
    paint(img, rim_d, met[2])
    side = c.mask()
    _seg(c, side, [t[0], t[3]], sx, sy, 1.4)
    paint(img, side, met[2])
    side2 = c.mask()
    _seg(c, side2, [t[1], t[2]], sx, sy, 1.2)
    paint(img, side2, met[2])
    dx, dy, drx, dry = cfg["dirt"]
    pile = c.mask()
    _blob(c, pile, dx, dy - 0.6, drx, dry, cfg["seed"] + 5, sx, sy, 0.8, 18)
    paint(img, pile, DIRT[1])
    for i in range(3):
        _lump(c, img, dx - drx * 0.5 + i * drx * 0.45, dy - dry * 0.5 + (i % 2) * 1.0,
              drx * 0.26, dry * 0.5, DIRT, cfg["seed"] + 10 + i, sx, sy, 0.7, 12)
    pebble = c.mask()
    for i in range(6):
        _blob(c, pebble, dx - drx * 0.5 + i * drx * 0.18, dy + dry * 0.2, 0.6, 0.5, cfg["seed"] + 20 + i, sx, sy, 0.3, 6)
    paint(img, pebble, DIRT[2])
    _bone(c, img, dx + drx * 0.35, dy - dry * 0.8, 2.6, -0.35, BONE, cfg["seed"] + 30, sx, sy)
    _bone(c, img, dx - drx * 0.15, dy + 0.2, 2.0, 0.6, BONE, cfg["seed"] + 31, sx, sy)
    _lump(c, img, dx + drx * 0.8, dy - dry * 1.1, 1.4, 1.1, BONE, cfg["seed"] + 32, sx, sy, 0.3, 8)
    hub = c.mask()
    _blob(c, hub, wx, wy, wr * 0.42, wr * 0.38, cfg["seed"] + 40, sx, sy, 0.25, 8)
    paint(img, hub, MET[2][1])
    hub2 = c.mask()
    _blob(c, hub2, wx, wy, wr * 0.18, wr * 0.17, cfg["seed"] + 41, sx, sy, 0.2, 6)
    paint(img, hub2, MET[2][0])
    _rust(c, img, t[0][0] + 2.2, t[0][1] + 3.4, 2.0, RUST, cfg["seed"] + 50, sx, sy)
    _rust(c, img, t[2][0] - 2.2, t[2][1] - 2.2, 1.6, RUST_D, cfg["seed"] + 51, sx, sy)
    _drip(c, img, t[0][0] + 4.4, t[0][1] + 2.2, 3.4, FILTH[2], cfg["seed"] + 52, sx, sy, 1.3)
    _speckle(c, img, tray, (met[2], RUST[2]), 7, cfg["seed"] + 60)
    _puddle(c, img, wx + 1.0, wy + wr + 0.6, 5.0, 1.2, cfg["seed"] + 70, sx, sy)
    _fly(c, img, dx + drx * 0.4, dy - dry - 2.4, cfg["seed"] + 71, sx, sy)
    _shadow(c, img, (t[0][0] + t[1][0]) / 2.0,
            max(wy + wr for wx, wy, wr in (cfg["wheel"],)) + 0.8, 12.0 + v * 2.0, 1.8,
            cfg["seed"] + 80, sx, sy)
    return img


def _mannequin(v):
    cfg = MAN_CFG[v]
    plast = PLAST[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 54.0
    sy = cfg["h"] / 34.0
    tx, ty, trx, try_ = cfg["torso"]
    hx, hy, hr = cfg["head"]

    torso = c.mask()
    _blob(c, torso, tx, ty, trx, try_, cfg["seed"], sx, sy, 0.45, 20)
    chest = c.mask()
    _blob(c, chest, tx - trx * 0.28, ty - try_ * 0.18, trx * 0.74, try_ * 0.84, cfg["seed"] + 1, sx, sy, 0.4, 16)
    hips = c.mask()
    _blob(c, hips, tx + trx * 0.7, ty + 0.6, trx * 0.54, try_ * 0.82, cfg["seed"] + 2, sx, sy, 0.4, 14)
    head_m = c.mask()
    _blob(c, head_m, hx, hy, hr, hr * 0.96, cfg["seed"] + 3, sx, sy, 0.3, 18)
    neck = c.mask()
    _blob(c, neck, hx + hr * 0.9, hy + 0.4, hr * 0.52, hr * 0.36, cfg["seed"] + 4, sx, sy, 0.3, 10)
    legs = []
    feet = []
    for i, (a, b) in enumerate(cfg["legs"]):
        mid = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0 + 0.8)
        lm = c.mask()
        _poly(c, lm, [(a[0] - 1.5, a[1] - 1.7), (a[0] + 1.7, a[1] - 1.3),
                      (mid[0] + 1.5, mid[1] + 0.2), (mid[0] - 1.2, mid[1] + 1.9),
                      (b[0] - 1.0, b[1] + 0.9), (b[0] + 1.4, b[1] - 0.7)], sx, sy)
        legs.append(lm)
        fm = c.mask()
        _blob(c, fm, b[0] + 1.5, b[1] + 0.8, 2.0, 1.1, cfg["seed"] + 10 + i, sx, sy, 0.4, 9)
        feet.append(fm)
    arm = c.mask()
    _poly(c, arm, [(cfg["arm"][0][0] - 1.5, cfg["arm"][0][1] - 1.5), (cfg["arm"][0][0] + 1.4, cfg["arm"][0][1] - 1.0),
                   (cfg["arm"][1][0] + 1.1, cfg["arm"][1][1] + 0.7), (cfg["arm"][1][0] - 1.2, cfg["arm"][1][1] + 1.4)], sx, sy)
    hand = c.mask()
    _blob(c, hand, cfg["hand"][0], cfg["hand"][1], 1.7, 1.4, cfg["seed"] + 20, sx, sy, 0.35, 9)

    parts = [(torso, plast), (chest, plast), (hips, plast), (neck, plast), (head_m, plast), (arm, plast), (hand, plast)]
    parts += [(m, plast) for m in legs]
    parts += [(m, plast) for m in feet]
    sil = union(torso, chest, hips, neck, head_m, arm, hand, *legs, *feet)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), plast[1])
    img = _clean_rot(img)

    spine = c.mask()
    _seg(c, spine, [(tx - trx * 0.5, ty - try_ * 0.6), (tx + trx * 0.1, ty + try_ * 0.1), (tx + trx * 0.5, ty + try_ * 0.6)],
         sx, sy, 1.2)
    paint(img, spine, plast[2])
    collar = c.mask()
    _seg(c, collar, [(tx - trx * 0.6, ty - try_ * 0.72), (tx - trx * 0.1, ty - try_ * 0.9), (tx + trx * 0.4, ty - try_ * 0.72)],
         sx, sy, 1.1)
    paint(img, collar, HOLE[2])
    waist = c.mask()
    _seg(c, waist, [(tx + trx * 0.42, ty - try_ * 0.9), (tx + trx * 0.52, ty + try_ * 0.2), (tx + trx * 0.4, ty + try_ * 0.9)],
         sx, sy, 1.1)
    paint(img, waist, plast[2])
    for i, (a, b) in enumerate(cfg["legs"]):
        knee = c.mask()
        _blob(c, knee, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0 + 0.8, 1.1, 0.9, cfg["seed"] + 30 + i, sx, sy, 0.4, 8)
        paint(img, knee, plast[0])
    foot_l = c.mask()
    _seg(c, foot_l, [(cfg["legs"][0][1][0] + 0.6, cfg["legs"][0][1][1] + 0.4),
                     (cfg["legs"][0][1][0] + 2.4, cfg["legs"][0][1][1] + 0.1)], sx, sy, 0.9)
    paint(img, foot_l, plast[0])
    seam = c.mask()
    _seg(c, seam, [(hx + hr * 0.6, hy + hr * 0.2), (hx + hr * 1.05, hy + 0.4)], sx, sy, 1.3)
    paint(img, seam, HOLE[2])
    socket = c.mask()
    _blob(c, socket, hx + hr * 1.1, hy + 0.3, hr * 0.42, hr * 0.32, cfg["seed"] + 5, sx, sy, 0.3, 10)
    paint(img, socket, HOLE[1])
    face = c.mask()
    _blob(c, face, hx - hr * 0.14, hy + 0.3, hr * 0.7, hr * 0.6, cfg["seed"] + 6, sx, sy, 0.3, 14)
    paint(img, inter(face, head_m), plast[0])
    brow = c.mask()
    _seg(c, brow, [(hx + hr * 0.05, hy - hr * 0.28), (hx + hr * 0.5, hy - hr * 0.16)], sx, sy, 0.9)
    paint(img, inter(brow, head_m), plast[2])
    crack = c.mask()
    _seg(c, crack, [(hx - hr * 0.62, hy - hr * 0.55), (hx - hr * 0.2, hy - hr * 0.05),
                    (hx + hr * 0.1, hy + hr * 0.2), (hx + hr * 0.42, hy + hr * 0.7)], sx, sy, 1.2)
    paint(img, inter(crack, head_m), plast[2])
    crack2 = c.mask()
    _seg(c, crack2, [(hx - hr * 0.2, hy - hr * 0.05), (hx - hr * 0.5, hy + hr * 0.5)], sx, sy, 1.0)
    paint(img, inter(crack2, head_m), plast[2])
    chip = c.mask()
    _blob(c, chip, hx - hr * 0.66, hy - hr * 0.5, hr * 0.22, hr * 0.2, cfg["seed"] + 7, sx, sy, 0.3, 6)
    paint(img, inter(chip, head_m), HOLE[1])
    if cfg["crack"]:
        split = c.mask()
        _poly(c, split, [(tx + trx * 0.02, ty - try_ * 0.9), (tx + trx * 0.28, ty - try_ * 0.2),
                         (tx + trx * 0.08, ty + try_ * 0.5), (tx - trx * 0.12, ty - try_ * 0.1)], sx, sy)
        paint(img, inter(split, torso), HOLE[1])
    det_a, det_b = cfg["det"]
    _tube(c, img, [det_a, ((det_a[0] + det_b[0]) / 2.0, (det_a[1] + det_b[1]) / 2.0 + 0.8), det_b], plast, sx, sy, 1.8)
    _lump(c, img, det_b[0] + 0.6, det_b[1] + 0.7, 1.7, 1.3, plast, cfg["seed"] + 21, sx, sy, 0.3, 9)
    stump = c.mask()
    _blob(c, stump, det_a[0] + 0.4, det_a[1], 1.2, 1.0, cfg["seed"] + 22, sx, sy, 0.4, 8)
    paint(img, stump, HOLE[1])
    _rust(c, img, tx + 1.4, ty + try_ * 0.5, 1.5, RUST_D, cfg["seed"] + 30, sx, sy)
    _rust(c, img, hx - 0.8, hy + hr * 0.6, 1.1, RUST_D, cfg["seed"] + 31, sx, sy)
    grime = c.mask()
    _blob(c, grime, tx - trx * 0.4, ty + try_ * 0.35, trx * 0.42, try_ * 0.32, cfg["seed"] + 40, sx, sy, 0.6, 12)
    paint(img, inter(grime, torso), FILTH[2])
    if v == 2:
        _lump(c, img, hx + hr * 1.6, hy + hr * 1.8, 2.4, 1.3, BLOOD, cfg["seed"] + 41, sx, sy, 0.6, 10)
    _speckle(c, img, sil, (plast[2], FILTH[2], plast[0]), 10, cfg["seed"] + 50)
    _fly(c, img, hx + hr * 0.4, hy - hr - 2.0, cfg["seed"] + 55, sx, sy)
    ccx = (hx + cfg["legs"][-1][1][0]) / 2.0
    ccy = max(b[1] for a, b in cfg["legs"]) + 2.0
    _shadow(c, img, ccx, ccy, 12.0 + v * 1.8, 1.6, cfg["seed"] + 60, sx, sy)
    return img

PROPS = {
    "shopping_cart": {"draw": _shopping_cart, "variants": 3, "world_ws": [24.0, 30.0, 38.0]},
    "bucket": {"draw": _bucket, "variants": 3, "world_ws": [10.0, 13.0, 17.0]},
    "crate": {"draw": _crate, "variants": 3, "world_ws": [18.0, 26.0, 36.0]},
    "pallet_stack": {"draw": _pallet_stack, "variants": 3, "world_ws": [30.0, 40.0, 54.0]},
    "tv_wreck": {"draw": _tv_wreck, "variants": 3, "world_ws": [20.0, 28.0, 38.0]},
    "traffic_cone": {"draw": _traffic_cone, "variants": 3, "world_ws": [8.0, 10.0, 13.0]},
    "mailbox": {"draw": _mailbox, "variants": 3, "world_ws": [12.0, 15.0, 19.0]},
    "bench": {"draw": _bench, "variants": 3, "world_ws": [28.0, 38.0, 50.0]},
    "bush_dead": {"draw": _bush_dead, "variants": 3, "world_ws": [18.0, 28.0, 40.0]},
    "drum_stack": {"draw": _drum_stack, "variants": 3, "world_ws": [20.0, 28.0, 38.0]},
    "sign_post": {"draw": _sign_post, "variants": 3, "world_ws": [14.0, 17.0, 21.0]},
    "stroller": {"draw": _stroller, "variants": 3, "world_ws": [14.0, 18.0, 24.0]},
    "wheelbarrow": {"draw": _wheelbarrow, "variants": 3, "world_ws": [22.0, 28.0, 36.0]},
    "mannequin": {"draw": _mannequin, "variants": 3, "world_ws": [22.0, 28.0, 36.0]},
}
