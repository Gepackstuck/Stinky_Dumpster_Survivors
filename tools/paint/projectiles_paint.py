"""Снаряды врагов и боссов в Paint-стиле (смотрят вправо). Буквы тёщи берут форму из старых глифов и перекрашиваются."""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from chars import B, Ln, Pl, R
from sprites import BLACK, BROWN, CYAN, DGREEN, DGREY, DPINK, GREEN, GREY, PINK, RED, WHITE, YELLOW, finish, new_img, new_mask, paint, px, shade, union

ORANGE = (255, 122, 0)
DORANGE = (150, 60, 0)
DBROWN = (70, 38, 16)
STEEL = (140, 150, 175)
DSTEEL = (70, 78, 100)
CREAM = (240, 226, 190)
ROOT = os.path.join(os.path.dirname(__file__), "..", "..")


def bill():
    w, h = 14, 12
    img = new_img(w, h)
    m = Pl(w, h, [(1, 2), (12, 1), (12, 10), (1, 10)])
    paint(img, m, WHITE)
    shade(img, m, GREY, "checker", 1.0)
    paint(img, R(w, h, 2, 3, 11, 4), RED)
    paint(img, R(w, h, 3, 6, 8, 6), BLACK)
    paint(img, R(w, h, 3, 8, 7, 8), BLACK)
    paint(img, B(w, h, 10, 8, 1.5, 1.5, 3, 0.2, 8), RED)
    return finish(img, m)


def carrot():
    w, h = 30, 14
    img = new_img(w, h)
    body = Pl(w, h, [(8, 3), (28, 7), (8, 11)])
    leaves = union(Pl(w, h, [(8, 7), (1, 2), (3, 6)]), Pl(w, h, [(8, 7), (0, 7), (3, 8)]), Pl(w, h, [(8, 7), (1, 12), (3, 8)]))
    paint(img, leaves, GREEN)
    paint(img, body, ORANGE)
    shade(img, body, DORANGE, "checker", 1.0)
    for x in (12, 16, 20):
        paint(img, Ln(w, h, [(x, 5), (x, 8)], 1), DORANGE)
    px(img, 11, 5, YELLOW)
    return finish(img, union(body, leaves))


def glass():
    w = h = 12
    img = new_img(w, h)
    m = Pl(w, h, [(1, 5), (5, 0), (10, 4), (11, 8), (6, 11), (3, 9)])
    paint(img, m, CYAN)
    shade(img, m, (0, 120, 180), "checker", 1.0)
    paint(img, Ln(w, h, [(3, 4), (6, 2)], 1), WHITE)
    px(img, 4, 6, WHITE)
    return finish(img, m)


def wrench():
    w, h = 30, 14
    img = new_img(w, h)
    shaft = R(w, h, 7, 6, 22, 8)
    jaw = union(B(w, h, 25, 7, 4.5, 5, 3, 0.2, 10), B(w, h, 4, 7, 3.5, 4, 4, 0.2, 10))
    sil = union(shaft, jaw)
    paint(img, sil, STEEL)
    shade(img, sil, DSTEEL, "checker", 1.0)
    paint(img, Ln(w, h, [(9, 6), (20, 6)], 1), WHITE)
    paint(img, B(w, h, 24, 7, 1.5, 1.5, 3, 0.1, 8), DSTEEL)
    paint(img, R(w, h, 3, 6, 4, 7), BLACK)
    return finish(img, sil)


def poop():
    w, h = 26, 14
    img = new_img(w, h)
    m = union(B(w, h, 15, 8, 8, 4, 3, 0.8, 12), B(w, h, 15, 4, 5, 3, 4, 0.7, 10), Pl(w, h, [(1, 8), (8, 4), (8, 12)]))
    paint(img, m, BROWN)
    shade(img, m, DBROWN, "checker", 1.0)
    paint(img, Ln(w, h, [(12, 3), (18, 3)], 1), (200, 120, 50))
    px(img, 20, 8, BLACK)
    px(img, 21, 8, BLACK)
    px(img, 20, 7, WHITE)
    return finish(img, m)


def slipper_flat():
    w, h = 16, 10
    img = new_img(w, h)
    sole = B(w, h, 8, 5, 6.5, 3.5, 5, 0.3, 12)
    top = B(w, h, 10, 4, 4, 2.5, 6, 0.3, 10)
    paint(img, sole, WHITE)
    paint(img, top, PINK)
    shade(img, top, DPINK, "checker", 1.0)
    px(img, 3, 5, GREY)
    px(img, 4, 6, GREY)
    return finish(img, union(sole, top))


def bottle_grenade():
    w, h = 34, 13
    img = new_img(w, h)
    body = R(w, h, 12, 3, 31, 10)
    neck = R(w, h, 4, 5, 13, 8)
    rag = union(Pl(w, h, [(1, 6), (5, 3), (6, 8)]), Ln(w, h, [(0, 4), (3, 1)], 1))
    flame = Pl(w, h, [(0, 6), (2, 2), (4, 4), (3, 6)])
    sil = union(body, neck, rag)
    paint(img, body, GREEN)
    shade(img, body, DGREEN, "checker", 1.0)
    paint(img, neck, GREEN)
    paint(img, R(w, h, 16, 4, 24, 9), CREAM)
    paint(img, R(w, h, 18, 6, 22, 6), BLACK)
    paint(img, rag, WHITE)
    paint(img, flame, ORANGE)
    px(img, 1, 4, YELLOW)
    px(img, 2, 3, YELLOW)
    paint(img, Ln(w, h, [(14, 4), (14, 9)], 1), WHITE)
    return finish(img, sil)


def letter(path):
    src = Image.open(path).convert("RGBA")
    a = src.getchannel("A").point(lambda v: 255 if v > 90 else 0)
    w, h = src.width + 4, src.height + 4
    mask = new_mask(w, h)
    mask.paste(a, (2, 2))
    img = new_img(w, h)
    paint(img, mask, PINK)
    shade(img, mask, DPINK, "checker", 1.0)
    top = new_mask(w, h)
    top.paste(a.crop((0, 0, src.width, 2)), (2, 2))
    paint(img, top, WHITE)
    return finish(img, mask)


PROJ = {"proj_bill": bill, "proj_carrot": carrot, "proj_glass": glass, "proj_wrench": wrench, "proj_poop": poop, "proj_slipper_flat": slipper_flat,
        "bottle_grenade": bottle_grenade}


def letters():
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "assets", "sprites", "proj_letter_*.png"))):
        name = os.path.basename(p)[:-4]
        out[name] = (lambda pp=p: letter(pp))
    return out


if __name__ == "__main__":
    allp = {**PROJ, **letters()}
    k = 4
    sheet = Image.new("RGBA", (len(allp) * 22 * k // 2 + 40, 24 * k * 2), (46, 38, 58, 255))
    x = y = 0
    for n, fn in allp.items():
        im = fn()
        im = im.resize((im.width * k, im.height * k), Image.NEAREST)
        if x + im.width > sheet.width:
            x, y = 0, y + 24 * k
        sheet.alpha_composite(im, (x, y))
        x += im.width + 8
    out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "proj_enemy.png")
    sheet.save(out)
    print(len(allp))
