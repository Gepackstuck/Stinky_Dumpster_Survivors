import os
import sys

from PIL import ImageChops

sys.path.insert(0, os.path.dirname(__file__))
import heroes as H
import chars
import sprites
import gen_art

K = 1.0
HL_CUT = 0.62


def _light(color, f):
    return tuple(min(255, int(v * f + (255 - v) * 0.12)) for v in color)


def _hl_mask(mask):
    bb = mask.getbbox()
    if bb is None:
        return None
    x0, y0, x1, y1 = bb
    w = x1 - x0
    h = y1 - y0
    if w < 6 or h < 6:
        return None
    m = gen_art.new_mask(mask.width, mask.height)
    pts = [(x0, y0), (x0 + w * HL_CUT, y0), (x0, y0 + h * HL_CUT)]
    gen_art.poly(m, pts)
    return gen_art.inter(m, mask)


def paint(img, mask, color):
    gen_art.paint(img, mask, color)
    if sum(color) < 90:
        return
    hl = _hl_mask(mask)
    if hl is not None:
        gen_art.paint(img, hl, _light(color, 1.0))


def set_k(k):
    global K
    K = float(k)


def _s(v):
    return int(round(v * K))


def _wh(w, h):
    return _s(w), _s(h)


def B(w, h, cx, cy, rx, ry, seed, jit=0.8, n=14):
    W, Hh = _wh(w, h)
    m = gen_art.new_mask(W, Hh)
    import random
    gen_art.blob(m, cx * K, cy * K, rx * K, ry * K, random.Random(seed), jit, n)
    return m


def R(w, h, x0, y0, x1, y1):
    W, Hh = _wh(w, h)
    m = gen_art.new_mask(W, Hh)
    gen_art.rect(m, _s(x0), _s(y0), _s(x1) + (1 if K > 1.0 else 0), _s(y1) + (1 if K > 1.0 else 0))
    return m


def Pl(w, h, pts):
    W, Hh = _wh(w, h)
    m = gen_art.new_mask(W, Hh)
    gen_art.poly(m, [(x * K, y * K) for x, y in pts])
    return m


def Ln(w, h, pts, wd=1):
    W, Hh = _wh(w, h)
    m = gen_art.new_mask(W, Hh)
    gen_art.line(m, [(x * K, y * K) for x, y in pts], max(1, _s(wd)))
    return m


def sh(mask, dx, dy):
    ox, oy = _s(dx), _s(dy)
    return ImageChops.offset(mask, ox, oy) if (ox or oy) else mask


def new_img(w, h):
    W, Hh = _wh(w, h)
    return gen_art.new_img(W, Hh)


def px(img, x, y, color):
    n = max(1, _s(1))
    for ix in range(n):
        for iy in range(n):
            gen_art.px(img, _s(x) + ix, _s(y) + iy, color)


def eye(img, cx, cy, r, pupil, pdx, pdy, rng):
    sprites.eye(img, cx * K, cy * K, r * K, pupil * K, pdx * K, pdy * K, rng)


def install(k):
    set_k(k)
    for mod in (H,):
        mod.B = B
        mod.R = R
        mod.Pl = Pl
        mod.Ln = Ln
        mod.sh = sh
        mod.new_img = new_img
        mod.px = px
        mod.eye = eye
        mod.paint = paint
