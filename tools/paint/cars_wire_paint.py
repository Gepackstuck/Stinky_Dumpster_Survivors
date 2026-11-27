"""Машины на дороге (56x26, 6 видов по 2 кадра) и проволока границы (48x16, 10 ячеек: 6 статичных, ток 2 кадра, огонь 2 кадра) в Paint-стиле. python tools/paint/cars_wire_paint.py [--export]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from items_paint import BROWN, CREAM, DBROWN, DORANGE, GOLD, ICE, ORANGE, RUST, STEEL, DSTEEL
from sprites import BLACK, BLUE, CYAN, DGREEN, DGREY, DPINK, GREEN, GREY, PINK, PURPLE, RED, WHITE, YELLOW, finish, new_img, paint, px, shade, union

CW, CH = 56, 26
WW, WH = 48, 16


def wheels(img, xs, y, t):
    parts = []
    for x in xs:
        w = B(CW, CH, x, y, 4, 4, x, 0.1, 10)
        parts.append(w)
        paint(img, w, BLACK)
        paint(img, B(CW, CH, x, y, 2, 2, x, 0.1, 8), GREY)
        px(img, x + (1 if t else -1), y, WHITE)
    return parts


def exhaust(out, x, t):
    for k in range(3):
        paint(out, B(CW, CH, x - k * 3 - (t * 2) % 3, 20 - k - t, 1.5 + k * 0.4, 1.5 + k * 0.3, k, 0.2, 6), (150, 150, 160))


def sedan(t):
    img = new_img(CW, CH)
    body = Pl(CW, CH, [(3, 20), (3, 13), (12, 11), (18, 5), (38, 5), (46, 11), (53, 13), (53, 20)])
    paint(img, body, RED)
    shade(img, body, (140, 0, 30), "checker", 0.9)
    paint(img, Pl(CW, CH, [(19, 7), (25, 7), (25, 11), (14, 11)]), CYAN)
    paint(img, Pl(CW, CH, [(28, 7), (37, 7), (43, 11), (28, 11)]), CYAN)
    paint(img, R(CW, CH, 50, 14, 53, 16), YELLOW)
    paint(img, R(CW, CH, 3, 14, 5, 16), WHITE)
    paint(img, Ln(CW, CH, [(26, 11), (26, 19)], 1), BLACK)
    paint(img, B(CW, CH, 34, 16, 3, 2, 4, 0.6, 8), RUST)
    ws = wheels(img, (14, 42), 21, t)
    out = finish(img, union(body, *ws))
    exhaust(out, 3, t)
    return out


def truck(t):
    img = new_img(CW, CH)
    box = R(CW, CH, 3, 4, 36, 20)
    cab = Pl(CW, CH, [(37, 20), (37, 8), (46, 8), (53, 14), (53, 20)])
    paint(img, box, ORANGE)
    shade(img, box, DORANGE, "checker", 0.9)
    paint(img, cab, PINK)
    shade(img, cab, DPINK, "checker", 0.9)
    paint(img, Pl(CW, CH, [(40, 10), (45, 10), (49, 14), (40, 14)]), CYAN)
    paint(img, Ln(CW, CH, [(5, 12), (34, 12)], 1), RED)
    paint(img, R(CW, CH, 6, 7, 14, 9), WHITE)
    paint(img, R(CW, CH, 51, 15, 53, 17), YELLOW)
    ws = wheels(img, (10, 22, 44), 21, t)
    out = finish(img, union(box, cab, *ws))
    exhaust(out, 3, t)
    return out


def bus(t):
    img = new_img(CW, CH)
    body = R(CW, CH, 2, 4, 54, 20)
    paint(img, body, GREEN)
    shade(img, body, DGREEN, "checker", 0.9)
    paint(img, R(CW, CH, 2, 14, 54, 15), YELLOW)
    for x in range(6, 44, 8):
        paint(img, R(CW, CH, x, 7, x + 5, 12), CYAN)
    paint(img, Pl(CW, CH, [(46, 7), (53, 7), (53, 13), (46, 13)]), CYAN)
    paint(img, R(CW, CH, 52, 16, 54, 18), YELLOW)
    paint(img, B(CW, CH, 22, 5, 3, 1.5, 3, 0.1, 6), WHITE)
    ws = wheels(img, (11, 43), 21, t)
    out = finish(img, union(body, *ws))
    exhaust(out, 2, t)
    return out


def police(t):
    img = new_img(CW, CH)
    body = Pl(CW, CH, [(3, 20), (3, 13), (12, 11), (18, 5), (38, 5), (46, 11), (53, 13), (53, 20)])
    paint(img, body, WHITE)
    shade(img, body, GREY, "checker", 0.9)
    paint(img, R(CW, CH, 3, 14, 53, 16), BLUE)
    paint(img, Pl(CW, CH, [(19, 7), (25, 7), (25, 11), (14, 11)]), CYAN)
    paint(img, Pl(CW, CH, [(28, 7), (37, 7), (43, 11), (28, 11)]), CYAN)
    ws = wheels(img, (14, 42), 21, t)
    bar = R(CW, CH, 24, 2, 34, 5)
    out = finish(img, union(body, bar, *ws))
    paint(out, R(CW, CH, 24, 2, 28, 4), RED if t == 0 else BLUE)
    paint(out, R(CW, CH, 29, 2, 34, 4), BLUE if t == 0 else RED)
    return out


def army(t):
    img = new_img(CW, CH)
    box = R(CW, CH, 3, 5, 34, 20)
    cab = Pl(CW, CH, [(35, 20), (35, 9), (45, 9), (52, 15), (52, 20)])
    paint(img, box, (80, 130, 50))
    shade(img, box, (40, 80, 30), "checker", 0.9)
    paint(img, cab, (100, 150, 60))
    paint(img, Pl(CW, CH, [(38, 11), (44, 11), (48, 15), (38, 15)]), CYAN)
    paint(img, Pl(CW, CH, [(3, 5), (34, 5), (30, 2), (7, 2)]), (60, 100, 40))
    paint(img, Pl(CW, CH, [(18, 9), (21, 15), (15, 15)]), YELLOW)
    ws = wheels(img, (10, 24, 43), 21, t)
    out = finish(img, union(box, cab, Pl(CW, CH, [(3, 5), (34, 5), (30, 2), (7, 2)]), *ws))
    exhaust(out, 3, t)
    return out


def ice_cream(t):
    img = new_img(CW, CH)
    body = Pl(CW, CH, [(3, 20), (3, 6), (40, 6), (50, 13), (53, 14), (53, 20)])
    paint(img, body, (255, 120, 190))
    shade(img, body, DPINK, "checker", 0.9)
    paint(img, R(CW, CH, 8, 9, 30, 15), WHITE)
    paint(img, Pl(CW, CH, [(42, 8), (47, 8), (50, 13), (42, 13)]), CYAN)
    cone = Pl(CW, CH, [(18, 3), (23, 3), (20.5, -1)])
    paint(img, Pl(CW, CH, [(15, 6), (27, 6), (21, 0)]), YELLOW)
    paint(img, B(CW, CH, 21, 3, 3, 3, 5, 0.1, 8), PINK)
    paint(img, R(CW, CH, 12, 11, 14, 12), BLACK)
    paint(img, R(CW, CH, 24, 11, 26, 12), BLACK)
    paint(img, Ln(CW, CH, [(14, 14), (24, 14)], 1), RED)
    ws = wheels(img, (12, 40), 21, t)
    out = finish(img, union(body, Pl(CW, CH, [(15, 6), (27, 6), (21, 0)]), *ws))
    exhaust(out, 3, t)
    return out


CARS = [sedan, truck, bus, police, army, ice_cream]


def cars_sheet():
    out = new_img(CW * 12, CH)
    for k, fn in enumerate(CARS):
        for t in range(2):
            out.alpha_composite(fn(t), ((k * 2 + t) * CW, 0))
    return out


def wire_base(img, y=8):
    pts = [(0, y), (12, y - 3), (24, y), (36, y + 3), (48, y)]
    return Ln(WW, WH, pts, 1)


def barbed(t=0):
    img = new_img(WW, WH)
    w1 = Ln(WW, WH, [(0, 5), (12, 8), (24, 5), (36, 8), (47, 5)], 1)
    w2 = Ln(WW, WH, [(0, 11), (12, 8), (24, 11), (36, 8), (47, 11)], 1)
    sp = [Ln(WW, WH, [(x - 2, y - 3), (x + 2, y + 3)], 1) for x, y in ((6, 8), (18, 8), (30, 8), (42, 8))] + [Ln(WW, WH, [(x + 2, y - 3), (x - 2, y + 3)], 1) for x, y in ((6, 8), (18, 8), (30, 8), (42, 8))]
    sil = union(w1, w2, *sp)
    paint(img, sil, STEEL)
    paint(img, w1, RUST)
    paint(img, w2, RUST)
    paint(img, B(WW, WH, 18, 8, 2, 2, 1, 0.2, 6), RED)
    return finish(img, sil)


def chain_link(t=0):
    img = new_img(WW, WH)
    post = [R(WW, WH, x, 0, x + 1, 15) for x in (0, 23, 46)]
    mesh = [Ln(WW, WH, [(x, 0), (x + 16, 15)], 1) for x in range(-16, 48, 8)] + [Ln(WW, WH, [(x + 16, 0), (x, 15)], 1) for x in range(-16, 48, 8)]
    sil = union(*post, *mesh)
    paint(img, sil, STEEL)
    for p in post:
        paint(img, p, DSTEEL)
    paint(img, R(WW, WH, 0, 0, 47, 0), RUST)
    paint(img, B(WW, WH, 30, 10, 4, 3, 3, 0.5, 8), RED)
    return finish(img, sil)


def cans(t=0):
    img = new_img(WW, WH)
    w = Ln(WW, WH, [(0, 3), (12, 5), (24, 3), (36, 5), (47, 3)], 1)
    strings = [Ln(WW, WH, [(x, 4), (x, 8)], 1) for x in (8, 22, 38)]
    cs = [R(WW, WH, x - 2, 8, x + 2, 13) for x in (8, 22, 38)]
    sil = union(w, *strings, *cs)
    paint(img, sil, STEEL)
    for k, c in enumerate(cs):
        paint(img, c, (RED, YELLOW, CYAN)[k])
    return finish(img, sil)


def skulls(t=0):
    img = new_img(WW, WH)
    w = Ln(WW, WH, [(0, 4), (24, 6), (47, 4)], 1)
    sk = [B(WW, WH, x, 9, 4, 4, x, 0.2, 8) for x in (10, 36)]
    sil = union(w, *sk)
    paint(img, sil, STEEL)
    for s in sk:
        paint(img, s, WHITE)
    for x in (10, 36):
        px(img, x - 2, 8, BLACK)
        px(img, x + 1, 8, BLACK)
        px(img, x - 1, 11, BLACK)
        px(img, x + 1, 11, BLACK)
    return finish(img, sil)


def razor(t=0):
    img = new_img(WW, WH)
    pts = []
    for i in range(30):
        a = i * 0.9
        pts.append((i * 1.6, 8 + 5 * math.sin(a)))
    coil = Ln(WW, WH, pts, 1)
    blades = [Ln(WW, WH, [(x, 3), (x + 2, 13)], 1) for x in range(4, 46, 6)]
    sil = union(coil, *blades)
    paint(img, sil, (200, 210, 230))
    paint(img, coil, STEEL)
    return finish(img, sil)


def rags(t=0):
    img = new_img(WW, WH)
    w = Ln(WW, WH, [(0, 3), (24, 5), (47, 3)], 1)
    rg = [Pl(WW, WH, [(x - 2, 4), (x + 3, 4), (x + 2, 14), (x - 1, 11)]) for x in (7, 20, 33, 44)]
    sil = union(w, *rg)
    paint(img, sil, STEEL)
    for k, r in enumerate(rg):
        paint(img, r, (PINK, CREAM, GREEN, YELLOW)[k])
    paint(img, B(WW, WH, 21, 10, 1.5, 1.5, 2, 0.1, 6), RED)
    return finish(img, sil)


def electric(t):
    img = barbed()
    for (x, y) in ((6, 4), (20, 11), (34, 5), (42, 10)) if t == 0 else ((10, 10), (26, 4), (38, 11), (3, 6)):
        paint(img, Ln(WW, WH, [(x, y), (x + 3, y + 2), (x + 1, y + 3), (x + 4, y + 6)], 1), CYAN)
        px(img, x, y, WHITE)
    if t:
        paint(img, Ln(WW, WH, [(0, 8), (47, 8)], 1), (120, 200, 255))
    return img


def fire(t):
    img = new_img(WW, WH)
    base = Ln(WW, WH, [(0, 13), (47, 13)], 2)
    paint(img, base, DBROWN)
    for k, x in enumerate(range(4, 46, 8)):
        h = 8 + ((k + t) % 3) * 2
        paint(img, Pl(WW, WH, [(x - 4, 13), (x, 13 - h), (x + 4, 13)]), ORANGE)
        paint(img, Pl(WW, WH, [(x - 2, 13), (x, 13 - h + 3), (x + 2, 13)]), YELLOW)
    return finish(img, union(base))


WIRES = [barbed, chain_link, cans, skulls, razor, rags, lambda t=0: electric(0), lambda t=0: electric(1), lambda t=0: fire(0), lambda t=0: fire(1)]


def wire_sheet():
    out = new_img(WW * 10, WH)
    for k, fn in enumerate(WIRES):
        out.alpha_composite(fn(), (k * WW, 0))
    return out


if __name__ == "__main__":
    cs, ws = cars_sheet(), wire_sheet()
    k = 3
    pv = Image.new("RGBA", (CW * 12 * 2, CH * 2 + WH * 2 + 8), (46, 38, 58, 255))
    pv.alpha_composite(cs.resize((cs.width * 2, cs.height * 2), Image.NEAREST), (0, 0))
    pv.alpha_composite(ws.resize((ws.width * 2, ws.height * 2), Image.NEAREST), (0, CH * 2 + 8))
    pv.save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "cars_wire.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "sprites")
        cs.save(os.path.join(d, "border_cars.png"))
        ws.save(os.path.join(d, "arena_wire.png"))
        print("exported")
