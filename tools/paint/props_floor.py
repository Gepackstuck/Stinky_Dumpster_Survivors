"""Плоские декорации пола: трещины, латки, люки, лужи, разметка, следы шин, масло,
засохшая кровь, подпалины, решётки ливнёвки, щебень, кости, мел и ржавые потёки."""
import math
import os
import random
import sys

import numpy
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import blob, dilate4, dither, inter, minus, noise, paint, union
from layers import KCanvas, ramp3

K = 4.0 / 3.0
PAD = 6.0
EDGE = (62, 58, 60)

ASPHALT = ramp3((132, 128, 122), (94, 92, 90), (58, 56, 58))
CRACK_LIP = (
    ramp3((140, 134, 124), (104, 99, 92), (70, 66, 64)),
    ramp3((132, 126, 116), (98, 93, 86), (66, 62, 60)),
    ramp3((144, 132, 116), (108, 96, 82), (72, 62, 56)),
    ramp3((128, 132, 130), (94, 98, 98), (62, 66, 68)),
)
CRACK_DARK = ramp3((58, 54, 56), (34, 32, 34), (18, 18, 20))
PATCH = (
    ramp3((146, 142, 132), (112, 108, 100), (72, 70, 66)),
    ramp3((112, 110, 106), (86, 84, 82), (54, 53, 54)),
    ramp3((154, 148, 136), (118, 112, 102), (76, 72, 66)),
    ramp3((122, 118, 112), (94, 90, 86), (58, 56, 54)),
)
IRON = (
    ramp3((160, 158, 150), (116, 114, 108), (70, 68, 68)),
    ramp3((152, 138, 122), (110, 96, 82), (64, 56, 50)),
    ramp3((138, 144, 148), (98, 104, 108), (58, 62, 66)),
    ramp3((146, 142, 134), (104, 100, 94), (62, 60, 58)),
)
RUST = (
    ramp3((170, 116, 76), (118, 76, 46), (68, 42, 24)),
    ramp3((158, 108, 72), (108, 72, 42), (62, 40, 22)),
    ramp3((178, 124, 84), (126, 84, 50), (72, 46, 26)),
    ramp3((150, 106, 78), (104, 72, 46), (60, 42, 26)),
)
WATER = (
    ramp3((128, 132, 124), (88, 94, 88), (48, 52, 52)),
    ramp3((124, 118, 126), (86, 82, 94), (46, 46, 54)),
    ramp3((138, 128, 112), (96, 88, 76), (50, 46, 42)),
    ramp3((118, 130, 128), (82, 92, 92), (44, 50, 52)),
)
SHEEN = ((126, 132, 122), (120, 112, 122), (134, 124, 104), (116, 130, 126))
PAINT = (
    ramp3((216, 212, 196), (176, 172, 154), (124, 120, 104)),
    ramp3((204, 196, 176), (162, 154, 134), (112, 106, 90)),
    ramp3((212, 208, 196), (168, 164, 150), (116, 112, 100)),
    ramp3((198, 192, 176), (154, 148, 132), (104, 98, 84)),
)
TIRE = (
    ramp3((84, 80, 82), (56, 54, 56), (30, 29, 31)),
    ramp3((76, 74, 76), (50, 48, 50), (26, 26, 28)),
    ramp3((90, 84, 80), (60, 56, 54), (32, 30, 30)),
    ramp3((80, 78, 80), (52, 50, 52), (28, 27, 29)),
)
OIL = (
    ramp3((84, 78, 70), (54, 50, 46), (28, 27, 27)),
    ramp3((72, 72, 74), (46, 46, 50), (24, 24, 28)),
    ramp3((88, 80, 68), (58, 52, 44), (30, 28, 26)),
    ramp3((76, 74, 70), (50, 48, 46), (26, 26, 26)),
)
BLOOD = (
    ramp3((148, 88, 76), (104, 54, 46), (60, 30, 26)),
    ramp3((138, 82, 74), (96, 50, 44), (54, 28, 26)),
    ramp3((156, 96, 78), (110, 60, 46), (64, 34, 26)),
    ramp3((128, 78, 72), (88, 48, 44), (50, 26, 24)),
)
CHAR = (
    ramp3((78, 72, 68), (52, 48, 46), (28, 27, 28)),
    ramp3((84, 76, 70), (56, 50, 46), (30, 28, 28)),
    ramp3((72, 70, 70), (48, 46, 48), (26, 26, 28)),
    ramp3((88, 80, 72), (58, 52, 46), (32, 28, 28)),
)
ASH = ramp3((142, 138, 132), (104, 100, 96), (62, 60, 60))
COAL = ramp3((152, 110, 92), (108, 66, 56), (62, 38, 34))
MUCK = ramp3((116, 100, 68), (82, 68, 44), (44, 36, 24))
STONE = (
    ramp3((176, 170, 156), (132, 126, 114), (82, 78, 72)),
    ramp3((168, 156, 138), (124, 112, 96), (76, 66, 58)),
    ramp3((160, 162, 158), (116, 120, 116), (70, 74, 72)),
    ramp3((182, 174, 160), (138, 130, 116), (86, 80, 72)),
)
GLASS = ramp3((214, 212, 200), (170, 170, 162), (116, 118, 116))
BONE = (
    ramp3((226, 220, 202), (180, 172, 150), (120, 112, 94)),
    ramp3((218, 210, 190), (170, 162, 140), (112, 104, 88)),
    ramp3((232, 226, 210), (188, 180, 158), (126, 118, 100)),
    ramp3((212, 206, 190), (164, 158, 138), (108, 102, 88)),
)
GRIME = ramp3((112, 104, 88), (80, 74, 62), (46, 42, 36))
CHALK = (
    ramp3((232, 228, 210), (196, 190, 172), (140, 134, 118)),
    ramp3((224, 216, 198), (186, 178, 158), (132, 124, 108)),
    ramp3((236, 230, 214), (200, 194, 176), (144, 138, 122)),
    ramp3((228, 220, 202), (190, 182, 162), (136, 128, 112)),
)

CRACK_WS = (30.0, 44.0, 62.0, 90.0)
PATCH_WS = (26.0, 38.0, 52.0, 70.0)
MANHOLE_WS = (18.0, 20.0, 24.0, 28.0)
PUDDLE_WS = (20.0, 32.0, 48.0, 70.0)
STRIPE_WS = (26.0, 40.0, 60.0, 90.0)
TIRE_WS = (30.0, 44.0, 64.0, 90.0)
OIL_WS = (14.0, 22.0, 32.0, 46.0)
BLOOD_WS = (18.0, 28.0, 42.0, 62.0)
SCORCH_WS = (16.0, 24.0, 34.0, 48.0)
GRATE_WS = (14.0, 18.0, 22.0, 28.0)
PEBBLE_WS = (14.0, 22.0, 34.0, 50.0)
BONES_WS = (14.0, 22.0, 32.0, 46.0)
CHALK_WS = (22.0, 32.0, 44.0, 60.0)
RUST_WS = (14.0, 20.0, 30.0, 44.0)


class FlatCanvas(KCanvas):
    def __init__(self, w, h, k):
        self.pad = PAD
        self.dw = w
        self.dh = h
        KCanvas.__init__(self, w + PAD * 2.0, h + PAD * 2.0, k)

    def blob(self, m, cx, cy, rx, ry, seed, jitter=0.8, n=16):
        KCanvas.blob(self, m, cx + self.pad, cy + self.pad, rx, ry, seed, jitter, n)

    def rect(self, m, x0, y0, x1, y1):
        KCanvas.rect(self, m, x0 + self.pad, y0 + self.pad, x1 + self.pad, y1 + self.pad)

    def poly(self, m, pts):
        KCanvas.poly(self, m, [(x + self.pad, y + self.pad) for x, y in pts])

    def line(self, m, pts, width=1):
        KCanvas.line(self, m, [(x + self.pad, y + self.pad) for x, y in pts], width)

    def px(self, x, y, color):
        KCanvas.px(self, x + self.pad, y + self.pad, color)


def _blob(c, x, y, rx, ry, seed, jit=0.7, n=18):
    m = c.mask()
    c.blob(m, x, y, rx, ry, seed, jit, n)
    return m


def _erode(mask):
    a = numpy.array(mask) > 0
    e = a.copy()
    e[1:] &= a[:-1]
    e[:-1] &= a[1:]
    e[:, 1:] &= a[:, :-1]
    e[:, :-1] &= a[:, 1:]
    return Image.fromarray((e * 255).astype("uint8"), "L")


def _inner_edge(mask):
    return minus(mask, _erode(mask))


def _eat(c, mask, seed, count, r0, r1):
    rng = random.Random(seed)
    pts = numpy.argwhere(numpy.array(mask) > 0)
    out = mask
    if len(pts) == 0:
        return out
    for _ in range(count):
        y, x = pts[rng.randrange(len(pts))]
        r = rng.uniform(r0, r1) * c.k
        hole = c.mask()
        blob(hole, x, y, r, r * rng.uniform(0.6, 1.0),
             random.Random(seed + int(x) * 7 + int(y) * 13), 0.9, 12)
        out = minus(out, hole)
    return out


def _quad(c, cx, cy, hw, hh, seed, amp=0.6, rot=0.0):
    rng = random.Random(seed)
    corners = ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))
    ca, sa = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(4):
        x0, y0 = corners[i]
        x1, y1 = corners[(i + 1) % 4]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 2.0))
        for s in range(steps):
            t = s / float(steps)
            lx = x0 + (x1 - x0) * t + rng.uniform(-amp, amp)
            ly = y0 + (y1 - y0) * t + rng.uniform(-amp, amp)
            pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    m = c.mask()
    c.poly(m, pts)
    return m


def _curve(x0, y0, x1, y1, bend, steps):
    mx = (x0 + x1) * 0.5 - (y1 - y0) * bend
    my = (y0 + y1) * 0.5 + (x1 - x0) * bend
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        u = 1.0 - t
        pts.append((u * u * x0 + 2 * u * t * mx + t * t * x1,
                    u * u * y0 + 2 * u * t * my + t * t * y1))
    return pts


def _offset(path, off):
    out = []
    n = len(path)
    for i in range(n):
        x0, y0 = path[max(0, i - 1)]
        x1, y1 = path[min(n - 1, i + 1)]
        ln = math.hypot(x1 - x0, y1 - y0) or 1.0
        out.append((path[i][0] - (y1 - y0) / ln * off, path[i][1] + (x1 - x0) / ln * off))
    return out


def _flat(c, img, mask, ramp, seed, edge=EDGE, grain=(), lights=3, darks=3):
    paint(img, mask, ramp[1])
    rng = random.Random(seed)
    pts = numpy.argwhere(numpy.array(mask) > 0)
    if len(pts) == 0:
        return
    for i in range(lights):
        y, x = pts[rng.randrange(len(pts))]
        r = (0.9 + rng.random() * 1.5) * c.k
        spot = c.mask()
        blob(spot, x, y, r, r * (0.6 + rng.random() * 0.5),
             random.Random(seed + 17 + i * 31), 0.8, 14)
        paint(img, inter(spot, mask), ramp[0])
    for i in range(darks):
        y, x = pts[rng.randrange(len(pts))]
        r = (1.0 + rng.random() * 1.8) * c.k
        spot = c.mask()
        blob(spot, x, y, r, r * (0.6 + rng.random() * 0.5),
             random.Random(seed + 71 + i * 23), 0.8, 14)
        dither(img, inter(spot, mask), ramp[2], "dots")
    paint(img, _inner_edge(mask), edge)
    if grain:
        noise(img, mask, grain, 7, rng)


def _branch(c, m, rng, x, y, ang, ln, w, depth):
    steps = max(4, int(ln / max(w * 2.0, 2.0)))
    lx0 = c.dw * 0.06
    lx1 = c.dw * 0.94
    ly0 = c.dh * 0.06
    ly1 = c.dh * 0.94
    pts = [(x, y)]
    for _ in range(steps):
        ang += rng.uniform(-0.46, 0.46)
        x = min(max(x + math.cos(ang) * ln / steps, lx0), lx1)
        y = min(max(y + math.sin(ang) * ln / steps, ly0), ly1)
        pts.append((x, y))
    c.line(m, pts, w)
    if depth > 0:
        for _ in range(rng.randint(1, 2)):
            i = rng.randrange(max(1, steps // 3), steps)
            bx, by = pts[i]
            _branch(c, m, rng, bx, by,
                    ang + rng.choice((-1.0, 1.0)) * rng.uniform(0.55, 1.05),
                    ln * rng.uniform(0.26, 0.48), max(1.0, w * 0.7), depth - 1)


def _crack(v):
    W = CRACK_WS[v] * 1.55
    H = W * (0.68, 0.74, 0.62, 0.56)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    lip = CRACK_LIP[v]
    rng = random.Random(1310 + v * 41)
    w = max(1.6, W * (0.032, 0.028, 0.034, 0.026)[v])
    main = c.mask()
    hubx = W * (0.34, 0.46, 0.40, 0.52)[v]
    huby = H * (0.52, 0.46, 0.58, 0.50)[v]
    base = (0.15, 2.1, -1.4, 0.4)[v]
    for i in range(2 + v % 2):
        ang = base + i * 2.15 + rng.uniform(-0.25, 0.25)
        ln = W * rng.uniform(0.34, 0.50)
        _branch(c, main, rng, hubx, huby, ang, ln, w, 2 + (v + i) % 2)
    bpts = numpy.argwhere(numpy.array(main) > 0)
    for i in range(2):
        y, x = bpts[rng.randrange(len(bpts))]
        _branch(c, main, rng, x / c.k - c.pad, y / c.k - c.pad,
                rng.uniform(0, math.tau), W * 0.13, max(1.0, w * 0.55), 1)
    bulge = c.mask()
    for i in range(3 + v // 2):
        y, x = bpts[rng.randrange(len(bpts))]
        r = rng.uniform(2.6, 4.6) * c.k
        blob(bulge, x, y, r, r * 0.78, random.Random(1400 + v * 7 + i), 0.7, 18)
    paint(img, bulge, lip[1])
    for i in range(2):
        d = _blob(c, W * rng.uniform(0.2, 0.8), H * rng.uniform(0.2, 0.8),
                  W * 0.018, W * 0.014, 1410 + v * 5 + i, 0.9, 10)
        dither(img, d, lip[2], "dots")
    rim = minus(dilate4(main), main)
    paint(img, rim, lip[2])
    dither(img, rim, lip[1], "dots")
    paint(img, main, CRACK_DARK[1])
    inner = minus(main, _erode(main))
    paint(img, inner, CRACK_DARK[2])
    spall = c.mask()
    for i in range(5):
        y, x = bpts[rng.randrange(len(bpts))]
        sx = x / c.k + rng.uniform(-4.0, 4.0)
        sy = y / c.k + rng.uniform(-4.0, 4.0)
        sr = W * rng_pt(1422 + v * 9 + i, 0.006, 0.013)
        spall = union(spall, _blob(c, sx, sy, sr, sr * 0.8, 1423 + v * 9 + i, 0.7, 8))
    dither(img, spall, lip[1], "dots")
    noise(img, union(bulge, rim), (lip[2], CRACK_DARK[2], lip[0]), 20, rng)
    return img


def _patch(v):
    W = PATCH_WS[v] * 1.55
    H = W * (0.62, 0.70, 0.58, 0.66)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = PATCH[v]
    rot = (-0.10, 0.16, -0.26, 0.07)[v]
    m = _quad(c, W * 0.50, H * 0.50, W * 0.44, H * 0.40, 1500 + v, amp=W * 0.010, rot=rot)
    m = _eat(c, m, 1510 + v, 5, W * 0.018, W * 0.040)
    _flat(c, img, m, ramp, 1520 + v, edge=ramp[2], grain=(ramp[2], EDGE), lights=4, darks=4)
    seam = _inner_edge(m)
    paint(img, seam, ramp[2])
    seam2 = _inner_edge(_erode(m))
    paint(img, seam2, ramp[0])
    dither(img, seam2, ramp[1], "checker")
    for i in range(2):
        pts = _curve(W * rng_pt(1540 + v * 3 + i, 0.25, 0.55), H * rng_pt(1541 + v * 3 + i, 0.30, 0.70),
                     W * rng_pt(1542 + v * 3 + i, 0.45, 0.80), H * rng_pt(1543 + v * 3 + i, 0.40, 0.80),
                     rng_pt(1544 + v * 3 + i, -0.06, 0.06), 12)
        cm = c.mask()
        c.line(cm, pts, 1)
        paint(img, inter(cm, m), ramp[2])
    smudge = _blob(c, W * (0.70, 0.32, 0.66, 0.28)[v], H * (0.30, 0.72, 0.74, 0.32)[v],
                   W * 0.09, H * 0.06, 1560 + v, 0.9, 16)
    paint(img, inter(smudge, m), MUCK[1])
    noise(img, inter(smudge, m), (MUCK[2],), 8, random.Random(1565 + v))
    for i in range(2):
        sx = W * rng_pt(1570 + v * 5 + i, 0.28, 0.72)
        sy = H * rng_pt(1571 + v * 5 + i, 0.30, 0.70)
        st = _blob(c, sx, sy, W * 0.016, W * 0.012, 1572 + v * 5 + i, 0.8, 10)
        paint(img, st, STONE[v][1])
        paint(img, _blob(c, sx - W * 0.004, sy - W * 0.004, W * 0.009, W * 0.006,
                         1573 + v * 5 + i, 0.6, 8), STONE[v][0])
    noise(img, m, (ramp[2], ASPHALT[2], MUCK[2]), 20, random.Random(1580 + v))
    return img


def rng_pt(seed, lo, hi):
    return random.Random(seed).uniform(lo, hi)


def _manhole(v):
    W = MANHOLE_WS[v] * 1.55
    H = W * (0.94, 0.90, 0.96, 0.92)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    iron = IRON[v]
    rng = random.Random(1600 + v * 23)
    cx = W * 0.46
    cy = H * 0.48
    R = W * 0.40
    disc = _blob(c, cx, cy, R, R * 0.97, 1610 + v, 0.35, 24)
    ring = minus(_blob(c, cx, cy, R + W * 0.035, R * 1.02 + W * 0.03, 1611 + v, 0.3, 24), disc)
    _flat(c, img, disc, iron, 1620 + v, edge=iron[2], grain=(iron[2], RUST[v][2]), lights=3, darks=3)
    paint(img, ring, iron[2])
    arc = c.mask()
    pts = []
    for i in range(9):
        a0 = math.pi * 1.04 + i * 0.13
        pts.append((cx + math.cos(a0) * (R + W * 0.016), cy + math.sin(a0) * (R * 1.0 + W * 0.012)))
    c.line(arc, pts, 1)
    paint(img, inter(arc, ring), iron[0])
    pat = c.mask()
    if v == 0:
        pat = union(pat, minus(_blob(c, cx, cy, R * 0.74, R * 0.71, 1630 + v, 0.25, 24),
                               _blob(c, cx, cy, R * 0.64, R * 0.62, 1631 + v, 0.25, 22)))
        for i in range(8):
            a0 = math.tau * i / 8.0 + 0.2
            c.line(pat, [(cx + math.cos(a0) * R * 0.30, cy + math.sin(a0) * R * 0.30),
                         (cx + math.cos(a0) * R * 0.80, cy + math.sin(a0) * R * 0.78)], 1)
    elif v == 1:
        for i in range(-2, 3):
            c.line(pat, [(cx + i * R * 0.26, cy - R * 0.86), (cx + i * R * 0.26, cy + R * 0.84)], 1)
            c.line(pat, [(cx - R * 0.86, cy + i * R * 0.26), (cx + R * 0.86, cy + i * R * 0.26)], 1)
    elif v == 2:
        for i in range(-3, 4):
            c.line(pat, [(cx + i * R * 0.28 - R, cy - R), (cx + i * R * 0.28 + R, cy + R)], 1)
            c.line(pat, [(cx + i * R * 0.28 - R, cy + R), (cx + i * R * 0.28 + R, cy - R)], 1)
    else:
        pat = union(pat, minus(_blob(c, cx, cy, R * 0.36, R * 0.35, 1632 + v, 0.3, 20),
                               _blob(c, cx, cy, R * 0.24, R * 0.23, 1633 + v, 0.3, 18)))
        for i in range(4):
            a0 = math.tau * i / 4.0 + 0.5
            c.line(pat, [(cx + math.cos(a0) * R * 0.20, cy + math.sin(a0) * R * 0.20),
                         (cx + math.cos(a0) * R * 0.80, cy + math.sin(a0) * R * 0.78)], 1)
    pat = inter(pat, disc)
    paint(img, pat, iron[2])
    hub = _blob(c, cx, cy, R * 0.12, R * 0.11, 1640 + v, 0.3, 14)
    paint(img, hub, iron[2])
    paint(img, _blob(c, cx - R * 0.03, cy - R * 0.03, R * 0.05, R * 0.045, 1641 + v, 0.3, 10), iron[0])
    rivets = c.mask()
    for i in range(8):
        a0 = math.tau * i / 8.0 + 0.4
        rivets = union(rivets, _blob(c, cx + math.cos(a0) * R * 0.86, cy + math.sin(a0) * R * 0.84,
                                     R * 0.05, R * 0.045, 1650 + v * 3 + i, 0.4, 8))
    paint(img, rivets, iron[2])
    for i in range(2 + v % 2):
        r = R * rng.uniform(0.12, 0.24)
        a0 = rng.uniform(0, math.tau)
        rx0 = cx + math.cos(a0) * R * 0.52
        ry0 = cy + math.sin(a0) * R * 0.52
        rust = _blob(c, rx0, ry0, r, r * 0.7, 1660 + v * 7 + i, 0.6, 14)
        paint(img, inter(rust, disc), RUST[v][1])
        paint(img, inter(_blob(c, rx0 + r * 0.2, ry0 + r * 0.2, r * 0.45, r * 0.3,
                               1661 + v * 7 + i, 0.5, 10), disc), RUST[v][2])
    crack = c.mask()
    c.line(crack, [(cx + R * 0.22, cy - R * 0.62), (cx + R * 0.34, cy - R * 0.22),
                   (cx + R * 0.26, cy + R * 0.24)], 1)
    paint(img, inter(crack, disc), iron[2])
    stain = _blob(c, W * 0.14, H * 0.85, W * 0.12, H * 0.075, 1670 + v, 0.95, 18)
    paint(img, stain, MUCK[1])
    noise(img, stain, (MUCK[2], RUST[v][2]), 10, random.Random(1672 + v))
    paint(img, _blob(c, W * 0.13, H * 0.85, W * 0.06, H * 0.04, 1671 + v, 0.8, 14), RUST[v][2])
    noise(img, disc, (iron[2], RUST[v][2], iron[0]), 12, rng)
    noise(img, stain, (MUCK[2], RUST[v][2]), 8, rng)
    return img


def _puddle(v):
    W = PUDDLE_WS[v] * 1.55
    H = W * (0.72, 0.66, 0.62, 0.58)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    water = WATER[v]
    rng = random.Random(1700 + v * 29)
    main = _blob(c, W * 0.48, H * 0.50, W * 0.44, H * 0.35, 1710 + v, 0.95, 24)
    spots = ((0.87, 0.30, 0.06), (0.13, 0.66, 0.05), (0.72, 0.87, 0.05),
             (0.24, 0.18, 0.04), (0.90, 0.72, 0.035), (0.55, 0.10, 0.03))
    sil = main
    for i in range(2 + v):
        sx, sy, sr = spots[i]
        sil = union(sil, _blob(c, W * sx, H * sy, W * sr, W * sr * 0.72, 1720 + v * 5 + i, 0.9, 14))
    _flat(c, img, sil, water, 1730 + v, edge=water[2], grain=(water[2], SHEEN[v]), lights=2, darks=2)
    for i in range(2):
        p0x = W * rng.uniform(0.16, 0.38)
        p0y = H * rng.uniform(0.28, 0.58)
        p1x = W * rng.uniform(0.54, 0.84)
        p1y = H * rng.uniform(0.34, 0.70)
        pts = _curve(p0x, p0y, p1x, p1y, rng.uniform(-0.20, 0.20), 14)
        sw = c.mask()
        c.line(sw, pts, 1.2)
        paint(img, inter(sw, sil), SHEEN[v])
    lip = c.mask()
    pts = []
    for i in range(11):
        a0 = math.pi * 0.92 + i * 0.16
        pts.append((W * 0.48 + math.cos(a0) * W * 0.36, H * 0.50 + math.sin(a0) * H * 0.27))
    c.line(lip, pts, 1)
    dither(img, inter(lip, sil), water[0], "dots")
    refl = _blob(c, W * 0.36, H * 0.38, W * 0.14, H * 0.065, 1740 + v, 0.55, 14)
    paint(img, inter(refl, sil), water[0])
    dither(img, inter(refl, sil), water[1], "stripes")
    glow = _blob(c, W * 0.32, H * 0.35, W * 0.055, H * 0.028, 1742 + v, 0.5, 10)
    paint(img, inter(glow, sil), SHEEN[v])
    for i in range(3 + v):
        bx = W * rng.uniform(0.2, 0.76)
        by = H * rng.uniform(0.25, 0.75)
        c.px(bx, by, water[0])
    noise(img, sil, (water[0], water[2], SHEEN[v]), 10, rng)
    return img


def _stripe(v):
    W = STRIPE_WS[v] * 1.55
    H = W * (0.56, 0.62, 0.52, 0.44)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = PAINT[v]
    seed = 1800 + v * 31
    if v == 0:
        bands = _quad(c, W * 0.50, H * 0.50, W * 0.45, H * 0.17, seed, W * 0.007, 0.12)
    elif v == 1:
        bands = c.mask()
        t = H * 0.17
        c.poly(bands, [(W * 0.13, H * 0.22), (W * 0.50, H * 0.50), (W * 0.87, H * 0.22),
                       (W * 0.87, H * 0.22 + t), (W * 0.50, H * 0.50 + t), (W * 0.13, H * 0.22 + t)])
    elif v == 2:
        bars = []
        for i in range(4):
            bars.append(_quad(c, W * (0.16 + i * 0.225), H * 0.50, W * 0.080, H * 0.36,
                              seed + i * 5, W * 0.005, -0.05))
        bands = union(*bars)
    else:
        b1 = _quad(c, W * 0.50, H * 0.33, W * 0.44, H * 0.085, seed, W * 0.005, -0.10)
        b2 = _quad(c, W * 0.47, H * 0.68, W * 0.40, H * 0.080, seed + 3, W * 0.005, -0.10)
        bands = union(b1, b2)
    bands = _eat(c, bands, seed + 11, 8 + v * 2, W * 0.008, W * 0.026)
    if v == 3:
        gap1 = _quad(c, W * 0.36, H * 0.32, W * 0.035, H * 0.09, seed + 20, W * 0.004, -0.10)
        gap2 = _quad(c, W * 0.62, H * 0.62, W * 0.030, H * 0.08, seed + 21, W * 0.004, -0.10)
        bands = minus(bands, union(gap1, gap2))
    for i in range(2 + v):
        cm = c.mask()
        x0 = W * rng_pt(seed + 30 + i, 0.2, 0.8)
        y0 = H * rng_pt(seed + 31 + i, 0.15, 0.85)
        c.line(cm, [(x0, y0), (x0 + W * rng_pt(seed + 32 + i, -0.07, 0.07),
                               y0 + H * rng_pt(seed + 33 + i, -0.16, 0.16))], 1)
        bands = minus(bands, cm)
    _flat(c, img, bands, ramp, seed + 40, edge=ramp[2], grain=(ramp[2], ASPHALT[2]), lights=3, darks=2)
    for i in range(3):
        spot = _blob(c, W * rng_pt(seed + 50 + i, 0.15, 0.85), H * rng_pt(seed + 51 + i, 0.2, 0.8),
                     W * 0.018, W * 0.011, seed + 52 + i, 0.8, 10)
        dither(img, inter(spot, bands), ramp[2], "dots")
    dust = c.mask()
    for i in range(4 + v * 2):
        dx = W * rng_pt(seed + 60 + i, 0.1, 0.9)
        dy = H * rng_pt(seed + 61 + i, 0.1, 0.9)
        dust = union(dust, _blob(c, dx, dy, W * 0.007, W * 0.005, seed + 62 + i, 0.6, 8))
    dither(img, dust, ramp[1], "dots")
    return img


def _tire_band(c, path, width, seed):
    rng = random.Random(seed)
    m = c.mask()
    c.line(m, path, width)
    edge = numpy.argwhere(numpy.array(_inner_edge(m)) > 0)
    for i in range(5):
        if len(edge) == 0:
            break
        y, x = edge[rng.randrange(len(edge))]
        r = width * rng.uniform(0.12, 0.26) * c.k
        chip = c.mask()
        blob(chip, x, y, r, r * 0.8, random.Random(seed + i * 7), 0.8, 10)
        m = minus(m, chip)
    return m


def _tire_mark(v):
    W = TIRE_WS[v] * 1.55
    H = W * (0.62, 0.66, 0.54, 0.58)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = TIRE[v]
    seed = 1900 + v * 37
    width = W * (0.085, 0.075, 0.15, 0.064)[v]
    if v == 0:
        paths = (_curve(W * 0.09, H * 0.70, W * 0.91, H * 0.36, 0.03, 24),
                 _curve(W * 0.09, H * 0.91, W * 0.91, H * 0.57, 0.02, 24))
    elif v == 1:
        paths = (_curve(W * 0.09, H * 0.79, W * 0.91, H * 0.30, 0.24, 26),
                 _curve(W * 0.09, H * 0.94, W * 0.91, H * 0.56, 0.06, 26))
    elif v == 2:
        paths = (_curve(W * 0.10, H * 0.34, W * 0.90, H * 0.64, -0.12, 26),)
    else:
        paths = (_curve(W * 0.09, H * 0.32, W * 0.91, H * 0.62, 0.20, 26),
                 _curve(W * 0.09, H * 0.64, W * 0.91, H * 0.36, -0.16, 26))
    bands = []
    for i, p in enumerate(paths):
        bands.append(_tire_band(c, p, width, seed + i * 11))
    if v == 2:
        bands.append(_tire_band(c, _offset(paths[0], width * 0.30), width * 0.7, seed + 41))
    sil = union(*bands)
    paint(img, sil, ramp[1])
    paint(img, _inner_edge(sil), ramp[2])
    for i, p in enumerate(paths):
        worn = c.mask()
        c.line(worn, _offset(p, -width * 0.16), max(1, width * 0.22))
        dither(img, inter(worn, sil), ramp[0], "dots")
    noise(img, sil, (ramp[0], ramp[2], (86, 82, 80)), 14, random.Random(seed))
    for i in range(4 + v * 2):
        gx = W * rng_pt(seed + 51 + i, 0.05, 0.95)
        gy = H * rng_pt(seed + 52 + i, 0.05, 0.95)
        c.px(gx, gy, ramp[2])
    return img



def _oil(v):
    W = OIL_WS[v] * 1.55
    H = W * (0.78, 0.70, 0.66, 0.60)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = OIL[v]
    rng = random.Random(2000 + v * 19)
    main = _blob(c, W * 0.46, H * 0.52, W * 0.40, H * 0.32, 2010 + v, 0.95, 22)
    spots = ((0.84, 0.28, 0.07), (0.16, 0.72, 0.06), (0.74, 0.84, 0.05),
             (0.28, 0.20, 0.045), (0.92, 0.62, 0.04), (0.56, 0.12, 0.035))
    sil = main
    for i in range(3 + v):
        sx, sy, sr = spots[i]
        sil = union(sil, _blob(c, W * sx, H * sy, W * sr, W * sr * 0.7, 2020 + v * 7 + i, 0.9, 12))
    _flat(c, img, sil, ramp, 2030 + v, edge=ramp[2], grain=(ramp[2], EDGE), lights=2, darks=2)
    core = _blob(c, W * 0.44, H * 0.54, W * 0.19, H * 0.13, 2040 + v, 0.8, 18)
    paint(img, inter(core, sil), ramp[2])
    core2 = _blob(c, W * 0.52, H * 0.46, W * 0.10, H * 0.07, 2041 + v, 0.8, 14)
    paint(img, inter(core2, sil), ramp[2])
    noise(img, inter(union(core, core2), sil), (ramp[1], ramp[2]), 22, rng)
    for i in range(2):
        pts = _curve(W * rng.uniform(0.20, 0.40), H * rng.uniform(0.36, 0.62),
                     W * rng.uniform(0.52, 0.74), H * rng.uniform(0.36, 0.66),
                     rng.uniform(-0.15, 0.15), 12)
        sw = c.mask()
        c.line(sw, pts, 1.1)
        paint(img, inter(sw, sil), ramp[0])
    for i in range(4 + v):
        dx = W * rng_pt(2050 + v * 9 + i, 0.08, 0.92)
        dy = H * rng_pt(2051 + v * 9 + i, 0.10, 0.90)
        dr = W * rng_pt(2052 + v * 9 + i, 0.008, 0.018)
        paint(img, _blob(c, dx, dy, dr, dr * 0.85, 2053 + v * 9 + i, 0.18, 12), ramp[1])
    noise(img, sil, (ramp[2], ramp[0]), 8, rng)
    return img


def _old_blood(v):
    W = BLOOD_WS[v] * 1.55
    H = W * (0.66, 0.62, 0.54, 0.50)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = BLOOD[v]
    rng = random.Random(2100 + v * 31)
    main = _blob(c, W * 0.40, H * 0.50, W * 0.28, H * 0.28, 2110 + v, 0.95, 22)
    lobe = _blob(c, W * 0.50, H * 0.46, W * 0.18, H * 0.18, 2111 + v, 0.9, 18)
    drag = c.mask()
    d0 = (W * 0.56, H * 0.52)
    d1 = (W * (0.94, 0.92, 0.96, 0.90)[v], H * (0.42, 0.60, 0.36, 0.62)[v])
    steps = 6
    for i in range(steps):
        t = i / float(steps - 1)
        x = d0[0] + (d1[0] - d0[0]) * t
        y = d0[1] + (d1[1] - d0[1]) * t
        r = W * (0.075 - t * 0.060)
        drag = union(drag, _blob(c, x, y, r, r * 0.62, 2115 + v * 7 + i, 0.8, 12))
    sil = union(main, lobe, drag)
    _flat(c, img, sil, ramp, 2120 + v, edge=ramp[2], grain=(ramp[2], (92, 74, 58)), lights=3, darks=2)
    core = _blob(c, W * 0.38, H * 0.52, W * 0.16, H * 0.13, 2130 + v, 0.9, 18)
    paint(img, inter(core, sil), ramp[2])
    noise(img, inter(core, sil), (ramp[1], ramp[2]), 16, rng)
    ring = minus(_blob(c, W * 0.44, H * 0.50, W * 0.32, H * 0.30, 2131 + v, 0.95, 20), sil)
    dither(img, ring, (98, 78, 62), "dots")
    for i in range(5 + v * 2):
        dx = W * rng_pt(2140 + v * 11 + i, 0.08, 0.94)
        dy = H * rng_pt(2141 + v * 11 + i, 0.08, 0.92)
        dr = W * rng_pt(2142 + v * 11 + i, 0.008, 0.020)
        paint(img, _blob(c, dx, dy, dr, dr * 0.85, 2143 + v * 11 + i, 0.3, 10), ramp[1])
    for i in range(2):
        cm = c.mask()
        x0 = W * rng_pt(2150 + v * 3 + i, 0.28, 0.62)
        y0 = H * rng_pt(2151 + v * 3 + i, 0.28, 0.72)
        c.line(cm, [(x0, y0), (x0 + W * rng_pt(2152 + v * 3 + i, -0.04, 0.04),
                               y0 + H * rng_pt(2153 + v * 3 + i, -0.10, 0.10))], 1)
        paint(img, inter(cm, sil), ramp[2])
    noise(img, sil, (ramp[2], (86, 64, 50)), 10, rng)
    return img


def _scorch(v):
    W = SCORCH_WS[v] * 1.55
    H = W * (0.78, 0.68, 0.62, 0.56)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = CHAR[v]
    rng = random.Random(2200 + v * 29)
    main = _blob(c, W * 0.46, H * 0.50, W * 0.34, H * 0.30, 2210 + v, 0.95, 24)
    main = union(main, _blob(c, W * 0.58, H * 0.46, W * 0.19, H * 0.19, 2211 + v, 0.9, 18))
    main = union(main, _blob(c, W * 0.36, H * 0.60, W * 0.17, H * 0.16, 2212 + v, 0.9, 18))
    _flat(c, img, main, ramp, 2220 + v, edge=ramp[2], grain=(ramp[2], ASH[2]), lights=3, darks=2)
    for i in range(2 + v % 2):
        ax = W * rng_pt(2225 + v * 5 + i, 0.30, 0.66)
        ay = H * rng_pt(2226 + v * 5 + i, 0.34, 0.66)
        ash = _blob(c, ax, ay, W * 0.085, H * 0.065, 2227 + v * 5 + i, 0.9, 16)
        paint(img, inter(ash, main), ASH[2])
        noise(img, inter(ash, main), (ASH[1], ASH[0]), 14, rng)
    for i in range(4 + v):
        cx0 = W * rng_pt(2240 + v * 7 + i, 0.24, 0.74)
        cy0 = H * rng_pt(2241 + v * 7 + i, 0.26, 0.72)
        cr = W * rng_pt(2242 + v * 7 + i, 0.026, 0.048)
        coal = _blob(c, cx0, cy0, cr, cr * 0.78, 2243 + v * 7 + i, 0.6, 12)
        paint(img, coal, COAL[2])
        paint(img, _blob(c, cx0 - cr * 0.24, cy0 - cr * 0.26, cr * 0.34, cr * 0.24,
                         2244 + v * 7 + i, 0.5, 8), COAL[1])
        dither(img, inter(_blob(c, cx0 + cr * 0.30, cy0 + cr * 0.30, cr * 0.45, cr * 0.32,
                                2245 + v * 7 + i, 0.5, 10), coal), ASH[2], "dots")
        paint(img, _inner_edge(coal), ASH[2])
    for i in range(6 + v * 3):
        dx = W * rng_pt(2250 + v * 13 + i, 0.06, 0.94)
        dy = H * rng_pt(2251 + v * 13 + i, 0.06, 0.94)
        dr = W * rng_pt(2252 + v * 13 + i, 0.006, 0.016)
        paint(img, _blob(c, dx, dy, dr, dr * 0.8, 2253 + v * 13 + i, 0.6, 8), ramp[1])
    ring = minus(_blob(c, W * 0.48, H * 0.50, W * 0.40, H * 0.35, 2260 + v, 0.95, 22), main)
    dither(img, ring, ASH[2], "dots")
    ember = c.mask()
    for i in range(2):
        ex = W * rng_pt(2270 + v * 5 + i, 0.34, 0.62)
        ey = H * rng_pt(2271 + v * 5 + i, 0.36, 0.60)
        ember = union(ember, _blob(c, ex, ey, W * 0.014, W * 0.012, 2272 + v * 5 + i, 0.5, 8))
    paint(img, inter(ember, main), COAL[0])
    return img


def _grate(v):
    W = GRATE_WS[v] * 1.55
    H = W * (0.94, 0.90, 0.96, 0.92)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    iron = IRON[v]
    rng = random.Random(2300 + v * 17)
    rot = (-0.05, 0.08, -0.13, 0.04)[v]
    outer = _quad(c, W * 0.50, H * 0.52, W * 0.44, H * 0.40, 2310 + v, W * 0.008, rot)
    inner = _quad(c, W * 0.50, H * 0.52, W * 0.35, H * 0.30, 2311 + v, W * 0.006, rot)
    frame = minus(outer, inner)
    _flat(c, img, outer, iron, 2320 + v, edge=iron[2], grain=(iron[2], RUST[v][2]), lights=3, darks=2)
    paint(img, inner, (30, 29, 30))
    bars = c.mask()
    n = 4 + v
    for i in range(n):
        t = (i + 0.5) / n
        x0 = W * 0.50 - W * 0.35 + W * 0.70 * t
        c.line(bars, [(x0 + rot * H * 0.2, H * 0.52 - H * 0.30),
                      (x0 - rot * H * 0.2, H * 0.52 + H * 0.30)], max(1.0, W * 0.022))
    bars = inter(bars, inner)
    paint(img, bars, iron[1])
    dither(img, _inner_edge(bars), iron[0], "dots")
    for i in range(2 + v % 2):
        mx = W * rng_pt(2330 + v * 5 + i, 0.30, 0.66)
        my = H * rng_pt(2331 + v * 5 + i, 0.60, 0.76)
        muck = _blob(c, mx, my, W * 0.12, H * 0.06, 2332 + v * 5 + i, 0.9, 14)
        paint(img, inter(muck, inner), MUCK[2])
        dither(img, inter(muck, inner), MUCK[1], "dots")
    leaf = _blob(c, W * 0.68, H * 0.40, W * 0.06, H * 0.035, 2333 + v, 0.7, 12)
    paint(img, inter(leaf, inner), (126, 104, 70))
    paint(img, inter(_blob(c, W * 0.69, H * 0.41, W * 0.035, H * 0.016,
                           2334 + v, 0.6, 10), inner), (98, 78, 52))
    paper = _quad(c, W * 0.34, H * 0.42, W * 0.065, H * 0.04, 2335 + v, W * 0.01, 0.4)
    paint(img, inter(paper, inner), (186, 178, 158))
    paint(img, inter(_inner_edge(paper), inner), (140, 132, 112))
    for i in range(3 + v):
        rx0 = W * rng_pt(2340 + v * 5 + i, 0.12, 0.88)
        ry0 = H * rng_pt(2341 + v * 5 + i, 0.12, 0.88)
        rr = W * rng_pt(2342 + v * 5 + i, 0.02, 0.040)
        paint(img, inter(_blob(c, rx0, ry0, rr, rr * 0.7, 2343 + v * 5 + i, 0.7, 10), frame),
              RUST[v][1])
    noise(img, frame, (iron[2], RUST[v][2], iron[0]), 10, rng)
    return img


def _stone(c, img, x, y, r, ramp, seed):
    body = _blob(c, x, y, r, r * 0.78, seed, 0.5, 12)
    paint(img, body, ramp[1])
    paint(img, inter(_blob(c, x - r * 0.22, y - r * 0.24, r * 0.48, r * 0.34,
                           seed + 1, 0.7, 8), body), ramp[0])
    lo = inter(_blob(c, x + r * 0.26, y + r * 0.28, r * 0.48, r * 0.30,
                     seed + 2, 0.6, 10), body)
    paint(img, lo, ramp[2])
    noise(img, lo, (ramp[1],), 4, random.Random(seed + 3))
    paint(img, _inner_edge(body), ramp[2])
    return body


def _shard(c, img, x, y, ln, ang, seed):
    ca, sa = math.cos(ang), math.sin(ang)
    hw = ln * 0.5
    hh = max(0.7, ln * 0.09)
    pts = [(x - hw * ca - hh * sa, y - hw * sa + hh * ca),
           (x + hw * ca * 0.8 - hh * sa * 0.5, y + hw * sa * 0.8 + hh * ca * 0.5),
           (x + hw * ca, y + hw * sa),
           (x + hw * ca * 0.8 + hh * sa * 0.5, y + hw * sa * 0.8 - hh * ca * 0.5),
           (x - hw * ca + hh * sa, y - hw * sa - hh * ca)]
    m = c.mask()
    c.poly(m, pts)
    paint(img, m, GLASS[1])
    light = c.mask()
    c.line(light, [(x - hw * ca * 0.7, y - hw * sa * 0.7), (x + hw * ca * 0.6, y + hw * sa * 0.6)], 1)
    paint(img, inter(light, m), GLASS[0])
    paint(img, _inner_edge(m), GLASS[2])
    return m


def _pebbles(v):
    W = PEBBLE_WS[v] * 1.55
    H = W * (0.76, 0.68, 0.62, 0.58)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = STONE[v]
    rng = random.Random(2400 + v * 23)
    count = (9, 15, 23, 31)[v]
    for i in range(count):
        x = W * rng.uniform(0.07, 0.93)
        y = H * rng.uniform(0.09, 0.91)
        r = W * rng.uniform(0.028, 0.065)
        _stone(c, img, x, y, r, STONE[(v + i * 2) % 4], 2410 + v * 41 + i)
    for i in range(1 + v):
        x = W * rng.uniform(0.12, 0.88)
        y = H * rng.uniform(0.14, 0.86)
        ln = W * rng.uniform(0.08, 0.18)
        _shard(c, img, x, y, ln, rng.uniform(0, math.tau), 2470 + v * 11 + i)
    dust = c.mask()
    for i in range(8 + v * 3):
        dx = W * rng.uniform(0.05, 0.95)
        dy = H * rng.uniform(0.05, 0.95)
        dust = union(dust, _blob(c, dx, dy, W * 0.007, W * 0.006, 2490 + v * 9 + i, 0.7, 8))
    dither(img, dust, ramp[2], "dots")
    return img


def _bone_flat(c, img, x0, y0, x1, y1, w, ramp, seed):
    m = c.mask()
    c.line(m, [(x0, y0), (x1, y1)], w)
    for i, (x, y) in enumerate(((x0, y0), (x1, y1))):
        m = union(m, _blob(c, x, y, w * 1.5, w * 1.15, seed + i * 3, 0.55, 10))
    paint(img, m, ramp[1])
    light = c.mask()
    c.line(light, [(x0, y0 - w * 0.45), (x1, y1 - w * 0.45)], max(1, int(round(w * 0.5))))
    paint(img, inter(light, m), ramp[0])
    dark = c.mask()
    c.line(dark, [(x0, y0 + w * 0.48), (x1, y1 + w * 0.48)], max(1, int(round(w * 0.4))))
    paint(img, inter(dark, m), ramp[2])
    paint(img, _inner_edge(m), ramp[2])
    for i, (x, y) in enumerate(((x0, y0), (x1, y1))):
        for s in (-1, 1):
            pit = _blob(c, x + w * 0.5 * s, y + w * 0.2, w * 0.28, w * 0.22,
                        seed + 10 + i * 4 + s, 0.5, 8)
            paint(img, inter(pit, m), ramp[2])
    return m


def _flat_skull(c, img, x, y, r, ramp, seed):
    head = _blob(c, x, y, r, r * 0.92, seed, 0.4, 14)
    jaw = c.mask()
    c.poly(jaw, [(x - r * 0.52, y + r * 0.40), (x + r * 0.52, y + r * 0.40),
                 (x + r * 0.30, y + r * 0.86), (x - r * 0.30, y + r * 0.86)])
    sil = union(head, jaw)
    paint(img, sil, ramp[1])
    paint(img, _inner_edge(sil), ramp[2])
    for s in (-0.40, 0.40):
        paint(img, inter(_blob(c, x + r * s, y - r * 0.06, r * 0.24, r * 0.22,
                               seed + 2 + int(s * 10), 0.4, 10), sil), ramp[2])
    nose = c.mask()
    c.poly(nose, [(x, y + r * 0.18), (x - r * 0.12, y + r * 0.38), (x + r * 0.12, y + r * 0.38)])
    paint(img, nose, ramp[2])
    for i in range(3):
        tx = x - r * 0.28 + i * r * 0.28
        tooth = c.mask()
        c.line(tooth, [(tx, y + r * 0.52), (tx, y + r * 0.80)], 1)
        paint(img, inter(tooth, sil), ramp[2])
    return sil


def _bones_flat(v):
    W = BONES_WS[v] * 1.55
    H = W * (0.56, 0.64, 0.60, 0.52)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = BONE[v]
    seed = 2500 + v * 37
    w = max(1.4, W * (0.036, 0.030, 0.026, 0.034)[v])
    grime = c.mask()
    for i in range(2):
        grime = union(grime, _blob(c, W * rng_pt(2510 + v * 5 + i, 0.28, 0.72),
                                   H * rng_pt(2511 + v * 5 + i, 0.34, 0.66),
                                   W * 0.14, H * 0.085, 2512 + v * 5 + i, 0.9, 16))
    paint(img, grime, GRIME[1])
    noise(img, grime, (GRIME[2],), 12, random.Random(2519 + v))
    bones = []
    if v == 0:
        bones.append(_bone_flat(c, img, W * 0.16, H * 0.52, W * 0.78, H * 0.42, w, ramp, seed))
        bones.append(_bone_flat(c, img, W * 0.26, H * 0.76, W * 0.56, H * 0.70, w * 0.7, ramp, seed + 20))
    elif v == 1:
        bones.append(_bone_flat(c, img, W * 0.12, H * 0.64, W * 0.58, H * 0.44, w, ramp, seed))
        bones.append(_bone_flat(c, img, W * 0.38, H * 0.82, W * 0.84, H * 0.66, w * 0.85, ramp, seed + 20))
        bones.append(_flat_skull(c, img, W * 0.76, H * 0.32, W * 0.14, ramp, seed + 40))
    elif v == 2:
        spine = c.mask()
        c.line(spine, [(W * 0.16, H * 0.50), (W * 0.82, H * 0.50)], max(1.4, w * 0.7))
        paint(img, spine, ramp[1])
        paint(img, _inner_edge(spine), ramp[2])
        bones.append(spine)
        for i in range(4):
            sx = W * (0.28 + i * 0.14)
            for side in (-1.0, 1.0):
                pts = _curve(sx, H * 0.50, sx + W * 0.10, H * (0.50 + side * 0.30),
                             -0.10 * side, 8)
                rib = c.mask()
                c.line(rib, pts, max(1.1, w * 0.5))
                paint(img, rib, ramp[1])
                paint(img, _inner_edge(rib), ramp[2])
                bones.append(rib)
    else:
        bones.append(_bone_flat(c, img, W * 0.10, H * 0.34, W * 0.52, H * 0.60, w, ramp, seed))
        bones.append(_bone_flat(c, img, W * 0.30, H * 0.82, W * 0.72, H * 0.42, w * 0.9, ramp, seed + 20))
        bones.append(_bone_flat(c, img, W * 0.58, H * 0.86, W * 0.90, H * 0.74, w * 0.65, ramp, seed + 40))
        bones.append(_flat_skull(c, img, W * 0.74, H * 0.28, W * 0.12, ramp, seed + 60))
    sil = union(*bones)
    noise(img, inter(sil, grime), (ramp[2], GRIME[2]), 12, random.Random(seed + 70))
    paint(img, _inner_edge(sil), ramp[2])
    return img


def _chalk_path(c, img, pts, color, dust, seed, width=1.3):
    rng = random.Random(seed)
    wobble = []
    for x, y in pts:
        wobble.append((x + rng.uniform(-0.4, 0.4), y + rng.uniform(-0.4, 0.4)))
    m = c.mask()
    c.line(m, wobble, width)
    mpts = numpy.argwhere(numpy.array(m) > 0)
    if len(mpts) > 0:
        for _ in range(max(1, len(mpts) // 140)):
            y, x = mpts[rng.randrange(len(mpts))]
            r = rng.uniform(0.6, 1.3) * c.k
            hole = c.mask()
            blob(hole, x, y, r, r, random.Random(seed + int(x) + int(y)), 0.6, 8)
            m = minus(m, hole)
    paint(img, m, color)
    for i in range(0, len(wobble), 2):
        x, y = wobble[i]
        if rng.random() < 0.4:
            c.px(x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6), dust)
    return m


def _chalk_figure(c, img, x, y, h, ramp, seed):
    r = h * 0.17
    hw = max(1.4, h * 0.045)
    pts = []
    for i in range(16):
        a0 = math.tau * i / 16.0
        pts.append((x + math.cos(a0) * r, y - h * 0.34 + math.sin(a0) * r))
    pts.append(pts[0])
    _chalk_path(c, img, pts, ramp[1], ramp[0], seed + 1, hw)
    _chalk_path(c, img, [(x, y - h * 0.17), (x, y + h * 0.14)], ramp[1], ramp[0], seed + 2, hw)
    _chalk_path(c, img, [(x, y + h * 0.14), (x - h * 0.18, y + h * 0.38)],
               ramp[1], ramp[0], seed + 3, hw)
    _chalk_path(c, img, [(x, y + h * 0.14), (x + h * 0.20, y + h * 0.36)],
               ramp[1], ramp[0], seed + 4, hw)
    _chalk_path(c, img, [(x - h * 0.22, y + h * 0.04), (x, y - h * 0.08)],
               ramp[1], ramp[0], seed + 5, hw)
    _chalk_path(c, img, [(x, y - h * 0.08), (x + h * 0.24, y - h * 0.02)],
               ramp[1], ramp[0], seed + 6, hw)


def _chalk(v):
    W = CHALK_WS[v] * 1.55
    H = W * (0.80, 0.72, 0.86, 0.74)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = CHALK[v]
    seed = 2600 + v * 43
    lw = max(1.5, W * 0.026)
    if v == 0:
        _chalk_figure(c, img, W * 0.30, H * 0.64, H * 0.86, ramp, seed)
        _chalk_figure(c, img, W * 0.66, H * 0.68, H * 0.76, ramp, seed + 20)
        _chalk_path(c, img, [(W * 0.45, H * 0.47), (W * 0.53, H * 0.49)],
                   ramp[0], ramp[1], seed + 40, lw * 0.8)
    elif v == 1:
        _chalk_path(c, img, [(W * 0.14, H * 0.80), (W * 0.18, H * 0.42), (W * 0.50, H * 0.42),
                             (W * 0.54, H * 0.80), (W * 0.14, H * 0.82)], ramp[1], ramp[0], seed, lw)
        _chalk_path(c, img, [(W * 0.12, H * 0.42), (W * 0.34, H * 0.16), (W * 0.56, H * 0.42)],
                   ramp[1], ramp[0], seed + 10, lw)
        _chalk_path(c, img, [(W * 0.30, H * 0.80), (W * 0.30, H * 0.62), (W * 0.40, H * 0.62),
                             (W * 0.40, H * 0.80)], ramp[0], ramp[1], seed + 20, lw * 0.85)
        _chalk_path(c, img, [(W * 0.21, H * 0.50), (W * 0.29, H * 0.50), (W * 0.29, H * 0.58),
                             (W * 0.21, H * 0.58), (W * 0.21, H * 0.50)], ramp[1], ramp[0],
                   seed + 30, lw * 0.8)
        sun = c.mask()
        for i in range(14):
            a0 = math.tau * i / 14.0
            sun = union(sun, _blob(c, W * 0.78 + math.cos(a0) * W * 0.075,
                                   H * 0.24 + math.sin(a0) * W * 0.075, W * 0.010, W * 0.010,
                                   seed + 40 + i, 0.3, 6))
        paint(img, sun, ramp[1])
        for i in range(6):
            a0 = math.tau * i / 6.0 + 0.2
            _chalk_path(c, img, [(W * 0.78 + math.cos(a0) * W * 0.105, H * 0.24 + math.sin(a0) * W * 0.105),
                                 (W * 0.78 + math.cos(a0) * W * 0.155, H * 0.24 + math.sin(a0) * W * 0.155)],
                       ramp[1], ramp[0], seed + 50 + i, lw * 0.8)
        _chalk_path(c, img, [(W * 0.06, H * 0.90), (W * 0.28, H * 0.86), (W * 0.50, H * 0.92),
                             (W * 0.72, H * 0.86), (W * 0.94, H * 0.90)], ramp[0], ramp[1], seed + 60, lw * 0.8)
    elif v == 2:
        x0 = W * 0.36
        x1 = W * 0.64
        mid = (x0 + x1) * 0.5
        y0 = H * 0.14
        cell = (H * 0.88 - y0) / 5.0
        for r0 in range(5):
            ya = y0 + r0 * cell
            yb = ya + cell
            _chalk_path(c, img, [(x0, ya), (x1, ya)], ramp[1], ramp[0], seed + r0 * 7, lw)
            _chalk_path(c, img, [(x0, yb), (x1, yb)], ramp[0], ramp[1], seed + r0 * 7 + 1, lw)
            if r0 in (1, 3):
                _chalk_path(c, img, [(mid, ya), (mid, yb)], ramp[1], ramp[0], seed + r0 * 7 + 2, lw)
            _chalk_path(c, img, [(x0, ya), (x0, yb)], ramp[0], ramp[1], seed + r0 * 7 + 3, lw * 0.85)
            _chalk_path(c, img, [(x1, ya), (x1, yb)], ramp[0], ramp[1], seed + r0 * 7 + 4, lw * 0.85)
        _chalk_path(c, img, [(W * 0.78, H * 0.30), (W * 0.90, H * 0.26), (W * 0.86, H * 0.44),
                             (W * 0.76, H * 0.38)], ramp[1], ramp[0], seed + 50, lw * 0.85)
    else:
        _chalk_figure(c, img, W * 0.28, H * 0.60, H * 0.76, ramp, seed)
        body = c.mask()
        pts = []
        for i in range(12):
            a0 = math.tau * i / 12.0
            pts.append((W * 0.68 + math.cos(a0) * W * 0.11, H * 0.72 + math.sin(a0) * W * 0.065))
        pts.append(pts[0])
        _chalk_path(c, img, pts, ramp[1], ramp[0], seed + 20, lw)
        head = c.mask()
        hpts = []
        for i in range(10):
            a0 = math.tau * i / 10.0
            hpts.append((W * 0.82 + math.cos(a0) * W * 0.045, H * 0.63 + math.sin(a0) * W * 0.045))
        hpts.append(hpts[0])
        _chalk_path(c, img, hpts, ramp[1], ramp[0], seed + 30, lw)
        _chalk_path(c, img, [(W * 0.80, H * 0.60), (W * 0.76, H * 0.55), (W * 0.80, H * 0.57)],
                   ramp[1], ramp[0], seed + 35, lw * 0.8)
        for i, lx in enumerate((0.62, 0.69, 0.75, 0.82)):
            _chalk_path(c, img, [(W * lx, H * 0.77), (W * lx, H * (0.89 + (i % 2) * 0.02))],
                       ramp[0], ramp[1], seed + 40 + i, lw * 0.85)
        _chalk_path(c, img, [(W * 0.57, H * 0.70), (W * 0.54, H * 0.60), (W * 0.58, H * 0.56)],
                   ramp[1], ramp[0], seed + 46, lw * 0.8)
        _chalk_path(c, img, [(W * 0.46, H * 0.50), (W * 0.62, H * 0.64)], ramp[1], ramp[0],
                   seed + 50, lw * 0.8)
    return img


def _rust_spill(v):
    W = RUST_WS[v] * 1.55
    H = W * (1.10, 1.02, 1.16, 1.06)[v]
    c = FlatCanvas(W, H, K)
    img = c.img
    ramp = RUST[v]
    rng = random.Random(2700 + v * 31)
    sx = W * (0.42, 0.32, 0.52, 0.38)[v]
    sy = H * 0.15
    src = _blob(c, sx, sy, W * 0.16, H * 0.085, 2710 + v, 0.85, 22)
    trail = c.mask()
    endx = W * (0.62, 0.62, 0.44, 0.58)[v]
    endy = H * 0.92
    steps = 24
    for i in range(steps):
        t = i / float(steps - 1)
        x = sx + (endx - sx) * t + math.sin(t * 5.0 + v * 2.0) * W * 0.03
        y = sy + (endy - sy) * t
        r = W * (0.110 - t * 0.080) * rng.uniform(0.95, 1.06)
        trail = union(trail, _blob(c, x, y, r, r * 0.82, 2715 + v * 29 + i, 0.7, 12))
    pool = _blob(c, endx, endy, W * 0.085, H * 0.045, 2720 + v, 0.9, 16)
    trail = union(trail, pool)
    if v == 2:
        branch = c.mask()
        for i in range(12):
            t = i / 11.0
            x = sx + W * 0.34 * t + math.sin(t * 4.0) * W * 0.015
            y = sy + H * 0.38 * t
            r = W * (0.050 - t * 0.036)
            branch = union(branch, _blob(c, x, y, r, r * 0.85, 2730 + v * 13 + i, 0.7, 10))
        trail = union(trail, branch)
    sil = union(src, trail)
    edge = numpy.argwhere(numpy.array(_inner_edge(sil)) > 0)
    for i in range(9):
        if len(edge) == 0:
            break
        y, x = edge[rng.randrange(len(edge))]
        r = W * rng.uniform(0.006, 0.014) * c.k
        chip = c.mask()
        blob(chip, x, y, r, r * 0.8, random.Random(2740 + v * 7 + i), 0.7, 8)
        sil = minus(sil, chip)
    _flat(c, img, sil, ramp, 2750 + v, edge=ramp[2], grain=(ramp[2], MUCK[1]), lights=4, darks=2)
    core = c.mask()
    c.line(core, _curve(sx, sy + H * 0.03, endx, endy - H * 0.01, 0.06, 10),
           max(1.2, W * 0.020))
    dither(img, inter(core, sil), MUCK[2], "dots")
    for i in range(4 + v * 2):
        dx = W * rng_pt(2770 + v * 19 + i, 0.06, 0.94)
        dy = H * rng_pt(2771 + v * 19 + i, 0.06, 0.94)
        dr = W * rng_pt(2772 + v * 19 + i, 0.008, 0.026)
        drop = _blob(c, dx, dy, dr, dr * 0.85, 2773 + v * 19 + i, 0.35, 10)
        paint(img, drop, ramp[1])
        paint(img, _inner_edge(drop), ramp[2])
    for i in range(2):
        ex = sx + W * rng_pt(2785 + v * 5 + i, -0.08, 0.08)
        ey = H * rng_pt(2786 + v * 5 + i, 0.03, 0.10)
        drips = c.mask()
        c.line(drips, [(ex, ey), (ex + W * 0.012, ey + H * 0.08)], 1)
        paint(img, drips, ramp[2])
    noise(img, sil, (ramp[2], ramp[0], MUCK[1]), 16, rng)
    return img


PROPS = {
    "crack": {"draw": _crack, "variants": 4, "world_ws": [30.0, 44.0, 62.0, 90.0], "flat": True},
    "patch": {"draw": _patch, "variants": 4, "world_ws": [26.0, 38.0, 52.0, 70.0], "flat": True},
    "manhole": {"draw": _manhole, "variants": 4, "world_ws": [18.0, 20.0, 24.0, 28.0], "flat": True},
    "puddle": {"draw": _puddle, "variants": 4, "world_ws": [20.0, 32.0, 48.0, 70.0], "flat": True},
    "stripe": {"draw": _stripe, "variants": 4, "world_ws": [26.0, 40.0, 60.0, 90.0], "flat": True},
    "tire_mark": {"draw": _tire_mark, "variants": 4, "world_ws": [30.0, 44.0, 64.0, 90.0], "flat": True},
    "oil": {"draw": _oil, "variants": 4, "world_ws": [14.0, 22.0, 32.0, 46.0], "flat": True},
    "old_blood": {"draw": _old_blood, "variants": 4, "world_ws": [18.0, 28.0, 42.0, 62.0], "flat": True},
    "scorch": {"draw": _scorch, "variants": 4, "world_ws": [16.0, 24.0, 34.0, 48.0], "flat": True},
    "grate": {"draw": _grate, "variants": 4, "world_ws": [14.0, 18.0, 22.0, 28.0], "flat": True},
    "pebbles": {"draw": _pebbles, "variants": 4, "world_ws": [14.0, 22.0, 34.0, 50.0], "flat": True},
    "bones_flat": {"draw": _bones_flat, "variants": 4, "world_ws": [14.0, 22.0, 32.0, 46.0], "flat": True},
    "chalk": {"draw": _chalk, "variants": 4, "world_ws": [22.0, 32.0, 44.0, 60.0], "flat": True},
    "rust_spill": {"draw": _rust_spill, "variants": 4, "world_ws": [14.0, 20.0, 30.0, 44.0], "flat": True},
}
