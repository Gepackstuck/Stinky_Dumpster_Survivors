"""Декорации партии misc: уличный фонарь, бочка с огнём, кости, труп, матрас, диван."""
import os
import random
import sys

from numpy import mgrid
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import layers
from gen_art import dilate4, dither, inter, minus, paint, px, union
from layers import KCanvas, ramp3

K = 4.0 / 3.0
RIM = (70, 66, 78)
DARK = (30, 26, 28)

POST = ramp3((178, 172, 158), (124, 118, 106), (62, 60, 58))
POST2 = ramp3((162, 150, 128), (114, 104, 86), (56, 50, 42))
POST3 = ramp3((154, 154, 160), (104, 104, 112), (52, 52, 60))
CONC = ramp3((152, 150, 142), (106, 104, 98), (56, 56, 54))
WIRE = ramp3((116, 112, 106), (76, 72, 70), (38, 36, 36))
GLASS = ramp3((255, 246, 206), (250, 210, 140), (196, 142, 70))
PAPER = ramp3((210, 200, 170), (176, 164, 134), (104, 94, 74))
BARREL = ramp3((168, 106, 64), (116, 68, 38), (58, 32, 18))
BARREL2 = ramp3((148, 134, 114), (102, 92, 78), (50, 44, 38))
BARREL3 = ramp3((130, 106, 86), (90, 70, 54), (46, 34, 26))
RUST = ramp3((200, 126, 66), (146, 80, 32), (80, 42, 18))
SOOT = ramp3((86, 80, 78), (54, 50, 50), (28, 26, 28))
FLAME = ramp3((255, 208, 128), (240, 144, 52), (158, 60, 18))
BONE = ramp3((248, 242, 222), (208, 196, 164), (128, 116, 92))
BONE2 = ramp3((230, 222, 198), (182, 170, 140), (106, 94, 74))
FLESH = ramp3((198, 168, 152), (146, 112, 100), (78, 54, 50))
FLESH2 = ramp3((172, 150, 132), (126, 100, 86), (66, 48, 42))
RAG = ramp3((158, 146, 120), (110, 100, 78), (54, 48, 38))
RAG2 = ramp3((136, 128, 112), (94, 86, 70), (44, 40, 34))
RAG3 = ramp3((148, 118, 102), (100, 78, 66), (46, 34, 28))
BLOOD = ramp3((156, 42, 42), (104, 24, 28), (52, 12, 16))
GUT = ramp3((184, 116, 116), (136, 72, 74), (70, 30, 34))
MAT1 = ramp3((152, 148, 126), (110, 106, 88), (60, 58, 48))
MAT2 = ramp3((152, 138, 114), (102, 92, 74), (54, 46, 38))
MAT3 = ramp3((142, 144, 142), (102, 104, 104), (54, 56, 58))
FOAM = ramp3((240, 228, 192), (198, 184, 142), (126, 112, 82))
SPRING = ramp3((212, 210, 202), (156, 154, 148), (88, 86, 84))
SOFA1 = ramp3((158, 98, 76), (120, 70, 52), (60, 34, 26))
SOFA2 = ramp3((168, 156, 128), (128, 116, 92), (66, 58, 46))
SOFA3 = ramp3((118, 122, 130), (92, 96, 104), (46, 50, 56))
SOFA1B = ramp3((198, 138, 110), (148, 92, 70), (74, 42, 32))
SOFA2B = ramp3((200, 188, 156), (152, 140, 114), (80, 72, 58))
SOFA3B = ramp3((156, 160, 168), (112, 116, 124), (58, 62, 68))
MAT1D = ramp3((122, 118, 100), (84, 80, 66), (44, 42, 36))
MAT2D = ramp3((114, 102, 84), (78, 70, 56), (40, 34, 28))
MAT3D = ramp3((112, 114, 114), (78, 80, 80), (40, 42, 44))
SHEET = ramp3((186, 178, 154), (144, 136, 114), (86, 80, 64))
RAT = ramp3((124, 120, 118), (80, 76, 78), (40, 38, 42))
WOOD = ramp3((148, 112, 72), (102, 74, 46), (54, 38, 26))
EYEW = (238, 232, 216)


def _blob(c, cx, cy, rx, ry, seed, jitter=0.5, n=18):
    m = c.mask()
    c.blob(m, cx, cy, rx, ry, seed, jitter, n)
    return m


def _bone(c, x0, y0, x1, y1, w, seed):
    m = c.mask()
    c.line(m, [(x0, y0), (x1, y1)], w)
    c.blob(m, x0, y0, w * 0.85, w * 0.85, seed, 0.45, 8)
    c.blob(m, x1, y1, w * 0.85, w * 0.85, seed + 3, 0.45, 8)
    return m


def _dot(c, img, x, y, color):
    px(img, int(round(x * c.k)), int(round(y * c.k)), color)


def _smear(c, img, cx, cy, rx, ry, seed, color, jitter=0.7):
    m = _blob(c, cx, cy, rx, ry, seed, jitter, 20)
    paint(img, m, color)
    return m


def _ink(c, img, sil, grow=2, color=DARK):
    edge = sil
    for _ in range(grow):
        edge = dilate4(edge)
    paint(img, minus(edge, sil), color)


def _mix(a, b, t):
    return (int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t)),
            int(round(a[2] + (b[2] - a[2]) * t)))


def _compose(c, sil, parts, base, seed):
    rng = random.Random(seed)
    layers.silhouette(c, sil, base)
    w, h = c.img.size
    yy, xx = mgrid[0:h, 0:w]
    t = xx / max(w - 1, 1) + yy / max(h - 1, 1)
    light = Image.fromarray(((t <= 0.83) * 255).astype("uint8"), "L")
    mid = Image.fromarray((((t >= 1.40) & (t < 1.70)) * 255).astype("uint8"), "L")
    dark = Image.fromarray(((t >= 1.70) * 255).astype("uint8"), "L")
    for mask, ramp in parts:
        paint(c.img, mask, ramp[1])
        paint(c.img, inter(mask, light), ramp[0])
        dither(c.img, inter(mask, mid), _mix(ramp[1], ramp[2], 0.30), "checker")
        dither(c.img, inter(mask, dark), _mix(ramp[1], ramp[2], 0.72), "checker")
    layers.rim(c, sil, RIM)
    layers.material(c, parts, rng)
    return layers.outline(c, sil)


def _rust_dots(c, img, pts, seed, ramp):
    for i, (x, y, r) in enumerate(pts):
        m = _blob(c, x, y, r, r * 0.8, seed + i * 7, 0.6, 10)
        paint(img, m, ramp[1])
        d = _blob(c, x + r * 0.2, y + r * 0.2, r * 0.45, r * 0.34, seed + i * 7 + 3, 0.5, 8)
        paint(img, d, ramp[2])


def _lamp(v):
    W = (30.0, 36.0, 42.0)[v]
    H = W * 2.30
    c = KCanvas(W, H, K)
    post = (POST, POST2, POST3)[v]
    lean = (0.09, -0.06, 0.03)[v]
    bx = W * 0.44
    tx = bx + lean * W
    top = H * (0.21, 0.20, 0.19)[v]
    base = c.mask()
    c.poly(base, [(bx - W * 0.15, H - H * 0.008), (bx + W * 0.16, H - H * 0.008),
                  (bx + W * 0.09, H - H * 0.055), (bx - W * 0.07, H - H * 0.055)])
    stem = c.mask()
    c.poly(stem, [(bx - W * 0.058, H - H * 0.052), (bx + W * 0.062, H - H * 0.052),
                  (tx + W * 0.020, top), (tx - W * 0.020, top)])
    ax = tx + W * (0.30, 0.27, 0.31)[v]
    arm = c.mask()
    c.line(arm, [(tx - W * 0.01, top + H * 0.004), (tx + (ax - tx) * 0.55, top - H * 0.008),
                 (ax, top + H * 0.002)], W * 0.038)
    hook = c.mask()
    c.line(hook, [(ax, top + H * 0.002), (ax + W * 0.006, top + H * 0.017)], 1)
    cap = c.mask()
    c.poly(cap, [(ax - W * 0.118, top + H * 0.016), (ax + W * 0.118, top + H * 0.016),
                 (ax + W * 0.084, top + H * 0.042), (ax - W * 0.084, top + H * 0.042)])
    glass = c.mask()
    c.poly(glass, [(ax - W * 0.078, top + H * 0.043), (ax + W * 0.078, top + H * 0.043),
                   (ax + W * 0.062, top + H * 0.100), (ax - W * 0.062, top + H * 0.100)])
    foot = c.mask()
    c.poly(foot, [(ax - W * 0.094, top + H * 0.101), (ax + W * 0.094, top + H * 0.101),
                  (ax + W * 0.058, top + H * 0.120), (ax - W * 0.058, top + H * 0.120)])
    wire_a = c.mask()
    c.line(wire_a, [(tx - W * 0.026, H * 0.36), (tx - W * 0.22, H * 0.39),
                    (tx - W * 0.15, H * 0.47), (tx - W * 0.25, H * 0.51)], 1)
    wire_b = c.mask()
    c.line(wire_b, [(tx + W * 0.026, H * 0.31), (tx + W * 0.20, H * 0.35),
                    (tx + W * 0.15, H * 0.41)], 1)
    poster = c.mask()
    c.poly(poster, [(bx - W * 0.098, H * 0.58), (bx + W * 0.062, H * 0.565),
                    (bx + W * 0.050, H * 0.70), (bx - W * 0.108, H * 0.715)])
    parts = [(base, CONC), (stem, post), (arm, post), (hook, WIRE),
             (wire_a, WIRE), (wire_b, WIRE), (cap, post), (foot, post),
             (poster, PAPER), (glass, GLASS)]
    sil = union(base, stem, arm, hook, wire_a, wire_b, cap, foot, poster, glass)
    img = _compose(c, sil, parts, post[1], 1600 + v)

    _smear(c, img, bx, H - H * 0.004, W * 0.26, H * 0.010, 620 + v, (44, 42, 44))
    _rust_dots(c, img, [(bx - W * 0.035, H * 0.47, W * 0.045), (tx + W * 0.010, H * 0.29, W * 0.035),
                        (bx + W * 0.025, H * 0.76, W * 0.050), (tx - W * 0.030, H * 0.60, W * 0.035)],
               640 + v * 3, RUST)
    grid_l = c.mask()
    c.line(grid_l, [(ax - W * 0.026, top + H * 0.046), (ax - W * 0.021, top + H * 0.098)], 1)
    grid_r = c.mask()
    c.line(grid_r, [(ax + W * 0.026, top + H * 0.046), (ax + W * 0.021, top + H * 0.098)], 1)
    paint(img, grid_l, (176, 130, 62))
    paint(img, grid_r, (176, 130, 62))
    crack = c.mask()
    c.line(crack, [(ax - W * 0.052, top + H * 0.050), (ax - W * 0.012, top + H * 0.068),
                   (ax - W * 0.032, top + H * 0.092)], 1)
    paint(img, crack, (150, 96, 40))
    _dot(c, img, ax - W * 0.034, top + H * 0.056, (255, 252, 232))
    _dot(c, img, ax + W * 0.030, top + H * 0.086, (255, 238, 180))
    loop = c.mask()
    c.line(loop, [(tx - W * 0.25, H * 0.51), (tx - W * 0.29, H * 0.54), (tx - W * 0.24, H * 0.55)], 1)
    paint(img, loop, WIRE[2])
    tear = c.mask()
    c.line(tear, [(bx - W * 0.055, H * 0.585), (bx - W * 0.045, H * 0.675)], 1)
    paint(img, tear, (96, 84, 66))
    return img


def _tongue(c, cx, cy, w, h, seed):
    m = c.mask()
    c.blob(m, cx, cy - h * 0.26, w * 0.5, h * 0.34, seed, 0.55, 14)
    c.blob(m, cx - w * 0.07, cy - h * 0.60, w * 0.32, h * 0.30, seed + 2, 0.6, 12)
    c.blob(m, cx + w * 0.09, cy - h * 0.86, w * 0.16, h * 0.17, seed + 4, 0.7, 8)
    return m


def _barrel_fire(v):
    W = (22.0, 30.0, 40.0)[v]
    H = W * (1.28, 1.30, 1.26)[v]
    c = KCanvas(W, H, K)
    body_pal = (BARREL, BARREL2, BARREL3)[v]
    top = H * (0.31, 0.33, 0.31)[v]
    body = c.mask()
    c.poly(body, [(W * 0.13, top), (W * 0.87, top), (W * (0.80, 0.78, 0.79)[v], H * 0.95),
                  (W * (0.20, 0.22, 0.21)[v], H * 0.95)])
    belly = _blob(c, W * 0.5, H * 0.63, W * 0.37, H * 0.20, 700 + v, 0.35, 18)
    rim_o = _blob(c, W * 0.5, top, W * 0.375, H * 0.052, 701 + v, 0.35, 20)
    rim_i = _blob(c, W * 0.5, top + H * 0.004, W * 0.300, H * 0.036, 702 + v, 0.3, 20)
    rim = minus(rim_o, rim_i)
    coal = _blob(c, W * 0.5, top + H * 0.004, W * 0.265, H * 0.030, 703 + v, 0.55, 16)
    fork = c.mask()
    c.poly(fork, [(W * 0.30, H * 0.95), (W * 0.70, H * 0.95), (W * 0.66, H * 0.89), (W * 0.34, H * 0.89)])
    parts = [(belly, body_pal), (body, body_pal), (fork, body_pal), (rim, RUST), (coal, SOOT)]
    sil = union(body, belly, fork, rim, rim_i, coal)
    img = _compose(c, sil, parts, body_pal[1], 1700 + v)

    fy = top + H * 0.006
    t1 = _tongue(c, W * 0.50, fy, W * (0.27, 0.24, 0.22)[v], H * (0.22, 0.19, 0.18)[v], 710 + v)
    t2 = _tongue(c, W * (0.37, 0.36, 0.38)[v], fy, W * 0.15, H * 0.13, 720 + v)
    t3 = _tongue(c, W * (0.63, 0.65, 0.62)[v], fy, W * 0.13, H * 0.11, 730 + v)
    fire = union(t1, t2, t3)
    _ink(c, img, fire, 1)
    paint(img, fire, FLAME[1])
    core = _blob(c, W * 0.5, fy - H * 0.040, W * 0.090, H * 0.065, 750 + v, 0.45, 12)
    paint(img, inter(core, fire), FLAME[0])
    ember = _blob(c, W * 0.5, fy, W * 0.20, H * 0.014, 752 + v, 0.4, 10)
    paint(img, ember, FLAME[0])
    tip = c.mask()
    c.line(tip, [(W * 0.50, fy - H * 0.22), (W * 0.52, fy - H * 0.15)], 1)
    paint(img, inter(tip, fire), FLAME[2])
    lower = c.mask()
    c.rect(lower, 0, top + H * 0.002, W, H)
    front = inter(rim, lower)
    paint(img, front, RUST[1])
    lip = c.mask()
    c.line(lip, [(W * 0.155, top + H * 0.012), (W * 0.5, top + H * 0.028), (W * 0.845, top + H * 0.012)], 1)
    paint(img, lip, RUST[0])

    _smear(c, img, W * 0.5, H * 0.965, W * (0.52, 0.48, 0.44)[v], H * 0.045, 760 + v, (40, 38, 38), 0.85)
    _smear(c, img, W * 0.5, H * 0.955, W * 0.32, H * 0.026, 762 + v, (60, 54, 52), 0.7)
    for x0, ln in ((W * 0.21, H * 0.07), (W * 0.79, H * 0.05)):
        drip = c.mask()
        c.line(drip, [(x0, top + H * 0.03), (x0 - W * 0.008, top + H * 0.03 + ln)], 1)
        paint(img, drip, SOOT[2])
    for i in range(3):
        yy = H * (0.48 + i * 0.17)
        band = c.mask()
        c.line(band, [(W * 0.150 + i * W * 0.010, yy), (W * 0.850 - i * W * 0.010, yy + H * 0.004)], 1)
        paint(img, band, body_pal[2])
        hoops = c.mask()
        c.line(hoops, [(W * 0.150 + i * W * 0.010, yy - H * 0.010),
                       (W * 0.850 - i * W * 0.010, yy - H * 0.006)], 1)
        paint(img, hoops, RUST[1])
        shine = c.mask()
        c.line(shine, [(W * 0.158 + i * W * 0.010, yy - H * 0.016),
                       (W * 0.842 - i * W * 0.010, yy - H * 0.012)], 1)
        paint(img, shine, body_pal[0])
    hole = _blob(c, W * (0.66, 0.36, 0.58)[v], H * (0.64, 0.72, 0.60)[v], W * 0.07, H * 0.032, 770 + v, 0.6, 10)
    paint(img, hole, RUST[2])
    for ex, ey in ((W * 0.34, H * 0.10), (W * 0.72, H * 0.16), (W * 0.56, H * 0.06)):
        _dot(c, img, ex, ey, (255, 188, 96))
    return img


def _skull(c, img, cx, cy, r, seed):
    m = _blob(c, cx, cy, r, r * 0.92, seed, 0.3, 16)
    jaw = c.mask()
    c.poly(jaw, [(cx - r * 0.55, cy + r * 0.42), (cx + r * 0.55, cy + r * 0.42),
                 (cx + r * 0.32, cy + r * 0.92), (cx - r * 0.32, cy + r * 0.92)])
    sil = union(m, jaw)
    _ink(c, img, sil, 1)
    paint(img, m, BONE[1])
    paint(img, jaw, BONE[1])
    top = _blob(c, cx - r * 0.3, cy - r * 0.35, r * 0.5, r * 0.36, seed + 2, 0.4, 10)
    paint(img, top, BONE[0])
    for sx in (-0.42, 0.42):
        e = _blob(c, cx + r * sx, cy - r * 0.06, r * 0.26, r * 0.25, seed + int(sx * 10), 0.4, 10)
        paint(img, e, DARK)
    nose = c.mask()
    c.poly(nose, [(cx, cy + r * 0.14), (cx - r * 0.14, cy + r * 0.40), (cx + r * 0.14, cy + r * 0.40)])
    paint(img, nose, DARK)
    for t in range(3):
        tx = cx - r * 0.32 + t * r * 0.32
        tt = c.mask()
        c.line(tt, [(tx, cy + r * 0.58), (tx, cy + r * 0.88)], 1)
        paint(img, tt, BONE[2])
    crack = c.mask()
    c.line(crack, [(cx - r * 0.1, cy - r * 0.9), (cx - r * 0.3, cy - r * 0.45)], 1)
    paint(img, crack, BONE[2])


def _bones(v):
    W = (30.0, 44.0, 64.0)[v]
    H = W * (0.60, 0.58, 0.56)[v]
    c = KCanvas(W, H, K)
    long_bones = [
        [(0.06, 0.62, 0.36, 0.34), (0.24, 0.86, 0.58, 0.60), (0.50, 0.24, 0.80, 0.42)],
        [(0.05, 0.50, 0.30, 0.26), (0.18, 0.82, 0.46, 0.56), (0.42, 0.28, 0.62, 0.52),
         (0.56, 0.74, 0.86, 0.88), (0.62, 0.18, 0.90, 0.34)],
        [(0.04, 0.40, 0.24, 0.62), (0.16, 0.84, 0.42, 0.56), (0.34, 0.22, 0.52, 0.42),
         (0.48, 0.78, 0.72, 0.90), (0.58, 0.20, 0.80, 0.36), (0.66, 0.68, 0.90, 0.52),
         (0.84, 0.88, 0.94, 0.74)],
    ]
    small = [
        [(0.60, 0.80, 0.72, 0.86), (0.14, 0.34, 0.22, 0.30)],
        [(0.34, 0.94, 0.40, 0.86), (0.86, 0.62, 0.94, 0.56), (0.12, 0.30, 0.20, 0.36)],
        [(0.28, 0.60, 0.38, 0.68), (0.06, 0.16, 0.16, 0.22), (0.72, 0.86, 0.80, 0.92),
         (0.92, 0.20, 0.98, 0.28)],
    ]
    wb = H * (0.075, 0.062, 0.050)[v]
    bones_m = []
    for x0, y0, x1, y1 in long_bones[v] + small[v]:
        bones_m.append(_bone(c, W * x0, H * y0, W * x1, H * y1, wb, 880 + int(x0 * 100) + v * 13))
    rib = c.mask()
    for i in range(3):
        c.line(rib, [(W * 0.74, H * (0.18 + i * 0.12)), (W * 0.84, H * (0.26 + i * 0.12))], 1)
    frag = _blob(c, W * (0.88, 0.10, 0.60)[v], H * (0.86, 0.76, 0.94)[v],
                 W * 0.045, H * 0.05, 892 + v, 0.5, 10)
    parts = [(m, BONE) for m in bones_m] + [(rib, BONE2), (frag, BONE2)]
    sil = union(frag, rib, *bones_m)
    img = _compose(c, sil, parts, BONE[1], 1800 + v)

    _skull(c, img, W * (0.66, 0.26, 0.42)[v], H * (0.62, 0.50, 0.40)[v], H * (0.30, 0.24, 0.20)[v], 1900 + v)
    _smear(c, img, W * 0.5, H * 0.95, W * 0.42, H * 0.05, 1910 + v, (48, 44, 42), 0.8)
    for i in range(4):
        _dot(c, img, W * (0.22 + i * 0.18), H * (0.30 + (i % 2) * 0.4), BONE[2])
    for bx0, by0, bx1, by1 in ((0.06, 0.12, 0.14, 0.08), (0.60, 0.08, 0.66, 0.12)):
        m = c.mask()
        c.line(m, [(W * bx0, H * by0), (W * bx1, H * by1)], 1)
        paint(img, m, BLOOD[2])
    return img


def _corpse(v):
    W = (56.0, 72.0, 96.0)[v]
    H = W * (0.46, 0.44, 0.42)[v]
    c = KCanvas(W, H, K)
    rag = (RAG, RAG2, RAG3)[v]
    pants = (RAG2, RAG3, RAG)[v]
    flip = (1.0, -1.0, 1.0)[v]

    def X(f):
        return W * (0.5 + (f - 0.5) * flip)

    head_x = X(0.13)
    head_y = H * (0.42, 0.46, 0.40)[v]
    leg_y = H * (0.56, 0.60, 0.54)[v]
    body = _blob(c, X(0.46), H * 0.53, W * 0.20, H * 0.27, 1001 + v, 0.55, 20)
    hip = _blob(c, X(0.63), H * 0.58, W * 0.095, H * 0.21, 1002 + v, 0.5, 16)
    leg_a = c.mask()
    c.poly(leg_a, [(X(0.62), leg_y - H * 0.08), (X(0.79), leg_y - H * 0.06),
                   (X(0.97), H * 0.62), (X(0.96), H * 0.80), (X(0.82), H * 0.72),
                   (X(0.70), H * 0.58)])
    leg_b = c.mask()
    c.poly(leg_b, [(X(0.62), leg_y + H * 0.10), (X(0.77), leg_y + H * 0.14),
                   (X(0.93), H * 0.78), (X(0.91), H * 0.99), (X(0.76), H * 0.97),
                   (X(0.63), H * 0.86)])
    boot_a = _blob(c, X(0.955), H * 0.72, W * 0.038, H * 0.09, 1003 + v, 0.5, 10)
    boot_b = _blob(c, X(0.93), H * 0.90, W * 0.034, H * 0.07, 1004 + v, 0.5, 10)
    arm_a = c.mask()
    c.line(arm_a, [(X(0.40), H * 0.36), (X(0.33), H * 0.12), (X(0.42), H * 0.05)], W * 0.040)
    arm_b = c.mask()
    c.line(arm_b, [(X(0.44), H * 0.74), (X(0.39), H * 0.94), (X(0.31), H * 0.90)], W * 0.040)
    hand_a = _blob(c, X(0.43), H * 0.05, W * 0.032, H * 0.055, 1005 + v, 0.6, 10)
    hand_b = _blob(c, X(0.30), H * 0.90, W * 0.032, H * 0.055, 1006 + v, 0.6, 10)
    neck = c.mask()
    c.line(neck, [(head_x + W * 0.03 * flip, head_y + H * 0.06), (X(0.30), H * 0.46)], W * 0.070)
    head = _blob(c, head_x, head_y, W * 0.088, H * 0.21, 1007 + v, 0.35, 16)
    jaw = c.mask()
    c.poly(jaw, [(head_x - W * 0.055, head_y + H * 0.08), (head_x + W * 0.055, head_y + H * 0.10),
                 (head_x + W * 0.030, head_y + H * 0.22), (head_x - W * 0.050, head_y + H * 0.19)])
    patch = c.mask()
    c.poly(patch, [(X(0.35), H * 0.40), (X(0.52), H * 0.34), (X(0.55), H * 0.58), (X(0.37), H * 0.64)])
    parts = [(leg_b, pants), (leg_a, pants), (boot_b, WOOD), (boot_a, WOOD), (hip, rag),
             (body, rag), (arm_a, rag), (arm_b, rag), (patch, rag), (neck, FLESH),
             (head, FLESH), (jaw, FLESH), (hand_a, FLESH2), (hand_b, FLESH2)]
    sil = union(leg_a, leg_b, hip, body, arm_a, arm_b, neck, head, jaw, hand_a, hand_b, boot_a, boot_b)
    img = _compose(c, sil, parts, rag[1], 2000 + v)

    hole_x = X((0.46, 0.50, 0.44)[v])
    hole_y = H * (0.62, 0.56, 0.66)[v]
    _smear(c, img, hole_x, hole_y, W * 0.10, H * 0.15, 2012 + v, BLOOD[1], 0.85)
    hole = _blob(c, hole_x, hole_y, W * 0.072, H * 0.115, 2010 + v, 0.6, 14)
    paint(img, hole, BLOOD[2])
    gut = c.mask()
    c.line(gut, [(hole_x - W * 0.04, hole_y - H * 0.05), (hole_x + W * 0.03, hole_y + H * 0.01),
                 (hole_x - W * 0.02, hole_y + H * 0.08), (hole_x + W * 0.05, hole_y + H * 0.12)], 1.6)
    paint(img, gut, GUT[1])
    for t in range(3):
        rib = c.mask()
        c.line(rib, [(X(0.34), H * (0.46 + t * 0.08)), (X(0.50), H * (0.42 + t * 0.08))], 1)
        paint(img, rib, BONE2[1])
    eye_x = head_x + W * 0.012 * flip
    eye = _blob(c, eye_x, head_y - H * 0.02, W * 0.026, H * 0.05, 2020 + v, 0.4, 10)
    paint(img, eye, EYEW)
    pup = _blob(c, eye_x + W * 0.006 * flip, head_y - H * 0.01, W * 0.011, H * 0.024, 2022 + v, 0.5, 8)
    paint(img, pup, (36, 28, 30))
    shut = c.mask()
    c.line(shut, [(head_x - W * 0.055 * flip, head_y - H * 0.085),
                  (head_x + W * 0.045 * flip, head_y - H * 0.095)], 1)
    paint(img, shut, (74, 46, 42))
    mouth = c.mask()
    c.line(mouth, [(head_x - W * 0.030 * flip, head_y + H * 0.13),
                   (head_x + W * 0.040 * flip, head_y + H * 0.15)], 1)
    paint(img, mouth, (52, 24, 26))
    for t in range(2):
        _dot(c, img, head_x + W * (0.0 + t * 0.02) * flip, head_y + H * 0.12, BONE[0])
    _smear(c, img, X(0.38), H * 0.94, W * 0.18, H * 0.05, 2030 + v, BLOOD[1], 0.8)
    for sx, sy in ((0.30, 0.62), (0.58, 0.40), (0.74, 0.62)):
        _dot(c, img, X(sx), H * sy, BLOOD[2])
    stitch = c.mask()
    for t in range(4):
        c.line(stitch, [(X(0.39 + t * 0.03), H * 0.42), (X(0.40 + t * 0.03), H * 0.53)], 1)
    paint(img, stitch, rag[2])
    return img


def _spring(c, img, cx, cy, r, seed):
    coil = c.mask()
    c.line(coil, [(cx - r, cy + r * 0.4), (cx - r * 0.5, cy - r * 0.5), (cx, cy + r * 0.3),
                  (cx + r * 0.5, cy - r * 0.6), (cx + r, cy + r * 0.2)], 1)
    paint(img, coil, SPRING[1])
    _dot(c, img, cx - r * 0.5, cy - r * 0.5, SPRING[0])


def _mattress(v):
    W = (62.0, 82.0, 112.0)[v]
    H = W * (0.55, 0.56, 0.53)[v]
    c = KCanvas(W, H, K)
    mat = (MAT1, MAT2, MAT3)[v]
    under_pal = (MAT1D, MAT2D, MAT3D)[v]
    body = _blob(c, W * 0.50, H * 0.55, W * 0.47, H * 0.27, 1101 + v, 0.3, 24)
    under = _blob(c, W * 0.50, H * 0.76, W * 0.45, H * 0.11, 1102 + v, 0.4, 20)
    lump_x = W * (0.63, 0.38, 0.55)[v]
    lump_y = H * (0.43, 0.45, 0.42)[v]
    lump = _blob(c, lump_x, lump_y, W * 0.185, H * 0.135, 1103 + v, 0.55, 18)
    head_bump = _blob(c, lump_x - W * (0.150, 0.135, 0.160)[v], lump_y + H * 0.015,
                      W * 0.055, H * 0.090, 1104 + v, 0.45, 12)
    hand = c.mask()
    c.line(hand, [(lump_x - W * 0.05, lump_y + H * 0.09), (lump_x - W * 0.09, lump_y + H * 0.19)],
           H * 0.050)
    palm = _blob(c, lump_x - W * 0.10, lump_y + H * 0.21, W * 0.026, H * 0.042, 1105 + v, 0.5, 10)
    foot_a = _blob(c, lump_x + W * 0.200, lump_y + H * 0.09, W * 0.030, H * 0.036, 1106 + v, 0.4, 10)
    foot_b = _blob(c, lump_x + W * (0.210, 0.195, 0.215)[v], lump_y + H * (0.02, 0.04, 0.01)[v],
                   W * 0.028, H * 0.032, 1107 + v, 0.4, 10)
    flaps = c.mask()
    c.poly(flaps, [(W * 0.26, H * 0.44), (W * 0.40, H * 0.39), (W * 0.35, H * 0.58)])
    parts = [(under, under_pal), (body, mat), (flaps, mat), (lump, SHEET), (head_bump, SHEET),
             (hand, FLESH2), (palm, FLESH2), (foot_a, FLESH2), (foot_b, FLESH2)]
    sil = union(body, under, flaps, lump, head_bump, hand, palm, foot_a, foot_b)
    img = _compose(c, sil, parts, mat[1], 2100 + v)
    _ink(c, img, union(lump, head_bump), 1, SHEET[2])

    for i in range(3):
        yy = H * (0.40 + i * 0.15)
        seam = c.mask()
        c.line(seam, [(W * 0.08, yy), (W * 0.46, yy + H * 0.012), (W * 0.92, yy - H * 0.008)], 1)
        paint(img, seam, _mix(mat[1], mat[2], 0.55))
    for i in range(4):
        xx = W * (0.24 + i * 0.19)
        seam = c.mask()
        c.line(seam, [(xx, H * 0.30), (xx + W * 0.006, H * 0.78)], 1)
        paint(img, seam, _mix(mat[1], mat[2], 0.55))
    _smear(c, img, lump_x + W * 0.01, lump_y + H * 0.115, W * 0.155, H * 0.035, 2108 + v,
           _mix(mat[2], mat[1], 0.55), 0.85)
    fold_a = c.mask()
    c.line(fold_a, [(lump_x - W * 0.10, lump_y + H * 0.04), (lump_x - W * 0.01, lump_y + H * 0.07),
                    (lump_x + W * 0.05, lump_y + H * 0.11)], 1)
    fold_b = c.mask()
    c.line(fold_b, [(lump_x + W * 0.01, lump_y - H * 0.06), (lump_x + W * 0.06, lump_y - H * 0.01),
                    (lump_x + W * 0.09, lump_y + H * 0.04)], 1)
    paint(img, fold_a, SHEET[2])
    paint(img, fold_b, SHEET[2])
    hair = _blob(c, lump_x - W * (0.170, 0.155, 0.180)[v], lump_y - H * 0.020,
                 W * 0.030, H * 0.030, 2109 + v, 0.6, 10)
    paint(img, hair, (66, 56, 48))
    for fx, fy in ((lump_x + W * 0.195, lump_y + H * 0.09), (lump_x + W * 0.205, lump_y + H * 0.015)):
        _dot(c, img, fx + W * 0.012, fy + H * 0.012, FLESH2[2])
    _dot(c, img, lump_x - W * 0.11, lump_y + H * 0.215, FLESH2[2])
    stains = [(0.20, 0.64, 0.10, 0.05), (0.36, 0.72, 0.065, 0.035), (0.80, 0.66, 0.085, 0.045),
              (0.52, 0.34, 0.055, 0.03)]
    for i, (sx, sy, rx, ry) in enumerate(stains):
        _smear(c, img, W * sx, H * sy, W * rx, H * ry, 2110 + i + v * 5,
               BLOOD[1] if i % 2 == 0 else (88, 72, 48), 0.85)
    tear_x = W * (0.22, 0.72, 0.30)[v]
    tear_y = H * (0.60, 0.58, 0.52)[v]
    slit = c.mask()
    c.line(slit, [(tear_x - W * 0.10, tear_y - H * 0.03), (tear_x + W * 0.02, tear_y + H * 0.02),
                  (tear_x + W * 0.11, tear_y - H * 0.01)], H * 0.035)
    paint(img, slit, (36, 32, 32))
    for i in range(3):
        f = _blob(c, tear_x + W * (i - 1) * 0.055, tear_y + H * (0.02 + (i % 2) * 0.03),
                  W * 0.032, H * 0.035, 2120 + i + v, 0.6, 10)
        paint(img, f, FOAM[1])
    _dot(c, img, tear_x - W * 0.06, tear_y + H * 0.04, FOAM[0])
    _spring(c, img, tear_x + W * (0.02, -0.04, 0.06)[v], tear_y + H * 0.07, W * 0.038, 2130 + v)
    _spring(c, img, tear_x - W * 0.04, tear_y + H * 0.11, W * 0.030, 2135 + v)
    _dot(c, img, lump_x + W * 0.06, lump_y - H * 0.09, SHEET[2])
    shoe = c.mask()
    c.poly(shoe, [(W * 0.13, H * 0.86), (W * 0.23, H * 0.83), (W * 0.22, H * 0.95), (W * 0.12, H * 0.94)])
    paint(img, shoe, WOOD[2])
    edge = c.mask()
    c.line(edge, [(W * 0.08, H * 0.79), (W * 0.92, H * 0.79)], 1)
    paint(img, edge, mat[2])
    return img


def _sofa(v):
    W = (68.0, 92.0, 124.0)[v]
    H = W * (0.62, 0.60, 0.58)[v]
    c = KCanvas(W, H, K)
    fab = (SOFA1, SOFA2, SOFA3)[v]
    back = _blob(c, W * 0.50, H * 0.31, W * 0.45, H * 0.23, 1201 + v, 0.35, 24)
    back_top = _blob(c, W * 0.50, H * 0.17, W * 0.42, H * 0.095, 1202 + v, 0.4, 20)
    seat = _blob(c, W * 0.50, H * 0.64, W * 0.42, H * 0.18, 1203 + v, 0.35, 24)
    arm_l = _blob(c, W * 0.055, H * 0.60, W * 0.072, H * 0.235, 1204 + v, 0.4, 16)
    arm_r = _blob(c, W * 0.945, H * 0.60, W * 0.072, H * 0.235, 1205 + v, 0.4, 16)
    cush_a = _blob(c, W * 0.29, H * 0.55, W * 0.155, H * 0.10, 1206 + v, 0.35, 16)
    cush_b = _blob(c, W * 0.71, H * 0.55, W * 0.155, H * 0.10, 1207 + v, 0.35, 16)
    cush_c = _blob(c, W * 0.50, H * 0.25, W * 0.18, H * 0.095, 1208 + v, 0.35, 16) if v == 2 else c.mask()
    leg_l = c.mask()
    c.rect(leg_l, W * 0.155, H * 0.80, W * 0.205, H * 0.96)
    leg_r = c.mask()
    c.rect(leg_r, W * 0.795, H * 0.80, W * 0.845, H * 0.96)
    fab2 = (SOFA1B, SOFA2B, SOFA3B)[v]
    parts = [(back, fab), (back_top, fab2), (arm_l, fab), (arm_r, fab), (seat, fab2),
             (cush_a, fab2), (cush_b, fab2), (cush_c, fab2), (leg_l, WOOD), (leg_r, WOOD)]
    sil = union(back, back_top, arm_l, arm_r, seat, cush_a, cush_b, cush_c, leg_l, leg_r)
    img = _compose(c, sil, parts, fab[1], 2200 + v)

    for x0, y0, x1, y1 in ((0.12, 0.21, 0.88, 0.21), (0.09, 0.74, 0.91, 0.74),
                           (0.50, 0.16, 0.49, 0.42)):
        seam = c.mask()
        c.line(seam, [(W * x0, H * y0), (W * x1, H * y1)], 1)
        paint(img, seam, fab[2])
    hole_x = W * (0.58, 0.32, 0.46)[v]
    hole_y = H * (0.58, 0.62, 0.60)[v]
    hole = _blob(c, hole_x, hole_y, W * 0.075, H * 0.095, 2210 + v, 0.65, 14)
    paint(img, hole, (34, 28, 28))
    for i in range(3):
        f = _blob(c, hole_x + W * (i - 1) * 0.05, hole_y + H * (0.06 - i * 0.035),
                  W * 0.045, H * 0.032, 2220 + i + v, 0.6, 10)
        paint(img, f, FOAM[1])
    _dot(c, img, hole_x + W * 0.03, hole_y - H * 0.05, FOAM[0])
    _spring(c, img, hole_x - W * 0.01, hole_y + H * 0.02, W * 0.042, 2230 + v)

    rat_x = W * (0.30, 0.70, 0.76)[v]
    rat_y = H * (0.46, 0.26, 0.50)[v]
    body = _blob(c, rat_x, rat_y, W * 0.048, H * 0.058, 2240 + v, 0.5, 12)
    head = _blob(c, rat_x + W * 0.046, rat_y + H * 0.010, W * 0.024, H * 0.030, 2242 + v, 0.45, 10)
    ear = _blob(c, rat_x + W * 0.034, rat_y - H * 0.030, W * 0.012, H * 0.016, 2244 + v, 0.5, 8)
    tail = c.mask()
    c.line(tail, [(rat_x - W * 0.042, rat_y + H * 0.012), (rat_x - W * 0.105, rat_y + H * 0.055),
                  (rat_x - W * 0.155, rat_y + H * 0.020)], 1)
    rat_sil = union(body, head, ear, tail)
    _ink(c, img, rat_sil, 1)
    paint(img, body, RAT[1])
    paint(img, head, RAT[1])
    paint(img, ear, RAT[0])
    paint(img, tail, RAT[0])
    _dot(c, img, rat_x + W * 0.058, rat_y + H * 0.004, (172, 44, 40))
    _dot(c, img, rat_x + W * 0.070, rat_y + H * 0.016, RAT[2])

    _smear(c, img, W * 0.24, H * 0.76, W * 0.10, H * 0.05, 2260 + v, (76, 62, 44), 0.85)
    _smear(c, img, W * 0.74, H * 0.42, W * 0.06, H * 0.04, 2262 + v, BLOOD[2], 0.8)
    for i in range(5):
        _dot(c, img, W * (0.16 + i * 0.17), H * (0.70 + (i % 2) * 0.06), fab[2])
    flap = c.mask()
    c.poly(flap, [(W * 0.86, H * 0.54), (W * 0.96, H * 0.47), (W * 0.95, H * 0.66)])
    paint(img, flap, fab[2])
    stitch = c.mask()
    for i in range(4):
        c.line(stitch, [(W * (0.36 + i * 0.028), H * 0.66), (W * (0.37 + i * 0.028), H * 0.76)], 1)
    paint(img, stitch, fab[2])
    return img


PROPS = {
    "lamp": {"draw": _lamp, "variants": 3, "world_ws": [20.0, 24.0, 28.0],
             "light": {"color": [1.0, 0.82, 0.45], "energy": 0.45, "radius": 105.0}},
    "barrel_fire": {"draw": _barrel_fire, "variants": 3, "world_ws": [14.0, 18.0, 24.0],
                    "light": {"color": [1.0, 0.5, 0.15], "energy": 0.55, "radius": 85.0}},
    "bones": {"draw": _bones, "variants": 3, "world_ws": [18.0, 26.0, 38.0]},
    "corpse": {"draw": _corpse, "variants": 3, "world_ws": [34.0, 44.0, 58.0]},
    "mattress": {"draw": _mattress, "variants": 3, "world_ws": [38.0, 50.0, 68.0]},
    "sofa": {"draw": _sofa, "variants": 3, "world_ws": [42.0, 56.0, 76.0]},
}
