"""Партия декораций solid: контейнер, покрышки, забор, куча мусора, унитаз, надгробие."""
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

D_METAL = (
    ramp3((176, 182, 154), (122, 128, 104), (78, 82, 66)),
    ramp3((208, 166, 120), (158, 114, 74), (104, 70, 42)),
    ramp3((162, 170, 184), (112, 120, 134), (70, 76, 92)),
)
D_RUST = ramp3((228, 146, 72), (178, 88, 28), (96, 42, 10))
D_WHEEL = ramp3((124, 122, 126), (76, 74, 80), (36, 34, 38))
D_BAG = (
    ramp3((176, 168, 138), (126, 118, 90), (66, 60, 44)),
    ramp3((162, 148, 128), (112, 100, 84), (56, 48, 38)),
    ramp3((156, 160, 166), (108, 112, 120), (54, 56, 64)),
)
D_INNER = ramp3((78, 70, 60), (46, 40, 34), (20, 18, 18))
D_PUDDLE = ramp3((96, 72, 44), (62, 44, 24), (32, 22, 12))

DUMP_CFG = (
    {"w": 48, "h": 40, "ribs": 4, "lift": 1.6, "extra": 0, "seed": 601},
    {"w": 53, "h": 38, "ribs": 5, "lift": 2.8, "extra": 1, "seed": 604},
    {"w": 45, "h": 42, "ribs": 3, "lift": 0.8, "extra": 0, "seed": 607},
)

T_RUB = (
    ramp3((152, 150, 154), (104, 102, 108), (56, 54, 60)),
    ramp3((140, 122, 102), (94, 80, 68), (50, 40, 34)),
    ramp3((126, 132, 122), (82, 88, 80), (42, 46, 40)),
)
T_MUD = ramp3((180, 148, 102), (128, 98, 58), (66, 48, 26))
T_BONE = ramp3((222, 214, 186), (178, 168, 138), (112, 104, 84))
T_HOLE = ramp3((44, 42, 44), (22, 20, 22), (10, 9, 10))

TIRE_CFG = (
    {"w": 26, "h": 25, "n": 3, "step": 6.2, "tilt": -0.7, "seed": 701},
    {"w": 28, "h": 30, "n": 4, "step": 5.6, "tilt": 0.5, "seed": 711},
    {"w": 30, "h": 35, "n": 5, "step": 4.7, "tilt": 0.0, "seed": 721},
)

F_MET = (
    ramp3((198, 202, 206), (142, 146, 152), (78, 82, 90)),
    ramp3((190, 180, 164), (136, 126, 110), (74, 66, 56)),
    ramp3((168, 174, 180), (114, 120, 128), (58, 62, 70)),
)
F_RAG = (
    ramp3((168, 136, 126), (112, 84, 82), (58, 42, 44)),
    ramp3((176, 164, 126), (120, 110, 80), (62, 54, 38)),
    ramp3((150, 150, 158), (100, 100, 110), (48, 48, 56)),
)

FENCE_CFG = (
    {"w": 42, "h": 34, "hole": (20.0, 19.0, 6.8), "rag": (15.0, 6.4), "barb": 1, "seed": 801},
    {"w": 54, "h": 42, "hole": (31.0, 19.0, 7.8), "rag": (12.0, 6.4), "barb": 1, "seed": 811},
    {"w": 70, "h": 48, "hole": (37.0, 22.0, 8.4), "rag": (20.0, 6.4), "barb": 0, "seed": 821},
)

P_BAG = (
    ramp3((152, 156, 136), (118, 120, 104), (60, 62, 52)),
    ramp3((140, 126, 108), (104, 92, 78), (52, 44, 36)),
    ramp3((136, 140, 148), (100, 104, 112), (48, 50, 58)),
)
P_BOX = ramp3((200, 168, 122), (152, 120, 78), (90, 66, 36))
P_RAG = ramp3((188, 174, 152), (136, 122, 104), (72, 64, 54))
P_GLASS = ramp3((126, 140, 110), (76, 90, 66), (36, 44, 32))
P_MUD = ramp3((150, 120, 80), (104, 78, 46), (52, 36, 20))
P_BLOOD = ramp3((146, 56, 52), (96, 30, 30), (48, 14, 16))

TRASH_CFG = (
    {
        "w": 40, "h": 32, "seed": 901,
        "bags": ((19.0, 24.0, 8.4, 7.2), (31.0, 25.0, 7.0, 6.0)),
        "boxes": ((24.0, 33.0, 12.0, 7.0),),
        "rags": ((36.0, 30.0, 4.6, 2.6),),
        "bottles": ((37.6, 23.6),),
        "flies": ((22.0, 14.4), (33.0, 15.6)),
    },
    {
        "w": 50, "h": 40, "seed": 911,
        "bags": ((14.0, 27.0, 7.2, 6.4), (23.0, 21.0, 8.4, 7.4), (33.0, 25.0, 7.0, 6.2), (27.0, 32.0, 9.4, 6.2)),
        "boxes": ((13.0, 34.0, 11.0, 6.4), (40.0, 32.0, 7.0, 5.4)),
        "rags": ((38.0, 27.0, 5.0, 2.8),),
        "bottles": ((9.0, 29.0), (44.0, 24.0)),
        "flies": ((20.0, 13.0), (30.0, 15.4), (38.0, 19.0)),
    },
    {
        "w": 58, "h": 48, "seed": 921,
        "bags": ((12.0, 31.0, 8.0, 6.6), (21.0, 24.0, 9.6, 8.4), (31.0, 20.0, 8.2, 7.2),
                 (37.5, 26.0, 7.2, 6.2), (29.0, 30.0, 9.4, 6.6), (39.5, 33.0, 4.8, 4.8)),
        "boxes": ((17.0, 35.0, 13.0, 7.4), (38.0, 33.0, 7.6, 5.4)),
        "rags": ((24.0, 33.5, 6.0, 3.0), (35.0, 32.0, 4.6, 2.6)),
        "bottles": ((7.0, 29.0), (43.0, 26.0), (35.0, 12.6)),
        "flies": ((18.0, 16.0), (27.0, 11.0), (38.0, 13.6), (44.0, 19.0), (13.0, 23.0)),
    },
)

W_POR = (
    ramp3((226, 222, 206), (174, 168, 148), (108, 102, 84)),
    ramp3((214, 206, 176), (158, 148, 120), (96, 88, 64)),
    ramp3((190, 190, 190), (138, 138, 142), (82, 82, 88)),
)
W_FILTH = ramp3((96, 72, 44), (60, 42, 22), (30, 20, 10))
W_RUST = ramp3((168, 104, 58), (112, 54, 22), (64, 28, 8))
TOILET_CFG = (
    {"w": 26, "h": 32, "lid": -1.0, "eyes": ((9.4, 8.0, 2.5, 1.4, 0.3, 0.1), (15.2, 9.6, 1.1, 1.0, -0.2, 0.3)), "seed": 1001},
    {"w": 28, "h": 33, "lid": 1.2, "eyes": ((9.0, 8.8, 2.2, 1.3, 0.4, -0.2), (14.8, 7.0, 1.3, 1.0, -0.3, 0.4)), "seed": 1011},
    {"w": 24, "h": 31, "lid": 0.3, "eyes": ((9.6, 7.2, 2.8, 1.5, 0.2, 0.4), (15.0, 10.2, 1.0, 1.0, -0.4, 0.1)), "seed": 1021},
)

G_STONE = (
    ramp3((174, 174, 164), (124, 124, 116), (70, 70, 66)),
    ramp3((184, 166, 138), (136, 118, 92), (78, 64, 46)),
    ramp3((158, 162, 154), (108, 112, 106), (56, 60, 58)),
)
G_EARTH = ramp3((130, 102, 68), (88, 66, 40), (44, 30, 18))
G_FLOWER = ramp3((200, 120, 68), (156, 74, 30), (86, 34, 12))
G_MOSS = ramp3((140, 146, 96), (96, 100, 62), (56, 58, 36))
G_RUST = ramp3((160, 100, 56), (104, 50, 20), (58, 26, 8))

GRAVE_CFG = (
    {"w": 20, "h": 28, "shape": 0, "lean": -1.2, "seed": 1101},
    {"w": 22, "h": 32, "shape": 1, "lean": 1.4, "seed": 1111},
    {"w": 24, "h": 30, "shape": 2, "lean": 2.0, "seed": 1121},
)

ROT_COLORS = ((210, 30, 60), (120, 10, 40), (60, 190, 120), (240, 235, 80))


def _poly(c, m, seq, sx, sy):
    c.poly(m, [(x * sx, y * sy) for x, y in seq])


def _seg(c, m, seq, sx, sy, width=1.0):
    c.line(m, [(x * sx, y * sy) for x, y in seq], width)


def _blob(c, m, x, y, rx, ry, seed, sx, sy, jit=0.6, n=16):
    c.blob(m, x * sx, y * sy, rx * sx, ry * sy, seed, jit, n)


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


def _drip(c, img, x, y0, ln, color, seed, sx=1.0, sy=1.0):
    m = c.mask()
    _seg(c, m, [(x, y0), (x + 0.5, y0 + ln * 0.6), (x - 0.3, y0 + ln)], sx, sy, 1.1)
    paint(img, m, color)
    d = c.mask()
    _blob(c, d, x - 0.3, y0 + ln + 0.7, 0.8, 1.1, seed, sx, sy, 0.3, 6)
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
    _blob(c, b, x, y, 1.1, 0.9, seed, sx, sy, 0.3, 7)
    paint(img, b, (34, 32, 38))
    w1 = c.mask()
    _seg(c, w1, [(x - 0.4, y - 0.5), (x - 2.0, y - 1.6)], sx, sy, 1.0)
    paint(img, w1, (196, 200, 208))
    w2 = c.mask()
    _seg(c, w2, [(x + 0.4, y - 0.5), (x + 2.0, y - 1.4)], sx, sy, 1.0)
    paint(img, w2, (196, 200, 208))


def _bone(c, img, x, y, ln, ang, ramp, seed, sx=1.0, sy=1.0):
    dx, dy = math.cos(ang), math.sin(ang)
    m = c.mask()
    _seg(c, m, [(x - dx * ln, y - dy * ln), (x + dx * ln, y + dy * ln)], sx, sy, 1.5)
    paint(img, m, ramp[1])
    for s in (-1, 1):
        b = c.mask()
        _blob(c, b, x + dx * ln * s, y + dy * ln * s, 1.15, 1.0, seed + s, sx, sy, 0.3, 6)
        paint(img, b, ramp[1])
    top = c.mask()
    _seg(c, top, [(x - dx * ln * 0.8, y - dy * ln * 0.8 - 0.5), (x + dx * ln * 0.8, y + dy * ln * 0.8 - 0.5)], sx, sy, 1.0)
    paint(img, top, ramp[0])


def _contact(c, img, x, y, rx, ry, color, sx=1.0, sy=1.0):
    m = c.mask()
    pts = []
    for j in range(9):
        a0 = math.pi * 0.16 + j * 0.085
        pts.append((x + rx * math.cos(a0), y + ry * math.sin(a0)))
    _seg(c, m, pts, sx, sy, 1.0)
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
    paint(img, m, D_PUDDLE[1])
    core = c.mask()
    _blob(c, core, x - 1.0, y, rx * 0.6, ry * 0.55, seed + 1, sx, sy, 0.4, 12)
    paint(img, core, D_PUDDLE[2])
    rim = c.mask()
    _blob(c, rim, x + rx * 0.3, y - ry * 0.3, rx * 0.35, ry * 0.25, seed + 2, sx, sy, 0.3, 8)
    paint(img, rim, D_PUDDLE[0])


def _dumpster(v):
    cfg = DUMP_CFG[v]
    met = D_METAL[v]
    bag = D_BAG[(v + 2) % 3]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 48.0
    sy = cfg["h"] / 40.0
    lift = cfg["lift"]

    lx0, ly0 = 10.8, 15.6
    lx1, ly1 = 43.6, 9.8 - lift * 0.7
    inner = c.mask()
    _poly(c, inner, [(13.6, 14.6), (41.0, 13.6), (lx1, ly1), (12.0, 16.2)], sx, sy)
    body = c.mask()
    _poly(c, body, [(7.2, 15.2), (41.0, 13.4), (37.6, 32.0), (10.8, 32.4)], sx, sy)
    lid = c.mask()
    _poly(c, lid, [(5.0, 12.6), (37.4, 7.4 - lift), (lx1, ly1), (lx0, ly0)], sx, sy)
    bag1 = c.mask()
    _blob(c, bag1, 18.8, 14.8, 5.4, 4.2, cfg["seed"], sx, sy, 0.7)
    bag2 = c.mask()
    _blob(c, bag2, 29.0, 13.2, 4.4, 3.2, cfg["seed"] + 1, sx, sy, 0.7)
    bag3 = c.mask()
    _blob(c, bag3, 38.6, 10.6, 3.2, 2.6, cfg["seed"] + 2, sx, sy, 0.7)
    wheel_a = c.mask()
    _blob(c, wheel_a, 14.2, 33.4, 2.8, 2.2, cfg["seed"] + 3, sx, sy, 0.4, 12)
    wheel_b = c.mask()
    _blob(c, wheel_b, 34.2, 33.2, 2.8, 2.2, cfg["seed"] + 4, sx, sy, 0.4, 12)
    wheels = [wheel_a, wheel_b]
    if cfg["extra"]:
        caster = c.mask()
        _blob(c, caster, 24.0, 33.8, 2.2, 1.6, cfg["seed"] + 5, sx, sy, 0.4, 12)
        wheels.append(caster)

    parts = [
        (inner, D_INNER),
        (body, met),
        (lid, met),
        (bag1, bag), (bag2, bag), (bag3, bag),
        (wheel_a, D_WHEEL), (wheel_b, D_WHEEL),
    ]
    for w in wheels[2:]:
        parts.append((w, D_WHEEL))
    sil = union(inner, body, lid, bag1, bag2, bag3, *wheels)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"] * 7), met[1])
    img = _clean_rot(img)

    for t in range(cfg["ribs"]):
        f = (t + 0.5) / cfg["ribs"]
        xt = lx0 + (lx1 - lx0) * f
        yt = ly0 + (ly1 - ly0) * f
        xb = 10.8 + 26.8 * f
        dark = c.mask()
        _seg(c, dark, [(xt, yt), (xb, 32.0)], sx, sy, 1.0)
        paint(img, inter(dark, body), met[2])
        light = c.mask()
        _seg(c, light, [(xt + 0.9, yt - 0.4), (xt + 0.9 + (xb - xt) * 0.2, yt + 3.2)], sx, sy, 1.0)
        paint(img, inter(light, body), met[0])
    band = c.mask()
    _seg(c, band, [(9.6, 21.0), (40.2, 19.4)], sx, sy, 1.0)
    paint(img, inter(band, body), met[2])
    band2 = c.mask()
    _seg(c, band2, [(9.6, 21.9), (40.0, 20.3)], sx, sy, 1.0)
    paint(img, inter(band2, body), met[0])
    seam = c.mask()
    _seg(c, seam, [(lx0, ly0), ((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0), (lx1, ly1)], sx, sy, 1.4)
    paint(img, inter(seam, body), D_INNER[2])
    lip = c.mask()
    _seg(c, lip, [(lx0 + 0.4, ly0 - 0.8), (lx1 - 0.6, ly1 - 0.8)], sx, sy, 1.0)
    paint(img, lip, met[0])
    for f in (0.34, 0.64):
        lb = c.mask()
        _seg(c, lb, [(5.0 + (lx0 - 5.0) * f, 12.6 + (ly0 - 12.6) * f),
                     (37.4 + (lx1 - 37.4) * f, (7.4 - lift) + (ly1 - 7.4 + lift) * f)], sx, sy, 1.0)
        paint(img, inter(lb, lid), met[2])
    handle = c.mask()
    _seg(c, handle, [(21.6, 11.8 - lift * 0.4), (26.6, 11.0 - lift * 0.4)], sx, sy, 1.2)
    paint(img, inter(handle, lid), met[2])
    handle_l = c.mask()
    _seg(c, handle_l, [(21.6, 11.2 - lift * 0.4), (26.6, 10.4 - lift * 0.4)], sx, sy, 1.0)
    paint(img, inter(handle_l, lid), met[0])
    for f in (0.18, 0.46, 0.72, 0.9):
        x0 = lx0 + (lx1 - lx0) * f
        y0 = ly0 + (ly1 - ly0) * f
        ln = 4.0 + (1 - f) * 6.0 + v
        tone = D_RUST[1] if f > 0.5 else D_RUST[2]
        _drip(c, img, x0, y0 + 0.8, ln, tone, cfg["seed"] + int(x0 * 3), sx, sy)
    bottom_edge = c.mask()
    _seg(c, bottom_edge, [(10.8, 31.8), (24.0, 32.0), (37.6, 31.8)], sx, sy, 1.3)
    paint(img, bottom_edge, D_INNER[2])
    _contact(c, img, 18.8, 14.8, 5.4, 4.2, D_INNER[1], sx, sy)
    _contact(c, img, 29.0, 13.2, 4.4, 3.2, D_INNER[1], sx, sy)
    for bxx, byy, rr in ((12.4, 29.6, 2.2), (33.8, 27.0, 2.6), (16.0, 24.4, 1.6), (36.4, 20.0, 1.8)):
        _rust(c, img, bxx, byy, rr, D_RUST, cfg["seed"] + int(bxx), sx, sy)
    _rust(c, img, 31.4, 8.6, 2.0, D_RUST, cfg["seed"] + 71, sx, sy)
    for dx0, dy0, dw in ((13.4, 26.4, 5.0), (31.0, 24.0, 3.4)):
        dark = c.mask()
        _seg(c, dark, [(dx0, dy0), (dx0 + dw, dy0 + 0.8)], sx, sy, 1.0)
        paint(img, inter(dark, body), met[2])
        light = c.mask()
        _seg(c, light, [(dx0 + 0.4, dy0 - 0.9), (dx0 + dw - 0.4, dy0 - 0.1)], sx, sy, 1.0)
        paint(img, inter(light, body), met[0])
    for wcx, wcy in ((14.2, 33.4), (34.2, 33.2)):
        hub = c.mask()
        _blob(c, hub, wcx, wcy - 0.2, 1.0, 0.7, cfg["seed"] + int(wcx), sx, sy, 0.2, 6)
        paint(img, hub, D_WHEEL[0])
        axle = c.mask()
        _blob(c, axle, wcx, wcy - 0.2, 0.5, 0.4, cfg["seed"] + int(wcx) + 1, sx, sy, 0.2, 6)
        paint(img, axle, D_WHEEL[2])
    knot = c.mask()
    _blob(c, knot, 21.6, 10.8, 1.5, 1.2, cfg["seed"] + 81, sx, sy, 0.3, 6)
    paint(img, knot, bag[0])
    knot2 = c.mask()
    _blob(c, knot2, 30.8, 10.0, 1.2, 1.0, cfg["seed"] + 82, sx, sy, 0.3, 6)
    paint(img, knot2, bag[0])
    crease = c.mask()
    _seg(c, crease, [(16.2, 14.0), (18.0, 16.6), (20.8, 15.8)], sx, sy, 1.0)
    paint(img, crease, bag[2])
    crease2 = c.mask()
    _seg(c, crease2, [(26.6, 13.2), (28.4, 15.4)], sx, sy, 1.0)
    paint(img, crease2, bag[2])
    neck = c.mask()
    _poly(c, neck, [(23.0, 9.8), (23.6, 6.4), (24.8, 5.8), (25.2, 9.6)], sx, sy)
    paint(img, neck, P_GLASS[2])
    neck_l = c.mask()
    _seg(c, neck_l, [(23.6, 9.2), (24.2, 6.6)], sx, sy, 1.0)
    paint(img, neck_l, P_GLASS[0])
    _speckle(c, img, body, (met[2], D_RUST[2], met[0]), 6, cfg["seed"] + 90)
    _fly(c, img, 24.6, 5.0, cfg["seed"] + 91, sx, sy)
    _fly(c, img, 41.4, 5.4, cfg["seed"] + 92, sx, sy)
    _shadow(c, img, 24.0, 35.6, 15.0, 1.6, cfg["seed"] + 93, sx, sy)
    return img


def _tire_ring(c, cx, cy, rx, ry, seed, sx, sy):
    outer = c.mask()
    _blob(c, outer, cx, cy, rx, ry, seed, sx, sy, 0.35, 20)
    hole = c.mask()
    _blob(c, hole, cx, cy - ry * 0.18, rx * 0.5, ry * 0.56, seed + 1, sx, sy, 0.3, 14)
    return outer, hole, minus(outer, hole)


def _tires(v):
    cfg = TIRE_CFG[v]
    rub = T_RUB[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 28.0
    sy = cfg["h"] / 32.0
    n = cfg["n"]
    rx = 10.4
    ry = 3.1
    base_y = 24.8
    centers = []
    for i in range(n):
        dx = (i - (n - 1) / 2.0) * cfg["tilt"]
        centers.append((14.0 + dx, base_y - i * cfg["step"], rx, ry))

    parts = []
    outers = []
    for i, (cx, cy, rrx, rry) in enumerate(centers):
        outer, hole, ring = _tire_ring(c, cx, cy, rrx, rry, cfg["seed"] + i * 3, sx, sy)
        outers.append(outer)
        parts.append((hole, T_HOLE))
        parts.append((ring, rub))
    sil = union(*outers)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), rub[1])
    img = _clean_rot(img)

    for i, (cx, cy, rrx, rry) in enumerate(centers):
        hx = cx
        hy = cy - rry * 0.18
        inner_rim = c.mask()
        pts = []
        for j in range(15):
            a0 = math.tau * j / 15.0
            pts.append((hx + rrx * 0.52 * math.cos(a0), hy + rry * 0.58 * math.sin(a0)))
        _seg(c, inner_rim, pts, sx, sy, 1.0)
        paint(img, inner_rim, rub[2])
        edge = c.mask()
        pts = []
        for j in range(13):
            a0 = math.pi * 0.6 + j * 0.16
            pts.append((cx + rrx * 0.98 * math.cos(a0), cy + rry * 0.98 * math.sin(a0)))
        _seg(c, edge, pts, sx, sy, 1.0)
        paint(img, edge, rub[2])
        arc = c.mask()
        pts = []
        for j in range(7):
            a0 = math.pi * 1.02 + j * 0.18
            pts.append((cx + rrx * 0.9 * math.cos(a0), cy + rry * 0.9 * math.sin(a0)))
        _seg(c, arc, pts, sx, sy, 1.0)
        paint(img, arc, rub[0])
        inner_l = c.mask()
        pts = []
        for j in range(7):
            a0 = math.pi * 0.12 + j * 0.12
            pts.append((hx + rrx * 0.52 * math.cos(a0), hy + rry * 0.58 * math.sin(a0)))
        _seg(c, inner_l, pts, sx, sy, 1.0)
        paint(img, inner_l, rub[0])
        contact = c.mask()
        pts = []
        for j in range(9):
            a0 = math.pi * 0.2 + j * 0.09
            pts.append((cx + rrx * 0.96 * math.cos(a0), cy + rry * 0.96 * math.sin(a0)))
        _seg(c, contact, pts, sx, sy, 1.0)
        paint(img, contact, (16, 14, 16))
        for j in range(-2, 3):
            a0 = math.pi * 0.5 + j * 0.42
            x0 = cx + rrx * 0.84 * math.cos(a0)
            y0 = cy + rry * 0.84 * math.sin(a0)
            tick = c.mask()
            _seg(c, tick, [(x0, y0), (x0 + 0.5 * math.cos(a0), y0 + 1.1 * math.sin(a0))], sx, sy, 1.0)
            paint(img, tick, rub[2])
        _speckle(c, img, outers[i], (rub[2], T_MUD[1], rub[0]), 7, cfg["seed"] + 40 + i * 7)

    if v != 1:
        gx = centers[0][0] + 4.4
        gy = centers[0][1] - 0.6
        gash = c.mask()
        _poly(c, gash, [(gx - 2.4, gy - 1.2), (gx + 0.4, gy - 1.9), (gx + 2.8, gy + 0.6), (gx - 0.6, gy + 1.5)], sx, sy)
        paint(img, gash, (18, 16, 18))
        lip = c.mask()
        _seg(c, lip, [(gx - 2.4, gy - 1.6), (gx + 0.6, gy - 2.3), (gx + 3.0, gy + 0.2)], sx, sy, 1.0)
        paint(img, lip, rub[0])
    if v == 2:
        tb = centers[-1]
        _bone(c, img, tb[0] + 1.0, tb[1] - 0.6, 3.6, -0.5, T_BONE, cfg["seed"] + 60, sx, sy)
    if v == 1:
        tb = centers[-1]
        _bone(c, img, tb[0] - 0.8, tb[1] - 0.4, 3.0, 0.6, T_BONE, cfg["seed"] + 61, sx, sy)
    mud = c.mask()
    _blob(c, mud, 14.0, 26.4, 11.8, 1.5, cfg["seed"] + 70, sx, sy, 0.5, 16)
    paint(img, mud, T_MUD[1])
    core = c.mask()
    _blob(c, core, 13.0, 26.4, 7.2, 0.9, cfg["seed"] + 71, sx, sy, 0.4, 12)
    paint(img, core, T_MUD[2])
    _speckle(c, img, mud, (T_MUD[0], T_MUD[2]), 8, cfg["seed"] + 72)
    _fly(c, img, 23.4, 9.6, cfg["seed"] + 73, sx, sy)
    _shadow(c, img, 14.0, 27.0, 12.4, 1.3, cfg["seed"] + 74, sx, sy)
    return img


def _fence(v):
    cfg = FENCE_CFG[v]
    met = F_MET[v]
    rag = F_RAG[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 52.0
    sy = cfg["h"] / 42.0

    post_l = c.mask()
    _poly(c, post_l, [(4.8, 6.4), (8.2, 6.0), (8.6, 37.4), (5.2, 37.8)], sx, sy)
    post_r = c.mask()
    _poly(c, post_r, [(43.8, 5.8), (47.2, 5.4), (47.6, 36.6), (44.2, 37.0)], sx, sy)
    rail_t = c.mask()
    _poly(c, rail_t, [(4.6, 6.6), (47.4, 5.8), (47.4, 7.8), (4.6, 8.6)], sx, sy)
    rail_b = c.mask()
    _poly(c, rail_b, [(5.4, 33.4), (47.0, 32.6), (47.0, 34.2), (5.4, 35.0)], sx, sy)
    rx0, ry0 = cfg["rag"]
    rag_m = c.mask()
    _poly(c, rag_m, [(rx0 - 3.6, ry0 - 0.6), (rx0 + 3.0, ry0 - 0.8), (rx0 + 3.8, ry0 + 3.0),
                     (rx0 + 2.4, ry0 + 7.2), (rx0 + 3.2, ry0 + 9.4), (rx0 + 0.6, ry0 + 7.8),
                     (rx0 - 1.4, ry0 + 9.6), (rx0 - 2.6, ry0 + 6.0), (rx0 - 3.8, ry0 + 2.4)], sx, sy)
    flap = c.mask()
    _poly(c, flap, [(rx0 + 2.2, ry0 + 7.0), (rx0 + 4.6, ry0 + 10.2), (rx0 + 3.0, ry0 + 5.8)], sx, sy)

    parts = [
        (rail_t, met), (rail_b, met),
        (post_l, met), (post_r, met),
        (rag_m, rag), (flap, rag),
    ]
    sil = union(post_l, post_r, rail_t, rail_b, rag_m, flap)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), met[1])
    img = _clean_rot(img)

    mesh_region = c.mask()
    _poly(c, mesh_region, [(8.2, 8.6), (44.0, 8.0), (44.4, 32.8), (8.6, 33.4)], sx, sy)
    mesh = c.mask()
    step = 4.5
    y0, y1 = 8.4, 33.0
    hgt = y1 - y0
    slant = hgt * 0.82
    x0, x1 = 8.4, 44.0
    wid = x1 - x0
    count = int(wid // step) + int(slant // step) + 6
    for i in range(-count // 2 - 1, count // 2 + 2):
        xx = x0 + i * step
        c.line(mesh, [(xx * sx, y0 * sy), ((xx + slant) * sx, y1 * sy)], 1)
        c.line(mesh, [(xx * sx, y0 * sy), ((xx - slant) * sx, y1 * sy)], 1)
    mesh = inter(mesh, mesh_region)
    hcx, hcy, hr = cfg["hole"]
    hole = c.mask()
    _blob(c, hole, hcx, hcy, hr, hr * 0.86, cfg["seed"] + 1, sx, sy, 0.55, 14)
    mesh = minus(mesh, hole)
    paint(img, mesh, (108, 112, 120))
    mesh_l = c.mask()
    for i in range(-count // 2 - 1, count // 2 + 2):
        xx = x0 + i * step + 0.8
        c.line(mesh_l, [(xx * sx, y0 * sy), ((xx + slant) * sx, y1 * sy)], 1)
        c.line(mesh_l, [(xx * sx, y0 * sy), ((xx - slant) * sx, y1 * sy)], 1)
    mesh_l = inter(inter(mesh_l, mesh_region), mesh)
    paint(img, mesh_l, (156, 160, 166))

    for j in range(10):
        a0 = math.tau * j / 10.0 + 0.24
        px0 = hcx + hr * math.cos(a0) * 1.02
        py0 = hcy + hr * 0.86 * math.sin(a0) * 1.02
        px1 = px0 + math.cos(a0) * 2.6
        py1 = py0 + math.sin(a0) * 2.2
        bent = c.mask()
        _seg(c, bent, [(px0, py0), (px1, py1), (px1 + 0.9 * math.cos(a0 + 1.2), py1 - 0.9)], sx, sy, 1.0)
        paint(img, bent, (74, 76, 84))
        lit = c.mask()
        _seg(c, lit, [(px0, py0 - 0.4), (px1, py1 - 0.4)], sx, sy, 1.0)
        paint(img, lit, (158, 162, 168))

    if cfg["barb"]:
        wire = c.mask()
        pts = []
        for j in range(12):
            wx = 2.0 + j * 3.8
            wy = 3.6 + math.sin(j * 0.9) * 1.1
            pts.append((wx, wy))
        _seg(c, wire, pts, sx, sy, 1.0)
        paint(img, wire, (92, 88, 82))
        for j in range(2, 11, 2):
            bx = 2.0 + j * 3.8
            by = 3.6 + math.sin(j * 0.9) * 1.1
            for a0 in (0.6, 2.0, 3.6):
                barb = c.mask()
                _seg(c, barb, [(bx, by), (bx + 1.5 * math.cos(a0), by + 1.5 * math.sin(a0))], sx, sy, 1.0)
                paint(img, barb, (120, 112, 102))
        hang = c.mask()
        _seg(c, hang, [(39.6, 6.2), (41.0, 11.0), (39.8, 15.6), (40.8, 19.4)], sx, sy, 1.0)
        paint(img, hang, (92, 88, 82))
        for hy in (11.2, 15.8):
            barb = c.mask()
            _seg(c, barb, [(38.4, hy), (42.0, hy + 0.9)], sx, sy, 1.0)
            paint(img, barb, (120, 112, 102))

    tie = c.mask()
    _seg(c, tie, [(rx0 - 1.4, ry0 - 0.6), (rx0 - 0.6, ry0 + 1.6), (rx0 + 0.8, ry0 - 0.4)], sx, sy, 1.0)
    paint(img, tie, (58, 50, 44))
    fold = c.mask()
    _seg(c, fold, [(rx0 - 2.4, ry0 + 2.8), (rx0 + 0.6, ry0 + 4.6), (rx0 + 2.8, ry0 + 3.4)], sx, sy, 1.0)
    paint(img, fold, rag[2])
    fold2 = c.mask()
    _seg(c, fold2, [(rx0 - 0.8, ry0 + 6.0), (rx0 - 1.8, ry0 + 8.6)], sx, sy, 1.0)
    paint(img, fold2, rag[2])
    patch_m = c.mask()
    _poly(c, patch_m, [(rx0 + 0.6, ry0 + 1.0), (rx0 + 2.6, ry0 + 1.4), (rx0 + 2.4, ry0 + 4.2), (rx0 + 0.4, ry0 + 3.8)], sx, sy)
    paint(img, inter(patch_m, union(rag_m, flap)), rag[0])
    for px0, py0 in ((6.4, 35.0), (45.4, 34.4), (6.4, 8.0), (45.6, 7.0)):
        _rust(c, img, px0, py0, 1.9, D_RUST, cfg["seed"] + int(px0), sx, sy)
    joint = c.mask()
    for jx in (6.6, 45.4):
        _blob(c, joint, jx, 7.2, 0.9, 0.9, cfg["seed"] + int(jx), sx, sy, 0.2, 6)
    paint(img, joint, met[2])
    _speckle(c, img, sil, (met[2], D_RUST[2], met[0]), 10, cfg["seed"] + 91)
    _puddle(c, img, 26.0, 36.4, 20.0, 1.6, cfg["seed"] + 92, sx, sy)
    _shadow(c, img, 26.0, 36.6, 23.0, 1.8, cfg["seed"] + 93, sx, sy)
    return img


def _trash_bag(c, cx, cy, rrx, rry, seed, sx, sy):
    body = c.mask()
    _blob(c, body, cx, cy, rrx, rry, seed, sx, sy, 0.8, 18)
    ear_l = c.mask()
    _poly(c, ear_l, [(cx - rrx * 0.46, cy - rry * 0.70), (cx - rrx * 0.74, cy - rry * 1.12),
                     (cx - rrx * 0.08, cy - rry * 0.86)], sx, sy)
    ear_r = c.mask()
    _poly(c, ear_r, [(cx + rrx * 0.44, cy - rry * 0.72), (cx + rrx * 0.72, cy - rry * 1.16),
                     (cx + rrx * 0.06, cy - rry * 0.88)], sx, sy)
    return body, ear_l, ear_r


def _trash_pile(v):
    cfg = TRASH_CFG[v]
    bag = P_BAG[v]
    bag_b = P_BAG[(v + 1) % 3]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 48.0
    sy = cfg["h"] / 42.0

    parts = []
    masks = []
    for i, (bx, by, brx, bry) in enumerate(cfg["boxes"]):
        box = c.mask()
        _poly(c, box, [(bx - brx / 2, by + bry / 2), (bx + brx / 2, by + bry / 2),
                       (bx + brx / 2 + 1.0, by - bry / 2), (bx - brx / 2 + 1.0, by - bry / 2)], sx, sy)
        top = c.mask()
        _poly(c, top, [(bx - brx / 2 + 1.0, by - bry / 2), (bx + brx / 2 + 1.0, by - bry / 2),
                       (bx + brx / 2 - 1.2, by - bry / 2 - 2.6), (bx - brx / 2 - 0.6, by - bry / 2 - 2.2)], sx, sy)
        parts.append((box, P_BOX))
        parts.append((top, P_BOX))
        masks.append(box)
        masks.append(top)
    bag_index = len(cfg["boxes"]) * 2
    ears = []
    for i, (bx, by, brx, bry) in enumerate(cfg["bags"]):
        body, ear_l, ear_r = _trash_bag(c, bx, by, brx, bry, cfg["seed"] + i * 5, sx, sy)
        tone = bag if i % 2 == 0 else bag_b
        parts.append((body, tone))
        parts.append((ear_l, tone))
        parts.append((ear_r, tone))
        masks.append(body)
        masks.append(ear_l)
        masks.append(ear_r)
        ears.append((ear_l, ear_r, tone))
    rag_index = bag_index + len(cfg["bags"]) * 3
    for i, (rx0, ry0, rrx, rry) in enumerate(cfg["rags"]):
        rag = c.mask()
        _blob(c, rag, rx0, ry0, rrx, rry, cfg["seed"] + 30 + i, sx, sy, 0.8, 14)
        parts.append((rag, P_RAG))
        masks.append(rag)
    for i, (bx, by) in enumerate(cfg["bottles"]):
        glass = c.mask()
        _poly(c, glass, [(bx - 1.1, by + 4.0), (bx + 1.1, by + 4.0), (bx + 1.2, by - 1.4),
                         (bx + 0.4, by - 2.2), (bx + 0.4, by - 4.0), (bx - 0.4, by - 4.0),
                         (bx - 0.4, by - 2.2), (bx - 1.2, by - 1.4)], sx, sy)
        parts.append((glass, P_GLASS))
        masks.append(glass)
    sil = union(*masks)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), bag[1])
    img = _clean_rot(img)
    for ear_l, ear_r, tone in ears:
        paint(img, ear_l, tone[1])
        paint(img, ear_r, tone[1])

    for i, (bx, by, brx, bry) in enumerate(cfg["bags"]):
        tone = bag if i % 2 == 0 else bag_b
        shade = c.mask()
        pts = []
        for j in range(9):
            a0 = math.pi * 0.15 + j * 0.09
            pts.append((bx + brx * 0.97 * math.cos(a0), by + bry * 0.97 * math.sin(a0)))
        _seg(c, shade, pts, sx, sy, 1.0)
        paint(img, shade, (46, 40, 34))
        top_l = c.mask()
        pts = []
        for j in range(7):
            a0 = math.pi * 1.05 + j * 0.15
            pts.append((bx + brx * 0.88 * math.cos(a0), by + bry * 0.88 * math.sin(a0)))
        _seg(c, top_l, pts, sx, sy, 1.0)
        paint(img, top_l, tone[0])
        crease = c.mask()
        _seg(c, crease, [(bx - brx * 0.55, by - bry * 0.1), (bx - brx * 0.1, by + bry * 0.25),
                         (bx + brx * 0.5, by + bry * 0.15)], sx, sy, 1.0)
        paint(img, crease, tone[2])
        crease2 = c.mask()
        _seg(c, crease2, [(bx - brx * 0.2, by - bry * 0.6), (bx + brx * 0.1, by - bry * 0.1)], sx, sy, 1.0)
        paint(img, crease2, (bag if i % 2 == 0 else bag_b)[2])
        knot = c.mask()
        _blob(c, knot, bx + brx * 0.28, by - bry * 1.05, 1.2, 0.9, cfg["seed"] + 60 + i, sx, sy, 0.3, 6)
        paint(img, knot, (bag if i % 2 == 0 else bag_b)[0])
        _speckle(c, img, masks[bag_index + i * 3], (bag[2], P_MUD[1], bag[0]), 5, cfg["seed"] + 80 + i)
    for i, (bx, by, brx, bry) in enumerate(cfg["boxes"]):
        tape = c.mask()
        _seg(c, tape, [(bx - brx * 0.4, by + bry * 0.5), (bx - brx * 0.3, by - bry * 0.5)], sx, sy, 1.2)
        paint(img, inter(tape, masks[i * 2]), (212, 190, 150))
        hole = c.mask()
        _blob(c, hole, bx + brx * 0.2, by + bry * 0.1, 1.4, 1.0, cfg["seed"] + 70 + i, sx, sy, 0.4, 6)
        paint(img, hole, P_BOX[2])
        flap = c.mask()
        _poly(c, flap, [(bx - brx * 0.5, by - bry * 0.5), (bx - brx * 0.1, by - bry * 0.7),
                        (bx + brx * 0.05, by - bry * 1.1), (bx - brx * 0.42, by - bry * 0.9)], sx, sy)
        paint(img, flap, P_BOX[1])
        edge = c.mask()
        _seg(c, edge, [(bx - brx * 0.5 + 1.0, by - bry * 0.5), (bx + brx * 0.5 + 1.0, by - bry * 0.5)], sx, sy, 1.0)
        paint(img, edge, P_BOX[2])
    for i, (rx0, ry0, rrx, rry) in enumerate(cfg["rags"]):
        stitch = c.mask()
        _seg(c, stitch, [(rx0 - rrx * 0.7, ry0 - 0.4), (rx0 + rrx * 0.6, ry0 + 0.2)], sx, sy, 1.0)
        paint(img, stitch, P_RAG[2])
        _speckle(c, img, masks[rag_index + i], (P_RAG[2], P_MUD[1]), 4, cfg["seed"] + 90 + i)
    for i, (bx, by) in enumerate(cfg["bottles"]):
        lit = c.mask()
        _seg(c, lit, [(bx - 0.5, by + 3.2), (bx + 0.2, by - 0.4)], sx, sy, 1.0)
        paint(img, lit, P_GLASS[0])
        cap = c.mask()
        _blob(c, cap, bx, by - 3.8, 0.7, 0.5, cfg["seed"] + 100 + i, sx, sy, 0.2, 6)
        paint(img, cap, (168, 142, 92))
    blood = c.mask()
    _blob(c, blood, cfg["w"] * 0.34, cfg["h"] * 0.58, 2.4, 1.5, cfg["seed"] + 105, sx, sy, 0.6, 12)
    paint(img, inter(blood, sil), P_BLOOD[1])
    blood2 = c.mask()
    _blob(c, blood2, cfg["w"] * 0.34 - 0.4, cfg["h"] * 0.58 + 0.2, 1.2, 0.8, cfg["seed"] + 106, sx, sy, 0.4, 10)
    paint(img, inter(blood2, sil), P_BLOOD[2])
    _drip(c, img, cfg["w"] * 0.34, cfg["h"] * 0.58 + 1.2, 3.0, P_BLOOD[2], cfg["seed"] + 107, sx, sy)
    _puddle(c, img, 24.0, 36.4, 15.0, 1.6, cfg["seed"] + 110, sx, sy)
    for fx0, fy0 in cfg["flies"]:
        _fly(c, img, fx0, fy0, cfg["seed"] + int(fx0 * 3), sx, sy)
    _shadow(c, img, 24.0, 37.0, 17.0, 1.8, cfg["seed"] + 120, sx, sy)
    return img


def _toilet(v):
    cfg = TOILET_CFG[v]
    por = W_POR[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 26.0
    sy = cfg["h"] / 32.0
    tilt = cfg["lid"]

    base = c.mask()
    _poly(c, base, [(9.4, 22.8), (16.6, 22.8), (18.4, 29.4), (7.8, 29.4)], sx, sy)
    lid = c.mask()
    _blob(c, lid, 13.0 + tilt, 8.6, 6.6, 5.6, cfg["seed"], sx, sy, 0.5, 18)
    hinge = c.mask()
    _poly(c, hinge, [(7.8, 13.2), (18.4, 13.2), (18.0, 14.8), (8.2, 14.8)], sx, sy)
    bowl = c.mask()
    _blob(c, bowl, 13.0, 19.4, 10.2, 6.8, cfg["seed"] + 1, sx, sy, 0.4, 20)
    hole = c.mask()
    _blob(c, hole, 13.0, 19.6, 6.2, 4.2, cfg["seed"] + 2, sx, sy, 0.35, 16)
    filth = c.mask()
    _blob(c, filth, 12.4, 19.8, 3.6, 2.0, cfg["seed"] + 3, sx, sy, 0.6, 14)
    lump = c.mask()
    _blob(c, lump, 14.0, 19.2, 1.4, 0.9, cfg["seed"] + 4, sx, sy, 0.5, 10)

    parts = [
        (base, por),
        (lid, por),
        (hinge, por),
        (hole, W_FILTH),
        (filth, W_FILTH),
        (lump, W_FILTH),
        (minus(bowl, hole), por),
    ]
    sil = union(base, lid, hinge, bowl)
    eye_specs = []
    for ex, ey, er, pu, pdx, pdy in cfg["eyes"]:
        eye_specs.append((ex * sx, ey * sy, er * (sx + sy) * 0.5, pu, pdx, pdy))
    img = render(c, sil, parts, RIM, eye_specs, [], random.Random(cfg["seed"]), por[1])
    img = _clean_rot(img)

    lid_edge = c.mask()
    pts = []
    for j in range(9):
        a0 = math.pi * 0.12 + j * 0.09
        pts.append((13.0 + tilt + 6.6 * math.cos(a0), 8.6 + 5.6 * math.sin(a0)))
    _seg(c, lid_edge, pts, sx, sy, 1.1)
    paint(img, lid_edge, por[2])
    hinge_l = c.mask()
    _seg(c, hinge_l, [(8.0, 15.0), (13.0, 15.4), (18.2, 15.0)], sx, sy, 1.0)
    paint(img, hinge_l, por[0])

    seat = c.mask()
    pts = []
    for j in range(17):
        a0 = math.tau * j / 17.0
        pts.append((13.0 + 6.4 * math.cos(a0), 19.6 + 4.4 * math.sin(a0)))
    _seg(c, seat, pts, sx, sy, 1.0)
    paint(img, seat, por[2])
    seat_l = c.mask()
    pts = []
    for j in range(9):
        a0 = math.pi * 1.05 + j * 0.16
        pts.append((13.0 + 6.6 * math.cos(a0), 19.6 + 4.5 * math.sin(a0)))
    _seg(c, seat_l, pts, sx, sy, 1.0)
    paint(img, seat_l, por[0])
    outer = c.mask()
    pts = []
    for j in range(9):
        a0 = math.pi * 1.1 + j * 0.16
        pts.append((13.0 + 10.2 * math.cos(a0), 19.4 + 6.8 * math.sin(a0)))
    _seg(c, outer, pts, sx, sy, 1.0)
    paint(img, outer, por[2])

    for a0 in (0.15, 0.55, 1.05):
        ex = 13.0 + 9.0 * math.cos(math.pi + a0)
        ey = 19.4 + 5.8 * math.sin(math.pi + a0)
        _drip(c, img, ex, ey, 2.6, por[2], cfg["seed"] + int(ex * 5), sx, sy)
    crack = c.mask()
    _seg(c, crack, [(17.4, 10.4), (16.6, 12.0), (17.2, 13.4)], sx, sy, 1.0)
    paint(img, crack, por[2])
    chip = c.mask()
    _poly(c, chip, [(19.6, 20.6), (21.2, 20.0), (20.8, 22.0)], sx, sy)
    paint(img, chip, por[2])
    _rust(c, img, 7.4, 18.8, 1.2, W_RUST, cfg["seed"] + 20, sx, sy)
    _rust(c, img, 11.2, 26.6, 1.0, W_RUST, cfg["seed"] + 21, sx, sy)
    smear = c.mask()
    _seg(c, smear, [(7.4, 23.0), (9.2, 24.2), (8.4, 26.2)], sx, sy, 1.2)
    paint(img, smear, (122, 82, 38))
    bubble = c.mask()
    _blob(c, bubble, 11.0, 20.2, 1.0, 0.7, cfg["seed"] + 30, sx, sy, 0.3, 6)
    paint(img, bubble, (168, 130, 78))
    bubble2 = c.mask()
    _blob(c, bubble2, 14.6, 20.8, 0.7, 0.5, cfg["seed"] + 31, sx, sy, 0.3, 6)
    paint(img, bubble2, (196, 160, 104))
    _bone(c, img, 15.4, 19.4, 1.6, 0.5, T_BONE, cfg["seed"] + 32, sx, sy)
    _speckle(c, img, sil, (por[2], W_RUST[2], por[0]), 5, cfg["seed"] + 40)
    _puddle(c, img, 13.0, 29.0, 7.4, 1.2, cfg["seed"] + 45, sx, sy)
    _fly(c, img, 21.6, 12.4, cfg["seed"] + 60, sx, sy)
    _fly(c, img, 4.4, 14.4, cfg["seed"] + 61, sx, sy)
    _shadow(c, img, 13.0, 29.2, 9.0, 1.3, cfg["seed"] + 70, sx, sy)
    return img


def _gravestone(v):
    cfg = GRAVE_CFG[v]
    stone = G_STONE[v]
    c = KCanvas(cfg["w"], cfg["h"], K)
    sx = cfg["w"] / 22.0
    sy = cfg["h"] / 32.0
    lean = cfg["lean"]

    shape = cfg["shape"]
    slab = c.mask()
    if shape == 0:
        _poly(c, slab, [(5.0, 29.0), (5.4, 12.6 + lean), (7.4, 8.2 + lean), (11.0, 6.4 + lean),
                        (14.6, 8.2 + lean), (16.6, 12.6 + lean), (17.0, 29.0)], sx, sy)
    elif shape == 1:
        _poly(c, slab, [(8.8, 29.0), (9.0, 8.4 + lean), (11.0, 4.2 + lean), (13.0, 8.4 + lean),
                        (13.2, 12.6), (17.4, 12.8), (17.6, 15.2), (13.2, 15.0), (13.2, 29.0)], sx, sy)
        arm = c.mask()
        _poly(c, arm, [(4.4, 12.8), (8.8, 12.6), (8.8, 15.2), (4.6, 15.4)], sx, sy)
        slab = union(slab, arm)
    else:
        _poly(c, slab, [(4.8, 29.0), (5.2, 15.4), (7.6, 13.2), (9.6, 16.0 + lean * 0.4),
                        (12.4, 11.0 + lean), (15.2, 14.4 + lean), (17.0, 12.8), (17.4, 29.0)], sx, sy)
    mound = c.mask()
    _blob(c, mound, 11.0, 27.4, 7.6, 1.6, cfg["seed"], sx, sy, 0.7, 18)
    lump_l = c.mask()
    _blob(c, lump_l, 5.6, 26.8, 2.2, 1.4, cfg["seed"] + 1, sx, sy, 0.6, 10)
    lump_r = c.mask()
    _blob(c, lump_r, 16.6, 27.2, 2.4, 1.4, cfg["seed"] + 2, sx, sy, 0.6, 10)

    parts = [
        (mound, G_EARTH), (lump_l, G_EARTH), (lump_r, G_EARTH),
        (slab, stone),
    ]
    sil = union(slab, mound, lump_l, lump_r)
    img = render(c, sil, parts, RIM, [], [], random.Random(cfg["seed"]), stone[1])
    img = _clean_rot(img)

    crack = c.mask()
    _seg(c, crack, [(11.8, 16.0), (12.8, 19.4), (12.2, 22.2), (13.4, 25.0)], sx, sy, 1.0)
    paint(img, inter(crack, slab), stone[2])
    crack2 = c.mask()
    _seg(c, crack2, [(7.4, 20.0), (9.0, 21.4), (9.4, 23.6)], sx, sy, 1.0)
    paint(img, inter(crack2, slab), stone[2])
    chip = c.mask()
    _poly(c, chip, [(15.6, 9.6 + lean), (17.2, 9.8 + lean), (16.8, 11.8 + lean)], sx, sy)
    paint(img, inter(chip, slab), stone[2])
    edge = c.mask()
    _seg(c, edge, [(6.4, 11.8 + lean), (11.0, 9.0 + lean), (15.6, 11.8 + lean)], sx, sy, 1.0)
    paint(img, inter(edge, slab), stone[0])
    plinth = c.mask()
    _seg(c, plinth, [(4.4, 27.0), (11.0, 26.6), (17.6, 27.0)], sx, sy, 1.0)
    paint(img, inter(plinth, slab), stone[2])
    _rust(c, img, 6.2, 26.4, 1.4, G_RUST, cfg["seed"] + 10, sx, sy)
    _rust(c, img, 16.2, 24.6, 1.2, G_RUST, cfg["seed"] + 11, sx, sy)
    moss = c.mask()
    _blob(c, moss, 4.8, 26.6, 3.0, 1.3, cfg["seed"] + 20, sx, sy, 0.6, 10)
    paint(img, moss, G_MOSS[1])
    moss2 = c.mask()
    _blob(c, moss2, 17.0, 26.2, 2.4, 1.1, cfg["seed"] + 21, sx, sy, 0.6, 10)
    paint(img, moss2, G_MOSS[1])

    for i, (fx0, fy0, tx, ty) in enumerate(((6.6, 27.0, 5.2, 22.6), (8.6, 26.6, 8.0, 20.8))):
        stem = c.mask()
        _seg(c, stem, [(fx0, fy0), ((fx0 + tx) * 0.5 + 0.4, (fy0 + ty) * 0.5), (tx, ty)], sx, sy, 1.0)
        paint(img, stem, D_RUST[2])
        head = c.mask()
        _blob(c, head, tx, ty, 1.3, 1.2, cfg["seed"] + 28 + i, sx, sy, 0.3, 8)
        paint(img, head, G_FLOWER[2])
        for j in range(4):
            a0 = math.tau * j / 4.0 + i
            petal = c.mask()
            _blob(c, petal, tx + 0.6 * math.cos(a0), ty + 0.6 * math.sin(a0), 0.55, 0.55,
                  cfg["seed"] + 30 + i * 5 + j, sx, sy, 0.25, 6)
            paint(img, petal, G_FLOWER[1])
        heart = c.mask()
        _blob(c, heart, tx, ty, 0.4, 0.4, cfg["seed"] + 50 + i, sx, sy, 0.2, 6)
        paint(img, heart, G_FLOWER[2])
    _speckle(c, img, sil, (stone[2], G_MOSS[1], D_RUST[2], G_EARTH[2]), 10, cfg["seed"] + 60)
    _bone(c, img, 18.8, 26.2, 1.3, 2.2, T_BONE, cfg["seed"] + 70, sx, sy)
    return img


PROPS = {
    "dumpster": {"draw": _dumpster, "variants": 3, "world_ws": [34.0, 46.0, 64.0]},
    "tires": {"draw": _tires, "variants": 3, "world_ws": [20.0, 28.0, 40.0]},
    "fence": {"draw": _fence, "variants": 3, "world_ws": [40.0, 58.0, 84.0]},
    "trash_pile": {"draw": _trash_pile, "variants": 3, "world_ws": [26.0, 42.0, 66.0]},
    "toilet": {"draw": _toilet, "variants": 3, "world_ws": [11.0, 14.0, 18.0]},
    "gravestone": {"draw": _gravestone, "variants": 3, "world_ws": [13.0, 17.0, 23.0]},
}
