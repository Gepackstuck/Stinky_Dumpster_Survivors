"""Декорации арены, партия junk2: смятая банка энергетика, рыба-скелет на газете, недоеденный
хот-дог, мятый купон, кровавая тряпка, кость-дубина с изолентой, кастрюля с отбитой эмалью,
каска с глазом внутри, челюсть с золотым зубом на подстилке, пакет прокисшего молока."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import layers
from gen_art import BLACK, inter, minus, paint, px, union
from layers import KCanvas, ramp3

K = 4.0 / 3.0
RIM = (70, 66, 78)


def _render(c, sil, parts, seed, base):
    rng = random.Random(seed)
    layers.silhouette(c, sil, base)
    layers.volume(c, parts, rng)
    layers.rim(c, sil, RIM)
    layers.material(c, parts, rng)
    layers.accessories(c, [], rng)
    layers.eyes(c, [], rng)
    return layers.outline(c, sil)

CAN_BLUE = ramp3((166, 180, 198), (100, 114, 136), (52, 60, 78))
CAN_STEEL = ramp3((226, 228, 232), (158, 162, 170), (86, 90, 100))
CAN_OLIVE = ramp3((178, 178, 150), (126, 126, 100), (74, 74, 56))
METAL = ramp3((206, 210, 216), (146, 150, 160), (84, 88, 98))
PAPER_GREY = ramp3((220, 216, 202), (182, 176, 158), (128, 122, 106))
PAPER_BROWN = ramp3((210, 192, 164), (168, 148, 118), (114, 98, 74))
PAPER_BLUE = ramp3((194, 202, 208), (152, 160, 170), (102, 110, 120))
BONE = ramp3((238, 232, 208), (196, 186, 154), (130, 120, 94))
BONE_GREY = ramp3((222, 220, 206), (174, 170, 152), (112, 108, 94))
BUN = ramp3((224, 190, 134), (180, 140, 84), (120, 88, 46))
BUN_DARK = ramp3((194, 154, 102), (148, 110, 64), (94, 66, 36))
BUN_PALE = ramp3((208, 200, 178), (164, 154, 130), (110, 102, 84))
SAUSAGE = ramp3((178, 86, 64), (122, 50, 36), (72, 28, 20))
SAUSAGE_DARK = ramp3((148, 68, 54), (98, 42, 34), (56, 24, 20))
OCHRE = ramp3((208, 174, 106), (160, 124, 62), (104, 78, 34))
BLOOD = ramp3((166, 40, 44), (108, 20, 26), (62, 12, 18))
CLOTH_GREY = ramp3((188, 184, 174), (138, 134, 126), (86, 82, 76))
CLOTH_BLUE = ramp3((162, 174, 186), (110, 122, 138), (64, 74, 88))
CLOTH_BROWN = ramp3((178, 150, 118), (128, 102, 74), (78, 60, 42))
TAPE = ramp3((160, 158, 150), (110, 108, 102), (64, 62, 60))
ENAMEL = ramp3((230, 230, 222), (178, 178, 168), (118, 118, 110))
ENAMEL_BLUE = ramp3((178, 192, 202), (122, 138, 150), (72, 84, 96))
ENAMEL_BROWN = ramp3((194, 178, 154), (146, 130, 106), (94, 82, 64))
GOLD = ramp3((224, 196, 128), (178, 142, 66), (114, 86, 34))
STINK = ramp3((152, 144, 98), (110, 102, 64), (68, 62, 36))
CURD = ramp3((204, 196, 158), (152, 144, 106), (102, 96, 66))
DIRT = ramp3((140, 114, 80), (100, 78, 52), (60, 46, 30))
MAT_DARK = ramp3((106, 94, 86), (72, 62, 56), (44, 38, 34))
RUST = ramp3((198, 130, 70), (148, 84, 36), (88, 46, 18))


def _ellipse(c, cx, cy, rx, ry, ang, n=20):
    m = c.mask()
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for j in range(n):
        t = math.tau * j / n
        ex = rx * math.cos(t)
        ey = ry * math.sin(t)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    c.poly(m, pts)
    return m


def _rot_pts(cx, cy, hw, hh, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
            for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]


def _quad(c, pts, seed, amp=0.6):
    rng = random.Random(seed)
    loop = []
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        steps = max(2, int(round(math.dist((x0, y0), (x1, y1)))))
        for s in range(steps):
            t = s / float(steps)
            loop.append((x0 + (x1 - x0) * t + rng.uniform(-amp, amp),
                         y0 + (y1 - y0) * t + rng.uniform(-amp, amp)))
    m = c.mask()
    c.poly(m, loop)
    return m


def _crease(c, img, pts, dark, light, region=None):
    m = c.mask()
    c.line(m, pts, 1)
    if region is not None:
        m = inter(m, region)
    paint(img, m, dark)
    m2 = c.mask()
    c.line(m2, [(x, y - 1.2) for x, y in pts], 1)
    if region is not None:
        m2 = inter(m2, region)
    paint(img, m2, light)


def _stain(c, img, cx, cy, rx, ry, ramp, seed, shine=None):
    m = c.mask()
    c.blob(m, cx, cy, rx, ry, seed, 0.75, 18)
    paint(img, m, ramp[1])
    core = c.mask()
    c.blob(core, cx + rx * 0.1, cy + ry * 0.1, rx * 0.55, ry * 0.5, seed + 1, 0.6, 14)
    paint(img, core, ramp[2])
    if shine is not None:
        hi = c.mask()
        c.blob(hi, cx - rx * 0.32, cy - ry * 0.34, rx * 0.26, ry * 0.18, seed + 2, 0.4, 10)
        paint(img, hi, shine)


def _drip(c, img, x, y0, y1, w, color, seed=0):
    m = c.mask()
    c.line(m, [(x, y0), (x + 0.4, (y0 + y1) * 0.5), (x, y1)], w)
    paint(img, m, color)
    d = c.mask()
    c.blob(d, x, y1 + 0.7, w * 0.85, w * 1.2, seed + int(round(x * 5)), 0.3, 8)
    paint(img, d, color)


def _flies(c, img, spots):
    for i in range(len(spots)):
        x, y, a = spots[i]
        body = c.mask()
        c.blob(body, x, y, 0.9, 0.7, 900 + i * 7 + int(x), 0.4, 8)
        paint(img, body, (32, 30, 36))
        wl = c.mask()
        c.line(wl, [(x - 0.3, y - 0.5), (x - 1.7, y - 1.4 - a * 0.5)], 1)
        paint(img, wl, (162, 166, 174))
        wr = c.mask()
        c.line(wr, [(x + 0.3, y - 0.5), (x + 1.7, y - 1.3 + a * 0.5)], 1)
        paint(img, wr, (162, 166, 174))


def _spots(c, img, spots, region, ramp, seed):
    for i in range(len(spots)):
        x, y, r = spots[i]
        m = c.mask()
        c.blob(m, x, y, r, r * 0.75, seed + i, 0.6, 10)
        paint(img, inter(m, region), ramp[1])
        m2 = c.mask()
        c.blob(m2, x + r * 0.2, y + r * 0.15, r * 0.45, r * 0.35, seed + i + 40, 0.5, 8)
        paint(img, inter(m2, region), ramp[2])


def _energy_can(variant):
    if variant == 0:
        W, H, ramp, seed, band, ang = 24.0, 14.0, CAN_BLUE, 701, (172, 94, 42), -0.08
    elif variant == 1:
        W, H, ramp, seed, band, ang = 21.0, 15.0, CAN_STEEL, 721, (144, 52, 46), 0.14
    else:
        W, H, ramp, seed, band, ang = 26.0, 13.0, CAN_OLIVE, 741, (92, 96, 74), -0.18
    c = KCanvas(W, H, K)
    cx = W * 0.46
    cy = H * 0.44
    dx = math.cos(ang)
    dy = math.sin(ang)
    half_len = W * 0.34
    rad = H * 0.21
    body = _quad(c, _rot_pts(cx, cy, half_len, rad, ang), seed, 0.45)
    end_a = _ellipse(c, cx - dx * half_len, cy - dy * half_len, rad * 1.02, rad, ang, 16)
    end_b = _ellipse(c, cx + dx * half_len, cy + dy * half_len, rad * 1.02, rad, ang, 16)
    body = union(body, end_a, end_b)
    notch = c.mask()
    nx = cx + dx * half_len * 0.34
    ny = cy + dy * half_len * 0.34
    c.poly(notch, [(nx - 1.8, ny - rad * 1.4), (nx + 0.6, ny - rad * 0.1), (nx + 2.2, ny - rad * 1.4)])
    body = minus(body, notch)
    cap = c.mask()
    c.blob(cap, cx + dx * half_len, cy + dy * half_len, W * 0.05, rad * 1.04, seed + 1, 0.25, 14)
    heel = c.mask()
    c.blob(heel, cx - dx * half_len, cy - dy * half_len, W * 0.035, rad * 0.95, seed + 2, 0.25, 12)
    sil = union(body, cap, heel)
    parts = [(inter(cap, sil), METAL), (inter(heel, sil), METAL), (inter(body, sil), ramp)]
    img = _render(c, sil, parts, seed, ramp[1])

    for t in (0.24, 0.52, 0.78):
        gx = cx - dx * half_len + dx * half_len * 2.0 * t
        gy = cy - dy * half_len + dy * half_len * 2.0 * t
        groove = c.mask()
        c.line(groove, [(gx - dy * rad * 1.1, gy + dx * rad * 1.1),
                        (gx + dy * rad * 1.1, gy - dx * rad * 1.1)], 1)
        paint(img, inter(groove, body), ramp[2])
        light = c.mask()
        c.line(light, [(gx + dx * 1.0 - dy * rad * 1.0, gy + dy * 1.0 + dx * rad * 1.0),
                       (gx + dx * 1.0 + dy * rad * 1.0, gy + dy * 1.0 - dx * rad * 1.0)], 1)
        paint(img, inter(light, body), ramp[0])

    label = _quad(c, _rot_pts(cx + dx * half_len * 0.1, cy + dy * half_len * 0.1, half_len * 0.16, rad * 1.05, ang), seed + 3, 0.3)
    paint(img, inter(label, body), band)
    stripe = c.mask()
    c.line(stripe, [(cx + dx * half_len * 0.1 - dx * half_len * 0.1 - dy * rad, cy + dy * half_len * 0.1 - dy * half_len * 0.1 + dx * rad),
                    (cx + dx * half_len * 0.1 - dx * half_len * 0.1 + dy * rad, cy + dy * half_len * 0.1 - dy * half_len * 0.1 - dx * rad)], 1)
    paint(img, inter(stripe, body), (58, 54, 48))
    stripe2 = c.mask()
    c.line(stripe2, [(cx + dx * half_len * 0.1 + dx * half_len * 0.1 - dy * rad, cy + dy * half_len * 0.1 + dy * half_len * 0.1 + dx * rad),
                     (cx + dx * half_len * 0.1 + dx * half_len * 0.1 + dy * rad, cy + dy * half_len * 0.1 + dy * half_len * 0.1 - dx * rad)], 1)
    paint(img, inter(stripe2, body), (58, 54, 48))

    for k in range(3):
        spot = c.mask()
        sx = cx - dx * half_len * 0.55 + dx * half_len * 1.1 * (k / 2.0)
        sy = cy - dy * half_len * 0.55 + dy * half_len * 1.1 * (k / 2.0)
        c.blob(spot, sx + dy * rad * 0.7, sy - dx * rad * 0.7, 1.2, 0.8, seed + 30 + k, 0.6, 10)
        paint(img, inter(spot, body), RUST[1])
        bit = c.mask()
        c.blob(bit, sx + dy * rad * 0.9, sy - dx * rad * 0.9, 0.5, 0.4, seed + 50 + k, 0.4, 6)
        paint(img, inter(bit, body), RUST[2])

    _crease(c, img, [(nx - 1.2, ny - rad * 0.9), (nx + 0.2, ny + rad * 0.2), (nx + 1.8, ny - rad * 0.7)],
            ramp[2], ramp[0], body)
    _crease(c, img, [(cx - dx * half_len * 0.1 - dy * rad * 0.6, cy - dy * half_len * 0.1 + dx * rad * 0.6),
                     (cx - dx * half_len * 0.02, cy - dy * half_len * 0.02),
                     (cx - dx * half_len * 0.06 - dy * rad * 0.5, cy - dy * half_len * 0.06 + dx * rad * 0.5)],
            ramp[2], ramp[0], body)

    lip = c.mask()
    c.line(lip, [(cx + dx * half_len - dy * rad * 0.9, cy + dy * half_len + dx * rad * 0.9),
                 (cx + dx * half_len + dy * rad * 0.9, cy + dy * half_len - dx * rad * 0.9)], 1)
    paint(img, inter(lip, cap), METAL[2])
    tab = c.mask()
    c.blob(tab, cx + dx * half_len, cy + dy * half_len, W * 0.03, rad * 0.55, seed + 60, 0.3, 10)
    paint(img, inter(tab, cap), METAL[2])
    pull = c.mask()
    c.line(pull, [(cx + dx * half_len - 0.8, cy + dy * half_len), (cx + dx * half_len + 0.6, cy + dy * half_len)], 1)
    paint(img, inter(pull, cap), METAL[0])

    leak_x = cx + half_len * 0.8
    leak_y = cy + H * 0.30
    _stain(c, img, leak_x + W * 0.04, leak_y, W * 0.17, H * 0.10, STINK, seed + 70, (150, 142, 96))
    _drip(c, img, leak_x - 2.0, cy + rad * 0.4, leak_y - 0.8, 0.8, STINK[1], seed + 80)
    _drip(c, img, leak_x - 0.6, cy + rad * 0.5, leak_y - 1.2, 0.7, STINK[2], seed + 81)
    if variant > 0:
        _drip(c, img, leak_x + 1.0, cy + rad * 0.4, leak_y - 0.4, 0.6, STINK[1], seed + 82)
        _drip(c, img, leak_x + 2.4, cy + rad * 0.2, leak_y + 0.4, 0.5, STINK[2], seed + 83)
    if variant == 2:
        _flies(c, img, [(cx - W * 0.1, cy - H * 0.40, 0.4), (leak_x + 2.0, leak_y - 0.8, -0.3)])
    return img


def _dried_fish(variant):
    if variant == 0:
        W, H, paper, seed, ang, flip = 34.0, 17.0, PAPER_GREY, 801, -0.08, 1.0
    elif variant == 1:
        W, H, paper, seed, ang, flip = 31.0, 18.0, PAPER_BROWN, 821, 0.16, -1.0
    else:
        W, H, paper, seed, ang, flip = 27.0, 16.0, PAPER_BLUE, 841, -0.26, 1.0
    c = KCanvas(W, H, K)
    pcx = W * 0.50
    pcy = H * 0.60
    sheet = _quad(c, _rot_pts(pcx, pcy, W * 0.38, H * 0.24, ang), seed, 0.7)
    fa = _rot_pts(pcx, pcy, W * 0.38, H * 0.24, ang)
    fold = c.mask()
    c.line(fold, [(fa[0][0], fa[0][1]), (pcx, pcy + 0.6), (fa[2][0], fa[2][1])], 1)
    fold = inter(fold, sheet)

    ax = W * 0.22
    ay = H * 0.55 + (1.0 if variant == 2 else 0.0)
    bx = W * 0.78
    by = H * 0.46 - flip * 1.2
    spine = []
    for i in range(7):
        t = i / 6.0
        spine.append((ax + (bx - ax) * t, ay + (by - ay) * t + math.sin(t * math.pi) * flip * 1.2))
    skull = c.mask()
    c.blob(skull, ax, ay, W * 0.115, H * 0.21, seed + 1, 0.4, 16)
    jaw = c.mask()
    c.poly(jaw, [(ax - W * 0.11, ay + 0.2), (ax + W * 0.01, ay + H * 0.13), (ax + W * 0.02, ay + H * 0.19),
                 (ax - W * 0.10, ay + H * 0.08)])
    spine_m = c.mask()
    c.line(spine_m, spine, 1.4)
    ribs = []
    bones = []
    bones.append([(ax + W * 0.04, ay + H * 0.02), (ax + W * 0.10, ay + H * 0.01)])
    for i in range(2, 6):
        rx0, ry0 = spine[i]
        ln = 3.4 - (i - 2) * 0.4
        up = [(rx0, ry0), (rx0 + 0.9, ry0 - ln * 0.6), (rx0 + 1.6, ry0 - ln)]
        dn = [(rx0, ry0), (rx0 + 0.9, ry0 + ln * 0.6), (rx0 + 1.6, ry0 + ln)]
        rib = c.mask()
        c.line(rib, up, 1)
        rib2 = c.mask()
        c.line(rib2, dn, 1)
        ribs.extend([rib, rib2])
        bones.extend([up, dn])
    tail = c.mask()
    rays = [[(bx, by), (bx + W * 0.13, by - H * 0.24)],
            [(bx, by), (bx + W * 0.13, by + H * 0.26)],
            [(bx, by), (bx + W * 0.12, by + H * 0.01)],
            [(bx, by), (bx + W * 0.10, by - H * 0.12)],
            [(bx, by), (bx + W * 0.11, by + H * 0.14)]]
    for ray in rays:
        c.line(tail, ray, 1)
        bones.append(ray)
    fin = c.mask()
    fin_pts = [(spine[3][0], spine[3][1]), (spine[3][0] - 1.8, spine[3][1] - flip * H * 0.22)]
    c.line(fin, fin_pts, 1)
    bones.append(fin_pts)
    fish = union(skull, jaw, spine_m, tail, fin, *ribs)
    bite = c.mask()
    c.blob(bite, spine[2][0], spine[2][1], W * 0.035, H * 0.06, seed + 2, 0.5, 10)
    fish = minus(fish, bite) if variant == 2 else fish
    sil = union(sheet, fish)
    parts = [(inter(sheet, sil), paper), (inter(fish, sil), BONE)]
    img = _render(c, sil, parts, seed, paper[1])

    paint(img, inter(fold, sheet), paper[2])
    _crease(c, img, [(fa[0][0] + W * 0.06, fa[0][1] + 1.0), (pcx, pcy)], paper[0], paper[2], sheet)
    for i in range(4):
        y = H * 0.50 + i * H * 0.085
        ln = c.mask()
        c.line(ln, [(W * 0.13, y + i * 0.2), (W * 0.26, y), (W * 0.38, y + 0.4)], 1)
        paint(img, inter(ln, sheet), paper[2])
    _spots(c, img, [(W * 0.72, H * 0.76, 2.0), (W * 0.32, H * 0.80, 1.5),
                    (W * 0.58, H * 0.55, 1.1)], sheet, DIRT, seed + 10)
    for hx, hy, hr in ((W * 0.48, H * 0.72, 1.4), (W * 0.66, H * 0.58, 1.0)):
        hole = c.mask()
        c.blob(hole, hx, hy, hr, hr * 0.8, seed + 20 + int(hx), 0.5, 10)
        paint(img, inter(hole, sheet), (54, 46, 38))
        lip = c.mask()
        c.blob(lip, hx - 0.5, hy - 0.5, hr * 0.6, hr * 0.4, seed + 30 + int(hx), 0.4, 8)
        paint(img, inter(lip, sheet), paper[0])
    for poly in bones:
        shade = c.mask()
        c.line(shade, poly, 2)
        paint(img, shade, (104, 92, 68))
    for poly in bones:
        bright = c.mask()
        c.line(bright, poly, 1)
        paint(img, bright, (238, 232, 206))
    socket = c.mask()
    c.blob(socket, ax + 0.9, ay - 0.7, W * 0.042, H * 0.10, seed + 3, 0.35, 12)
    paint(img, socket, (36, 32, 28))
    socket_lip = c.mask()
    c.line(socket_lip, [(ax - 1.6, ay - H * 0.08), (ax + 0.8, ay - H * 0.12), (ax + 3.0, ay - H * 0.04)], 1)
    paint(img, socket_lip, (104, 92, 68))
    gill = c.mask()
    c.line(gill, [(ax + W * 0.03, ay - H * 0.09), (ax + W * 0.02, ay + H * 0.02), (ax + W * 0.05, ay + H * 0.08)], 1)
    paint(img, gill, (104, 92, 68))
    for xx in (0.0, 0.03, 0.06):
        tooth = c.mask()
        c.line(tooth, [(ax - W * 0.095 + xx * W, ay + H * 0.10), (ax - W * 0.085 + xx * W, ay + H * 0.20)], 1)
        paint(img, tooth, (232, 226, 200))
    _spots(c, img, [(ax + W * 0.01, ay + H * 0.27, 1.2)], sheet, BLOOD, seed + 40)
    if variant == 0:
        _flies(c, img, [(W * 0.36, H * 0.30, 0.3), (W * 0.62, H * 0.28, -0.4)])
    elif variant == 1:
        _flies(c, img, [(W * 0.24, H * 0.30, 0.5), (bx + 1.6, by - 1.6, -0.2)])
    else:
        _flies(c, img, [(W * 0.5, H * 0.28, 0.2)])
    return img


def _hot_dog(variant):
    if variant == 0:
        W, H, bun, dog, seed, ang = 28.0, 15.0, BUN, SAUSAGE, 901, -0.05
    elif variant == 1:
        W, H, bun, dog, seed, ang = 26.0, 16.0, BUN_DARK, SAUSAGE_DARK, 921, 0.12
    else:
        W, H, bun, dog, seed, ang = 30.0, 14.0, BUN_PALE, SAUSAGE, 941, -0.14
    c = KCanvas(W, H, K)
    cx = W * 0.5
    cy = H * 0.5
    dx = math.cos(ang)
    dy = math.sin(ang)
    bun_b = c.mask()
    c.blob(bun_b, cx - dx * 1.0, cy + H * 0.12, W * 0.34, H * 0.17, seed, 0.5, 18)
    bun_t = c.mask()
    c.blob(bun_t, cx, cy - H * 0.10, W * 0.33, H * 0.15, seed + 1, 0.6, 18)
    dogm = c.mask()
    c.line(dogm, [(cx - dx * W * 0.36, cy - dy * W * 0.36), (cx + dx * W * 0.36, cy + dy * W * 0.36)], 3.6)
    dogm = union(dogm, _ellipse(c, cx - dx * W * 0.36, cy - dy * W * 0.36, 1.7, 1.7, ang, 12),
                 _ellipse(c, cx + dx * W * 0.36, cy + dy * W * 0.36, 1.7, 1.7, ang, 12))
    bite_side = 1.0 if variant != 1 else -1.0
    bite = c.mask()
    c.poly(bite, [(cx + bite_side * W * 0.30, cy - H * 0.30), (cx + bite_side * W * 0.40, cy - H * 0.10),
                  (cx + bite_side * W * 0.31, cy + 0.4), (cx + bite_side * W * 0.41, cy + H * 0.18),
                  (cx + bite_side * W * 0.28, cy + H * 0.32), (cx + bite_side * W * 0.50, cy + H * 0.40),
                  (cx + bite_side * W * 0.50, cy - H * 0.40)])
    sil = minus(union(bun_b, bun_t, dogm), bite)
    parts = [(inter(bun_b, sil), bun), (inter(dogm, sil), dog), (inter(bun_t, sil), bun)]
    img = _render(c, sil, parts, seed, bun[1])

    split = c.mask()
    c.line(split, [(cx - dx * W * 0.24, cy - H * 0.10), (cx - dx * W * 0.04, cy - H * 0.14),
                   (cx + dx * W * 0.18, cy - H * 0.12)], 1.2)
    paint(img, inter(split, bun_t), bun[2])
    for i in range(3):
        p = (cx - dx * W * 0.16 + dx * i * W * 0.14, cy - H * 0.14 + dy * i * W * 0.1)
        seedm = c.mask()
        c.blob(seedm, p[0], p[1], 0.7, 0.5, seed + 10 + i, 0.3, 6)
        paint(img, inter(seedm, bun_t), BUN[0])
    crust = c.mask()
    c.line(crust, [(cx - dx * W * 0.30, cy - dy * W * 0.30 + 1.1), (cx, cy + dy * 2.0),
                   (cx + dx * W * 0.24, cy + dy * W * 0.24 + 1.0)], 1)
    paint(img, inter(crust, dogm), SAUSAGE[2])
    glint = c.mask()
    c.line(glint, [(cx - dx * W * 0.26, cy - dy * W * 0.26 - 1.0), (cx - dx * W * 0.06, cy - 1.0)], 1)
    paint(img, inter(glint, dogm), SAUSAGE[0])
    mush = c.mask()
    c.line(mush, [(cx - dx * W * 0.20, cy - 1.4), (cx - dx * W * 0.10, cy + 1.2), (cx, cy - 1.6),
                  (cx + dx * W * 0.10, cy + 1.0), (cx + dx * W * 0.18, cy - 1.2)], 1.2)
    paint(img, inter(mush, dogm), OCHRE[1])
    for i in range(4):
        dx0 = cx - W * 0.24 + i * W * 0.14
        speck = c.mask()
        c.blob(speck, dx0, cy + H * 0.2 - (i % 2) * 1.6, 0.6, 0.4, seed + 20 + i, 0.4, 6)
        paint(img, speck, (52, 42, 32))

    if variant == 1:
        for i in range(3):
            bar = c.mask()
            off = -H * 0.10 + i * H * 0.10
            c.line(bar, [(cx - W * 0.15, cy + off - 1.2), (cx + W * 0.13, cy + off + 1.0)], 2)
            paint(img, inter(bar, sil), (78, 70, 60))
        mark_hi = c.mask()
        c.line(mark_hi, [(cx - W * 0.14, cy + H * 0.18), (cx + W * 0.12, cy + H * 0.16)], 1)
        paint(img, inter(mark_hi, sil), (120, 110, 94))
    if variant == 2:
        _spots(c, img, [(cx - W * 0.16, cy - 2.4, 1.6), (cx + W * 0.06, cy + 2.0, 1.2),
                        (cx + W * 0.2, cy - 1.0, 1.0)], sil, DIRT, seed + 30)
        _spots(c, img, [(cx - W * 0.12, cy + 2.2, 0.9)], sil, BLOOD, seed + 32)
        _flies(c, img, [(cx - W * 0.24, cy - H * 0.4, 0.4), (cx + W * 0.30, cy - H * 0.2, -0.4)])
    _drip(c, img, cx + dx * W * 0.30, cy + dy * W * 0.30 + 1.4, cy + H * 0.36, 0.5, (104, 34, 26), seed + 40)
    return img


def _coupon(variant):
    if variant == 0:
        W, H, paper, seed, ang = 22.0, 16.0, PAPER_GREY, 1001, -0.12
    elif variant == 1:
        W, H, paper, seed, ang = 20.0, 18.0, PAPER_BROWN, 1021, 0.22
    else:
        W, H, paper, seed, ang = 24.0, 15.0, PAPER_BLUE, 1041, -0.3
    c = KCanvas(W, H, K)
    cx = W * 0.5
    cy = H * 0.56
    if variant == 0:
        sheet = _quad(c, _rot_pts(cx, cy, W * 0.36, H * 0.26, ang), seed, 0.6)
        curl = c.mask()
        c.poly(curl, [(cx + W * 0.24, cy - H * 0.30), (cx + W * 0.38, cy - H * 0.18),
                      (cx + W * 0.22, cy - H * 0.10)])
        sil = union(sheet, curl)
    elif variant == 1:
        sheet = c.mask()
        c.blob(sheet, cx, cy, W * 0.32, H * 0.26, seed, 0.9, 20)
        crumple = c.mask()
        c.poly(crumple, [(cx - W * 0.26, cy - H * 0.05), (cx - W * 0.10, cy - H * 0.30),
                         (cx + W * 0.16, cy - H * 0.22), (cx + W * 0.32, cy + H * 0.06),
                         (cx + W * 0.08, cy + H * 0.30), (cx - W * 0.20, cy + H * 0.22)])
        sheet = union(sheet, crumple)
        curl = c.mask()
        c.poly(curl, [(cx - W * 0.06, cy + H * 0.10), (cx + W * 0.10, cy + H * 0.02),
                      (cx + W * 0.02, cy + H * 0.24)])
        sil = union(sheet, curl)
    else:
        sheet = _quad(c, _rot_pts(cx, cy, W * 0.35, H * 0.24, ang), seed, 0.8)
        tear = c.mask()
        c.poly(tear, [(cx - W * 0.34, cy - H * 0.28), (cx - W * 0.18, cy - H * 0.07),
                      (cx - W * 0.33, cy + H * 0.09), (cx - W * 0.36, cy + H * 0.26),
                      (cx - W * 0.48, cy + H * 0.26), (cx - W * 0.48, cy - H * 0.28)])
        sheet = minus(sheet, tear)
        curl = c.mask()
        c.poly(curl, [(cx - W * 0.30, cy - H * 0.26), (cx - W * 0.40, cy - H * 0.10),
                      (cx - W * 0.28, cy - H * 0.10)])
        sil = union(sheet, curl)
    parts = [(inter(sheet, sil), paper), (inter(curl, sil), paper)]
    img = _render(c, sil, parts, seed, paper[1])

    _crease(c, img, [(cx - W * 0.30, cy - H * 0.10), (cx - W * 0.04, cy + H * 0.02),
                     (cx + W * 0.24, cy - H * 0.12)], paper[2], paper[0], sil)
    _crease(c, img, [(cx - W * 0.18, cy + H * 0.24), (cx + W * 0.02, cy - H * 0.02),
                     (cx + W * 0.18, cy + H * 0.22)], paper[2], paper[0], sil)
    band = c.mask()
    c.poly(band, [(cx - W * 0.36, cy - H * 0.26), (cx + W * 0.36, cy - H * 0.26),
                  (cx + W * 0.36, cy - H * 0.17), (cx - W * 0.36, cy - H * 0.17)])
    paint(img, inter(band, sheet), (128, 62, 52) if variant != 2 else (88, 98, 82))
    _spots(c, img, [(cx + W * 0.12, cy + H * 0.12, 2.2), (cx - W * 0.16, cy + H * 0.08, 1.5),
                    (cx + W * 0.22, cy + H * 0.02, 1.2)], sheet, DIRT, seed + 10)
    for hx, hy, hr in ((cx + W * 0.02, cy + H * 0.16, 1.3), (cx - W * 0.20, cy - H * 0.02, 1.0)):
        hole = c.mask()
        c.blob(hole, hx, hy, hr, hr * 0.8, seed + 20 + int(hx), 0.6, 10)
        paint(img, inter(hole, sil), (50, 42, 36))
        rim = c.mask()
        c.blob(rim, hx - 0.4, hy - 0.5, hr * 0.7, hr * 0.4, seed + 30 + int(hx), 0.5, 8)
        paint(img, inter(rim, sil), paper[0])
    if variant == 1:
        for i in range(3):
            crinkle = c.mask()
            c.line(crinkle, [(cx - W * 0.20 + i * W * 0.10, cy - H * 0.16),
                             (cx - W * 0.12 + i * W * 0.10, cy + H * 0.02),
                             (cx - W * 0.18 + i * W * 0.10, cy + H * 0.18)], 1)
            paint(img, inter(crinkle, sil), paper[2])
    if variant == 2:
        _drip(c, img, cx - W * 0.34, cy + H * 0.04, cy + H * 0.32, 0.7, STINK[1], seed + 40)
        _flies(c, img, [(cx + W * 0.24, cy - H * 0.32, 0.3)])
    return img


def _bloody_rag(variant):
    if variant == 0:
        W, H, cloth, seed, ang = 26.0, 17.0, CLOTH_GREY, 1101, -0.08
    elif variant == 1:
        W, H, cloth, seed, ang = 24.0, 18.0, CLOTH_BLUE, 1121, 0.2
    else:
        W, H, cloth, seed, ang = 28.0, 15.0, CLOTH_BROWN, 1141, -0.24
    c = KCanvas(W, H, K)
    cx = W * 0.5
    cy = H * 0.55
    rag = c.mask()
    c.blob(rag, cx, cy, W * 0.36, H * 0.26, seed, 0.9, 20)
    tails = []
    for i in range(3):
        t = c.mask()
        bx = cx - W * 0.30 + i * W * 0.24
        by = cy + H * 0.16
        c.poly(t, [(bx - 2.4, by - 1.0), (bx + 1.0, by + 1.0), (bx + 4.4 + i, by + H * 0.28),
                   (bx - 2.0, by + H * 0.22)])
        tails.append(t)
    rag = union(rag, *tails)
    fold = c.mask()
    c.poly(fold, [(cx - W * 0.28, cy + H * 0.02), (cx - W * 0.10, cy - H * 0.16),
                  (cx - W * 0.04, cy + H * 0.18)])
    rag = minus(rag, fold) if variant != 1 else rag
    sil = rag
    parts = [(sil, cloth)]
    img = _render(c, sil, parts, seed, cloth[1])

    _crease(c, img, [(cx - W * 0.26, cy - H * 0.06), (cx - W * 0.06, cy + H * 0.02),
                     (cx + W * 0.18, cy - H * 0.10), (cx + W * 0.30, cy + H * 0.02)], cloth[2], cloth[0], sil)
    _crease(c, img, [(cx - W * 0.10, cy + H * 0.02), (cx - W * 0.02, cy + H * 0.24)], cloth[2], cloth[0], sil)
    _crease(c, img, [(cx + W * 0.02, cy - H * 0.20), (cx + W * 0.10, cy + H * 0.06)], cloth[2], cloth[0], sil)
    soak = c.mask()
    c.blob(soak, cx + W * 0.08, cy + H * 0.02, W * 0.20, H * 0.17, seed + 1, 0.8, 18)
    paint(img, inter(soak, sil), BLOOD[1])
    soak_core = c.mask()
    c.blob(soak_core, cx + W * 0.10, cy + H * 0.04, W * 0.11, H * 0.09, seed + 2, 0.7, 14)
    paint(img, inter(soak_core, sil), BLOOD[2])
    splat = c.mask()
    c.blob(splat, cx - W * 0.16, cy - H * 0.10, W * 0.07, H * 0.05, seed + 3, 0.8, 12)
    paint(img, inter(splat, sil), BLOOD[1])
    rim_blood = c.mask()
    c.line(rim_blood, [(cx - W * 0.24, cy + H * 0.16), (cx - W * 0.10, cy + H * 0.20)], 1)
    paint(img, inter(rim_blood, sil), BLOOD[0])
    _drip(c, img, cx + W * 0.16, cy + H * 0.22, cy + H * 0.42, 0.8, BLOOD[1], seed + 10)
    _drip(c, img, cx + W * 0.05, cy + H * 0.24, cy + H * 0.36, 0.6, BLOOD[2], seed + 11)
    thread = c.mask()
    c.line(thread, [(cx - W * 0.30, cy - H * 0.14), (cx - W * 0.40, cy - H * 0.02),
                    (cx - W * 0.34, cy + H * 0.10)], 1)
    paint(img, thread, cloth[0])
    if variant == 1:
        _stain(c, img, cx + W * 0.26, cy + H * 0.4, W * 0.14, H * 0.09, BLOOD, seed + 20, BLOOD[0])
    if variant == 2:
        maggot = c.mask()
        pts = [(cx - W * 0.12, cy - 1.0), (cx - W * 0.08, cy + 1.6), (cx - W * 0.04, cy - 0.4)]
        c.line(maggot, pts, 1.3)
        paint(img, maggot, (216, 208, 178))
        for i in range(2):
            px(img, int(round((cx - W * 0.10 + i * 2.2) * c.k)), int(round(cy * c.k)), (150, 142, 118))
        _flies(c, img, [(cx - W * 0.2, cy - H * 0.4, 0.4), (cx + W * 0.3, cy - H * 0.2, -0.3)])
    return img


def _bone(c, x0, y0, x1, y1, r, seed):
    shaft = c.mask()
    c.line(shaft, [(x0, y0), (x1, y1)], max(1, int(round(r * 1.5))))
    dx = x1 - x0
    dy = y1 - y0
    ln = max(0.001, math.hypot(dx, dy))
    nx = -dy / ln
    ny = dx / ln
    knobs = [shaft]
    for t, rs in ((0.0, r * 0.85), (1.0, r * 1.0)):
        ex = x0 + dx * t
        ey = y0 + dy * t
        for s in (-1.0, 1.0):
            m = c.mask()
            c.blob(m, ex + nx * rs * s, ey + ny * rs * s, r * 0.95, r * 0.8, seed + int(t * 10) + int(s * 3), 0.5, 12)
            knobs.append(m)
    return union(*knobs)


def _bone_club(variant):
    if variant == 0:
        W, H, ramp, seed, r = 32.0, 14.0, BONE, 1201, 2.4
        x0, y0, x1, y1 = W * 0.16, H * 0.64, W * 0.84, H * 0.40
        tape_t = (0.14, 0.26)
    elif variant == 1:
        W, H, ramp, seed, r = 28.0, 16.0, BONE_GREY, 1221, 3.2
        x0, y0, x1, y1 = W * 0.18, H * 0.36, W * 0.82, H * 0.62
        tape_t = (0.42, 0.56)
    else:
        W, H, ramp, seed, r = 34.0, 13.0, BONE, 1241, 2.0
        x0, y0, x1, y1 = W * 0.12, H * 0.58, W * 0.86, H * 0.46
        tape_t = (0.12, 0.22, 0.32)
    c = KCanvas(W, H, K)
    bone = _bone(c, x0, y0, x1, y1, r, seed)
    chip = c.mask()
    c.blob(chip, x1 - 0.5, y1 - r * 0.9, r * 0.7, r * 0.6, seed + 5, 0.5, 10)
    bone = minus(bone, chip) if variant == 2 else bone
    sil = bone
    img = _render(c, sil, [(sil, ramp)], seed, ramp[1])

    dx = x1 - x0
    dy = y1 - y0
    ln = math.hypot(dx, dy)
    nx = -dy / ln
    ny = dx / ln
    for t in tape_t:
        tx = x0 + dx * t
        ty = y0 + dy * t
        band = c.mask()
        half = r * 1.65
        wdt = 2.5
        c.poly(band, [(tx - nx * half - (dx / ln) * wdt, ty - ny * half - (dy / ln) * wdt),
                      (tx + nx * half - (dx / ln) * wdt, ty + ny * half - (dy / ln) * wdt),
                      (tx + nx * half + (dx / ln) * wdt, ty + ny * half + (dy / ln) * wdt),
                      (tx - nx * half + (dx / ln) * wdt, ty - ny * half + (dy / ln) * wdt)])
        paint(img, inter(band, sil), TAPE[1])
        lip = c.mask()
        c.line(lip, [(tx - nx * half, ty - ny * half + 0.6), (tx + nx * half, ty + ny * half + 0.6)], 1)
        paint(img, inter(lip, sil), TAPE[0])
        for j in range(3):
            stripe = c.mask()
            off = -half * 0.6 + j * half * 0.6
            c.line(stripe, [(tx + nx * off - (dx / ln) * 1.8, ty + ny * off - (dy / ln) * 1.8),
                            (tx + nx * off + (dx / ln) * 1.8, ty + ny * off + (dy / ln) * 1.8)], 1)
            paint(img, inter(stripe, sil), TAPE[2])
    _crease(c, img, [(x0 + dx * 0.6, y0 + dy * 0.6 - r * 0.4),
                     (x0 + dx * 0.72, y0 + dy * 0.72), (x0 + dx * 0.66, y0 + dy * 0.66 + r * 0.5)],
            ramp[2], ramp[0], sil)
    _crease(c, img, [(x0 + dx * 0.78, y0 + dy * 0.78 - r * 0.5),
                     (x0 + dx * 0.88, y0 + dy * 0.88 + r * 0.2)], ramp[2], ramp[0], sil)
    _spots(c, img, [(x0 + dx * 0.52, y0 + dy * 0.52 - r * 0.5, 1.2),
                    (x0 + dx * 0.40, y0 + dy * 0.40 + r * 0.4, 0.9),
                    (x1 - 1.6, y1 - 1.0, 1.4)], sil, DIRT, seed + 20)
    crust = c.mask()
    c.blob(crust, x1 - 1.0, y1 - 0.4, r * 1.0, r * 0.7, seed + 30, 0.7, 12)
    paint(img, inter(crust, sil), BLOOD[1])
    crust_edge = c.mask()
    c.blob(crust_edge, x1 - 1.6, y1 - 0.8, r * 0.5, r * 0.4, seed + 31, 0.6, 10)
    paint(img, inter(crust_edge, sil), BLOOD[2])
    shine = c.mask()
    c.line(shine, [(x0 + dx * 0.1, y0 + dy * 0.1 - r * 0.7), (x0 + dx * 0.3, y0 + dy * 0.3 - r * 0.7),
                   (x0 + dx * 0.5, y0 + dy * 0.5 - r * 0.6)], 1)
    paint(img, inter(shine, sil), ramp[0])
    if variant == 1:
        hole = c.mask()
        c.blob(hole, x0 + dx * 0.7, y0 + dy * 0.7, 1.2, 1.0, seed + 40, 0.6, 10)
        paint(img, inter(hole, sil), (56, 50, 44))
    for tx, ty, out in ((x0, y0, -1.0), (x1, y1, 1.0)):
        notch = c.mask()
        c.blob(notch, tx + (dx / ln) * r * 0.8 * out, ty + (dy / ln) * r * 0.8 * out,
               r * 0.42, r * 0.38, seed + int(tx * 3 + ty), 0.5, 8)
        paint(img, inter(notch, sil), ramp[2])
        lobe = c.mask()
        c.blob(lobe, tx + nx * r * 0.9, ty + ny * r * 0.9, r * 0.35, r * 0.3,
               seed + int(tx * 5), 0.4, 8)
        paint(img, inter(lobe, sil), ramp[0])
    if variant == 0:
        crack = c.mask()
        c.line(crack, [(x1 - dx * 0.16 - nx * r * 0.8, y1 - dy * 0.16 - ny * r * 0.8),
                       (x1 - dx * 0.12, y1 - dy * 0.12),
                       (x1 - dx * 0.15 + nx * r * 0.8, y1 - dy * 0.15 + ny * r * 0.8)], 1)
        paint(img, inter(crack, sil), ramp[2])
    if variant == 2:
        _drip(c, img, x1 - 2.0, y1 + 0.6, y1 + 4.4, 0.7, BLOOD[2], seed + 41)
        _flies(c, img, [(x1 - 2.4, y1 - 3.0, 0.4)])
    return img


def _pot(variant):
    if variant == 0:
        W, H, enamel, seed, handle_side = 24.0, 20.0, ENAMEL, 1301, 1.0
    elif variant == 1:
        W, H, enamel, seed, handle_side = 21.0, 18.0, ENAMEL_BLUE, 1321, -1.0
    else:
        W, H, enamel, seed, handle_side = 26.0, 21.0, ENAMEL_BROWN, 1341, 1.0
    c = KCanvas(W, H, K)
    cx = W * 0.48
    rim_y = H * 0.24
    rx = W * 0.34
    ry = H * 0.11
    body = c.mask()
    c.poly(body, [(cx - rx, rim_y), (cx + rx, rim_y),
                  (cx + rx * 0.86, H * 0.80), (cx - rx * 0.86, H * 0.80)])
    bottom = c.mask()
    c.blob(bottom, cx, H * 0.80, rx * 0.86, ry * 0.5, seed, 0.4, 14)
    rim_o = c.mask()
    c.blob(rim_o, cx, rim_y, rx * 1.06, ry * 1.18, seed + 1, 0.35, 18)
    rim_i = c.mask()
    c.blob(rim_i, cx, rim_y, rx * 0.90, ry * 0.86, seed + 1, 0.35, 18)
    ring = minus(rim_o, rim_i)
    inside = c.mask()
    c.blob(inside, cx, rim_y, rx * 0.90, ry * 0.86, seed + 2, 0.5, 16)
    handle = c.mask()
    hx = cx + handle_side * rx * 1.0
    c.line(handle, [(hx, rim_y + 1.0), (hx + handle_side * W * 0.10, rim_y + H * 0.03),
                    (hx + handle_side * W * 0.09, rim_y + H * 0.16), (hx - handle_side * 0.6, rim_y + H * 0.19)],
           max(1.0, W * 0.055))
    hang = c.mask()
    c.blob(hang, hx, rim_y + 0.8, W * 0.035, H * 0.03, seed + 3, 0.4, 10)
    hang_b = c.mask()
    c.blob(hang_b, hx, rim_y + H * 0.19, W * 0.035, H * 0.028, seed + 4, 0.4, 10)
    sil = union(body, bottom, ring, handle, hang, hang_b)
    parts = [(inter(inside, sil), STINK), (inter(body, sil), enamel), (inter(bottom, sil), enamel),
             (inter(ring, sil), enamel), (inter(handle, sil), METAL), (inter(hang, sil), METAL),
             (inter(hang_b, sil), METAL)]
    img = _render(c, sil, parts, seed, enamel[1])

    water = c.mask()
    c.blob(water, cx, rim_y + 0.4, rx * 0.80, ry * 0.72, seed + 5, 0.7, 16)
    paint(img, water, STINK[1])
    scum = c.mask()
    c.blob(scum, cx - rx * 0.3, rim_y + ry * 0.3, rx * 0.22, ry * 0.24, seed + 6, 0.7, 12)
    paint(img, scum, STINK[2])
    sheen = c.mask()
    c.line(sheen, [(cx - rx * 0.4, rim_y - ry * 0.3), (cx - rx * 0.1, rim_y - ry * 0.42),
                   (cx + rx * 0.3, rim_y - ry * 0.28)], 1)
    paint(img, inter(sheen, water), (156, 148, 104))
    if variant == 2:
        bone = c.mask()
        c.line(bone, [(cx + rx * 0.1, rim_y + 1.0), (cx + rx * 0.34, rim_y - H * 0.10)], 1.6)
        knob = c.mask()
        c.blob(knob, cx + rx * 0.38, rim_y - H * 0.12, 1.6, 1.4, seed + 7, 0.4, 10)
        paint(img, union(bone, knob), BONE[1])
        paint(img, inter(union(bone, knob), sil), BONE[1])
    for i in range(4):
        chip = c.mask()
        cha = seed + 10 + i
        ccx = cx - rx * 0.7 + i * rx * 0.5
        ccy = rim_y + H * 0.10 + (i % 2) * H * 0.12
        c.blob(chip, ccx, ccy, 1.5 + (i % 2) * 0.7, 1.1, cha, 0.7, 10)
        paint(img, inter(chip, sil), (108, 78, 52))
        core = c.mask()
        c.blob(core, ccx + 0.3, ccy + 0.2, 0.7, 0.5, cha + 20, 0.5, 6)
        paint(img, inter(core, sil), RUST[2])
    dent_x = cx - handle_side * rx * 0.55
    _crease(c, img, [(dent_x, H * 0.42), (dent_x + handle_side * rx * 0.2, H * 0.50),
                     (dent_x, H * 0.58)], enamel[2], enamel[0], sil)
    _crease(c, img, [(cx + rx * 0.5, H * 0.36), (cx + rx * 0.55, H * 0.62)], enamel[2], enamel[0], sil)
    for i in range(3):
        streak = c.mask()
        sx = cx - rx * 0.5 + i * rx * 0.5
        c.line(streak, [(sx, rim_y + H * 0.12), (sx + 0.3, rim_y + H * 0.3), (sx - 0.2, rim_y + H * 0.44)], 1)
        paint(img, inter(streak, sil), RUST[1])
    rim_hi = c.mask()
    c.line(rim_hi, [(cx - rx * 0.9, rim_y - ry * 0.5), (cx, rim_y - ry * 1.05),
                    (cx + rx * 0.85, rim_y - ry * 0.5)], 1)
    paint(img, inter(rim_hi, sil), enamel[0])
    inside_rim = c.mask()
    c.line(inside_rim, [(cx - rx * 0.82, rim_y + ry * 0.2), (cx, rim_y + ry * 0.9),
                        (cx + rx * 0.82, rim_y + ry * 0.2)], 1)
    paint(img, inside_rim, (58, 50, 40))
    _stain(c, img, cx + handle_side * rx * 0.2, H * 0.94, rx * 0.9, H * 0.06, DIRT, seed + 30, DIRT[0])
    if variant == 0:
        _flies(c, img, [(cx - rx * 0.2, rim_y - ry * 1.6, 0.3)])
    if variant == 2:
        _drip(c, img, cx + rx * 0.4, rim_y + H * 0.06, H * 0.6, 0.8, STINK[1], seed + 40)
    return img


def _helmet(variant):
    if variant == 0:
        W, H, shell, seed = 24.0, 19.0, (ramp3((214, 204, 172), (170, 158, 124), (112, 104, 80))), 1401
    elif variant == 1:
        W, H, shell, seed = 22.0, 18.0, (ramp3((204, 140, 96), (158, 94, 54), (102, 56, 30))), 1421
    else:
        W, H, shell, seed = 26.0, 20.0, (ramp3((170, 184, 196), (118, 132, 146), (68, 80, 94))), 1441
    c = KCanvas(W, H, K)
    cx = W * 0.48
    cy = H * 0.44
    dome = c.mask()
    c.blob(dome, cx, cy, W * 0.37, H * 0.30, seed, 0.5, 20)
    brim = c.mask()
    c.blob(brim, cx + W * 0.03, cy + H * 0.26, W * 0.44, H * 0.11, seed + 1, 0.5, 18)
    rib = c.mask()
    c.line(rib, [(cx - W * 0.01, cy - H * 0.28), (cx - W * 0.03, cy - H * 0.10),
                 (cx + W * 0.01, cy + H * 0.14)], max(1.0, W * 0.05))
    sil = union(dome, brim, rib)
    img = _render(c, sil, [(sil, shell)], seed, shell[1])

    rib_dark = c.mask()
    c.line(rib_dark, [(cx - W * 0.06, cy - H * 0.27), (cx - W * 0.08, cy - H * 0.10),
                      (cx - W * 0.03, cy + H * 0.12)], 1)
    paint(img, rib_dark, shell[2])
    rib_hi = c.mask()
    c.line(rib_hi, [(cx + W * 0.03, cy - H * 0.26), (cx + W * 0.01, cy - H * 0.08),
                    (cx + W * 0.05, cy + H * 0.12)], 1)
    paint(img, rib_hi, shell[0])
    brim_dark = c.mask()
    c.line(brim_dark, [(cx - W * 0.40, cy + H * 0.26), (cx - W * 0.16, cy + H * 0.33),
                       (cx + W * 0.16, cy + H * 0.34), (cx + W * 0.43, cy + H * 0.25)], 1.3)
    paint(img, brim_dark, shell[2])

    ox = cx - W * 0.06
    oy = cy + H * 0.19
    cavity = c.mask()
    c.blob(cavity, ox, oy, W * 0.30, H * 0.16, seed + 2, 0.45, 18)
    paint(img, cavity, (36, 32, 36))
    cavity_edge = c.mask()
    c.blob(cavity_edge, ox, oy - H * 0.01, W * 0.34, H * 0.18, seed + 3, 0.8, 18)
    cavity_edge = minus(cavity_edge, cavity)
    paint(img, cavity_edge, shell[2])

    eye_x = ox - W * 0.03
    eye_y = oy - H * 0.01
    ball = c.mask()
    c.blob(ball, eye_x, eye_y, W * 0.11, H * 0.09, seed + 4, 0.25, 14)
    paint(img, ball, (226, 224, 212))
    vein = c.mask()
    c.line(vein, [(eye_x - W * 0.07, eye_y - H * 0.04), (eye_x - W * 0.03, eye_y - H * 0.01)], 1)
    paint(img, inter(vein, ball), (156, 44, 48))
    vein2 = c.mask()
    c.line(vein2, [(eye_x + W * 0.02, eye_y + H * 0.05), (eye_x + W * 0.06, eye_y + H * 0.02)], 1)
    paint(img, inter(vein2, ball), (156, 44, 48))
    pupil = c.mask()
    c.blob(pupil, eye_x - W * 0.02, eye_y + H * 0.01, W * 0.04, H * 0.045, seed + 5, 0.2, 10)
    paint(img, pupil, BLACK)
    px(img, int(round((eye_x - W * 0.045) * c.k)), int(round((eye_y - H * 0.02) * c.k)), (250, 248, 238))

    crack = c.mask()
    c.line(crack, [(cx + W * 0.06, cy - H * 0.30), (cx + W * 0.12, cy - H * 0.18),
                   (cx + W * 0.08, cy - H * 0.08), (cx + W * 0.16, cy + H * 0.02),
                   (cx + W * 0.14, cy + H * 0.12)], 1)
    paint(img, inter(crack, sil), (34, 30, 34))
    crack_hi = c.mask()
    c.line(crack_hi, [(cx + W * 0.075, cy - H * 0.29), (cx + W * 0.135, cy - H * 0.17),
                      (cx + W * 0.095, cy - H * 0.07)], 1)
    paint(img, inter(crack_hi, sil), shell[0])
    _spots(c, img, [(cx - W * 0.22, cy + H * 0.06, 1.8), (cx + W * 0.24, cy + H * 0.10, 1.4),
                    (cx - W * 0.10, cy - H * 0.16, 1.0)], sil, DIRT, seed + 20)
    smudge = c.mask()
    c.blob(smudge, cx + W * 0.20, cy + H * 0.2, 2.4, 1.4, seed + 30, 0.7, 12)
    paint(img, inter(smudge, sil), BLOOD[1])
    strap = c.mask()
    c.line(strap, [(cx - W * 0.34, cy + H * 0.2), (cx - W * 0.42, cy + H * 0.38),
                   (cx - W * 0.30, cy + H * 0.5)], 1.2)
    paint(img, strap, (70, 64, 58))
    if variant == 1:
        _drip(c, img, cx + W * 0.18, cy + H * 0.26, cy + H * 0.5, 0.8, BLOOD[1], seed + 40)
    if variant == 2:
        _flies(c, img, [(cx - W * 0.16, cy - H * 0.34, 0.4), (cx + W * 0.26, cy - H * 0.22, -0.3)])
    return img


def _cursed_teeth(variant):
    if variant == 0:
        W, H, mat, seed, ang = 28.0, 17.0, MAT_DARK, 1501, -0.10
    elif variant == 1:
        W, H, mat, seed, ang = 25.0, 18.0, CLOTH_BROWN, 1521, 0.18
    else:
        W, H, mat, seed, ang = 30.0, 16.0, CLOTH_BLUE, 1541, -0.26
    c = KCanvas(W, H, K)
    cx = W * 0.50
    cy = H * 0.48
    rag = c.mask()
    c.blob(rag, cx, cy + H * 0.17, W * 0.40, H * 0.17, seed, 0.9, 20)
    fray = c.mask()
    c.poly(fray, [(cx - W * 0.44, cy + H * 0.16), (cx - W * 0.50, cy + H * 0.32),
                  (cx - W * 0.28, cy + H * 0.30)])
    rag = union(rag, fray)
    ca = math.cos(ang)
    sa = math.sin(ang)
    half = W * 0.25
    jaw_y = cy - H * 0.06
    gum_t = c.mask()
    c.line(gum_t, [(cx - half * ca + H * 0.11 * sa, jaw_y - half * sa - H * 0.11 * ca),
                   (cx + half * ca + H * 0.11 * sa, jaw_y + half * sa - H * 0.11 * ca)], 2.6)
    gum_b = c.mask()
    c.line(gum_b, [(cx - half * ca - H * 0.11 * sa, jaw_y - half * sa + H * 0.11 * ca),
                   (cx + half * ca - H * 0.11 * sa, jaw_y + half * sa + H * 0.11 * ca)], 2.6)
    gum = union(gum_t, gum_b)
    count = 7 if variant != 1 else 6
    gold_index = 1 if variant == 0 else (4 if variant == 1 else 6)
    up_masks = []
    low_masks = []
    gold_masks = []
    pos = []
    for i in range(count):
        t = -1.0 + 2.0 * i / (count - 1.0)
        bx = cx + half * t * ca
        by = jaw_y + half * t * sa
        ln = 2.0 + 0.8 * math.cos(t * 2.2)
        tu = c.mask()
        c.poly(tu, [(bx - 1.0, by - H * 0.10), (bx + 1.0, by - H * 0.10),
                    (bx + 0.6, by - H * 0.10 + ln), (bx - 0.7, by - H * 0.10 + ln)])
        tl = c.mask()
        c.poly(tl, [(bx - 1.0, by + H * 0.10), (bx + 1.0, by + H * 0.10),
                    (bx + 0.7, by + H * 0.10 - ln), (bx - 0.6, by + H * 0.10 - ln)])
        pos.append((bx, by))
        if i == gold_index:
            gold_masks.extend([tu, tl])
        else:
            up_masks.append(tu)
            low_masks.append(tl)
    teeth_up = union(*up_masks) if up_masks else c.mask()
    teeth_low = union(*low_masks) if low_masks else c.mask()
    gold = union(*gold_masks)
    loose = c.mask()
    if variant != 1:
        c.poly(loose, [(cx + W * 0.31, cy + H * 0.22), (cx + W * 0.37, cy + H * 0.20),
                       (cx + W * 0.35, cy + H * 0.31)])
    sil = union(rag, gum, teeth_up, teeth_low, gold, loose)
    parts = [(inter(rag, sil), mat), (inter(gum, sil), BLOOD), (inter(teeth_up, sil), BONE),
             (inter(teeth_low, sil), BONE), (inter(gold, sil), GOLD)]
    img = _render(c, sil, parts, seed, mat[1])

    _crease(c, img, [(cx - W * 0.34, cy + H * 0.12), (cx - W * 0.06, cy + H * 0.18),
                     (cx + W * 0.26, cy + H * 0.10)], mat[2], mat[0], rag)
    gap = c.mask()
    c.line(gap, [(cx - half * 0.84 * ca, jaw_y - half * 0.84 * sa),
                 (cx + half * 0.84 * ca, jaw_y + half * 0.84 * sa)], 1)
    paint(img, gap, (52, 30, 30))
    for i in range(3):
        crack = c.mask()
        tx = cx + half * (-0.6 + i * 0.5) * ca
        ty = jaw_y + half * (-0.6 + i * 0.5) * sa
        c.line(crack, [(tx, ty - H * 0.06), (tx + 0.4, ty - H * 0.03), (tx - 0.2, ty + H * 0.01)], 1)
        paint(img, crack, (116, 106, 86))
    gx, gy = pos[gold_index]
    glint = c.mask()
    c.line(glint, [(gx - 0.5, gy - H * 0.05), (gx + 0.3, gy - H * 0.03)], 1)
    paint(img, glint, GOLD[0])
    px(img, int(round((gx + 0.1) * c.k)), int(round((gy - H * 0.02) * c.k)), (246, 236, 194))
    _spots(c, img, [(cx - W * 0.14, cy - H * 0.02, 1.4), (cx + W * 0.10, cy + H * 0.08, 1.0),
                    (cx + W * 0.24, cy + H * 0.18, 1.6)], rag, BLOOD, seed + 10)
    if variant == 1:
        _stain(c, img, cx + W * 0.30, cy + H * 0.32, W * 0.10, H * 0.06, BLOOD, seed + 20, BLOOD[0])
    if variant == 2:
        _flies(c, img, [(cx - W * 0.22, cy - H * 0.30, 0.4), (cx + W * 0.30, cy - H * 0.12, -0.3)])
    return img


def _old_milk(variant):
    if variant == 0:
        W, H, pack, seed, tilt = 24.0, 19.0, (ramp3((186, 202, 214), (136, 154, 170), (80, 96, 112))), 1601, 0.12
    elif variant == 1:
        W, H, pack, seed, tilt = 26.0, 18.0, (ramp3((226, 224, 210), (176, 174, 158), (118, 116, 104))), 1621, -0.22
    else:
        W, H, pack, seed, tilt = 22.0, 20.0, (ramp3((206, 184, 152), (162, 140, 110), (108, 90, 68))), 1641, 0.3
    c = KCanvas(W, H, K)
    cx = W * 0.46
    cy = H * 0.44
    box = _quad(c, _rot_pts(cx, cy, W * 0.24, H * 0.26, tilt), seed, 0.6)
    top = c.mask()
    pts = _rot_pts(cx, cy, W * 0.24, H * 0.26, tilt)
    peakx = cx + math.sin(tilt) * -H * 0.14
    peaky = cy - H * 0.36
    c.poly(top, [pts[0], (peakx, peaky), pts[1]])
    spout = c.mask()
    c.poly(spout, [pts[1], (peakx + W * 0.06, peaky + H * 0.04), (peakx + W * 0.10, peaky + H * 0.12),
                   (peakx + W * 0.03, peaky + H * 0.14)])
    cap = c.mask()
    c.blob(cap, peakx + W * 0.02, peaky + H * 0.02, W * 0.045, H * 0.035, seed + 1, 0.4, 10)
    sil = union(box, top, spout, cap)
    parts = [(inter(box, sil), pack), (inter(top, sil), pack), (inter(spout, sil), pack),
             (inter(cap, sil), METAL)]
    img = _render(c, sil, parts, seed, pack[1])

    side = _quad(c, _rot_pts(cx + W * 0.11, cy + H * 0.02, W * 0.11, H * 0.22, tilt), seed + 2, 0.4)
    paint(img, inter(side, sil), pack[2])
    label = _quad(c, _rot_pts(cx, cy + H * 0.05, W * 0.25, H * 0.08, tilt), seed + 3, 0.4)
    paint(img, inter(label, sil), (128, 62, 52) if variant != 1 else (92, 104, 118))
    seam = c.mask()
    c.line(seam, [(peakx, peaky + H * 0.03), (cx + W * 0.02, cy - H * 0.10)], 1)
    paint(img, inter(seam, sil), pack[2])
    _crease(c, img, [(pts[0][0] + 1.0, pts[0][1] + 2.0), (pts[2][0] - 1.4, pts[2][1] - 2.0)],
            pack[2], pack[0], sil)
    _crease(c, img, [(pts[1][0] - 1.4, pts[1][1] + 2.0), (pts[3][0] + 1.0, pts[3][1] - 2.0)],
            pack[2], pack[0], sil)
    _crease(c, img, [(peakx - W * 0.08, peaky + H * 0.06), (peakx + W * 0.04, peaky + H * 0.12)],
            pack[2], pack[0], sil)
    _spots(c, img, [(cx - W * 0.10, cy + H * 0.12, 1.1), (cx + W * 0.12, cy - H * 0.06, 0.8),
                    (cx - W * 0.06, cy - H * 0.16, 0.6)], sil, DIRT, seed + 10)
    if variant == 2:
        _crease(c, img, [(cx - W * 0.16, cy - H * 0.02), (cx + W * 0.02, cy + H * 0.10),
                         (cx + W * 0.16, cy - H * 0.04)], pack[2], pack[0], sil)

    spill_x = cx + W * 0.17
    spill_y = cy + H * 0.32
    _stain(c, img, spill_x, spill_y, W * (0.18 + 0.02 * variant), H * 0.13, CURD, seed + 20, (232, 226, 194))
    _drip(c, img, cx + W * 0.20, cy + H * 0.18, cy + H * 0.25, 0.9, CURD[1], seed + 21)
    for i in range(3):
        curd = c.mask()
        c.blob(curd, spill_x - W * 0.09 + i * W * 0.09, spill_y + (i % 2) * H * 0.04,
               1.4 + (i % 2) * 0.6, 1.1, seed + 30 + i, 0.6, 10)
        paint(img, curd, (196, 190, 154))
        cvdots = c.mask()
        c.blob(cvdots, spill_x - W * 0.09 + i * W * 0.09 + 0.3, spill_y + (i % 2) * H * 0.04 + 0.3,
               0.5, 0.4, seed + 40 + i, 0.4, 6)
        paint(img, cvdots, (124, 118, 86))
    if variant == 1:
        _drip(c, img, spill_x + W * 0.12, spill_y - H * 0.02, spill_y + H * 0.10, 0.7, CURD[0], seed + 50)
    if variant == 2:
        _drip(c, img, cx - W * 0.20, cy + H * 0.18, cy + H * 0.36, 0.7, CURD[1], seed + 51)
        _flies(c, img, [(spill_x - W * 0.10, spill_y - H * 0.10, 0.4), (spill_x + W * 0.12, spill_y, -0.3)])
    return img


PROPS = {
    "energy_can": {"draw": _energy_can, "variants": 3, "world_ws": [9.0, 12.0, 15.0], "junk": True},
    "dried_fish": {"draw": _dried_fish, "variants": 3, "world_ws": [14.0, 19.0, 26.0], "junk": True},
    "hot_dog": {"draw": _hot_dog, "variants": 3, "world_ws": [11.0, 15.0, 20.0], "junk": True},
    "coupon": {"draw": _coupon, "variants": 3, "world_ws": [9.0, 12.0, 16.0], "junk": True},
    "bloody_rag": {"draw": _bloody_rag, "variants": 3, "world_ws": [12.0, 17.0, 23.0], "junk": True},
    "bone_club": {"draw": _bone_club, "variants": 3, "world_ws": [14.0, 19.0, 26.0], "junk": True},
    "pot": {"draw": _pot, "variants": 3, "world_ws": [12.0, 16.0, 22.0], "junk": True},
    "helmet": {"draw": _helmet, "variants": 3, "world_ws": [12.0, 16.0, 22.0], "junk": True},
    "cursed_teeth": {"draw": _cursed_teeth, "variants": 3, "world_ws": [10.0, 13.0, 18.0], "junk": True},
    "old_milk": {"draw": _old_milk, "variants": 3, "world_ws": [10.0, 13.0, 17.0], "junk": True},
}
