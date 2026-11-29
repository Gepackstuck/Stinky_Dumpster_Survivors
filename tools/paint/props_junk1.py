import math
import os
import random
import sys

from PIL import ImageChops

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import inter, minus, paint, union
from layers import KCanvas, outline, ramp3, rim, silhouette

K = 4.0 / 3.0
RIM = (70, 66, 78)

RUBBER = (
    ramp3((142, 138, 126), (96, 92, 86), (46, 44, 46)),
    ramp3((124, 132, 146), (82, 90, 106), (40, 46, 62)),
    ramp3((150, 114, 78), (106, 76, 50), (54, 38, 26)),
)
SOLE = (
    ramp3((112, 104, 92), (76, 70, 62), (38, 36, 34)),
    ramp3((96, 92, 92), (64, 62, 64), (32, 32, 36)),
    ramp3((92, 76, 58), (62, 50, 38), (32, 26, 22)),
)
SLUDGE = ramp3((130, 110, 70), (88, 72, 42), (44, 36, 20))
BLOOD = ramp3((150, 52, 44), (104, 32, 32), (54, 14, 18))
ASH = ramp3((160, 156, 150), (112, 108, 104), (62, 60, 60))
CAP = (
    ramp3((182, 110, 54), (134, 74, 26), (74, 38, 12)),
    ramp3((156, 158, 158), (108, 110, 114), (54, 56, 62)),
    ramp3((172, 150, 110), (124, 106, 76), (64, 54, 40)),
)
BAG = (
    ramp3((140, 146, 136), (100, 108, 100), (52, 58, 56)),
    ramp3((150, 138, 116), (108, 98, 82), (56, 50, 40)),
    ramp3((120, 130, 140), (84, 94, 106), (42, 50, 60)),
)
BREAD = (
    ramp3((198, 168, 112), (150, 120, 74), (86, 64, 38)),
    ramp3((182, 154, 106), (136, 110, 72), (78, 60, 38)),
    ramp3((164, 140, 98), (120, 98, 64), (68, 54, 36)),
)
CRUST = (
    ramp3((146, 104, 56), (106, 70, 34), (60, 36, 18)),
    ramp3((132, 96, 52), (96, 64, 32), (52, 32, 16)),
    ramp3((120, 88, 48), (86, 58, 30), (46, 30, 16)),
)
MOLD = ramp3((134, 122, 104), (98, 88, 74), (56, 50, 44))
MEAT = ramp3((152, 88, 74), (110, 58, 50), (58, 30, 28))
FUR = (
    ramp3((162, 158, 148), (114, 110, 102), (58, 56, 52)),
    ramp3((156, 124, 88), (112, 86, 58), (58, 42, 28)),
    ramp3((124, 122, 128), (84, 82, 90), (42, 42, 48)),
)
PALE = (198, 184, 158)
BELLY = (186, 170, 156)
BANDAGE = (
    ramp3((206, 196, 176), (162, 152, 132), (98, 90, 76)),
    ramp3((192, 178, 152), (148, 136, 112), (88, 80, 64)),
    ramp3((170, 168, 162), (128, 126, 122), (72, 72, 72)),
)
TOBACCO = (88, 64, 40)
FILTER = (192, 134, 66)
PAPER = (212, 204, 184)
SOCK = (
    ramp3((134, 144, 154), (94, 102, 114), (46, 52, 62)),
    ramp3((162, 148, 120), (120, 106, 82), (62, 54, 40)),
    ramp3((134, 128, 114), (96, 90, 80), (48, 46, 42)),
)
GUM = (
    ramp3((180, 140, 134), (134, 100, 96), (74, 52, 50)),
    ramp3((170, 154, 120), (126, 112, 84), (66, 58, 42)),
    ramp3((152, 148, 144), (110, 108, 106), (58, 58, 60)),
)
GLASS = (
    ramp3((158, 170, 166), (110, 126, 120), (54, 66, 64)),
    ramp3((154, 122, 82), (110, 84, 52), (52, 38, 24)),
    ramp3((170, 172, 166), (122, 124, 120), (62, 64, 62)),
)
LABEL = ramp3((196, 180, 148), (152, 134, 104), (88, 74, 54))
WET = (84, 74, 54)


def _shift(mask, dx, dy):
    return ImageChops.offset(mask, dx, dy)


class _Pad(KCanvas):
    def __init__(self, w, h, k, pad=4.0):
        super().__init__(w + pad * 2.0, h + pad * 2.0, k)
        self.ox = pad
        self.oy = pad

    def blob(self, m, cx, cy, rx, ry, seed, jitter=0.8, n=16):
        super().blob(m, cx + self.ox, cy + self.oy, rx, ry, seed, jitter, n)

    def rect(self, m, x0, y0, x1, y1):
        super().rect(m, x0 + self.ox, y0 + self.oy, x1 + self.ox, y1 + self.oy)

    def poly(self, m, pts):
        super().poly(m, [(x + self.ox, y + self.oy) for x, y in pts])

    def line(self, m, pts, width=1):
        super().line(m, [(x + self.ox, y + self.oy) for x, y in pts], width)

    def px(self, x, y, color):
        super().px(x + self.ox, y + self.oy, color)


def _render(c, sil, parts, base, seed):
    step = max(1, int(round(c.k)))
    silhouette(c, sil, base)
    for mask, pal in parts:
        paint(c.img, mask, pal[1])
        paint(c.img, inter(mask, minus(mask, _shift(mask, step, step))), pal[0])
        paint(c.img, inter(mask, minus(mask, _shift(mask, -step, -step))), pal[2])
    rim(c, sil, RIM)
    return outline(c, sil)


def _pxl(c, img, x, y, color):
    c.px(x, y, color)


def _fly(c, img, x, y, seed, size=1.3):
    body = c.mask()
    c.blob(body, x, y, size, size * 0.72, seed, 0.4, 8)
    paint(img, body, (30, 28, 32))
    for dx in (-1.0, 1.0):
        wing = c.mask()
        c.line(wing, [(x + dx * 0.3, y - 0.4), (x + dx * 1.9, y - 1.5)], 1)
        paint(img, wing, (198, 202, 210))
    _pxl(c, img, x + 0.7, y - 0.3, (150, 44, 44))


def _blood(c, img, x, y, rx, ry, seed, pal=BLOOD):
    m = c.mask()
    c.blob(m, x, y, rx, ry, seed, 0.6, 12)
    paint(img, m, pal[1])
    core = c.mask()
    c.blob(core, x - rx * 0.15, y + ry * 0.12, rx * 0.55, ry * 0.5, seed + 1, 0.5, 8)
    paint(img, core, pal[2])


def _drip(c, img, x, y, ln, wd, seed, color):
    m = c.mask()
    c.line(m, [(x, y), (x - 0.4, y + ln * 0.55), (x + 0.2, y + ln)], wd)
    paint(img, m, color)
    drop = c.mask()
    c.blob(drop, x + 0.2, y + ln + 0.3, wd * 0.7, wd, seed, 0.4, 8)
    paint(img, drop, color)


def _seg(x0, y0, ang, ln, t0, t1, thick):
    ca, sa = math.cos(ang), math.sin(ang)
    xa, ya = x0 + ln * t0 * ca, y0 + ln * t0 * sa
    xb, yb = x0 + ln * t1 * ca, y0 + ln * t1 * sa
    return [(xa - thick * sa, ya + thick * ca), (xb - thick * sa, yb + thick * ca),
            (xb + thick * sa, yb - thick * ca), (xa + thick * sa, ya - thick * ca)]


def _boot(variant):
    W, H = 30, 21
    c = _Pad(W, H, K)
    pal = RUBBER[variant]
    sole_pal = SOLE[variant]
    sx, sy = ((1.0, 1.0), (0.9, 1.12), (1.14, 0.9))[variant]
    cx, cy = 15.0, 12.0

    def B(x, y):
        return (cx + (x - cx) * sx, cy + (y - cy) * sy)

    mud = c.mask()
    c.blob(mud, *B(15.0, 18.4), 10.8 * sx, 2.0 * sy, 601 + variant, 0.55, 18)
    paint(c.img, mud, (58, 50, 38))

    sole = c.mask()
    c.poly(sole, [B(x, y) for x, y in ((3.4, 17.0), (4.4, 14.2), (19.4, 13.4),
                                       (23.8, 14.8), (23.2, 17.8), (4.8, 18.4))])
    toe = c.mask()
    c.blob(toe, *B(4.6, 15.0), 3.0 * sx, 3.0 * sy, 602 + variant, 0.5, 12)
    heel = c.mask()
    c.poly(heel, [B(x, y) for x, y in ((19.2, 17.0), (23.6, 16.6), (23.0, 18.8), (19.4, 18.8))])
    shaft = c.mask()
    c.poly(shaft, [B(x, y) for x, y in ((18.6, 14.4), (17.8, 8.2), (24.0, 5.2),
                                        (27.6, 7.0), (27.8, 13.2), (23.0, 13.8))])
    cuff_o = c.mask()
    c.blob(cuff_o, *B(25.6, 7.4), 3.6 * sx, 3.2 * sy, 603 + variant, 0.35, 16)
    cuff_i = c.mask()
    c.blob(cuff_i, *B(26.8, 7.4), 1.9 * sx, 2.2 * sy, 604 + variant, 0.25, 14)
    cuff = minus(cuff_o, cuff_i)

    sil = union(sole, toe, heel, shaft, cuff_o)
    parts = [(heel, sole_pal), (sole, sole_pal), (shaft, pal), (toe, pal), (cuff, pal)]
    img = _render(c, sil, parts, pal[1], 610 + variant)

    paint(img, cuff_i, (26, 24, 26))
    inner = c.mask()
    c.line(inner, [B(25.2, 5.6), B(26.2, 5.2), B(27.6, 5.8)], 1)
    paint(img, inner, pal[2])

    hole = c.mask()
    c.blob(hole, *B(20.8, 10.6), 2.2 * sx, 1.6 * sy, 605 + variant, 0.55, 12)
    paint(img, hole, (24, 22, 24))
    lip = c.mask()
    c.line(lip, [B(18.7, 10.0), B(20.4, 9.0), B(22.6, 9.8)], 1)
    paint(img, lip, pal[0])
    _drip(c, img, *B(21.0, 10.8), 3.0 * sy, 1.1, 606 + variant, SLUDGE[2])
    _drip(c, img, *B(19.4, 10.4), 2.2 * sy, 0.9, 607 + variant, SLUDGE[1])

    seam = c.mask()
    c.line(seam, [B(4.8, 14.4), B(12.0, 14.0), B(19.4, 13.4)], 1)
    paint(img, seam, sole_pal[2])
    for x in (6.0, 8.6, 11.2, 13.8, 16.4, 19.0):
        notch = c.mask()
        c.line(notch, [B(x, 15.0), B(x + 0.5, 17.4)], 1)
        paint(img, notch, sole_pal[2])
    band = c.mask()
    c.line(band, [B(17.8, 9.0), B(21.0, 8.2), B(24.2, 7.4)], 1)
    paint(img, band, pal[2])
    shine = c.mask()
    c.line(shine, [B(22.8, 12.4), B(24.4, 9.0), B(25.0, 8.4)], 1)
    paint(img, shine, pal[0])

    if variant == 0:
        for bx, by, br in ((13.0, 16.4, 2.0), (9.0, 15.6, 1.4), (22.4, 15.6, 1.2)):
            m = c.mask()
            c.blob(m, *B(bx, by), br * sx, br * 0.7 * sy, 615 + int(bx), 0.6, 10)
            paint(img, m, WET)
        _pxl(c, img, *B(5.8, 16.0), (70, 60, 44))
    if variant == 1:
        for i in range(3):
            crack = c.mask()
            x0 = 20.0 + i * 2.0
            c.line(crack, [B(x0, 12.6), B(x0 + 1.2, 11.2), B(x0 + 0.6, 9.8)], 1)
            paint(img, crack, pal[0])
        mud2 = c.mask()
        c.blob(mud2, *B(7.4, 16.0), 3.4 * sx, 1.8 * sy, 617, 0.6, 12)
        paint(img, mud2, (74, 62, 44))
    if variant == 2:
        tear = c.mask()
        c.poly(tear, [B(x, y) for x, y in ((17.0, 13.4), (18.6, 11.6), (20.0, 13.8), (18.4, 14.6))])
        paint(img, tear, (30, 26, 26))
        _blood(c, img, 8.2, 15.0, 2.6, 1.5, 618)
        _fly(c, img, 6.4, 8.6, 619, 1.2)
    return img


def _bottle_cap(variant):
    W, H = 18, 14
    c = _Pad(W, H, K)
    pal = CAP[variant]
    ang = (0.0, 0.26, -0.16)[variant]
    rx, ry = ((5.6, 4.3), (5.1, 4.6), (6.4, 3.3))[variant]
    cx, cy = ((8.6, 7.0), (8.8, 6.6), (9.0, 7.3))[variant]
    ca, sa = math.cos(ang), math.sin(ang)

    def R(x, y):
        dx, dy = x - cx, y - cy
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    stain = c.mask()
    c.blob(stain, 13.6, 11.4, 3.6, 1.6, 621 + variant, 0.6, 14)
    paint(c.img, stain, (78, 58, 38))
    core = c.mask()
    c.blob(core, 13.4, 11.4, 1.9, 0.8, 622 + variant, 0.4, 10)
    paint(c.img, core, (54, 38, 24))

    crimp = c.mask()
    pts = []
    for j in range(20):
        a = math.tau * j / 20
        wob = 1.0 if j % 2 == 0 else 0.8
        pts.append(R(cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a) + 0.5))
    c.poly(crimp, pts)
    top = c.mask()
    c.poly(top, [R(cx + rx * 0.6 * math.cos(math.tau * j / 20),
                   cy + ry * 0.6 * math.sin(math.tau * j / 20) - 0.4) for j in range(20)])
    sil = union(crimp, top)
    img = _render(c, sil, [(crimp, pal), (top, pal)], pal[1], 630 + variant)

    for j in range(10):
        a = math.tau * (j + 0.5) / 10
        x0, y0 = R(cx + rx * 0.58 * math.cos(a), cy + ry * 0.58 * math.sin(a) + 0.4)
        x1, y1 = R(cx + rx * 0.96 * math.cos(a), cy + ry * 0.96 * math.sin(a) + 0.7)
        tooth = c.mask()
        c.line(tooth, [(x0, y0), (x1, y1)], 1)
        paint(img, tooth, pal[2])
    gloss = c.mask()
    c.line(gloss, [R(cx - 3.0, cy - 1.8), R(cx + 1.2, cy - 2.6)], 1)
    paint(img, gloss, pal[0])
    dent = c.mask()
    c.poly(dent, [R(cx - 1.0, cy + 0.6), R(cx + 1.8, cy - 0.2), R(cx + 2.4, cy + 1.4), R(cx - 0.4, cy + 1.8)])
    paint(img, dent, pal[2])

    if variant == 0:
        for rx0, ry0, rr in ((cx + 2.6, cy + 1.0, 1.5), (cx - 3.0, cy + 1.8, 1.1)):
            m = c.mask()
            c.blob(m, rx0, ry0, rr, rr * 0.8, 631 + int(rx0 + ry0), 0.6, 8)
            paint(img, m, CAP[0][1])
    if variant == 1:
        bend = c.mask()
        c.poly(bend, [R(cx + 2.4, cy + 2.6), R(cx + 4.8, cy + 1.8), R(cx + 3.4, cy + 3.4)])
        paint(img, bend, pal[0])
        _pxl(c, img, cx + 3.4, cy + 2.8, (30, 28, 30))
        _blood(c, img, 4.4, 11.6, 1.4, 0.9, 632)
    if variant == 2:
        crack = c.mask()
        c.line(crack, [R(cx - 1.0, cy - 2.6), R(cx + 0.2, cy - 0.4), R(cx - 0.8, cy + 1.8)], 1)
        paint(img, crack, (30, 28, 28))
        rust = c.mask()
        c.blob(rust, cx + 3.6, cy - 0.2, 1.3, 1.0, 633, 0.6, 8)
        paint(img, rust, CAP[0][2])
        _fly(c, img, 14.4, 4.2, 634, 1.1)
    return img


def _plastic_bag(variant):
    W, H = 28, 26
    c = _Pad(W, H, K)
    pal = BAG[variant]
    bx, by = ((13.4, 14.4), (14.2, 13.6), (13.0, 14.8))[variant]
    rx, ry = ((10.2, 8.4), (9.4, 9.2), (10.8, 8.0))[variant]

    puddle = c.mask()
    c.blob(puddle, 14.0, 22.2, 9.4, 1.8, 641 + variant, 0.55, 16)
    paint(c.img, puddle, (60, 52, 40))

    body = c.mask()
    c.blob(body, bx, by, rx, ry, 642 + variant, 0.75, 18)
    knot = c.mask()
    c.blob(knot, bx - 0.2, by - ry + 1.6, 2.0, 1.8, 643 + variant, 0.5, 10)
    tail_a = c.mask()
    c.blob(tail_a, bx - 2.2, by - ry - 0.8, 1.5, 2.2, 644 + variant, 0.55, 8)
    tail_b = c.mask()
    c.blob(tail_b, bx + 1.0, by - ry - 1.6, 1.3, 2.0, 645 + variant, 0.55, 8)
    bulge = c.mask()
    c.blob(bulge, bx + 4.6, by + 3.6, 4.6, 3.8, 646 + variant, 0.6, 14)

    sil = union(body, knot, tail_a, tail_b, bulge)
    img = _render(c, sil, [(body, pal), (bulge, pal), (knot, pal), (tail_a, pal), (tail_b, pal)],
                  pal[1], 650 + variant)

    for fx, fy, ln in ((bx - 4.2, by - 4.0, 4.6), (bx + 0.4, by - 5.2, 3.8),
                       (bx + 3.0, by - 2.0, 5.0)):
        fold = c.mask()
        c.line(fold, [(fx, fy), (fx + ln * 0.4, fy + 1.4), (fx + ln * 0.7, fy + 3.6)], 1)
        paint(img, fold, pal[2])
    fold2 = c.mask()
    c.line(fold2, [(bx - 3.0, by + 2.6), (bx + 4.2, by + 5.0)], 1)
    paint(img, fold2, pal[2])
    lip = c.mask()
    c.line(lip, [(bx - 2.0, by - 3.0), (bx - 4.6, by - 2.4), (bx - 6.6, by - 3.4)], 1)
    paint(img, lip, pal[0])
    twist = c.mask()
    c.line(twist, [(bx - 1.6, by - ry + 0.4), (bx - 1.4, by - ry - 1.4)], 1)
    paint(img, twist, pal[2])

    spot = c.mask()
    c.blob(spot, bx - 3.4, by + 4.8, 2.6, 1.9, 647 + variant, 0.6, 10)
    paint(img, spot, (66, 58, 44))
    wet = c.mask()
    c.blob(wet, bx + 4.8, by + 4.0, 2.6, 1.9, 648 + variant, 0.55, 10)
    paint(img, wet, pal[2])
    glow = c.mask()
    c.line(glow, [(bx + 3.0, by + 1.8), (bx + 5.4, by + 2.6), (bx + 6.4, by + 4.2)], 1)
    paint(img, glow, pal[0])

    tear = c.mask()
    c.poly(tear, [(bx + 7.4, by + 1.8), (bx + 8.8, by + 3.6), (bx + 7.0, by + 4.6)])
    paint(img, tear, (28, 26, 28))
    for i, (lx, ly, lx2, ly2) in enumerate((
            (bx + 7.8, by + 3.2, bx + 11.0, by + 1.2),
            (bx + 7.4, by + 4.2, bx + 10.4, by + 5.6),
            (bx + 8.2, by + 2.4, bx + 10.6, by - 0.2))):
        leg = c.mask()
        c.line(leg, [(lx, ly), (lx2, ly2)], 1)
        paint(img, leg, (36, 30, 26))
        tip = c.mask()
        c.blob(tip, lx2, ly2, 0.8, 0.6, 651 + i + variant * 4, 0.4, 6)
        paint(img, tip, (36, 30, 26))

    if variant == 0:
        _fly(c, img, 4.6, 8.2, 655, 1.2)
    if variant == 1:
        bulge2 = c.mask()
        c.blob(bulge2, bx - 4.8, by + 2.2, 3.4, 2.8, 656, 0.5, 12)
        paint(img, bulge2, pal[0])
        crease = c.mask()
        c.line(crease, [(bx - 7.4, by + 2.8), (bx - 4.6, by + 3.6)], 1)
        paint(img, crease, pal[2])
        _drip(c, img, bx - 5.4, by + 3.4, 3.0, 0.9, 657, SLUDGE[1])
    if variant == 2:
        _drip(c, img, bx - 6.0, by + 4.6, 3.4, 1.0, 658, SLUDGE[1])
        _drip(c, img, bx - 3.2, by + 5.2, 4.4, 1.2, 659, SLUDGE[2])
        _pxl(c, img, bx - 0.4, by - 1.0, (30, 28, 30))
    return img


def _sandwich(variant):
    W, H = 26, 19
    c = _Pad(W, H, K)
    pal = BREAD[variant]
    crust_pal = CRUST[variant]
    sx, sy = ((1.0, 1.0), (0.9, 1.1), (1.12, 0.92))[variant]
    cx, cy = 13.0, 9.2

    def B(x, y):
        return (cx + (x - cx) * sx, cy + (y - cy) * sy)

    stain = c.mask()
    c.blob(stain, *B(13.4, 16.2), 8.6 * sx, 1.5 * sy, 661 + variant, 0.6, 16)
    paint(c.img, stain, (66, 54, 38))

    crust = c.mask()
    c.poly(crust, [B(x, y) for x, y in ((2.8, 12.2), (3.8, 7.4), (7.4, 4.8), (13.6, 3.8),
                                        (19.8, 4.6), (22.8, 7.6), (23.2, 11.6), (20.6, 14.0),
                                        (6.0, 14.0))])
    bread = c.mask()
    c.poly(bread, [B(x, y) for x, y in ((4.0, 11.8), (4.8, 7.8), (8.0, 5.6), (13.4, 4.8),
                                        (19.0, 5.6), (21.4, 8.0), (21.6, 11.2), (19.2, 13.2),
                                        (6.4, 13.2))])
    meat = c.mask()
    c.poly(meat, [B(x, y) for x, y in ((4.4, 9.0), (8.0, 8.2), (10.4, 9.6), (13.2, 8.4),
                                       (16.4, 9.8), (19.2, 8.6), (20.8, 9.4), (20.4, 11.6),
                                       (17.0, 10.8), (14.0, 11.8), (11.0, 10.8), (8.2, 11.6),
                                       (4.6, 11.2))])
    cheese = c.mask()
    c.poly(cheese, [B(x, y) for x, y in ((16.2, 6.4), (20.6, 6.0), (20.2, 8.4), (16.0, 8.6))])

    bite = c.mask()
    c.blob(bite, *B(22.8, 6.0), 3.0 * sx, 2.6 * sy, 662 + variant, 0.6, 12)
    if variant == 1:
        crust, bread, meat, cheese = [minus(m, bite) for m in (crust, bread, meat, cheese)]

    sil = union(crust, bread, meat, cheese)
    img = _render(c, sil, [(crust, crust_pal), (bread, pal), (meat, MEAT), (cheese, LABEL)],
                  pal[1], 670 + variant)

    top_line = c.mask()
    c.line(top_line, [B(5.6, 7.6), B(9.0, 6.6), B(12.6, 7.4)], 1)
    paint(img, top_line, pal[0])
    top_line2 = c.mask()
    c.line(top_line2, [B(13.0, 6.0), B(16.4, 5.8), B(19.2, 6.8)], 1)
    paint(img, top_line2, pal[2])
    wob = c.mask()
    c.line(wob, [B(5.4, 10.4), B(8.8, 9.6), B(12.4, 10.8), B(16.4, 9.8), B(19.8, 10.6)], 1)
    paint(img, wob, MEAT[2])

    for mx, my, mr in ((7.6, 6.6, 2.4), (14.6, 5.6, 2.0), (18.6, 11.4, 1.5)):
        m = c.mask()
        c.blob(m, *B(mx, my), mr * sx, mr * 0.78 * sy, 671 + int(mx), 0.65, 10)
        paint(img, m, MOLD[1])
        m2 = c.mask()
        c.blob(m2, *B(mx + mr * 0.3, my + mr * 0.2), mr * 0.45 * sx, mr * 0.4 * sy, 672 + int(my), 0.5, 8)
        paint(img, m2, MOLD[2])
        for j in range(4):
            _pxl(c, img, *B(mx + math.cos(j * 1.7) * mr * 1.25, my + math.sin(j * 2.1) * mr * 0.95), MOLD[0])
    crust_line = c.mask()
    c.line(crust_line, [B(4.6, 12.6), B(8.0, 13.4), B(13.0, 13.4), B(19.0, 12.8)], 1)
    paint(img, crust_line, crust_pal[2])
    _pxl(c, img, *B(10.4, 12.0), (96, 74, 48))
    _pxl(c, img, *B(10.8, 12.4), (60, 44, 30))

    if variant == 0:
        crmb = c.mask()
        c.blob(crmb, *B(3.2, 15.4), 1.5, 0.8, 673, 0.6, 8)
        paint(img, crmb, pal[1])
        _pxl(c, img, *B(24.2, 13.2), pal[0])
        _fly(c, img, *B(15.8, 2.6), 674, 1.3)
    if variant == 1:
        _blood(c, img, *B(9.4, 12.2), 2.2, 1.1, 675)
        _pxl(c, img, *B(24.4, 11.8), pal[2])
        _fly(c, img, *B(6.4, 3.0), 676, 1.1)
    if variant == 2:
        for px0, py0 in ((2.6, 13.6), (4.2, 15.0), (23.4, 11.6), (22.4, 15.4), (6.6, 16.2)):
            crumb = c.mask()
            c.blob(crumb, *B(px0, py0), 0.9, 0.7, 677 + int(px0), 0.5, 6)
            paint(img, crumb, pal[1])
        _fly(c, img, *B(11.0, 2.2), 678, 1.4)
        _fly(c, img, *B(19.4, 3.2), 679, 1.0)
        _drip(c, img, *B(13.0, 11.6), 3.0, 0.9, 680, SLUDGE[1])
    return img


def _dead_rat(variant):
    W, H = 34, 22
    c = _Pad(W, H, K)
    pal = FUR[variant]
    sx, sy = ((1.0, 1.0), (1.1, 0.92), (0.92, 1.1))[variant]
    cx, cy = 17.0, 12.0

    def B(x, y):
        return (cx + (x - cx) * sx, cy + (y - cy) * sy)

    stain = c.mask()
    c.blob(stain, *B(17.0, 18.6), 11.4 * sx, 2.2 * sy, 681 + variant, 0.55, 18)
    paint(c.img, stain, (76, 34, 30))
    dark = c.mask()
    c.blob(dark, *B(17.6, 18.8), 7.2 * sx, 1.2 * sy, 682 + variant, 0.4, 14)
    paint(c.img, dark, (46, 18, 20))

    body = c.mask()
    c.blob(body, *B(17.6, 13.2), 8.8 * sx, 4.2 * sy, 683 + variant, 0.45, 18)
    belly = c.mask()
    c.blob(belly, *B(17.4, 14.2), 6.6 * sx, 2.7 * sy, 684 + variant, 0.4, 16)
    head = c.mask()
    c.blob(head, *B(8.6, 11.8), 3.8 * sx, 3.2 * sy, 685 + variant, 0.5, 14)
    snout = c.mask()
    c.poly(snout, [B(x, y) for x, y in ((5.6, 10.2), (2.2, 12.2), (5.8, 14.0))])
    ear = c.mask()
    c.blob(ear, *B(10.6, 8.8), 1.6 * sx, 1.4 * sy, 686 + variant, 0.5, 8)
    tail_a = c.mask()
    c.line(tail_a, [B(25.8, 13.8), B(29.6, 12.6), B(31.4, 9.6)], 1.0)
    tail_b = c.mask()
    c.line(tail_b, [B(31.4, 9.6), B(30.6, 7.4), B(31.6, 5.8)], 0.8)

    legs = []
    for i, (lx, ly, tx, ty) in enumerate((
            (12.4, 10.4, 11.4, 6.2), (16.0, 10.0, 16.2, 5.6),
            (19.8, 10.4, 20.4, 6.2), (23.0, 11.6, 24.4, 8.0))):
        leg = c.mask()
        c.line(leg, [B(lx, ly), B((lx + tx) * 0.5 + 0.4, (ly + ty) * 0.5 - 0.6), B(tx, ty)], 1.1)
        paw = c.mask()
        c.blob(paw, *B(tx, ty), 1.0 * sx, 0.8 * sy, 687 + i + variant * 5, 0.4, 6)
        legs.append((leg, paw))

    sil = union(body, head, snout, ear, tail_a, tail_b, *[m for pair in legs for m in pair])
    parts = [(body, pal), (head, pal), (snout, pal), (ear, pal), (belly, ramp3(BELLY, (166, 150, 138), (108, 94, 88))),
             (tail_a, pal), (tail_b, pal)]
    parts += [(pair[0], pal) for pair in legs]
    parts += [(pair[1], pal) for pair in legs]
    img = _render(c, sil, parts, pal[1], 690 + variant)

    socket = c.mask()
    c.blob(socket, *B(10.0, 11.4), 0.9, 0.8, 691, 0.4, 6)
    paint(img, socket, (32, 28, 26))
    eye = c.mask()
    c.blob(eye, *B(6.8, 11.0), 1.5, 1.3, 692, 0.35, 8)
    paint(img, eye, PALE)
    for dx, dy in ((-0.9, -1.0), (0.9, -1.0)):
        line_a = c.mask()
        c.line(line_a, [B(6.8 - dx, 11.0 - dy), B(6.8 + dx, 11.0 + dy)], 1)
        paint(img, line_a, (28, 24, 26))
    mouth = c.mask()
    c.blob(mouth, *B(3.6, 13.4), 1.6, 1.0, 693, 0.5, 8)
    paint(img, mouth, (44, 18, 22))
    _pxl(c, img, *B(2.8, 13.0), (238, 228, 206))
    _pxl(c, img, *B(3.8, 13.8), (238, 228, 206))
    whisk = c.mask()
    c.line(whisk, [B(2.8, 11.8), B(0.8, 11.0)], 1)
    paint(img, whisk, (196, 190, 176))

    nick = c.mask()
    c.blob(nick, *B(14.0, 15.4), 2.0, 0.9, 694, 0.5, 8)
    paint(img, nick, BLOOD[1])
    _blood(c, img, 3.6, 15.8, 2.4 * sx, 1.2 * sy, 695 + variant)

    for fx, fy in ((28.6, 4.6), (12.2, 3.4), (22.8, 3.0)):
        _fly(c, img, *B(fx, fy), 696 + int(fx) + variant * 3, 1.1)

    if variant == 0:
        _speck(c, img, B, 18.0, 12.0, 5, 697, pal[2])
        tooth = c.mask()
        c.line(tooth, [B(5.2, 13.8), B(6.2, 15.0)], 1)
        paint(img, tooth, PALE)
    if variant == 1:
        _blood(c, img, 20.0, 16.0, 3.0 * sx, 1.5 * sy, 698)
        _drip(c, img, *B(17.4, 16.0), 2.6, 0.9, 699, BLOOD[1])
    if variant == 2:
        _speck(c, img, B, 8.0, 9.8, 4, 700, (196, 190, 176))
        _pxl(c, img, *B(22.0, 14.4), pal[0])
        _pxl(c, img, *B(21.0, 15.2), (30, 28, 30))
    return img


def _bandage(variant):
    W, H = 30, 16
    c = _Pad(W, H, K)
    pal = BANDAGE[variant]
    rx = (5.4, 5.0, 5.8)[variant]
    roll_x, roll_y = ((21.8, 7.2), (20.6, 8.0), (22.4, 6.8))[variant]
    left = (3.6, 5.0, 2.8)[variant]

    def B(x, y):
        return (x, y)

    stain = c.mask()
    c.blob(stain, 14.0, 12.8, 9.0, 2.0, 711 + variant, 0.6, 16)
    paint(c.img, stain, (72, 38, 32))

    strip = c.mask()
    c.poly(strip, [(roll_x - 1.6, roll_y - 2.8), (14.0, 4.2), (10.4, 5.4),
                   (left + 2.6, 4.8), (left, 6.4), (left + 0.6, 8.4),
                   (left + 3.4, 8.6), (10.8, 9.6), (14.6, 8.8), (roll_x - 1.2, 9.8)])
    outer = c.mask()
    c.blob(outer, roll_x, roll_y, rx, rx * 0.94, 712 + variant, 0.45, 20)
    sil = union(outer, strip)
    img = _render(c, sil, [(strip, pal), (outer, pal)], pal[1], 720 + variant)

    for i, rr in enumerate((rx * 0.82, rx * 0.6, rx * 0.38)):
        ring = c.mask()
        c.blob(ring, roll_x, roll_y, rr, rr * 0.94, 721 + i + variant * 3, 0.3, 16)
        paint(img, ring, pal[(i + 1) % 2])
        edge = c.mask()
        c.line(edge, [(roll_x - rr + 0.5, roll_y + 0.5), (roll_x + rr - 0.5, roll_y - 0.4)], 1)
        paint(img, edge, pal[2])
    hole = c.mask()
    c.blob(hole, roll_x, roll_y, 1.2, 1.2, 722 + variant, 0.3, 8)
    paint(img, hole, (38, 30, 26))

    fray = c.mask()
    c.line(fray, [(left + 0.2, 6.2), (left - 0.8, 5.2)], 1)
    paint(img, fray, pal[0])
    fray2 = c.mask()
    c.line(fray2, [(left + 0.6, 8.4), (left - 0.6, 9.4)], 1)
    paint(img, fray2, pal[0])
    weave = c.mask()
    for j in range(4):
        c.line(weave, [(8.0 + j * 3.0, 5.0), (9.2 + j * 3.0, 9.0)], 1)
    paint(img, inter(weave, strip), pal[2])

    blood_ink = ((12.4, 7.4, 3.8, 2.0), (9.4, 7.8, 3.2, 1.7), (15.0, 7.0, 2.4, 1.4))[variant]
    _blood(c, img, blood_ink[0], blood_ink[1], blood_ink[2], blood_ink[3], 723 + variant)
    edge_blood = c.mask()
    c.blob(edge_blood, roll_x - rx + 1.4, roll_y + 2.4, 1.6, 1.3, 724 + variant, 0.5, 8)
    paint(img, edge_blood, BLOOD[1])
    _drip(c, img, blood_ink[0] - 1.6, blood_ink[1] + 1.0, 3.2, 0.9, 725 + variant, BLOOD[2])

    for sx0, sy0 in ((6.0, 9.0), (16.0, 4.8), (13.0, 9.8), (18.4, 10.8)):
        _pxl(c, img, sx0, sy0, (84, 74, 58))
    if variant == 1:
        _speck(c, img, B, 14.0, 7.4, 5, 726, (78, 68, 54))
        _pxl(c, img, 15.6, 5.6, (40, 34, 30))
    if variant == 2:
        _blood(c, img, 17.8, 4.4, 2.2, 1.2, 727)
        _fly(c, img, 6.4, 3.4, 728, 1.1)
    return img


def _cigarette(variant):
    W, H = 24, 13
    c = _Pad(W, H, K)
    pal = ASH
    ax, ay = ((11.8, 10.0), (12.2, 9.8), (11.4, 10.2))[variant]

    def B(x, y):
        return (x, y)

    stain = c.mask()
    c.blob(stain, ax, ay + 0.2, 9.4, 2.4, 731 + variant, 0.6, 18)
    paint(c.img, stain, (82, 66, 48))
    ash = c.mask()
    c.blob(ash, ax, ay, 8.4, 1.9, 732 + variant, 0.55, 18)
    paint(c.img, ash, (132, 128, 124))
    ash2 = c.mask()
    c.blob(ash2, ax + 1.0, ay + 0.4, 5.2, 1.1, 733 + variant, 0.4, 14)
    paint(c.img, ash2, (92, 90, 92))

    b1 = c.mask()
    c.poly(b1, _seg(2.2, 4.2, 0.03, 8.2, 0.0, 1.0, 1.1))
    b2 = c.mask()
    c.poly(b2, _seg(20.8, 7.8, math.pi - 0.08, 7.4, 0.0, 1.0, 1.05))
    b3 = c.mask()
    c.poly(b3, _seg(5.2, 9.6, 0.02, 6.2, 0.0, 1.0, 0.7))

    sil = union(b1, b2, b3)
    img = _render(c, sil, [(b1, pal), (b2, pal), (b3, pal)], pal[1], 740 + variant)

    paint(img, b1, PAPER)
    paint(img, b2, PAPER)
    paint(img, b3, PAPER)
    f1 = c.mask()
    c.poly(f1, _seg(2.2, 4.2, 0.03, 8.2, 0.0, 0.3, 1.1))
    f2 = c.mask()
    c.poly(f2, _seg(20.8, 7.8, math.pi - 0.08, 7.4, 0.0, 0.3, 1.05))
    f3 = c.mask()
    c.poly(f3, _seg(5.2, 9.6, 0.02, 6.2, 0.0, 0.28, 0.7))
    paint(img, f1, FILTER)
    paint(img, f2, FILTER)
    paint(img, f3, FILTER)
    e1 = c.mask()
    c.poly(e1, _seg(2.2, 4.2, 0.03, 8.2, 0.88, 1.0, 1.1))
    e2 = c.mask()
    c.poly(e2, _seg(20.8, 7.8, math.pi - 0.08, 7.4, 0.88, 1.0, 1.05))
    e3 = c.mask()
    c.poly(e3, _seg(5.2, 9.6, 0.02, 6.2, 0.85, 1.0, 0.7))
    paint(img, e1, TOBACCO)
    paint(img, e2, TOBACCO)
    paint(img, e3, TOBACCO)
    _pxl(c, img, *B(10.2, 4.4), (164, 156, 140))
    _pxl(c, img, *B(10.6, 4.8), (70, 56, 38))
    _pxl(c, img, *B(2.8, 4.6), (152, 66, 42))
    _pxl(c, img, *B(14.0, 7.4), (76, 60, 40))
    _pxl(c, img, *B(10.6, 9.4), (70, 56, 38))

    if variant == 1:
        crush = c.mask()
        c.poly(crush, _seg(15.0, 10.6, 0.02, 4.4, 0.0, 1.0, 0.55))
        paint(img, crush, pal[1])
        _pxl(c, img, 18.6, 10.0, (150, 60, 40))
    if variant == 2:
        for j, (ex, ey) in enumerate(((8.0, 11.6), (19.0, 10.8), (5.2, 9.4))):
            m = c.mask()
            c.blob(m, ex, ey, 0.8, 0.5, 742 + j, 0.4, 6)
            paint(img, m, (52, 44, 36))
        _fly(c, img, 4.0, 3.4, 743, 1.2)
    if variant == 0:
        _fly(c, img, 20.0, 7.0, 744, 1.0)
        _pxl(c, img, 4.2, 5.0, (196, 188, 168))
    return img


def _holey_sock(variant):
    W, H = 24, 26
    c = _Pad(W, H, K)
    pal = SOCK[variant]
    sx, sy = ((1.0, 1.0), (1.08, 0.94), (0.92, 1.1))[variant]
    cx, cy = 12.0, 13.0

    def B(x, y):
        return (cx + (x - cx) * sx, cy + (y - cy) * sy)

    stain = c.mask()
    c.blob(stain, *B(12.4, 23.4), 8.2 * sx, 1.6 * sy, 751 + variant, 0.6, 16)
    paint(c.img, stain, (66, 54, 40))

    tube = c.mask()
    c.poly(tube, [B(x, y) for x, y in ((8.2, 3.4), (14.8, 3.2), (15.6, 11.6),
                                       (11.4, 16.4), (8.0, 11.0))])
    cuff = c.mask()
    c.poly(cuff, [B(x, y) for x, y in ((7.8, 2.8), (15.2, 2.6), (15.4, 6.4), (7.9, 6.6))])
    heel = c.mask()
    c.blob(heel, *B(17.6, 20.6), 3.6 * sx, 3.2 * sy, 752 + variant, 0.45, 14)
    foot = c.mask()
    c.poly(foot, [B(x, y) for x, y in ((10.0, 15.8), (16.0, 15.2), (19.4, 17.6),
                                       (20.8, 20.4), (20.2, 23.0), (10.2, 23.2), (8.2, 20.0))])
    toe = c.mask()
    c.blob(toe, *B(19.4, 21.2), 2.6 * sx, 2.4 * sy, 753 + variant, 0.4, 12)

    sil = union(tube, cuff, heel, foot, toe)
    img = _render(c, sil, [(tube, pal), (foot, pal), (heel, pal), (toe, pal), (cuff, pal)],
                  pal[1], 760 + variant)

    opening = c.mask()
    c.blob(opening, *B(11.5, 4.0), 2.9 * sx, 1.3 * sy, 761 + variant, 0.4, 12)
    paint(img, opening, (34, 30, 32))
    for j in range(5):
        rib = c.mask()
        c.line(rib, [B(8.6 + j * 1.5, 2.8), B(8.8 + j * 1.5, 4.2)], 1)
        paint(img, rib, pal[2])
    toe_line = c.mask()
    c.line(toe_line, [B(16.4, 17.4), B(19.4, 18.2), B(20.4, 20.0)], 1)
    paint(img, toe_line, pal[2])

    hx, hy = ((19.8, 21.0), (17.4, 19.0), (10.6, 8.8))[variant]
    hole = c.mask()
    c.blob(hole, *B(hx, hy), 2.1 * sx, 1.7 * sy, 754 + variant, 0.65, 10)
    paint(img, hole, (32, 28, 30))
    for j in range(6):
        a = math.tau * j / 6
        frays = c.mask()
        c.line(frays, [B(hx + math.cos(a) * 1.5, hy + math.sin(a) * 1.1),
                       B(hx + math.cos(a) * 2.6, hy + math.sin(a) * 1.8)], 1)
        paint(img, frays, pal[0])
    dirt_spot = c.mask()
    c.blob(dirt_spot, *B(14.4, 19.8), 2.8, 1.6, 756 + variant, 0.6, 10)
    paint(img, dirt_spot, (96, 76, 54))
    _drip(c, img, *B(13.2, 20.4), 2.4, 0.8, 7565 + variant, (74, 58, 40))

    if variant == 0:
        _pxl(c, img, *B(10.2, 13.0), pal[2])
        _pxl(c, img, *B(11.6, 11.6), pal[0])
    if variant == 1:
        patch = c.mask()
        c.poly(patch, [B(x, y) for x, y in ((9.0, 12.6), (12.8, 11.8), (13.4, 14.8), (9.6, 15.4))])
        paint(img, patch, pal[0])
        stitch = c.mask()
        c.line(stitch, [B(9.2, 12.8), B(13.0, 12.2)], 1)
        paint(img, stitch, pal[2])
        _fly(c, img, *B(6.0, 9.0), 758, 1.1)
    if variant == 2:
        stripe = c.mask()
        c.poly(stripe, [B(x, y) for x, y in ((8.6, 8.4), (15.2, 8.0), (15.0, 9.8), (8.6, 10.2))])
        paint(img, stripe, (128, 58, 52))
        _drip(c, img, *B(9.0, 15.0), 3.0, 0.9, 759, SLUDGE[1])
    return img


def _gum(variant):
    W, H = 20, 14
    c = _Pad(W, H, K)
    pal = GUM[variant]
    sx, sy = ((1.0, 1.0), (1.16, 0.86), (0.9, 1.12))[variant]
    cx, cy = 9.4, 7.6

    def B(x, y):
        return (cx + (x - cx) * sx, cy + (y - cy) * sy)

    shadow = c.mask()
    c.blob(shadow, *B(9.8, 9.6), 7.4 * sx, 2.0 * sy, 761 + variant, 0.5, 16)
    paint(c.img, shadow, (58, 48, 42))

    body = c.mask()
    c.blob(body, *B(9.4, 7.4), 7.0 * sx, 2.8 * sy, 762 + variant, 0.75, 18)
    skirt = c.mask()
    c.blob(skirt, *B(9.6, 8.8), 5.6 * sx, 1.5 * sy, 763 + variant, 0.6, 14)
    sil = union(body, skirt)
    img = _render(c, sil, [(body, pal), (skirt, pal)], pal[1], 770 + variant)

    tread = c.mask()
    for j in range(6):
        x0 = 3.8 + j * 1.9
        c.line(tread, [B(x0, 6.2), B(x0 + 1.1, 9.2)], 1)
    paint(img, tread, pal[2])
    tread_line = c.mask()
    c.line(tread_line, [B(3.6, 6.0), B(8.4, 5.4), B(13.0, 6.0)], 1)
    paint(img, tread_line, pal[2])
    rim = c.mask()
    c.line(rim, [B(4.6, 6.2), B(6.8, 4.8), B(10.4, 4.6), B(13.0, 5.4)], 1)
    paint(img, rim, pal[0])
    _pxl(c, img, *B(5.4, 5.6), pal[0])
    _pxl(c, img, *B(11.8, 5.2), pal[0])

    hair = c.mask()
    c.line(hair, [B(4.4, 10.0), B(7.0, 8.8), B(9.4, 9.6), B(11.6, 8.6)], 1)
    paint(img, hair, (44, 38, 34))
    _pxl(c, img, *B(14.4, 8.4), pal[2])
    _pxl(c, img, *B(14.0, 9.0), pal[2])
    if variant == 0:
        _pxl(c, img, *B(12.8, 7.8), (60, 46, 44))
        _pxl(c, img, *B(6.0, 8.6), (96, 70, 66))
    if variant == 1:
        _drip(c, img, *B(15.0, 8.2), 2.2, 0.7, 766, SLUDGE[1])
        _pxl(c, img, *B(13.4, 9.0), (84, 66, 48))
    if variant == 2:
        _drip(c, img, *B(15.6, 7.0), 2.6, 0.8, 767, SLUDGE[1])
        _pxl(c, img, *B(6.0, 10.2), (66, 56, 44))
        _pxl(c, img, *B(8.2, 10.4), (66, 56, 44))
    return img


def _vodka(variant):
    W, H = 26, 20
    c = _Pad(W, H, K)
    pal = GLASS[variant]
    sx, sy = ((1.0, 1.0), (1.1, 0.92), (0.9, 1.1))[variant]
    cx, cy = 12.0, 11.4

    def B(x, y):
        return (cx + (x - cx) * sx, cy + (y - cy) * sy)

    puddle = c.mask()
    c.blob(puddle, *B(12.4, 17.0), 9.6 * sx, 2.2 * sy, 771 + variant, 0.6, 18)
    paint(c.img, puddle, (100, 108, 104))
    wet = c.mask()
    c.blob(wet, *B(12.0, 17.0), 5.8 * sx, 1.2 * sy, 772 + variant, 0.4, 14)
    paint(c.img, wet, (58, 66, 60))

    body = c.mask()
    c.poly(body, [B(x, y) for x, y in ((3.8, 9.4), (4.2, 14.2), (8.6, 15.4), (15.0, 14.6),
                                       (16.0, 10.6), (14.6, 8.4), (5.2, 8.6))])
    neck = c.mask()
    if variant == 2:
        c.poly(neck, [B(x, y) for x, y in ((14.6, 10.2), (18.4, 9.2), (19.2, 11.8), (15.2, 12.6))])
    else:
        c.poly(neck, [B(x, y) for x, y in ((14.8, 9.2), (19.8, 8.4), (20.4, 10.8), (15.2, 12.0))])
    label = c.mask()
    c.poly(label, [B(x, y) for x, y in ((6.0, 9.4), (12.4, 9.0), (12.6, 13.4), (6.2, 13.8))])

    sil = union(body, neck, label)
    img = _render(c, sil, [(body, pal), (neck, pal), (label, LABEL)], pal[1], 780 + variant)

    jag = c.mask()
    c.poly(jag, [B(x, y) for x, y in ((19.4, 8.2), (20.6, 9.0), (19.8, 9.6), (21.0, 10.4), (19.8, 11.0))])
    paint(img, jag, pal[0])
    for j in range(3):
        cut = c.mask()
        c.line(cut, [B(19.2 + j * 0.5, 9.0 + j * 0.6), B(20.4 + j * 0.5, 9.4 + j * 0.6)], 1)
        paint(img, cut, (30, 28, 28))
    band = c.mask()
    c.poly(band, [B(x, y) for x, y in ((6.6, 10.8), (12.4, 10.4), (12.5, 12.0), (6.7, 12.4))])
    paint(img, band, (124, 56, 48))
    shine = c.mask()
    c.line(shine, [B(6.0, 9.6), B(9.4, 9.4), B(13.6, 9.2)], 1)
    paint(img, shine, pal[0])

    for j, (gx, gy, gw, gh) in enumerate((
            (18.6, 13.6, 2.6, 1.8), (21.0, 15.0, 2.0, 1.4), (16.4, 16.4, 2.2, 1.2),
            (22.4, 12.0, 1.6, 1.8))):
        shard = c.mask()
        c.poly(shard, [B(gx, gy), B(gx + gw, gy + 1.0), B(gx + gw * 0.4, gy - gh)])
        paint(img, shard, pal[j % 2])
        edge = c.mask()
        c.line(edge, [B(gx, gy), B(gx + gw * 0.4, gy - gh)], 1)
        paint(img, edge, (34, 40, 42))
    if variant == 0:
        _pxl(c, img, *B(11.0, 12.2), pal[0])
        _fly(c, img, *B(6.4, 4.4), 781, 1.2)
    if variant == 1:
        _blood(c, img, *B(9.0, 15.4), 2.6, 1.2, 782)
        for j in range(4):
            _pxl(c, img, *B(7.0 + j * 2.6, 7.4), pal[2])
    if variant == 2:
        _drip(c, img, *B(4.4, 15.2), 3.0, 1.0, 783, SLUDGE[1])
        _fly(c, img, *B(17.0, 4.0), 784, 1.0)
        _pxl(c, img, *B(13.8, 14.8), (34, 40, 42))
    return img


def _speck(c, img, B, x, y, count, seed, color):
    rng = random.Random(seed)
    for _ in range(count):
        dx = rng.uniform(-2.4, 2.4)
        dy = rng.uniform(-1.4, 1.4)
        _pxl(c, img, *B(x + dx, y + dy), color)


PROPS = {
    "boot": {"draw": _boot, "variants": 3, "world_ws": [14.0, 18.0, 24.0], "junk": True},
    "bottle_cap": {"draw": _bottle_cap, "variants": 3, "world_ws": [9.0, 12.0, 15.0], "junk": True},
    "plastic_bag": {"draw": _plastic_bag, "variants": 3, "world_ws": [13.0, 17.0, 23.0], "junk": True},
    "sandwich": {"draw": _sandwich, "variants": 3, "world_ws": [11.0, 15.0, 20.0], "junk": True},
    "dead_rat": {"draw": _dead_rat, "variants": 3, "world_ws": [13.0, 18.0, 24.0], "junk": True},
    "bandage": {"draw": _bandage, "variants": 3, "world_ws": [10.0, 14.0, 19.0], "junk": True},
    "cigarette": {"draw": _cigarette, "variants": 3, "world_ws": [8.0, 11.0, 14.0], "junk": True},
    "holey_sock": {"draw": _holey_sock, "variants": 3, "world_ws": [11.0, 15.0, 20.0], "junk": True},
    "gum": {"draw": _gum, "variants": 3, "world_ws": [8.0, 11.0, 15.0], "junk": True},
    "vodka": {"draw": _vodka, "variants": 3, "world_ws": [10.0, 13.0, 17.0], "junk": True},
}
