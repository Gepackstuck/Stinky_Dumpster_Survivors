"""Три врага (cockroach, microbe, spitter) и босс boss_minion по рецепту слоёв.
Ряды врагов: walk 8, attack 6, hurt 3, death 8; босса: walk 12, attack 8, act2..act4 8, hurt 4, death 14.
frames(name, K) -> список [(имя_ряда, [Image])] в плотности K."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from PIL import Image

from gen_art import BLACK, WHITE, blob, inter, paint, px, union
from layers import KCanvas, ramp3, render

RIM_ENEMY = (235, 90, 210)
RIM_BOSS = (255, 90, 40)


def _xform(im, sx=1.0, sy=1.0, rot=0.0, dx=0, dy=0, pivot=None):
    w, h = im.size
    px0, py0 = pivot if pivot else (w / 2.0, h - 4)
    t = math.radians(rot)
    c0, s0 = math.cos(t), math.sin(t)
    a = c0 / sx
    b = s0 / sx
    d = -s0 / sy
    e = c0 / sy
    cx = px0 - dx
    cy = py0 - dy
    inv = (a, b, px0 - a * cx - b * cy, d, e, py0 - d * cx - e * cy)
    return im.transform((w, h), Image.AFFINE, inv, resample=Image.NEAREST)


def _figure_box(im, thr=40):
    alpha = im.getchannel("A")
    return alpha.point(lambda v: 255 if v > thr else 0).getbbox()


def _shear_rows(im, top_dx):
    if top_dx == 0:
        return im
    box = _figure_box(im)
    if box is None:
        return im
    w, h = im.size
    top = box[1]
    bottom = box[3] - 1
    if bottom <= top:
        return im
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        if y >= bottom:
            dx = 0
        elif y <= top:
            dx = round(top_dx)
        else:
            dx = round(top_dx * (bottom - y) / (bottom - top))
        out.paste(im.crop((0, y, w, y + 1)), (dx, y))
    return out


def _stretch_rows(im, delta):
    if delta == 0:
        return im
    box = _figure_box(im)
    if box is None:
        return im
    w, h = im.size
    top = box[1]
    bottom = box[3]
    fh = bottom - top
    n = min(abs(delta), fh - 1)
    if n <= 0:
        return im
    picks = set()
    for j in range(n):
        picks.add(min(fh - 1, max(0, round((j + 0.5) * fh / (n + 1)))))
    rows = [im.crop((0, top + y, w, top + y + 1)) for y in range(fh)]
    keep = []
    for y in range(fh):
        if delta < 0 and y in picks:
            continue
        keep.append(rows[y])
        if delta > 0 and y in picks:
            keep.append(rows[y])
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    start = bottom - len(keep)
    for j, row in enumerate(keep):
        out.paste(row, (0, start + j))
    return out


def _puddle(w, h, color, dark, rx, k, seed=1):
    from gen_art import new_img, new_mask
    img = new_img(round(w * k), round(h * k))
    m = new_mask(round(w * k), round(h * k))
    blob(m, w / 2.0 * k, (h - 8) * k, rx * k, 5 * k, random.Random(seed), 1.8, 14)
    paint(img, m, color)
    dk = new_mask(round(w * k), round(h * k))
    blob(dk, (w / 2.0 - 2) * k, (h - 8) * k, rx * k * 0.5, 2.4 * k, random.Random(seed + 1), 0.9, 10)
    paint(img, dk, dark)
    return img


def _cockroach(k, legs=0, mouth=0, squint=False):
    c = KCanvas(44, 32, k)
    cx, cy = 20, 18
    shell = c.mask()
    c.blob(shell, cx, cy, 13, 8, 61, 0.8, 16)
    head = c.mask()
    c.blob(head, cx + 12, cy - 1, 6, 6, 62, 0.6, 12)
    ant = c.mask()
    c.line(ant, [(cx + 15, cy - 6), (cx + 22, cy - 13), (cx + 26, cy - 12)], 1)
    c.line(ant, [(cx + 17, cy - 5), (cx + 24, cy - 9), (cx + 29, cy - 7)], 1)
    lg = c.mask()
    for j in range(3):
        x = cx - 6 + j * 6
        up = 1 if (legs + j) % 2 else 0
        c.line(lg, [(x, cy + 6), (x - 4, cy + 12 - up), (x - 6, cy + 13)], 1)
        c.line(lg, [(x, cy - 6), (x - 4, cy - 12 + up), (x - 6, cy - 13)], 1)
    shell_r = ramp3((188, 104, 52), (150, 80, 30), (84, 42, 14))
    head_r = ramp3((216, 160, 92), (180, 122, 60), (96, 56, 24))
    parts = [(shell, shell_r), (head, head_r)]
    body = union(shell, head, ant, lg)
    items = [(ant, BLACK), (lg, BLACK)]
    eyes = [(cx + 11, cy - 3, 3, 2, 1, 1), (cx + 16, cy - 4, 2, 1, 1, 0)]
    img = render(c, body, parts, RIM_ENEMY, eyes, items, random.Random(31), shell_r[1])
    seam = c.mask()
    c.line(seam, [(cx - 12, cy), (cx + 10, cy)], 1)
    paint(img, inter(seam, shell), shell_r[2])
    if squint:
        for ex in (cx + 11, cx + 16):
            lid = c.mask()
            c.line(lid, [(ex - 2, cy - 3), (ex + 2, cy - 2)], 1)
            paint(img, lid, BLACK)
    if mouth:
        mth = c.mask()
        c.rect(mth, cx + 15, cy + 1, cx + 18, cy + 2 + mouth)
        paint(img, mth, BLACK)
    return img


def _microbe(k, sx=1.0, sy=1.0, dy=0, spike=0, mouth=0.4, pdx=0, pdy=0, squint=False, dx=0):
    c = KCanvas(44, 44, k)
    cx, cy = 22 + dx, 25 + dy
    rx, ry = 11 * sx, 11 * sy
    body = c.mask()
    c.blob(body, cx, cy, rx, ry, 21, 1.0, 18)
    spikes = c.mask()
    for j in range(8):
        a = math.tau * (j + 0.5) / 8
        r2 = (14.0 + (1.5 if (j + spike) % 2 else 0.0)) * (sx if abs(math.cos(a)) > 0.5 else sy)
        tip = (cx + math.cos(a) * r2 * (rx / 11.0), cy + math.sin(a) * r2 * (ry / 11.0))
        c.poly(spikes, [(cx + math.cos(a - 0.22) * rx * 0.9, cy + math.sin(a - 0.22) * ry * 0.9), tip, (cx + math.cos(a + 0.22) * rx * 0.9, cy + math.sin(a + 0.22) * ry * 0.9)])
    pur = ramp3((210, 120, 235), (150, 45, 190), (78, 18, 120))
    parts = [(body, pur), (spikes, pur)]
    body_sil = union(body, spikes)
    items = []
    eyes = [(cx - 5, cy - 5, 4, 3, 1 + pdx, 1 + pdy), (cx + 5, cy - 6, 3, 2, -1 + pdx, 1 + pdy)]
    img = render(c, body_sil, parts, RIM_ENEMY, eyes, items, random.Random(32), pur[1])
    half = 8 + 2 * mouth
    top = cy + 2
    bot = cy + 6 + 8 * mouth
    mth = c.mask()
    c.poly(mth, [(cx - half, top + 1), (cx + half, top), (cx + half - 1, bot - 2), (cx, bot + 1), (cx - half + 1, bot - 2)])
    paint(img, mth, BLACK)
    for j in range(4):
        x = cx - half + 2 + j * (2 * half - 4) / 3.0 - 1
        tooth = c.mask()
        c.poly(tooth, [(x, top + 1), (x + 3, top + 1), (x + 1.5, top + 4 + mouth * 2)])
        paint(img, tooth, WHITE)
    if squint:
        for ex, ey in ((cx - 5, cy - 5), (cx + 5, cy - 6)):
            lid = c.mask()
            c.line(lid, [(ex - 3, ey), (ex + 3, ey)], 1)
            paint(img, lid, BLACK)
    return img


def _spitter(k, legs=0, mouth=0.0, squint=False):
    c = KCanvas(48, 44, k)
    cx, cy = 24, 24
    body = c.mask()
    c.blob(body, cx, cy, 14, 12, 71, 0.9, 16)
    cheek = c.mask()
    c.blob(cheek, cx + 8, cy + 2, 7 + mouth * 2, 6 + mouth * 2, 72, 0.5, 12)
    lgs = c.mask()
    c.rect(lgs, cx - 12, cy + 10, cx - 8, cy + 18 - legs)
    c.rect(lgs, cx + 5, cy + 10, cx + 9, cy + 18 - (1 - legs))
    feet = c.mask()
    c.rect(feet, cx - 14, cy + 17 - legs, cx - 7, cy + 19 - legs)
    c.rect(feet, cx + 4, cy + 17 - (1 - legs), cx + 11, cy + 19 - (1 - legs))
    pink = ramp3((245, 140, 200), (210, 70, 170), (120, 20, 100))
    darkp = ramp3((150, 60, 130), (110, 30, 90), (60, 14, 50))
    parts = [(body, pink), (cheek, pink), (lgs, darkp), (feet, darkp)]
    body_sil = union(body, cheek, lgs, feet)
    items = []
    eyes = [(cx - 5, cy - 8, 4, 3, 1, 1), (cx + 4, cy - 9, 3, 2, 1, 1)]
    img = render(c, body_sil, parts, RIM_ENEMY, eyes, items, random.Random(33), pink[1])
    for wx, wy in ((-6, -2), (-2, 5), (4, -7), (-9, 5), (2, 8)):
        wart = c.mask()
        c.blob(wart, cx + wx, cy + wy, 2, 2, 73 + wx, 0.3, 8)
        paint(img, inter(wart, body), (150, 30, 90))
    if squint:
        for ex, ey in ((cx - 5, cy - 8), (cx + 4, cy - 9)):
            lid = c.mask()
            c.line(lid, [(ex - 3, ey), (ex + 3, ey)], 2)
            paint(img, lid, BLACK)
    spit = c.mask()
    c.line(spit, [(cx + 1, cy + 3), (cx + 14, cy + 4 + mouth * 2)], 1)
    paint(img, spit, BLACK)
    return img


def _minion(k, legs=0, mouth=0, squint=False, arm=0):
    c = KCanvas(96, 96, k)
    cx, cy = 48, 52
    lg = c.mask()
    c.rect(lg, cx - 12, cy + 22, cx - 4, cy + 34 - legs * 2)
    c.rect(lg, cx + 4, cy + 22, cx + 12, cy + 34 - (1 - legs) * 2)
    shoes = c.mask()
    c.blob(shoes, cx - 9, cy + 36 - legs * 2, 9, 4, 511, 0.3, 10)
    c.blob(shoes, cx + 9, cy + 36 - (1 - legs) * 2, 9, 4, 512, 0.3, 10)
    body = c.mask()
    c.poly(body, [(cx - 20, cy - 22), (cx + 20, cy - 22), (cx + 22, cy + 28), (cx - 22, cy + 28)])
    top = c.mask()
    c.blob(top, cx, cy - 24, 20, 14, 513, 0.5, 14)
    arms = c.mask()
    c.line(arms, [(cx - 20, cy - 4), (cx - 32, cy + 12)], 6)
    c.line(arms, [(cx + 20, cy - 4), (cx + 34, cy - 12 - arm), (cx + 36, cy - 26 - arm)], 6)
    wr = c.mask()
    c.line(wr, [(cx + 36, cy - 26 - arm), (cx + 40, cy - 40 - arm)], 3)
    over = c.mask()
    c.poly(over, [(cx - 20, cy), (cx + 20, cy), (cx + 22, cy + 28), (cx - 22, cy + 28)])
    orange = ramp3((255, 150, 60), (230, 100, 30), (140, 50, 10))
    blue = ramp3((120, 160, 235), (60, 90, 180), (24, 44, 110))
    grey = ramp3((170, 170, 180), (130, 130, 142), (74, 74, 88))
    parts = [(lg, grey), (shoes, grey), (body, orange), (top, orange), (arms, orange), (over, blue)]
    body_sil = union(lg, shoes, body, top, arms, wr, over)
    items = [(wr, grey[1])]
    img = render(c, body_sil, parts, RIM_BOSS, [], items, random.Random(34), orange[1])
    goggle = c.mask()
    c.blob(goggle, cx, cy - 24, 13, 13, 516, 0.3, 14)
    paint(img, goggle, grey[1])
    lens = c.mask()
    c.blob(lens, cx, cy - 24, 10, 10, 517, 0.2, 12)
    paint(img, lens, WHITE)
    if squint:
        lid = c.mask()
        c.line(lid, [(cx - 8, cy - 24), (cx + 8, cy - 22)], 2)
        paint(img, lid, BLACK)
    else:
        pup = c.mask()
        c.blob(pup, cx + 2, cy - 23, 5, 5, 518, 0.2, 10)
        paint(img, pup, BLACK)
        core = c.mask()
        c.blob(core, cx + 2, cy - 23, 2.5, 2.5, 519, 0.2, 8)
        paint(img, core, (200, 30, 30))
    if mouth:
        mth = c.mask()
        c.poly(mth, [(cx - 9, cy - 8), (cx + 9, cy - 8), (cx + 7, cy - 8 + 5 * mouth), (cx - 7, cy - 8 + 5 * mouth)])
        paint(img, mth, BLACK)
        for j in range(5):
            x = cx - 7 + j * 3
            tooth = c.mask()
            c.poly(tooth, [(x, cy - 8), (x + 2, cy - 8), (x + 1, cy - 5)])
            paint(img, tooth, WHITE)
    return img


def _walk(draw, n, k, kind):
    out = []
    for i in range(n):
        p = math.tau * i / n
        s = math.sin(p)
        c = math.cos(p)
        im = draw(k, legs=i % 2)
        if kind == "hop":
            im = _stretch_rows(im, round(abs(s) * 3) - round((1 - abs(s)) * 3))
            im = _xform(im, 1.0, 1.0, 0, round(s), -round(abs(s) * 5))
        elif kind == "sneak":
            im = _shear_rows(im, round(s * 2))
            im = _stretch_rows(im, -3 - round(abs(c)))
            im = _xform(im, 1.0, 1.0, 0, 0, -round(abs(s) * 3))
        else:
            im = _shear_rows(im, round(s * 3))
            im = _stretch_rows(im, -round(abs(c) * 2))
            im = _xform(im, 1.0, 1.0, 0, 0, -round(abs(s) * 3))
        out.append(im)
    return out


def _attack(draw, n, k):
    out = []
    for i in range(n):
        im = draw(k, mouth=1 if i in (2, 3) else 0)
        if i in (0, 1):
            im = _shear_rows(im, -3)
            im = _stretch_rows(im, 2)
        elif i in (2, 3):
            im = _shear_rows(im, 5)
            im = _stretch_rows(im, -3)
        elif i == 4:
            im = _shear_rows(im, 2)
        out.append(im)
    return out


def _hurt(draw, n, k):
    out = []
    for i in range(n):
        im = draw(k, squint=i < 2)
        if i == 0:
            im = _shear_rows(im, -4)
            im = _stretch_rows(im, -3)
        elif i == 1:
            im = _shear_rows(im, -2)
            im = _stretch_rows(im, -1)
        out.append(im)
    return out


def _death(draw, n, k, w, h, color, dark, rx):
    out = []
    for i in range(n):
        if i < 3:
            out.append(_xform(draw(k, squint=True, mouth=1), 1.0 + 0.08 * i, 1.0 + 0.08 * i, [-4, -9, -16][i], 0, -i))
        elif i == 3:
            out.append(_xform(draw(k, squint=True, mouth=1), 1.2, 0.5, -26, 0, 4))
        else:
            out.append(_puddle(w, h, color, dark, [rx * 0.7, rx * 0.95, rx, rx][i - 4], k, 7))
    return out


def cockroach_rows(k):
    color = (150, 80, 30)
    dark = (84, 42, 14)
    return [("walk", _walk(_cockroach, 8, k, "hop")), ("attack", _attack(_cockroach, 6, k)), ("hurt", _hurt(_cockroach, 3, k)), ("death", _death(_cockroach, 8, k, 44, 32, color, dark, 14))]


def microbe_rows(k):
    color = (150, 45, 190)
    dark = (78, 18, 120)
    walk = []
    for i in range(8):
        p = math.tau * i / 8
        s = math.sin(p)
        hop = abs(s)
        walk.append(_microbe(k, sx=1.0 + 0.10 * (1 - hop) - 0.06 * hop, sy=1.0 - 0.10 * (1 - hop) + 0.08 * hop, dy=-round(hop * 3), spike=i, mouth=0.35 + 0.2 * math.sin(p + 1), pdx=round(s * 1), pdy=0))
    attack = []
    for i in range(6):
        kk = [0.0, 0.5, 1.0, 1.0, 0.5, 0.0][i]
        wind = [1, 0, 0, 0, 0, 0][i]
        attack.append(_microbe(k, sx=1.0 + 0.14 * kk - 0.06 * wind, sy=1.0 + 0.14 * kk - 0.06 * wind, dx=round(kk * 3), dy=-round(kk * 1), spike=i, mouth=0.2 if wind else 0.5 + 0.5 * kk, pdx=1))
    hurt = [_microbe(k, sx=[1.2, 1.15, 1.05][i], sy=[0.8, 0.85, 0.95][i], dy=[2, 1, 0][i], mouth=[0.9, 0.7, 0.4][i], squint=i < 2, dx=[-2, -1, 0][i]) for i in range(3)]
    death = []
    for i in range(8):
        if i < 3:
            kk = [0.3, 0.7, 1.0][i]
            death.append(_microbe(k, sx=1.0 + 0.25 * kk, sy=1.0 + 0.25 * kk, dy=-round(kk * 2), spike=i, mouth=0.9, squint=True))
        else:
            death.append(_puddle(44, 44, color, dark, 13 + i, k, 8))
    return [("walk", walk), ("attack", attack), ("hurt", hurt), ("death", death)]


def spitter_rows(k):
    color = (210, 70, 170)
    dark = (110, 30, 90)
    return [("walk", _walk(_spitter, 8, k, "waddle")), ("attack", _attack(_spitter, 6, k)), ("hurt", _hurt(_spitter, 3, k)), ("death", _death(_spitter, 8, k, 48, 44, color, dark, 15))]


def minion_rows(k):
    color = (230, 100, 30)
    dark = (140, 50, 10)
    walk = []
    for i in range(12):
        p = math.tau * i / 12
        s = math.sin(p)
        walk.append(_xform(_minion(k, legs=1 if s > 0 else 0, mouth=0.15 + 0.1 * abs(s)), 1.0, 1.0, s * 2, 0, -round(abs(s) * 2), (48 * k, 90 * k)))
    action = {
        "attack": [(1.0, 1.06, 0, -3, 0, 3), (0.97, 1.12, 0, -7, -2, 7), (0.96, 1.14, 0, -9, -3, 10), (1.1, 0.84, 0, 5, 3, -2), (1.14, 0.8, 0, 7, 2, -4), (1.06, 0.92, 0, 3, 0, 0), (1.02, 0.97, 0, 1, 0, 0), (1.0, 1.0, 0, 0, 0, 0)],
        "act2": [(1.0, 1.03, -1, -2, -3, 4), (0.97, 1.06, -3, -4, -6, 9), (0.96, 1.08, -4, -5, -8, 12), (1.04, 0.98, 4, -1, 6, 0), (1.06, 0.95, 6, 0, 8, -3), (1.03, 0.98, 3, 0, 4, 0), (1.0, 1.0, 1, 0, 1, 0), (1.0, 1.0, 0, 0, 0, 0)],
        "act3": [(0.98, 1.04, -1, -1, -3, 0), (0.96, 1.08, -2, -2, -6, 0), (0.95, 1.1, -3, -3, -8, 0), (1.06, 0.94, 3, 0, 4, 0), (1.08, 0.92, 4, 1, 5, 0), (1.04, 0.96, 2, 0, 3, 0), (1.01, 0.99, 0, 0, 1, 0), (1.0, 1.0, 0, 0, 0, 0)],
        "act4": [(1.04, 1.04, 1, -1, 1, 6), (1.1, 1.08, -1, -2, -2, 10), (1.12, 1.1, 1, -3, 2, 12), (1.12, 1.1, -1, -2, -2, 12), (1.12, 1.1, 1, -3, 2, 12), (1.1, 1.08, -1, -2, -1, 10), (1.06, 1.04, 1, -1, 1, 6), (1.0, 1.0, 0, 0, 0, 0)],
    }
    rows = [("walk", walk)]
    for rn, steps in action.items():
        rows.append((rn, [_xform(_minion(k, legs=i % 2, mouth=1 if arm > 0 else 0, arm=arm), sx, sy, rot, dx, dy, (48 * k, 90 * k)) for i, (sx, sy, dx, dy, rot, arm) in enumerate(steps)]))
    hurt = []
    for i, (sx, sy, dx, rot) in enumerate([(1.1, 0.92, -4, -5), (1.06, 0.95, -3, -3), (1.03, 0.98, -1, -1), (1.0, 1.0, 0, 0)]):
        hurt.append(_xform(_minion(k, squint=i < 3, mouth=1 if i < 2 else 0), sx, sy, rot, dx, 0, (48 * k, 90 * k)))
    rows.append(("hurt", hurt))
    death = []
    for i in range(14):
        if i < 5:
            death.append(_xform(_minion(k, squint=True, mouth=1), 1.0 + 0.03 * i, 1.0 - 0.02 * i, [-2, -4, -6, -8, -10][i], 0, i, (48 * k, 90 * k)))
        elif i < 8:
            death.append(_xform(_minion(k, squint=True, mouth=1), 1.1 + 0.05 * (i - 5), 0.9 - 0.14 * (i - 5), -8, 0, 4 + (i - 5) * 4, (48 * k, 90 * k)))
        else:
            death.append(_puddle(96, 96, color, dark, min(38, 12 + (i - 8) * 5), k, 9))
    rows.append(("death", death))
    return rows


def frames(name, K):
    if name == "cockroach":
        return cockroach_rows(K)
    if name == "microbe":
        return microbe_rows(K)
    if name == "spitter":
        return spitter_rows(K)
    if name == "boss_minion":
        return minion_rows(K)
    raise ValueError(name)
