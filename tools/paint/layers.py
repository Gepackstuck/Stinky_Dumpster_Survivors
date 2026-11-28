"""Библиотека слоёв рецепта спрайта (раздел 4 BLOCK_Y): 8 слоёв, каждый - отдельная функция над холстом.

Холст задаётся в "прежних" координатах (w, h) и множителем плотности k. Все формы описываются в
прежних координатах и умножаются на k, поэтому одно описание существа рисуется в любой плотности.
Палитра существа - 8-10 цветов, рампа из 3 тонов на материал; дизеринг только в тенях, свет сверху-слева.
Роли контражура: герой и опыт зелёные, враги розово-фиолетово-синие, элиты и боссы красно-оранжевые.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import (BLACK, WHITE, blob, dilate4, dither, inter, line, minus, new_img, new_mask, paint, pattern, poly, px, rect, union)


class KCanvas:
    """Холст (w, h) в прежних координатах, умноженный на плотность k."""

    def __init__(self, w, h, k):
        self.k = float(k)
        self.w = int(round(w * self.k))
        self.h = int(round(h * self.k))
        self.img = new_img(self.w, self.h)

    def mask(self):
        return new_mask(self.w, self.h)

    def blob(self, m, cx, cy, rx, ry, seed, jitter=0.8, n=16):
        blob(m, cx * self.k, cy * self.k, rx * self.k, ry * self.k, random.Random(seed), jitter, n)

    def rect(self, m, x0, y0, x1, y1):
        rect(m, int(round(x0 * self.k)), int(round(y0 * self.k)), int(round(x1 * self.k)), int(round(y1 * self.k)))

    def poly(self, m, pts):
        poly(m, [(x * self.k, y * self.k) for x, y in pts])

    def line(self, m, pts, width=1):
        line(m, [(x * self.k, y * self.k) for x, y in pts], max(1, int(round(width * self.k))))

    def px(self, x, y, color):
        px(self.img, int(round(x * self.k)), int(round(y * self.k)), color)


def ramp3(light, mid, dark):
    return (light, mid, dark)


def _top_left(w, h, cut=1.0):
    yy, xx = np.mgrid[0:h, 0:w]
    a = (xx / max(w - 1, 1) + yy / max(h - 1, 1)) <= cut
    return Image.fromarray((a * 255).astype("uint8"), "L")


def _bottom_right(w, h, cut=1.0):
    yy, xx = np.mgrid[0:h, 0:w]
    a = (xx / max(w - 1, 1) + yy / max(h - 1, 1)) > cut
    return Image.fromarray((a * 255).astype("uint8"), "L")


def silhouette(c, sil, base):
    """Слой 1: крупные формы, заливка базовым тоном."""
    paint(c.img, sil, base)


def volume(c, parts, rng):
    """Слой 2: три тона на материал, свет сверху-слева, тени дизерингом."""
    w, h = c.img.size
    light = _top_left(w, h)
    dark = _bottom_right(w, h)
    for mask, ramp in parts:
        paint(c.img, mask, ramp[1])
        paint(c.img, inter(mask, light), ramp[0])
        dither(c.img, inter(mask, dark), ramp[2], "checker")


def rim(c, sil, color):
    """Слой 3: контражур - кромка 1-2 px по внешнему контуру, цвет по роли."""
    edge = minus(dilate4(dilate4(sil)), dilate4(sil)) if c.k >= 1.5 else minus(dilate4(sil), sil)
    paint(c.img, edge, color)


def material(c, parts, rng):
    """Слой 4: ржавчина, плесень, швы, стежки, потёки."""
    for mask, ramp in parts:
        pts = np.argwhere(np.array(mask) > 0)
        if len(pts) == 0:
            continue
        for _ in range(3):
            y, x = pts[rng.randrange(len(pts))]
            px(c.img, int(x), int(y), rng.choice([ramp[2], ramp[2], BLACK]))
        for _ in range(2):
            y, x = pts[rng.randrange(len(pts))]
            dx = rng.randint(-4, 4)
            seam = c.mask()
            c.line(seam, [(x / c.k, y / c.k), ((x + dx) / c.k, (y + 6) / c.k)], 1)
            paint(c.img, inter(seam, mask), ramp[2])


def rot(c, sil, rng):
    """Слой 5: раны, гной, кишки, слюна, прилипший мусор."""
    pts = np.argwhere(np.array(sil) > 0)
    if len(pts) == 0:
        return
    colors = [(210, 30, 60), (120, 10, 40), (60, 190, 120), (240, 235, 80)]
    for _ in range(4):
        y, x = pts[rng.randrange(len(pts))]
        r = 1.5 + rng.random() * 2.0
        spot = c.mask()
        blob(spot, x, y, r * c.k, r * c.k, random.Random(rng.randrange(1000)), 0.4, 8)
        paint(c.img, inter(spot, sil), rng.choice(colors))


def accessories(c, items, rng):
    """Слой 6: узнаваемые аксессуары - мелкие маски со своим цветом."""
    for mask, color in items:
        paint(c.img, mask, color)


def eyes(c, specs, rng):
    """Слой 7: глаза - прожилки, блик, веки, разный размер и косина."""
    for cx, cy, r, pupil, pdx, pdy in specs:
        ex = cx * c.k
        ey = cy * c.k
        er = r * c.k
        ep = max(1, int(round(pupil * c.k)))
        ring = c.mask()
        blob(ring, ex, ey, er + c.k, er + c.k, random.Random(11), 0.3, 10)
        paint(c.img, ring, BLACK)
        ball = c.mask()
        blob(ball, ex, ey, er, er, random.Random(12), 0.2, 10)
        paint(c.img, ball, WHITE)
        for _ in range(3):
            ang = rng.random() * math.tau
            rr = rng.random() * er * 0.8
            px(c.img, int(round(ex + math.cos(ang) * rr)), int(round(ey + math.sin(ang) * rr)), (200, 40, 60))
        pm = c.mask()
        x0 = ex + pdx * c.k - ep / 2.0
        y0 = ey + pdy * c.k - ep / 2.0
        rect(pm, int(round(x0)), int(round(y0)), int(round(x0 + ep - 1)), int(round(y0 + ep - 1)))
        paint(c.img, pm, BLACK)
        px(c.img, int(round(ex - er * 0.3)), int(round(ey - er * 0.4)), WHITE)


def outline(c, sil):
    """Слой 8: чёрная неровная обводка (где 2 px, где 1 px, с разрывами)."""
    edge = union(minus(dilate4(sil), sil), minus(dilate4(dilate4(sil)), dilate4(sil)))
    out = new_img(c.w, c.h)
    paint(out, edge, BLACK)
    for _ in range(8):
        gx = random.Random(300 + _).randrange(c.w)
        gy = random.Random(400 + _).randrange(c.h)
        gap = c.mask()
        blob(gap, gx, gy, c.k * 1.4, c.k * 1.4, random.Random(500 + _), 0.4, 6)
        out = Image.composite(new_img(c.w, c.h), out, inter(edge, gap))
    out.alpha_composite(c.img)
    return out


def render(c, sil, parts, rim_color, eye_specs, items, rng, base):
    """Собрать кадр по 8 слоям в порядке рецепта. Возвращает готовый Image с обводкой."""
    silhouette(c, sil, base)
    volume(c, parts, rng)
    rim(c, sil, rim_color)
    material(c, parts, rng)
    rot(c, sil, rng)
    accessories(c, items, rng)
    eyes(c, eye_specs, rng)
    return outline(c, sil)
