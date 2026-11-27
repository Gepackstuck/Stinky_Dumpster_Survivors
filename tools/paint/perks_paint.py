"""Иконки перков и статов (40x40, в игре x2 = 80 px, assets/hd/icons/<имя>.png). python tools/paint/perks_paint.py [--export]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from items_paint import (BROWN, CREAM, DBROWN, DGOLD, DORANGE, GOLD, ICE, ORANGE, RUST, S, STEEL, DSTEEL, centered, fin, fumes)
from sprites import BLACK, BLUE, CYAN, DGREEN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, WHITE, YELLOW, new_img, paint, px, shade, union


def boot_shape(img, dx=0):
    leg = Pl(S, S, [(10 + dx, 6), (22 + dx, 6), (23 + dx, 22), (10 + dx, 22)])
    foot = Pl(S, S, [(10 + dx, 21), (23 + dx, 21), (35 + dx, 27), (36 + dx, 34), (7 + dx, 34), (7 + dx, 26)])
    sole = R(S, S, 6 + dx, 33, 36 + dx, 36)
    return leg, foot, sole


def perk_speed():
    img = new_img(S, S)
    leg, foot, sole = boot_shape(img, 3)
    sil = union(leg, foot, sole)
    paint(img, sil, RED)
    shade(img, sil, DPINK, "checker", 0.8)
    paint(img, sole, WHITE)
    paint(img, R(S, S, 13, 6, 25, 9), WHITE)
    paint(img, Ln(S, S, [(17, 12), (20, 18)], 1), WHITE)
    out = fin(img, sil)
    for (x, y, r) in ((6, 28, 5), (2, 22, 4), (8, 20, 3), (4, 33, 3)):
        paint(out, B(S, S, x, y, r, r, x * y, 0.4, 10), GREEN)
        paint(out, B(S, S, x + 1, y - 1, r * 0.4, r * 0.4, x, 0.2, 6), (170, 255, 140))
    return out


def stat_speed():
    img = new_img(S, S)
    leg, foot, sole = boot_shape(img, 0)
    wing = Pl(S, S, [(10, 14), (2, 8), (4, 14), (0, 18), (7, 18), (4, 24), (12, 20)])
    sil = union(leg, foot, sole, wing)
    paint(img, wing, WHITE)
    shade(img, wing, GREY, "checker", 0.9)
    paint(img, union(leg, foot), CYAN)
    shade(img, union(leg, foot), BLUE, "checker", 0.8)
    paint(img, sole, DGREY)
    paint(img, R(S, S, 10, 6, 22, 9), WHITE)
    paint(img, Ln(S, S, [(27, 24), (33, 28)], 1), WHITE)
    return fin(img, sil)


def heart(cx, cy, k, seed=1):
    return union(B(S, S, cx - 6 * k, cy - 3 * k, 6 * k, 5 * k, seed, 0.2, 12), B(S, S, cx + 6 * k, cy - 3 * k, 6 * k, 5 * k, seed + 1, 0.2, 12),
                 Pl(S, S, [(cx - 12 * k, cy - 1 * k), (cx + 12 * k, cy - 1 * k), (cx, cy + 13 * k)]))


def stat_max_hp():
    img = new_img(S, S)
    h = heart(20, 17, 1.4)
    paint(img, h, RED)
    shade(img, h, (140, 0, 30), "checker", 0.9)
    paint(img, Ln(S, S, [(10, 9), (14, 6)], 2), WHITE)
    paint(img, Ln(S, S, [(20, 11), (17, 19), (22, 22), (19, 30)], 1), BLACK)
    for y in (14, 20, 26):
        paint(img, Ln(S, S, [(17, y), (23, y + 1)], 1), CREAM)
    return fin(img, h)


def stat_regen():
    img = new_img(S, S)
    pl = Pl(S, S, [(5, 12), (13, 6), (35, 28), (27, 34)])
    sil = pl
    paint(img, pl, SKIN_)
    shade(img, pl, (200, 130, 100), "checker", 0.9)
    paint(img, Pl(S, S, [(15, 14), (21, 11), (27, 19), (21, 22)]), WHITE)
    for (x, y) in ((8, 14), (11, 18), (30, 27), (27, 30)):
        px(img, x, y, (200, 100, 80))
    out = fin(img, sil)
    for (x, y) in ((29, 9), (34, 15), (7, 28)):
        paint(out, Ln(S, S, [(x - 2, y), (x + 2, y)], 1), GREEN)
        paint(out, Ln(S, S, [(x, y - 2), (x, y + 2)], 1), GREEN)
    return out


SKIN_ = (242, 176, 137)


def perk_regen():
    img = new_img(S, S)
    h = heart(20, 17, 1.2)
    paint(img, h, PINK)
    shade(img, h, DPINK, "checker", 0.9)
    paint(img, R(S, S, 18, 8, 22, 24), GREEN)
    paint(img, R(S, S, 12, 14, 28, 18), GREEN)
    drips = [Pl(S, S, [(x - 1, 28), (x + 1, 28), (x, 36)]) for x in (12, 20, 28)]
    for d in drips:
        paint(img, d, GREEN)
    return fin(img, union(h, *drips))


def perk_double_shot():
    img = new_img(S, S)
    parts = []
    for x in (4, 22):
        body = R(S, S, x, 16, x + 12, 34)
        tip = Pl(S, S, [(x, 16), (x + 12, 16), (x + 6, 4)])
        band = R(S, S, x, 28, x + 12, 31)
        parts.append((body, tip, band))
    sil = union(*[m for t in parts for m in t])
    for body, tip, band in parts:
        paint(img, body, GOLD)
        shade(img, body, DGOLD, "checker", 0.9)
        paint(img, tip, STEEL)
        paint(img, band, ORANGE)
    paint(img, Ln(S, S, [(7, 19), (7, 26)], 1), WHITE)
    paint(img, Ln(S, S, [(25, 19), (25, 26)], 1), WHITE)
    return fin(img, sil)


def perk_loot_goblin():
    img = new_img(S, S)
    bag = B(S, S, 20, 25, 14, 12, 4, 0.7, 14)
    neck = Pl(S, S, [(14, 14), (26, 14), (23, 7), (17, 7)])
    sil = union(bag, neck)
    paint(img, sil, (110, 170, 40))
    shade(img, sil, DGREEN, "checker", 0.9)
    paint(img, R(S, S, 13, 13, 27, 15), RED)
    paint(img, B(S, S, 14, 22, 4, 4, 5, 0.1, 8), WHITE)
    paint(img, B(S, S, 25, 22, 3, 3, 6, 0.1, 8), WHITE)
    paint(img, R(S, S, 14, 22, 15, 24), BLACK)
    paint(img, R(S, S, 24, 22, 25, 24), BLACK)
    paint(img, Ln(S, S, [(13, 30), (17, 33), (23, 33), (27, 30)], 1), BLACK)
    for x in (16, 19, 22):
        paint(img, R(S, S, x, 31, x + 1, 33), WHITE)
    out = fin(img, sil)
    for (x, y) in ((30, 8), (34, 14), (6, 10)):
        paint(out, B(S, S, x, y, 3, 3, x, 0.1, 8), GOLD)
        px(out, x - 1, y - 1, WHITE)
    return out


def stat_armor():
    img = new_img(S, S)
    lid = Pl(S, S, [(6, 6), (34, 6), (34, 20), (28, 30), (20, 37), (12, 30), (6, 20)])
    paint(img, lid, STEEL)
    shade(img, lid, DSTEEL, "checker", 0.9)
    paint(img, Pl(S, S, [(10, 10), (30, 10), (30, 19), (25, 27), (20, 32), (15, 27), (10, 19)]), (190, 200, 220))
    paint(img, Ln(S, S, [(20, 10), (20, 32)], 1), DSTEEL)
    paint(img, Ln(S, S, [(10, 19), (30, 19)], 1), DSTEEL)
    paint(img, B(S, S, 14, 14, 2, 2, 4, 0.1, 6), WHITE)
    paint(img, B(S, S, 26, 25, 3, 2, 4, 0.6, 8), RUST)
    paint(img, Ln(S, S, [(24, 12), (28, 17)], 1), BLACK)
    return fin(img, lid)


def stat_attack_speed():
    img = new_img(S, S)
    face = B(S, S, 20, 22, 15, 15, 4, 0.2, 16)
    knob = R(S, S, 17, 3, 23, 8)
    sil = union(face, knob)
    paint(img, sil, STEEL)
    paint(img, face, WHITE)
    shade(img, face, GREY, "checker", 0.9)
    for i in range(12):
        a = i * math.pi / 6
        paint(img, Ln(S, S, [(20 + 12 * math.cos(a), 22 + 12 * math.sin(a)), (20 + 14 * math.cos(a), 22 + 14 * math.sin(a))], 1), BLACK)
    paint(img, Pl(S, S, [(22, 10), (13, 24), (19, 24), (16, 34), (28, 19), (21, 19), (25, 10)]), YELLOW)
    paint(img, Ln(S, S, [(22, 12), (16, 22)], 1), WHITE)
    return fin(img, sil)


def stat_crit():
    img = new_img(S, S)
    pts = []
    for i in range(16):
        a = i * math.pi / 8 - math.pi / 2
        r = 18 if i % 2 == 0 else 9
        pts.append((20 + r * math.cos(a), 20 + r * math.sin(a)))
    star = Pl(S, S, pts)
    paint(img, star, RED)
    shade(img, star, (140, 0, 30), "checker", 0.9)
    paint(img, Pl(S, S, [(20, 9), (22, 18), (20, 19), (18, 18)]), YELLOW)
    paint(img, B(S, S, 20, 26, 2, 2, 5, 0.1, 8), YELLOW)
    return fin(img, star)


def stat_damage():
    img = new_img(S, S)
    handle = Ln(S, S, [(5, 35), (17, 23)], 5)
    blade = Pl(S, S, [(16, 24), (22, 8), (36, 6), (35, 20), (24, 28)])
    sil = union(handle, blade)
    paint(img, handle, BROWN)
    paint(img, blade, STEEL)
    shade(img, blade, DSTEEL, "checker", 0.9)
    paint(img, Ln(S, S, [(23, 10), (34, 8)], 1), WHITE)
    paint(img, B(S, S, 31, 18, 5, 4, 4, 0.7, 10), RED)
    paint(img, Pl(S, S, [(24, 20), (27, 28), (23, 26)]), RED)
    paint(img, B(S, S, 29, 12, 2, 2, 5, 0.1, 6), BLACK)
    return fin(img, sil)


def stat_dodge():
    img = new_img(S, S)
    peel = union(B(S, S, 20, 26, 14, 6, 4, 0.5, 14), Pl(S, S, [(8, 24), (4, 10), (12, 20)]), Pl(S, S, [(32, 24), (36, 10), (28, 20)]), Pl(S, S, [(16, 22), (20, 6), (24, 22)]))
    paint(img, peel, YELLOW)
    shade(img, peel, ORANGE, "checker", 0.9)
    paint(img, Pl(S, S, [(16, 22), (20, 6), (24, 22)]), CREAM)
    paint(img, B(S, S, 20, 28, 6, 2, 5, 0.3, 8), DBROWN)
    paint(img, Ln(S, S, [(10, 28), (14, 31)], 1), BROWN)
    out = fin(img, peel)
    for y in (12, 18):
        paint(out, Ln(S, S, [(0, y), (6, y)], 1), CYAN)
    return out


def stat_pickup():
    img = new_img(S, S)
    arm = R(S, S, 18, 2, 22, 22)
    palm = B(S, S, 20, 22, 7, 4, 3, 0.2, 10)
    claws = [Ln(S, S, [(14, 23), (10, 33)], 2), Ln(S, S, [(20, 25), (20, 35)], 2), Ln(S, S, [(26, 23), (30, 33)], 2)]
    coin = B(S, S, 20, 33, 5, 5, 5, 0.2, 10)
    sil = union(arm, palm, *claws, coin)
    paint(img, arm, DSTEEL)
    paint(img, palm, STEEL)
    for c in claws:
        paint(img, c, STEEL)
    paint(img, coin, GOLD)
    shade(img, coin, DGOLD, "checker", 0.9)
    paint(img, R(S, S, 19, 31, 20, 36), DGOLD)
    paint(img, R(S, S, 18, 2, 19, 20), GREY)
    return fin(img, sil)


ICONS0 = {"perk_speed": perk_speed, "stat_speed": stat_speed, "stat_max_hp": stat_max_hp, "stat_regen": stat_regen, "perk_regen": perk_regen,
          "perk_double_shot": perk_double_shot, "perk_loot_goblin": perk_loot_goblin, "stat_armor": stat_armor, "stat_attack_speed": stat_attack_speed,
          "stat_crit": stat_crit, "stat_damage": stat_damage, "stat_dodge": stat_dodge, "stat_pickup": stat_pickup}
ICONS = {k: centered(v) for k, v in ICONS0.items()}

if __name__ == "__main__":
    k = 3
    names = list(ICONS)
    sheet = Image.new("RGBA", (7 * S * k, 2 * S * k), (46, 38, 58, 255))
    for i, n in enumerate(names):
        sheet.alpha_composite(ICONS[n]().resize((S * k, S * k), Image.NEAREST), ((i % 7) * S * k, (i // 7) * S * k))
    sheet.save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "perks.png"))
    if "--export" in sys.argv:
        icons = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "icons")
        for n, fn in ICONS.items():
            im = fn()
            im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(os.path.join(icons, n + ".png"))
        print("exported", len(ICONS))
