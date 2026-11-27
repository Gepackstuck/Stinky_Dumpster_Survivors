"""Анимированные персонажи Paint-стиля. Каждая функция рисует ОДИН кадр по позе; циклы собирает build.py.
Герой (бомж Вася): виды side (смотрит ВЛЕВО - игра зеркалит), back, front. Размер ячейки 48x56, подошва на y=HERO_FOOT."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageChops
from sprites import (BLACK, BLUE, BROWN, CYAN, DGREEN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, SKIN, WHITE, YELLOW, blob, dither, eye, finish,
                     inter, line, minus, new_img, new_mask, paint, poly, px, rect, shade, union)

HW, HH = 48, 56
OX, OY = 7, 11


def sh(mask, dx, dy):
    return ImageChops.offset(mask, int(dx), int(dy)) if (dx or dy) else mask


def B(w, h, cx, cy, rx, ry, seed, jit=0.8, n=14):
    m = new_mask(w, h)
    blob(m, cx, cy, rx, ry, random.Random(seed), jit, n)
    return m


def R(w, h, x0, y0, x1, y1):
    m = new_mask(w, h)
    rect(m, x0, y0, x1, y1)
    return m


def Pl(w, h, pts):
    m = new_mask(w, h)
    poly(m, pts)
    return m


def Ln(w, h, pts, wd=1):
    m = new_mask(w, h)
    line(m, pts, wd)
    return m


# ---------------------------------------------------------------- ГЕРОЙ: вид спереди
def hobo_front(pose):
    w, h = HW, HH
    bob = pose.get("bob", 0)
    ll, lr = pose.get("ll", 0), pose.get("lr", 0)
    al, ar = pose.get("al", 0), pose.get("ar", 0)
    hx = pose.get("hx", 0)
    flap = pose.get("flap", 0)
    blink = pose.get("blink", False)
    mouth = pose.get("mouth", 0)
    ox, oy = OX, OY
    img = new_img(w, h)
    legs = union(R(w, h, ox + 11, oy + 31 - ll, ox + 15, oy + 38 - ll), R(w, h, ox + 18, oy + 31 - lr, ox + 22, oy + 38 - lr))
    boots = union(R(w, h, ox + 9, oy + 37 - ll, ox + 15, oy + 40 - ll), R(w, h, ox + 18, oy + 37 - lr, ox + 24, oy + 40 - lr))
    coat = sh(Pl(w, h, [(ox + 7, oy + 18), (ox + 27, oy + 18), (ox + 30, oy + 33), (ox + 4, oy + 33)]), 0, bob)
    sl_l = sh(Ln(w, h, [(ox + 7, oy + 20), (ox + 3, oy + 31)], 5), 0, bob + al)
    sl_r = sh(Ln(w, h, [(ox + 27, oy + 20), (ox + 31, oy + 30)], 5), 0, bob + ar)
    head = sh(B(w, h, ox + 17, oy + 12, 7, 7, 71, 0.8), hx, bob)
    beard = sh(B(w, h, ox + 17, oy + 19, 7, 6, 72, 1.1), hx, bob)
    hat = sh(B(w, h, ox + 17, oy + 6, 9, 5, 73, 0.9), hx, bob)
    fl_l = sh(R(w, h, ox + 6, oy + 6, ox + 9, oy + 15), hx - flap, bob)
    fl_r = sh(Pl(w, h, [(ox + 26, oy + 6), (ox + 30, oy + 1), (ox + 31, oy + 3), (ox + 28, oy + 8)]), hx + flap, bob - (1 if flap else 0))
    nose = sh(B(w, h, ox + 17, oy + 14, 3, 3, 74, 0.4, 8), hx, bob)
    bottle = sh(union(R(w, h, ox + 0, oy + 24, ox + 3, oy + 32), R(w, h, ox + 1, oy + 20, ox + 2, oy + 24)), 0, bob + al)
    sil = union(legs, boots, coat, sl_l, sl_r, head, beard, hat, fl_l, fl_r, bottle)
    paint(img, legs, DGREY)
    paint(img, boots, SKIN)
    paint(img, coat, GREEN)
    shade(img, coat, DGREEN, "checker", 1.0)
    paint(img, sl_l, GREEN)
    paint(img, sl_r, GREEN)
    paint(img, sh(R(w, h, ox + 10, oy + 24, ox + 14, oy + 28), 0, bob), PINK)
    paint(img, sh(R(w, h, ox + 20, oy + 21, ox + 23, oy + 24), 0, bob), YELLOW)
    paint(img, sh(R(w, h, ox + 6, oy + 29, ox + 28, oy + 30), 0, bob), BROWN)
    paint(img, bottle, CYAN)
    paint(img, sh(R(w, h, ox + 0, oy + 27, ox + 3, oy + 29), 0, bob + al), YELLOW)
    paint(img, sh(B(w, h, ox + 3, oy + 31, 2.5, 2.5, 75, 0.3, 8), 0, bob + al), SKIN)
    paint(img, sh(B(w, h, ox + 31, oy + 30, 2.5, 2.5, 76, 0.3, 8), 0, bob + ar), SKIN)
    paint(img, head, SKIN)
    paint(img, beard, WHITE)
    shade(img, beard, GREY, "checker", 1.0)
    paint(img, nose, RED)
    paint(img, hat, GREY)
    shade(img, hat, DGREY, "checker", 1.0)
    paint(img, fl_l, GREY)
    paint(img, fl_r, GREY)
    if blink:
        for (cx, cy) in ((13, 11), (21, 10)):
            paint(img, sh(R(w, h, ox + cx - 2, oy + cy, ox + cx + 2, oy + cy), hx, bob), BLACK)
    else:
        eye_shift = pose.get("look", 0)
        _eye(img, ox + 13 + hx, oy + 11 + bob, 2, 1, 1 + eye_shift, 0, 80)
        _eye(img, ox + 21 + hx, oy + 10 + bob, 3, 2, -1 + eye_shift, 1, 81)
    paint(img, sh(R(w, h, ox + 14, oy + 19, ox + 20, oy + 20 + mouth), hx, bob), BLACK)
    px(img, ox + 15 + hx, oy + 20 + bob, WHITE)
    px(img, ox + 19 + hx, oy + 20 + bob, RED)
    return finish(img, sil)


def _eye(img, cx, cy, r, pupil, pdx, pdy, seed):
    eye(img, cx, cy, r, pupil, pdx, pdy, random.Random(seed))


# ---------------------------------------------------------------- ГЕРОЙ: вид сзади
def hobo_back(pose):
    w, h = HW, HH
    bob = pose.get("bob", 0)
    ll, lr = pose.get("ll", 0), pose.get("lr", 0)
    al, ar = pose.get("al", 0), pose.get("ar", 0)
    hx = pose.get("hx", 0)
    flap = pose.get("flap", 0)
    ox, oy = OX, OY
    img = new_img(w, h)
    legs = union(R(w, h, ox + 11, oy + 31 - ll, ox + 15, oy + 38 - ll), R(w, h, ox + 18, oy + 31 - lr, ox + 22, oy + 38 - lr))
    boots = union(R(w, h, ox + 9, oy + 37 - ll, ox + 15, oy + 40 - ll), R(w, h, ox + 18, oy + 37 - lr, ox + 24, oy + 40 - lr))
    coat = sh(Pl(w, h, [(ox + 7, oy + 16), (ox + 27, oy + 16), (ox + 30, oy + 33), (ox + 4, oy + 33)]), 0, bob)
    sl_l = sh(Ln(w, h, [(ox + 7, oy + 19), (ox + 3, oy + 30)], 5), 0, bob + al)
    sl_r = sh(Ln(w, h, [(ox + 27, oy + 19), (ox + 31, oy + 29)], 5), 0, bob + ar)
    hair = sh(B(w, h, ox + 17, oy + 14, 7, 4, 82, 0.8), hx, bob)
    hat = sh(B(w, h, ox + 17, oy + 8, 9, 7, 83, 0.9), hx, bob)
    fl_l = sh(R(w, h, ox + 6, oy + 8, ox + 9, oy + 17), hx - flap, bob)
    fl_r = sh(Pl(w, h, [(ox + 26, oy + 7), (ox + 30, oy + 2), (ox + 31, oy + 4), (ox + 28, oy + 9)]), hx + flap, bob - (1 if flap else 0))
    ears = union(sh(B(w, h, ox + 9, oy + 13, 2, 2, 84, 0.2, 8), hx, bob), sh(B(w, h, ox + 25, oy + 13, 2, 2, 85, 0.2, 8), hx, bob))
    bottle = sh(union(R(w, h, ox + 29, oy + 26, ox + 32, oy + 33), R(w, h, ox + 30, oy + 22, ox + 31, oy + 26)), 0, bob + ar)
    sil = union(legs, boots, coat, sl_l, sl_r, hair, hat, fl_l, fl_r, ears, bottle)
    paint(img, legs, DGREY)
    paint(img, boots, SKIN)
    paint(img, coat, GREEN)
    shade(img, coat, DGREEN, "checker", 1.0)
    paint(img, sl_l, GREEN)
    paint(img, sl_r, GREEN)
    paint(img, sh(R(w, h, ox + 12, oy + 22, ox + 17, oy + 28), 0, bob), PINK)
    paint(img, sh(R(w, h, ox + 19, oy + 25, ox + 23, oy + 28), 0, bob), YELLOW)
    paint(img, sh(R(w, h, ox + 6, oy + 29, ox + 28, oy + 30), 0, bob), BROWN)
    paint(img, bottle, CYAN)
    paint(img, sh(R(w, h, ox + 29, oy + 29, ox + 32, oy + 31), 0, bob + ar), YELLOW)
    paint(img, sh(B(w, h, ox + 3, oy + 30, 2.5, 2.5, 86, 0.3, 8), 0, bob + al), SKIN)
    paint(img, sh(B(w, h, ox + 31, oy + 29, 2.5, 2.5, 87, 0.3, 8), 0, bob + ar), SKIN)
    paint(img, ears, SKIN)
    paint(img, hair, WHITE)
    shade(img, hair, GREY, "checker", 1.0)
    paint(img, hat, GREY)
    shade(img, hat, DGREY, "checker", 1.0)
    paint(img, fl_l, GREY)
    paint(img, fl_r, GREY)
    paint(img, sh(R(w, h, ox + 16, oy + 4, ox + 18, oy + 8), hx, bob), DGREY)
    return finish(img, sil)


# ---------------------------------------------------------------- ГЕРОЙ: вид сбоку (смотрит ВЛЕВО)
def hobo_side(pose):
    w, h = HW, HH
    bob = pose.get("bob", 0)
    sa = pose.get("sa", 0)
    sb = pose.get("sb", 0)
    la, lb = pose.get("la", 0), pose.get("lb", 0)
    arm = pose.get("arm", 0)
    hx = pose.get("hx", 0)
    flap = pose.get("flap", 0)
    blink = pose.get("blink", False)
    mouth = pose.get("mouth", 0)
    ox, oy = OX, OY
    img = new_img(w, h)
    leg_a = union(R(w, h, ox + 14 + sa, oy + 31 - la, ox + 18 + sa, oy + 38 - la), R(w, h, ox + 11 + sa, oy + 37 - la, ox + 18 + sa, oy + 40 - la))
    leg_b = union(R(w, h, ox + 14 + sb, oy + 31 - lb, ox + 18 + sb, oy + 38 - lb), R(w, h, ox + 11 + sb, oy + 37 - lb, ox + 18 + sb, oy + 40 - lb))
    coat = sh(Pl(w, h, [(ox + 10, oy + 18), (ox + 26, oy + 18), (ox + 28, oy + 33), (ox + 8, oy + 33)]), 0, bob)
    arm_far = sh(Ln(w, h, [(ox + 19, oy + 21), (ox + 19 - arm, oy + 31)], 4), 0, bob)
    arm_near = sh(Ln(w, h, [(ox + 18, oy + 21), (ox + 14 + arm, oy + 30)], 5), 0, bob)
    head = sh(B(w, h, ox + 17, oy + 12, 6, 7, 91, 0.8), hx, bob)
    beard = sh(B(w, h, ox + 13, oy + 19, 5, 5, 92, 1.0), hx, bob)
    hat = sh(B(w, h, ox + 18, oy + 6, 8, 5, 93, 0.9), hx, bob)
    fl_back = sh(R(w, h, ox + 22, oy + 6, ox + 25, oy + 15), hx + flap, bob)
    fl_up = sh(Pl(w, h, [(ox + 24, oy + 5), (ox + 28, oy + 0), (ox + 29, oy + 2), (ox + 26, oy + 7)]), hx + flap, bob)
    nose = sh(B(w, h, ox + 10, oy + 14, 3, 3, 94, 0.4, 8), hx, bob)
    bottle = sh(union(R(w, h, ox + 7 + arm, oy + 26, ox + 10 + arm, oy + 33), R(w, h, ox + 8 + arm, oy + 22, ox + 9 + arm, oy + 26)), 0, bob)
    sil = union(leg_a, leg_b, coat, arm_far, arm_near, head, beard, hat, fl_back, fl_up, nose, bottle)
    paint(img, arm_far, DGREEN)
    paint(img, leg_b, DGREY)
    paint(img, sh(R(w, h, ox + 11 + sb, oy + 37 - lb, ox + 18 + sb, oy + 40 - lb), 0, 0), SKIN)
    paint(img, leg_a, DGREY)
    paint(img, sh(R(w, h, ox + 11 + sa, oy + 37 - la, ox + 18 + sa, oy + 40 - la), 0, 0), SKIN)
    paint(img, coat, GREEN)
    shade(img, coat, DGREEN, "checker", 1.0)
    paint(img, sh(R(w, h, ox + 13, oy + 23, ox + 17, oy + 27), 0, bob), PINK)
    paint(img, sh(R(w, h, ox + 9, oy + 29, ox + 28, oy + 30), 0, bob), BROWN)
    paint(img, arm_near, GREEN)
    paint(img, bottle, CYAN)
    paint(img, sh(R(w, h, ox + 7 + arm, oy + 29, ox + 10 + arm, oy + 31), 0, bob), YELLOW)
    paint(img, sh(B(w, h, ox + 14 + arm, oy + 31, 2.5, 2.5, 95, 0.3, 8), 0, bob), SKIN)
    paint(img, head, SKIN)
    paint(img, beard, WHITE)
    shade(img, beard, GREY, "checker", 1.0)
    paint(img, nose, RED)
    paint(img, hat, GREY)
    shade(img, hat, DGREY, "checker", 1.0)
    paint(img, fl_back, GREY)
    paint(img, fl_up, GREY)
    if blink:
        paint(img, sh(R(w, h, ox + 11, oy + 10, ox + 15, oy + 10), hx, bob), BLACK)
    else:
        _eye(img, ox + 13 + hx, oy + 10 + bob, 3, 2, -1, 1, 96)
    paint(img, sh(R(w, h, ox + 9, oy + 18, ox + 13, oy + 19 + mouth), hx, bob), BLACK)
    px(img, ox + 10 + hx, oy + 19 + bob, WHITE)
    return finish(img, sil)


# ---------------------------------------------------------------- циклы героя
def hero_walk(view, i, n=8):
    p = math.tau * i / n
    s = math.sin(p)
    c = math.cos(p)
    bob = -round(abs(s) * 1.4)
    flap = round(math.sin(p - 0.9) * 1.2)
    if view == "side":
        return hobo_side({"bob": bob, "sa": round(s * 4), "sb": -round(s * 4), "la": round(max(0, c) * 2), "lb": round(max(0, -c) * 2), "arm": round(s * 3), "hx": round(math.sin(p - 0.5) * 0.7), "flap": flap})
    f = hobo_front if view == "front" else hobo_back
    return f({"bob": bob, "ll": round(max(0, s) * 3), "lr": round(max(0, -s) * 3), "al": round(s * 1.5), "ar": -round(s * 1.5), "hx": round(math.sin(p - 0.6) * 0.8), "flap": flap, "look": round(math.sin(p) * 0.6)})


def hero_idle(view, i, n=8):
    p = math.tau * i / n
    breath = -1 if 2 <= i <= 4 else 0
    blink = i == 6
    flap = 1 if i in (3, 4) else 0
    if view == "side":
        return hobo_side({"bob": breath, "hx": 0, "flap": flap, "blink": blink, "arm": 1 if i in (3, 4, 5) else 0, "mouth": 1 if i in (3, 4) else 0})
    f = hobo_front if view == "front" else hobo_back
    return f({"bob": breath, "hx": 1 if i in (3, 4) else 0, "flap": flap, "blink": blink, "al": 1 if i in (3, 4, 5) else 0, "mouth": 1 if i in (3, 4) else 0, "look": -1 if i in (5, 6) else 0})


# ================================================================ ВРАГИ
def _tent(w, h, x, y0, length, amp, phase, wd=2):
    pts = [(x + amp * math.sin(i * 0.9 + phase), y0 + i) for i in range(length + 1)]
    return Ln(w, h, pts, wd)


# ---------------------------------------------------------------- МИКРОБ (ячейка 44x44, смотрит вправо)
MW = MH = 44


def microbe_f(sx=1.0, sy=1.0, dy=0, spike=0, mouth=0.4, pdx=0, pdy=0, squint=False, dx=0):
    w = h = MW
    cx, cy = 22 + dx, 25 + dy
    rx, ry = 11 * sx, 11 * sy
    body = B(w, h, cx, cy, rx, ry, 21, 1.0, 18)
    spikes = new_mask(w, h)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        r2 = (14.0 + (1.5 if (i + spike) % 2 else 0.0)) * (sx if abs(math.cos(a)) > 0.5 else sy)
        tip = (cx + math.cos(a) * r2 * (rx / 11), cy + math.sin(a) * r2 * (ry / 11))
        poly(spikes, [(cx + math.cos(a - 0.22) * rx * 0.9, cy + math.sin(a - 0.22) * ry * 0.9), tip, (cx + math.cos(a + 0.22) * rx * 0.9, cy + math.sin(a + 0.22) * ry * 0.9)])
    sil = union(body, spikes)
    img = new_img(w, h)
    paint(img, sil, PURPLE)
    shade(img, sil, DPURPLE, "checker", 1.0)
    if squint:
        for (ex, ey) in ((cx - 5, cy - 5), (cx + 5, cy - 6)):
            paint(img, Ln(w, h, [(ex - 3, ey - 2), (ex, ey), (ex - 3, ey + 2)], 1), BLACK)
            paint(img, Ln(w, h, [(ex + 3, ey - 2), (ex, ey), (ex + 3, ey + 2)], 1), BLACK)
    else:
        eye(img, int(cx - 5), int(cy - 5), 4, 3, 1 + pdx, 1 + pdy, random.Random(5))
        eye(img, int(cx + 5), int(cy - 6), 3, 2, -1 + pdx, 1 + pdy, random.Random(6))
    top = cy + 2
    bot = cy + 6 + 8 * mouth
    half = 8 + 2 * mouth
    mouth_m = Pl(w, h, [(cx - half, top + 1), (cx + half, top), (cx + half - 1, bot - 2), (cx, bot + 1), (cx - half + 1, bot - 2)])
    paint(img, mouth_m, BLACK)
    nt = 4 + (1 if mouth > 0.6 else 0)
    for k in range(nt):
        x = cx - half + 2 + k * (2 * half - 4) / max(nt - 1, 1) - 1
        paint(img, Pl(w, h, [(x, top + 1), (x + 3, top + 1), (x + 1.5, top + 4 + mouth * 2)]), WHITE)
    if mouth > 0.6:
        for k in range(3):
            x = cx - half + 4 + k * 5
            paint(img, Pl(w, h, [(x, bot - 1), (x + 3, bot - 1), (x + 1.5, bot - 4)]), WHITE)
    tongue = inter(B(w, h, cx, bot - 1, 4, 2 + mouth * 2, 7, 0.4, 8), mouth_m)
    paint(img, tongue, PINK)
    return finish(img, sil)


def microbe_walk(i, n=8):
    p = math.tau * i / n
    s = math.sin(p)
    hop = abs(s)
    return microbe_f(sx=1.0 + 0.10 * (1 - hop) - 0.06 * hop, sy=1.0 - 0.10 * (1 - hop) + 0.08 * hop, dy=-round(hop * 3), spike=i, mouth=0.35 + 0.2 * math.sin(p + 1), pdx=round(math.sin(p) * 1), pdy=0)


def microbe_attack(i, n=6):
    k = [0.0, 0.5, 1.0, 1.0, 0.5, 0.0][i]
    wind = [1, 0, 0, 0, 0, 0][i]
    return microbe_f(sx=1.0 + 0.14 * k - 0.06 * wind, sy=1.0 + 0.14 * k - 0.06 * wind, dx=round(k * 3), dy=-round(k * 1), spike=i, mouth=0.2 if wind else 0.5 + 0.5 * k, pdx=1)


def microbe_hurt(i, n=3):
    return microbe_f(sx=[1.2, 1.15, 1.05][i], sy=[0.8, 0.85, 0.95][i], dy=[2, 1, 0][i], spike=0, mouth=[0.9, 0.7, 0.4][i], squint=i < 2, dx=[-2, -1, 0][i])


def microbe_death(i, n=8):
    w = h = MW
    if i < 3:
        k = [0.3, 0.7, 1.0][i]
        return microbe_f(sx=1.0 + 0.25 * k, sy=1.0 + 0.25 * k, dy=-round(k * 2), spike=i, mouth=0.9, squint=True)
    img = new_img(w, h)
    rng = random.Random(55)
    if i == 3:
        for a in range(8):
            ang = math.tau * a / 8
            r = 10
            tip = (22 + math.cos(ang) * r, 24 + math.sin(ang) * r)
            m = Pl(w, h, [(tip[0] - 2, tip[1] - 2), (tip[0] + 3, tip[1]), (tip[0], tip[1] + 3)])
            paint(img, m, PURPLE)
        paint(img, B(w, h, 22, 24, 5, 5, 3, 1.5, 10), PINK)
        return finish(img, union(*[B(w, h, 22 + math.cos(math.tau * a / 8) * 10, 24 + math.sin(math.tau * a / 8) * 10, 3, 3, a, 0.3, 8) for a in range(8)], B(w, h, 22, 24, 6, 6, 3, 1.5, 10)))
    spread = [13, 16, 17, 17, 17][i - 3]
    r = spread
    pud = B(w, h, 22, 34, r, 5, 9, 2.0, 14)
    paint(img, pud, PURPLE)
    shade(img, pud, DPURPLE, "checker", 1.0)
    paint(img, B(w, h, 22, 34, r * 0.55, 2.5, 11, 1.0, 10), PINK)
    paint(img, B(w, h, 16, 32, 3, 3, 12, 0.3, 8), WHITE)
    paint(img, B(w, h, 27, 33, 2, 2, 13, 0.3, 8), WHITE)
    px(img, 16, 32, BLACK)
    px(img, 27, 33, BLACK)
    for a in range(3):
        px(img, 22 + rng.randint(-r, r), 34 + rng.randint(-4, 4), BLACK)
    return finish(img, pud)


# ---------------------------------------------------------------- КАЛЬМАР-ГОПНИК (ячейка 44x56, смотрит вправо)
SW, SH = 44, 56
SOX, SOY = 7, 9


def squid_f(pose):
    w, h = SW, SH
    ox, oy = SOX, SOY
    bob = pose.get("bob", 0)
    ll, lr = pose.get("ll", 0), pose.get("lr", 0)
    lean = pose.get("lean", 0)
    punch = pose.get("punch", 0)
    ar_dy = pose.get("ar_dy", 0)
    ph = pose.get("tent", 0.0)
    closed = pose.get("closed", False)
    mouth = pose.get("mouth", 0)
    tilt = pose.get("tilt", 0)
    img = new_img(w, h)
    legs = union(R(w, h, ox + 9, oy + 29 - ll, ox + 13, oy + 37 - ll), R(w, h, ox + 16, oy + 29 - lr, ox + 20, oy + 37 - lr))
    shoes = union(R(w, h, ox + 8, oy + 37 - ll, ox + 14, oy + 40 - ll), R(w, h, ox + 15, oy + 37 - lr, ox + 21, oy + 40 - lr))
    jacket = sh(Pl(w, h, [(ox + 6, oy + 19), (ox + 24, oy + 19), (ox + 26, oy + 31), (ox + 4, oy + 31)]), lean, bob)
    arm_l = sh(Ln(w, h, [(ox + 6, oy + 20), (ox + 2, oy + 31)], 4), lean, bob)
    arm_r = sh(Ln(w, h, [(ox + 24, oy + 20), (ox + 28 + punch, oy + 30 - ar_dy)], 4), lean, bob)
    head = sh(B(w, h, ox + 15, oy + 11, 8, 10, 11, 0.9, 16), lean + tilt, bob)
    tent = new_mask(w, h)
    for k, x in enumerate((9, 12, 15, 18, 21)):
        tent = union(tent, sh(_tent(w, h, ox + x, oy + 16, 10 + (k % 2) * 2, 1.4, ph + k, 2), lean + tilt, bob))
    cap = sh(Pl(w, h, [(ox + 6, oy + 8), (ox + 8, oy + 2), (ox + 22, oy + 2), (ox + 24, oy + 8)]), lean + tilt, bob)
    brim = sh(Pl(w, h, [(ox + 22, oy + 6), (ox + 30, oy + 8), (ox + 29, oy + 10), (ox + 21, oy + 9)]), lean + tilt, bob)
    sil = union(legs, shoes, jacket, arm_l, arm_r, head, tent, cap, brim)
    paint(img, legs, BLACK)
    shade(img, legs, DGREY, "dots", 1.0)
    paint(img, shoes, WHITE)
    shade(img, shoes, CYAN, "checker", 1.0)
    paint(img, jacket, BLUE)
    shade(img, jacket, (12, 12, 150), "checker", 1.0)
    for x in (8, 22):
        paint(img, sh(Ln(w, h, [(ox + x, oy + 20), (ox + x + (1 if x < 15 else -1), oy + 30)], 1), lean, bob), WHITE)
    paint(img, arm_l, BLUE)
    paint(img, arm_r, BLUE)
    paint(img, sh(B(w, h, ox + 2, oy + 31, 2, 2, 21, 0.3, 8), lean, bob), PINK)
    paint(img, sh(B(w, h, ox + 28 + punch, oy + 30 - ar_dy, 2.5 if punch else 2, 2.5 if punch else 2, 22, 0.3, 8), lean, bob), PINK)
    paint(img, tent, DPINK)
    shade(img, tent, (110, 0, 100), "checker", 1.0)
    paint(img, head, PINK)
    shade(img, head, DPINK, "checker", 1.0)
    paint(img, cap, RED)
    paint(img, brim, RED)
    paint(img, sh(Ln(w, h, [(ox + 12, oy + 5), (ox + 14, oy + 4), (ox + 18, oy + 4)], 1), lean + tilt, bob), WHITE)
    hx = lean + tilt
    if closed:
        for (ex, ey) in ((11, 11), (19, 10)):
            paint(img, sh(Ln(w, h, [(ox + ex - 2, oy + ey - 1), (ox + ex + 1, oy + ey), (ox + ex - 2, oy + ey + 1)], 1), hx, bob), BLACK)
    else:
        eye(img, ox + 11 + hx, oy + 11 + bob, 3, 2, 1, 1, random.Random(31))
        eye(img, ox + 19 + hx, oy + 10 + bob, 2, 2, 1, 0, random.Random(32))
    paint(img, sh(Ln(w, h, [(ox + 14, oy + 17), (ox + 24, oy + 15)], 1), hx, bob), WHITE)
    px(img, ox + 25 + hx, oy + 15 + bob, YELLOW)
    px(img, ox + 26 + hx, oy + 14 + bob, RED)
    paint(img, sh(R(w, h, ox + 12, oy + 17, ox + 17, oy + 18 + mouth), hx, bob), BLACK)
    px(img, ox + 13 + hx, oy + 18 + bob, WHITE)
    px(img, ox + 15 + hx, oy + 18 + bob, WHITE)
    return finish(img, sil)


def squid_walk(i, n=8):
    p = math.tau * i / n
    s = math.sin(p)
    c = math.cos(p)
    return squid_f({"bob": -round(abs(s) * 1.3), "ll": round(max(0, s) * 3), "lr": round(max(0, -s) * 3), "tent": p, "lean": round(c * 0.7), "ar_dy": 0})


def squid_attack(i, n=6):
    k = [0, 1, 3, 6, 3, 0][i]
    return squid_f({"bob": 0, "lean": [-1, -2, 1, 3, 2, 0][i], "punch": k, "ar_dy": [0, -2, 3, 4, 2, 0][i], "mouth": 1 if i in (2, 3) else 0, "tent": i})


def squid_hurt(i, n=3):
    return squid_f({"bob": [1, 0, 0][i], "lean": [-3, -2, -1][i], "tilt": [-2, -1, 0][i], "closed": i < 2, "mouth": 2 if i < 2 else 0, "tent": i * 2})


def squid_death(i, n=8):
    w, h = SW, SH
    base = squid_f({"bob": 0, "lean": -2, "closed": True, "mouth": 2, "tent": i})
    if i < 5:
        ang = [6, 12, 20, 28, 36][i]
        r = base.rotate(ang, resample=Image.NEAREST, center=(SOX + 14, SOY + 40), expand=False)
        out = new_img(w, h)
        out.alpha_composite(r, (0, [0, 1, 3, 6, 10][i]))
        return out
    out = new_img(w, h)
    rng = random.Random(77)
    r = base.rotate(40, resample=Image.NEAREST, center=(SOX + 14, SOY + 40), expand=False)
    out.alpha_composite(r, (0, 12))
    pud = B(w, h, 24, 49, [13, 16, 18][i - 5], 4, 9, 1.6, 12)
    sp = new_img(w, h)
    paint(sp, pud, RED)
    shade(sp, pud, (120, 0, 30), "checker", 1.0)
    sp.alpha_composite(out)
    return sp


# ---------------------------------------------------------------- МУХА (ячейка 48x44)
FW, FH = 48, 44


def fly_f(wing=0.0, bob=0, sting=0, tilt=0, legs=0, closed=False):
    w, h = FW, FH
    cx, cy = 24, 22 + bob
    img = new_img(w, h)
    wy = -round(wing * 5)
    wl = B(w, h, cx - 9, cy - 9 + wy, 7, 5 - abs(wing) * 1.5, 41, 0.6, 12)
    wr = B(w, h, cx + 9, cy - 9 + wy, 7, 5 - abs(wing) * 1.5, 42, 0.6, 12)
    body = B(w, h, cx, cy + 1, 7, 8, 43, 0.8, 14)
    head = B(w, h, cx, cy - 6, 7, 6, 44, 0.6, 12)
    wings = union(wl, wr)
    stg = Ln(w, h, [(cx, cy + 8), (cx, cy + 12 + sting)], 2)
    lg = new_mask(w, h)
    for sx in (-1, 1):
        for k in range(3):
            line(lg, [(cx + sx * 5, cy + 2 + k * 3), (cx + sx * 10, cy + 5 + k * 3 + (1 if (legs + k) % 2 else 0))], 1)
    sil = union(wings, body, head, stg, lg)
    paint(img, wings, BLACK)
    inner = union(B(w, h, cx - 9, cy - 9 + wy, 5.5, 3.6 - abs(wing), 45, 0.4, 12), B(w, h, cx + 9, cy - 9 + wy, 5.5, 3.6 - abs(wing), 46, 0.4, 12))
    paint(img, inner, WHITE)
    shade(img, inner, CYAN, "checker", 0.9)
    paint(img, body, BLUE)
    shade(img, body, CYAN, "checker", 1.0)
    paint(img, head, PINK)
    paint(img, union(B(w, h, cx - 4, cy - 7, 4.5, 4.5, 47, 0.3, 10), B(w, h, cx + 4, cy - 7, 3.5, 3.5, 48, 0.3, 10)), BLACK)
    if closed:
        paint(img, Ln(w, h, [(cx - 7, cy - 8), (cx - 2, cy - 6)], 1), WHITE)
        paint(img, Ln(w, h, [(cx + 1, cy - 6), (cx + 6, cy - 8)], 1), WHITE)
    else:
        paint(img, B(w, h, cx - 4, cy - 7, 3.6, 3.6, 49, 0.2, 10), RED)
        paint(img, B(w, h, cx + 4, cy - 7, 2.6, 2.6, 50, 0.2, 10), RED)
        px(img, cx - 5, cy - 8, WHITE)
        px(img, cx - 4, cy - 8, WHITE)
        px(img, cx + 3, cy - 8, WHITE)
    for x in (cx - 1, cx, cx + 1, cx + 2):
        px(img, x, cy - 2, BLACK)
    paint(img, stg, YELLOW)
    paint(img, lg, BLACK)
    out = finish(img, sil)
    if tilt:
        out = out.rotate(tilt, resample=Image.NEAREST, center=(cx, cy))
    return out


def fly_walk(i, n=8):
    p = math.tau * i / n
    return fly_f(wing=math.sin(p * 2), bob=round(math.sin(p) * 1.5), legs=i, tilt=round(math.sin(p) * 4))


def fly_attack(i, n=6):
    return fly_f(wing=[0.3, 0.8, -0.8, -0.4, 0.4, 0.3][i], bob=[-2, -4, 1, 4, 2, 0][i], sting=[0, 0, 3, 6, 3, 0][i], tilt=[0, -8, 12, 18, 8, 0][i])


def fly_hurt(i, n=3):
    return fly_f(wing=[0.9, 0.5, 0.2][i], bob=[2, 1, 0][i], tilt=[-14, -8, -3][i], closed=i < 2)


def fly_death(i, n=8):
    w, h = FW, FH
    if i < 5:
        base = fly_f(wing=[1.0, -1.0, 0.8, -0.5, 0.2][i], bob=[0, 2, 5, 9, 12][i], tilt=[20, 60, 110, 160, 180][i], closed=True)
        return base
    out = new_img(w, h)
    pud = B(w, h, 24, 36, [10, 13, 15][i - 5], 4, 19, 1.6, 12)
    paint(out, pud, BLUE)
    shade(out, pud, CYAN, "checker", 1.0)
    paint(out, B(w, h, 24, 36, [4, 6, 7][i - 5], 2, 20, 0.8, 8), RED)
    for dx in (-8, 6):
        paint(out, B(w, h, 24 + dx, 34, 3, 2, 21, 0.3, 8), WHITE)
    return finish(out, pud)
