"""Обувь героев в Paint-стиле: пиксель обуви равен пикселю героя (масштаб 1.15). Лист на героя: 4 клетки 14x10 -
[бок цветной, анфас цветной, бок серый, анфас серый]; носок смотрит вправо. python tools/paint/shoes_paint.py [--export]"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image
from chars import B, Ln, Pl, R
from sprites import BLACK, BLUE, BROWN, CYAN, DGREEN, DGREY, GREEN, GREY, PINK, RED, WHITE, YELLOW, finish, new_img, paint, px, shade, union

CW, CH = 14, 10
ORANGE = (255, 122, 0)
SILVER = (200, 205, 215)
LIME = (150, 255, 40)
NAVY = (30, 40, 110)
FELT = (150, 150, 150)
SOCK = (235, 235, 225)
TOE = (240, 160, 150)
ARMY = (60, 80, 40)
RUBBER = (40, 90, 200)
SPEC = {
    "hobo": ("torn", BROWN, BLACK, TOE), "squid": ("galosh", PINK, (150, 0, 120), WHITE), "clerk": ("dress", (25, 25, 30), BLACK, WHITE),
    "janitor": ("boot", ORANGE, BLACK, YELLOW), "uncle_vitya": ("flip", (40, 90, 230), (20, 50, 160), SOCK), "blogger": ("sneaker", WHITE, PINK, CYAN),
    "granny": ("valenok", FELT, BLACK, WHITE), "courier": ("sneaker", YELLOW, (60, 60, 60), GREEN), "pigeon": ("sneaker", RED, WHITE, WHITE),
    "punk": ("boot", (30, 30, 36), (60, 60, 60), RED), "shawarma": ("slipper", SILVER, GREY, YELLOW), "guard": ("boot", ARMY, BLACK, (120, 140, 80)),
    "student": ("sneaker", RED, WHITE, WHITE), "plumber": ("boot", RUBBER, NAVY, CYAN), "dacha": ("galosh", DGREEN, BLACK, GREEN),
    "skater": ("sneaker", CYAN, WHITE, BLUE), "slime": ("croc", LIME, (40, 140, 20), BLACK), "gopnik_jock": ("sneaker", WHITE, BLACK, BLUE),
    "cat": ("boot", (120, 60, 25), BLACK, YELLOW),
}


def side(kind, up, sole, acc):
    img = new_img(CW, CH)
    base = R(CW, CH, 1, 8, 13, 9)
    if kind in ("boot", "valenok"):
        upper = union(R(CW, CH, 1, 0, 8, 7), Pl(CW, CH, [(1, 5), (13, 6), (13, 8), (1, 8)]))
    elif kind == "dress":
        upper = Pl(CW, CH, [(1, 4), (6, 3), (13, 7), (13, 8), (1, 8)])
    elif kind == "galosh":
        upper = union(B(CW, CH, 6, 5.5, 6, 3, 3, 0.3, 10), R(CW, CH, 1, 6, 12, 8))
    elif kind == "croc":
        upper = union(B(CW, CH, 7, 5, 7, 3.5, 4, 0.3, 10), R(CW, CH, 1, 6, 13, 8))
    elif kind == "flip":
        upper = Pl(CW, CH, [(3, 2), (9, 2), (10, 8), (3, 8)])
    elif kind == "slipper":
        upper = Pl(CW, CH, [(1, 6), (7, 4), (13, 6), (13, 8), (1, 8)])
    else:
        upper = Pl(CW, CH, [(1, 3), (7, 2), (10, 5), (13, 6), (13, 8), (1, 8)])
    sil = union(upper, base)
    paint(img, base, sole)
    paint(img, upper, up)
    shade(img, upper, tuple(max(c - 70, 0) for c in up), "checker", 0.95)
    paint(img, base, sole)
    if kind == "sneaker":
        for x in (4, 6, 8):
            px(img, x, 4 if x < 7 else 5, acc)
        paint(img, Ln(CW, CH, [(9, 6), (13, 6)], 1), WHITE if up != WHITE else (200, 200, 210))
    elif kind in ("boot", "valenok"):
        paint(img, R(CW, CH, 1, 0, 8, 1), acc)
        px(img, 3, 3, acc)
        px(img, 5, 4, acc)
    elif kind == "torn":
        paint(img, B(CW, CH, 11.5, 6, 2, 1.5, 5, 0.1, 6), acc)
        px(img, 3, 4, BLACK)
        px(img, 5, 6, BLACK)
    elif kind == "galosh":
        paint(img, Ln(CW, CH, [(2, 4), (7, 3)], 1), acc)
    elif kind == "dress":
        px(img, 5, 4, acc)
        px(img, 9, 6, acc)
    elif kind == "flip":
        paint(img, Pl(CW, CH, [(3, 2), (6, 1), (9, 2), (9, 4), (3, 4)]), acc)
    elif kind == "slipper":
        px(img, 7, 5, acc)
        px(img, 10, 6, acc)
    elif kind == "croc":
        for x in (4, 7, 10):
            px(img, x, 5, acc)
    return finish(img, sil)


def front(kind, up, sole, acc):
    img = new_img(CW, CH)
    tall = kind in ("boot", "valenok", "flip")
    top = 0 if tall else 3
    body = R(CW, CH, 4, top, 9, 7)
    base = R(CW, CH, 3, 8, 10, 9)
    paint(img, base, sole)
    paint(img, body, up)
    shade(img, body, tuple(max(c - 70, 0) for c in up), "checker", 0.95)
    if kind == "flip":
        paint(img, R(CW, CH, 4, 0, 9, 3), acc)
    elif kind in ("sneaker", "boot"):
        px(img, 6, top + (1 if tall else 0), acc)
        px(img, 7, top + (1 if tall else 0), acc)
        px(img, 6, top + 3, acc)
        px(img, 7, top + 3, acc)
    elif kind == "torn":
        paint(img, B(CW, CH, 6.5, 6, 2, 1.5, 5, 0.1, 6), acc)
    elif kind == "croc":
        px(img, 5, 5, acc)
        px(img, 8, 5, acc)
    else:
        px(img, 6, top + 1, acc)
    return finish(img, union(body, base))


def grey(im):
    a = np.array(im).astype(float)
    lum = (0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]) * 0.55 + 30
    for k in range(3):
        a[..., k] = lum
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def sheet(hero):
    kind, up, sole, acc = SPEC[hero]
    s, f = side(kind, up, sole, acc), front(kind, up, sole, acc)
    out = new_img(CW * 4, CH)
    for i, im in enumerate((s, f, grey(s), grey(f))):
        out.alpha_composite(im, (i * CW, 0))
    return out


if __name__ == "__main__":
    k = 5
    names = list(SPEC)
    prev = Image.new("RGBA", (CW * 4 * k * 2, ((len(names) + 1) // 2) * (CH * k + 4)), (46, 38, 58, 255))
    for i, h in enumerate(names):
        sh = sheet(h)
        prev.alpha_composite(sh.resize((sh.width * k, sh.height * k), Image.NEAREST), ((i % 2) * CW * 4 * k, (i // 2) * (CH * k + 4)))
    prev.save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "shoes.png"))
    if "--export" in sys.argv:
        import json
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "sprites")
        man_path = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "manifest.json")
        man = json.load(open(man_path))
        for h in names:
            sheet(h).save(os.path.join(d, "shoes_%s.png" % h))
            man["sprites/shoes_%s.png" % h] = {"h": 1, "v": 1, "scale": 1.0, "pixel": True, "generic": True}
        json.dump(man, open(man_path, "w"), indent=1, sort_keys=True)
        print("exported", len(names))
