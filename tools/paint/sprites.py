"""Эталон Paint-стиля «Кислотный Кринж»: спрайты рисуются вручную масками (крупные формы, плоские заливки, дизеринг, чёрная кривая обводка).
Правила: общая палитра ART_STYLE.md, максимум 6 цветов на спрайт, глаза разного размера, крупные глаза и зубы, пол темнее и спокойнее существ.
Запуск: python tools/paint/sprites.py sheet  -> tools/_preview/paint/sheet.png"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gen_art import (BLACK, BLUE, BROWN, CYAN, GREEN, PINK, RED, WHITE, YELLOW, blob, dither, eye, finish, inter, line, minus, new_img, new_mask, paint, pattern,
                     poly, px, rect, union)
from PIL import Image, ImageDraw

SKIN = (242, 176, 137)
GREY = (150, 150, 158)
DGREY = (92, 92, 102)
DGREEN = (22, 120, 30)
DPINK = (170, 10, 160)
PURPLE = (165, 40, 225)
DPURPLE = (86, 24, 150)
OUT = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")


def half(w, h, k=1.0):
    """Маска нижне-правой половины (теневая сторона)."""
    import numpy as np
    yy, xx = np.mgrid[0:h, 0:w]
    a = (xx / w + yy / h) > k
    return Image.fromarray((a * 255).astype("uint8"), "L")


def shade(img, region, color, kind="checker", k=1.0):
    w, h = img.size
    dither(img, inter(region, half(w, h, k)), color, kind)


def _wave_tentacle(mask, x, y0, length, amp, rng, width=2):
    pts = []
    for i in range(length + 1):
        pts.append((x + amp * math.sin(i * 0.9 + rng.random()), y0 + i))
    line(mask, pts, width)


# ------------------------------------------------------------------ враги
def microbe(frame=0, seed=21):
    rng = random.Random(seed)
    w = h = 32
    cx, cy = 16, 16
    body = new_mask(w, h)
    blob(body, cx, cy, 11, 11, rng, 1.0, 18)
    spikes = new_mask(w, h)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        r2 = 15.0 + (1.0 if (i + frame) % 2 else 0.0)
        tip = (cx + math.cos(a) * r2, cy + math.sin(a) * r2)
        l = (cx + math.cos(a - 0.22) * 10, cy + math.sin(a - 0.22) * 10)
        r = (cx + math.cos(a + 0.22) * 10, cy + math.sin(a + 0.22) * 10)
        poly(spikes, [l, tip, r])
    sil = union(body, spikes)
    img = new_img(w, h)
    paint(img, sil, PURPLE)
    shade(img, sil, DPURPLE, "checker", 1.0)
    eye(img, 11, 11, 4, 3, 1, 1, rng)
    eye(img, 21, 10, 3, 2, -1, 1, rng)
    mouth = new_mask(w, h)
    poly(mouth, [(8, 18), (24, 17), (23, 24), (16, 27), (9, 24)])
    paint(img, mouth, BLACK)
    for x in (10, 14, 18, 21):
        poly(t := new_mask(w, h), [(x, 18), (x + 3, 18), (x + 1.5, 21)])
        paint(img, t, WHITE)
    tongue = new_mask(w, h)
    blob(tongue, 16, 25, 4, 2, rng, 0.4, 8)
    paint(img, inter(tongue, mouth), PINK)
    return finish(img, sil)


def fly(frame=0, seed=31):
    rng = random.Random(seed)
    w, h = 32, 28
    up = -1 if frame % 2 else 1
    wl = new_mask(w, h)
    blob(wl, 7, 8 + up, 7, 5, rng, 0.6, 12)
    wr = new_mask(w, h)
    blob(wr, 25, 8 + up, 7, 5, rng, 0.6, 12)
    wings = union(wl, wr)
    body = new_mask(w, h)
    blob(body, 16, 17, 7, 8, rng, 0.8, 14)
    head = new_mask(w, h)
    blob(head, 16, 10, 7, 6, rng, 0.6, 12)
    sil = union(wings, body, head)
    img = new_img(w, h)
    wing_ring = minus(union(wl, wr), union(body, head))
    paint(img, wings, BLACK)
    inner_l = new_mask(w, h)
    blob(inner_l, 7, 8 + up, 5.5, 3.6, rng, 0.4, 12)
    inner_r = new_mask(w, h)
    blob(inner_r, 25, 8 + up, 5.5, 3.6, rng, 0.4, 12)
    paint(img, union(inner_l, inner_r), WHITE)
    shade(img, union(inner_l, inner_r), CYAN, "checker", 0.9)
    paint(img, body, BLUE)
    shade(img, body, CYAN, "checker", 1.0)
    paint(img, head, PINK)
    e1 = new_mask(w, h)
    blob(e1, 12, 9, 4.5, 4.5, rng, 0.3, 10)
    e2 = new_mask(w, h)
    blob(e2, 20, 9, 3.5, 3.5, rng, 0.3, 10)
    paint(img, union(e1, e2), BLACK)
    for (x, y, r) in ((12, 9, 3.6), (20, 9, 2.6)):
        m = new_mask(w, h)
        blob(m, x, y, r, r, rng, 0.2, 10)
        paint(img, m, RED)
    px(img, 11, 8, WHITE)
    px(img, 12, 8, WHITE)
    px(img, 19, 8, WHITE)
    for x in (14, 15, 16, 17):
        px(img, x, 14, BLACK)
    line(m2 := new_mask(w, h), [(16, 22), (16, 27)], 2)
    paint(img, m2, YELLOW)
    legs = new_mask(w, h)
    for sx in (-1, 1):
        for k in range(3):
            line(legs, [(16 + sx * 5, 18 + k * 3), (16 + sx * 10, 20 + k * 3 + (1 if (frame + k) % 2 else 0))], 1)
    paint(img, legs, BLACK)
    return finish(img, union(sil, legs, m2))


def squid(frame=0, seed=11):
    rng = random.Random(seed)
    w, h = 30, 42
    img = new_img(w, h)
    sway = 1 if frame % 2 else 0
    pants = new_mask(w, h)
    rect(pants, 9, 29, 13, 37)
    rect(pants, 16, 29, 20, 37)
    shoes = new_mask(w, h)
    rect(shoes, 8, 37, 14, 40)
    rect(shoes, 15, 37, 21, 40)
    jacket = new_mask(w, h)
    poly(jacket, [(6, 19), (24, 19), (26, 31), (4, 31)])
    arm_l = new_mask(w, h)
    line(arm_l, [(6, 20), (2, 31)], 4)
    arm_r = new_mask(w, h)
    line(arm_r, [(24, 20), (28, 30 - sway)], 4)
    head = new_mask(w, h)
    blob(head, 15, 11, 8, 10, rng, 0.9, 16)
    tent = new_mask(w, h)
    for i, x in enumerate((9, 12, 15, 18, 21)):
        _wave_tentacle(tent, x, 16, 10 + (i % 2) * 2, 1.2, rng, 2)
    cap = new_mask(w, h)
    poly(cap, [(6, 8), (8, 2), (22, 2), (24, 8)])
    brim = new_mask(w, h)
    poly(brim, [(22, 6), (30, 8), (29, 10), (21, 9)])
    sil = union(pants, shoes, jacket, arm_l, arm_r, head, tent, cap, brim)
    paint(img, pants, BLACK)
    shade(img, pants, DGREY, "dots")
    paint(img, shoes, WHITE)
    shade(img, shoes, CYAN, "checker", 1.0)
    paint(img, jacket, BLUE)
    shade(img, jacket, (12, 12, 150), "checker", 1.0)
    for x in (8, 22):
        line(st := new_mask(w, h), [(x, 20), (x + (1 if x < 15 else -1), 30)], 1)
        paint(img, st, WHITE)
    paint(img, arm_l, BLUE)
    paint(img, arm_r, BLUE)
    for (x, y) in ((2, 31), (28, 30 - sway)):
        hd = new_mask(w, h)
        blob(hd, x, y, 2, 2, rng, 0.3, 8)
        paint(img, hd, PINK)
    paint(img, tent, DPINK)
    shade(img, tent, (110, 0, 100), "checker", 1.0)
    paint(img, head, PINK)
    shade(img, head, DPINK, "checker", 1.0)
    paint(img, cap, RED)
    paint(img, brim, RED)
    line(lg := new_mask(w, h), [(12, 5), (14, 4), (18, 4)], 1)
    paint(img, lg, WHITE)
    eye(img, 11, 11, 3, 2, 1, 1, rng)
    eye(img, 19, 10, 2, 2, 1, 0, rng)
    line(cig := new_mask(w, h), [(14, 17), (24, 15)], 1)
    paint(img, cig, WHITE)
    px(img, 25, 15, YELLOW)
    px(img, 26, 14, RED)
    mouth = new_mask(w, h)
    rect(mouth, 12, 17, 17, 18)
    paint(img, mouth, BLACK)
    px(img, 13, 18, WHITE)
    px(img, 15, 18, WHITE)
    return finish(img, sil)


# ------------------------------------------------------------------ герой
def hobo(frame=0, seed=7):
    rng = random.Random(seed)
    w, h = 34, 42
    img = new_img(w, h)
    step = 1 if frame % 2 else 0
    legs = new_mask(w, h)
    rect(legs, 11, 31, 15, 38 - step)
    rect(legs, 18, 31, 22, 38 - (1 - step))
    boots = new_mask(w, h)
    rect(boots, 9, 37 - step, 15, 40 - step)
    rect(boots, 18, 37 - (1 - step), 24, 40 - (1 - step))
    coat = new_mask(w, h)
    poly(coat, [(7, 18), (27, 18), (30, 33), (4, 33)])
    sleeve_l = new_mask(w, h)
    line(sleeve_l, [(7, 20), (3, 31)], 5)
    sleeve_r = new_mask(w, h)
    line(sleeve_r, [(27, 20), (31, 30)], 5)
    head = new_mask(w, h)
    blob(head, 17, 12, 7, 7, rng, 0.8, 14)
    beard = new_mask(w, h)
    blob(beard, 17, 19, 7, 6, rng, 1.1, 14)
    hat = new_mask(w, h)
    blob(hat, 17, 6, 9, 5, rng, 0.9, 14)
    flap_l = new_mask(w, h)
    rect(flap_l, 6, 6, 9, 15)
    flap_r = new_mask(w, h)
    poly(flap_r, [(26, 6), (30, 1), (31, 3), (28, 8)])
    nose = new_mask(w, h)
    blob(nose, 17, 14, 3, 3, rng, 0.4, 8)
    bottle = new_mask(w, h)
    rect(bottle, 0, 24, 3, 32)
    rect(bottle, 1, 20, 2, 24)
    sil = union(legs, boots, coat, sleeve_l, sleeve_r, head, beard, hat, flap_l, flap_r, bottle)
    paint(img, legs, DGREY)
    paint(img, boots, BROWN)
    paint(img, coat, GREEN)
    shade(img, coat, DGREEN, "checker", 1.0)
    paint(img, sleeve_l, GREEN)
    paint(img, sleeve_r, GREEN)
    patch = new_mask(w, h)
    rect(patch, 10, 24, 14, 28)
    paint(img, patch, PINK)
    patch2 = new_mask(w, h)
    rect(patch2, 20, 21, 23, 24)
    paint(img, patch2, YELLOW)
    belt = new_mask(w, h)
    rect(belt, 6, 29, 28, 30)
    paint(img, belt, BROWN)
    paint(img, bottle, CYAN)
    lab = new_mask(w, h)
    rect(lab, 0, 27, 3, 29)
    paint(img, lab, YELLOW)
    for (x, y) in ((3, 31), (31, 30)):
        hd = new_mask(w, h)
        blob(hd, x, y, 2.5, 2.5, rng, 0.3, 8)
        paint(img, hd, SKIN)
    paint(img, head, SKIN)
    paint(img, beard, WHITE)
    shade(img, beard, GREY, "checker", 1.0)
    paint(img, nose, RED)
    paint(img, hat, GREY)
    shade(img, hat, DGREY, "checker", 1.0)
    paint(img, flap_l, GREY)
    paint(img, flap_r, GREY)
    eye(img, 13, 11, 2, 1, 1, 0, rng)
    eye(img, 21, 10, 3, 2, -1, 1, rng)
    mouth = new_mask(w, h)
    rect(mouth, 14, 19, 20, 20)
    paint(img, mouth, BLACK)
    px(img, 15, 20, WHITE)
    px(img, 19, 20, RED)
    return finish(img, sil)


# ------------------------------------------------------------------ снаряды, XP, пикапы
def bullet():
    w, h = 12, 8
    img = new_img(w, h)
    m = new_mask(w, h)
    blob(m, 6, 4, 4.5, 2.6, random.Random(3), 0.3, 10)
    paint(img, m, YELLOW)
    c = new_mask(w, h)
    rect(c, 3, 3, 8, 4)
    paint(img, c, WHITE)
    return finish(img, m)


def seed():
    w, h = 12, 8
    img = new_img(w, h)
    m = new_mask(w, h)
    poly(m, [(1, 4), (4, 1), (9, 2), (11, 4), (9, 6), (4, 7)])
    paint(img, m, WHITE)
    line(s := new_mask(w, h), [(2, 4), (10, 4)], 1)
    paint(img, s, BLACK)
    px(img, 5, 3, BLACK)
    px(img, 7, 5, BLACK)
    return finish(img, m)


def spit():
    w, h = 14, 10
    img = new_img(w, h)
    rng = random.Random(4)
    m = new_mask(w, h)
    blob(m, 8, 5, 5, 3.6, rng, 0.8, 10)
    tail = new_mask(w, h)
    poly(tail, [(0, 5), (4, 2), (4, 8)])
    paint(img, union(m, tail), PINK)
    paint(img, m, PINK)
    px(img, 9, 3, WHITE)
    px(img, 10, 3, WHITE)
    px(img, 6, 6, RED)
    px(img, 7, 6, RED)
    return finish(img, union(m, tail))


def xp():
    w = h = 10
    img = new_img(w, h)
    m = new_mask(w, h)
    poly(m, [(5, 0), (9, 5), (5, 9), (1, 5)])
    paint(img, m, GREEN)
    dither(img, m, DGREEN, "dots_off")
    px(img, 4, 3, WHITE)
    px(img, 5, 3, WHITE)
    px(img, 4, 4, YELLOW)
    return finish(img, m)


def coin():
    w = h = 10
    img = new_img(w, h)
    m = new_mask(w, h)
    blob(m, 5, 5, 4, 4, random.Random(8), 0.4, 10)
    paint(img, m, YELLOW)
    dither(img, m, BROWN, "dots_off")
    px(img, 3, 3, WHITE)
    px(img, 4, 3, WHITE)
    return finish(img, m)


def splat_red(seed=3, r=9):
    rng = random.Random(seed)
    w = h = r * 2 + 6
    img = new_img(w, h)
    m = new_mask(w, h)
    blob(m, w // 2, h // 2, r, r * 0.7, rng, 2.0, 12)
    for _ in range(5):
        blob(m, w // 2 + rng.randint(-r, r), h // 2 + rng.randint(-r // 2, r // 2), 2, 2, rng, 0.5, 8)
    paint(img, m, RED)
    dither(img, m, (120, 0, 30), "dots_off")
    return img


def cross():
    w = h = 14
    img = new_img(w, h)
    m = new_mask(w, h)
    line(m, [(2, 2), (11, 11)], 3)
    line(m, [(11, 2), (2, 11)], 3)
    paint(img, m, RED)
    return finish(img, m)


# ------------------------------------------------------------------ пол и реквизит
def ground(seed=5, size=64):
    rng = random.Random(seed)
    base = (52, 33, 19)
    DK = (38, 24, 13)
    LT = (70, 44, 25)
    img = Image.new("RGBA", (size, size), base + (255,))

    def region(fn):
        m = new_mask(size, size)
        for dx in (-size, 0, size):
            for dy in (-size, 0, size):
                fn(m, dx, dy)
        return m

    for col, n in ((DK, 9), (LT, 6)):
        for _ in range(n):
            cx, cy = rng.randrange(size), rng.randrange(size)
            r, r2 = rng.randint(4, 9), rng.randint(2, 5)
            m = region(lambda m, dx, dy: blob(m, cx + dx, cy + dy, r, r2, rng, 1.0, 10))
            dither(img, m, col, rng.choice(["dots", "dots_off", "checker"]))
    for _ in range(22):
        img.putpixel((rng.randrange(size), rng.randrange(size)), rng.choice([DK, LT]) + (255,))
    return img


def trash_bits(seed):
    rng = random.Random(seed)
    kind = seed % 4
    w = h = 12
    img = new_img(w, h)
    m = new_mask(w, h)
    if kind == 0:
        rect(m, 2, 3, 8, 9)
        paint(img, m, (120, 120, 130))
        rect(a := new_mask(w, h), 2, 3, 8, 4)
        paint(img, a, WHITE)
    elif kind == 1:
        line(m, [(2, 9), (9, 3)], 2)
        paint(img, m, WHITE)
        px(img, 2, 9, GREY)
    elif kind == 2:
        blob(m, 6, 6, 3, 2, rng, 0.5, 8)
        paint(img, m, (150, 90, 50))
    else:
        blob(m, 6, 6, 2.5, 2.5, rng, 0.3, 8)
        paint(img, m, WHITE)
        px(img, 6, 6, BLACK)
    return finish(img, m)


def dumpster():
    rng = random.Random(9)
    w, h = 54, 36
    img = new_img(w, h)
    body = new_mask(w, h)
    poly(body, [(2, 10), (52, 10), (49, 33), (5, 33)])
    lid = new_mask(w, h)
    poly(lid, [(0, 5), (54, 5), (52, 11), (2, 11)])
    paint(img, body, (62, 74, 98))
    shade(img, body, (40, 48, 68), "checker", 1.0)
    for x in (14, 27, 40):
        line(r := new_mask(w, h), [(x, 12), (x, 31)], 1)
        paint(img, r, (40, 48, 68))
    paint(img, lid, (88, 102, 130))
    junk = new_mask(w, h)
    blob(junk, 14, 4, 6, 3, rng, 0.8, 10)
    blob(junk, 38, 3, 7, 3, rng, 0.8, 10)
    paint(img, junk, (150, 90, 50))
    px(img, 12, 2, PINK)
    px(img, 38, 2, YELLOW)
    px(img, 41, 3, CYAN)
    return finish(img, union(body, lid, junk))


def tires():
    rng = random.Random(10)
    w, h = 44, 30
    img = new_img(w, h)
    sil = new_mask(w, h)
    for (cx, cy, rx, ry) in ((14, 22, 12, 7), (31, 22, 12, 7), (22, 12, 12, 7)):
        t = new_mask(w, h)
        blob(t, cx, cy, rx, ry, rng, 0.5, 14)
        paint(img, t, (46, 46, 56))
        shade(img, t, (30, 30, 38), "checker", 1.0)
        hole = new_mask(w, h)
        blob(hole, cx, cy, rx * 0.45, ry * 0.4, rng, 0.2, 10)
        paint(img, hole, BLACK)
        sil = union(sil, t)
    return finish(img, sil)


def shadow(w, h=6):
    img = new_img(w, h)
    m = new_mask(w, h)
    ImageDraw.Draw(m).ellipse([0, 0, w - 1, h - 1], fill=255)
    paint(img, m, BLACK)
    paint(img, minus(m, pattern(w, h, "checker")), (0, 0, 0, 0)[:3])
    out = new_img(w, h)
    paint(out, inter(m, pattern(w, h, "checker")), BLACK)
    return out


# ------------------------------------------------------------------ лист для просмотра
def sheet():
    items = [("hobo", hobo(0)), ("hobo2", hobo(1)), ("squid", squid(0)), ("squid2", squid(1)), ("microbe", microbe(0)), ("microbe2", microbe(1)), ("fly", fly(0)), ("fly2", fly(1)),
             ("bullet", bullet()), ("seed", seed()), ("spit", spit()), ("xp", xp()), ("coin", coin()), ("cross", cross()), ("dumpster", dumpster()), ("tires", tires())]
    K = 8
    cols = 4
    cw, ch = 300, 400
    o = Image.new("RGBA", (cols * cw, ((len(items) + cols - 1) // cols) * ch), (52, 33, 19, 255))
    d = ImageDraw.Draw(o)
    for i, (n, im) in enumerate(items):
        k = K if im.width < 40 else 5
        big = im.resize((im.width * k, im.height * k), Image.NEAREST)
        x, y = (i % cols) * cw, (i // cols) * ch
        o.alpha_composite(big, (x + 10, y + 24))
        d.text((x + 6, y + 4), n, fill=(255, 255, 0, 255))
    os.makedirs(OUT, exist_ok=True)
    o.convert("RGB").save(os.path.join(OUT, "sheet.png"))
    print("sheet ok", o.size)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sheet":
        sheet()


def stone():
    w = h = 11
    img = new_img(w, h)
    m = new_mask(w, h)
    blob(m, 5, 5, 3.6, 3.2, random.Random(12), 0.6, 9)
    paint(img, m, GREY)
    shade(img, m, DGREY, "checker", 0.9)
    px(img, 4, 3, WHITE)
    return finish(img, m)


def bottle_proj():
    w, h = 16, 9
    img = new_img(w, h)
    body = new_mask(w, h)
    rect(body, 4, 2, 11, 6)
    neck = new_mask(w, h)
    rect(neck, 11, 3, 14, 5)
    paint(img, union(body, neck), CYAN)
    paint(img, body, CYAN)
    rect(lab := new_mask(w, h), 6, 3, 9, 5)
    paint(img, lab, YELLOW)
    px(img, 5, 3, WHITE)
    px(img, 14, 4, BROWN)
    return finish(img, union(body, neck))
