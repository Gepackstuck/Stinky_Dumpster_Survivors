"""Кассеты героев для полки ящика (блок Ы, этап Ы3б, часть А п.3).

Рисует по набору на каждого героя из Balance.CHARACTER_ORDER: cassette_<id>.png (в ящике),
cassette_<id>_sel.png (выбрана) и cassette_<id>_lock.png (стёрта), плюс cassette_blank.png
и cassette_scrap.png. Мировой размер 64x42 при плотности d64 (K = 4/3), холст 86x56 px.
Наклейка несёт мини-портрет героя из листа player_<id>.png (ряд idle_front, кадр 0; для Васи
лист player_hobo_d64.png) на подложке доминирующего цвета кадра. Свет сверху-слева, палитра
8-10 цветов, контактный лист tools/_preview/room/cassettes.png (сетка 3 столбца, масштаб x3).
"""
import json
import os
import random
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import blob, dilate4, dither, inter, line, minus, paint, px, rect
from layers import KCanvas, _bottom_right, _top_left, outline, ramp3, volume

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
SPRITES = os.path.join(ROOT, "assets", "hd", "sprites")
MANIFEST = os.path.join(ROOT, "assets", "hd", "manifest.json")
OUT = os.path.join(ROOT, "assets", "hd", "ui", "cassettes")
PREVIEW = os.path.join(ROOT, "tools", "_preview", "room")
FONT_PNG = os.path.join(ROOT, "assets", "fonts", "pixel_font.png")
FONT_FNT = os.path.join(ROOT, "assets", "fonts", "pixel_font.fnt")

K = 4.0 / 3.0
WW, WH = 64.5, 42.0
CW, CH = int(round(WW * K)), int(round(WH * K))
SEED = 20261128
HOBO_SHEET = "player_hobo_d64.png"

IDS = [
    "hobo", "squid", "clerk", "janitor", "uncle_vitya", "blogger", "granny",
    "courier", "pigeon", "punk", "shawarma", "guard", "student", "plumber",
    "dacha", "skater", "slime", "gopnik_jock", "cat",
]

SHELL = ramp3((156, 152, 130), (114, 110, 92), (66, 64, 52))
LABEL = ramp3((216, 208, 176), (176, 166, 138), (118, 110, 88))
FILM = ramp3((116, 80, 56), (80, 54, 36), (44, 28, 18))
FILM_BRIGHT = ramp3((156, 112, 78), (112, 76, 52), (64, 42, 28))
GLASS = ramp3((120, 136, 128), (84, 98, 94), (46, 58, 56))
GLASS_BRIGHT = ramp3((152, 170, 160), (110, 126, 120), (64, 78, 74))
HUB = ramp3((214, 212, 192), (168, 166, 148), (104, 102, 90))
SCREW = ramp3((196, 200, 190), (142, 148, 140), (82, 88, 84))
RUST = (92, 54, 28)
MOLD = (62, 82, 40)
INK = (46, 40, 30)
SEL = (126, 255, 92)
DUST = (198, 194, 180)
STATES = (("", ""), ("sel", "_sel"), ("lock", "_lock"))

MANIFEST_DATA = json.load(open(MANIFEST, encoding="utf-8"))
PORTRAITS = {}


def _load_font():
    atlas = Image.open(FONT_PNG).convert("RGBA")
    glyphs = {}
    for text in open(FONT_FNT, encoding="utf-8").read().splitlines():
        if not text.startswith("char id="):
            continue
        fields = {}
        for part in text.split()[1:]:
            key, value = part.split("=")
            fields[key] = int(value)
        glyphs[fields["id"]] = fields
    return atlas, glyphs


ATLAS, GLYPHS = _load_font()


def _text(img, x, y, text, color, scale=1):
    cur = x
    for ch in text:
        g = GLYPHS.get(ord(ch))
        if g is None:
            cur += 4 * scale
            continue
        if g["width"] > 0 and g["height"] > 0:
            glyph = ATLAS.crop((g["x"], g["y"], g["x"] + g["width"], g["y"] + g["height"]))
            tint = Image.new("RGBA", glyph.size, color + (255,))
            tint.putalpha(glyph.getchannel("A"))
            if scale != 1:
                tint = tint.resize((glyph.width * scale, glyph.height * scale), Image.NEAREST)
            img.alpha_composite(tint, (cur + g["xoffset"] * scale, y + g["yoffset"] * scale))
        cur += g["xadvance"] * scale
    return cur - x


def _portrait(hero):
    if hero in PORTRAITS:
        return PORTRAITS[hero]
    name = HOBO_SHEET if hero == "hobo" else "player_%s.png" % hero
    path = os.path.join(SPRITES, name)
    if not os.path.exists(path):
        PORTRAITS[hero] = (None, None)
        return PORTRAITS[hero]
    entry = MANIFEST_DATA.get("sprites/" + name, {})
    src = Image.open(path).convert("RGBA")
    cols = int(entry.get("h", 8))
    rows = int(entry.get("v", 6))
    row = entry.get("rows", {}).get("idle_front", [5, 8])[0]
    cw = src.width // cols
    ch = src.height // rows
    cell = src.crop((0, row * ch, cw, row * ch + ch))
    box = cell.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    if box is None:
        PORTRAITS[hero] = (None, None)
        return PORTRAITS[hero]
    fig = cell.crop(box)
    arr = np.array(fig)
    solid = arr[:, :, 3] > 60
    rgb = arr[:, :, :3][solid]
    lum = rgb.mean(axis=1)
    keep = (lum > 40.0) & (lum < 235.0)
    picked = rgb[keep] if keep.any() else rgb
    quant = (picked // 24) * 24
    keys, counts = np.unique(quant, axis=0, return_counts=True)
    base = keys[counts.argmax()]
    tint = (
        min(255, int(base[0] * 0.45 + 202)),
        min(255, int(base[1] * 0.45 + 194)),
        min(255, int(base[2] * 0.45 + 164)),
    )
    PORTRAITS[hero] = (fig, tint)
    return PORTRAITS[hero]


def _shell(c, state):
    m = c.mask()
    if state == "scrap":
        c.poly(m, [(7.5, 3.5), (57.5, 3.5), (61.5, 7.5), (61.5, 26), (54, 30.5), (48, 32), (43, 38.5), (6.5, 38.5), (3, 34.5), (3, 7.5)])
    else:
        c.poly(m, [(7.5, 3.5), (57.5, 3.5), (61.5, 7.5), (61.5, 34.5), (57.5, 38.5), (6.5, 38.5), (3, 34.5), (3, 7.5)])
    return m


def _bevel(c, img, shell):
    light = c.mask()
    c.line(light, [(8.2, 4.4), (56.8, 4.4)], 1)
    c.line(light, [(3.8, 8.2), (3.8, 33.8)], 1)
    paint(img, inter(light, shell), SHELL[0])
    dark = c.mask()
    c.line(dark, [(4.2, 37.4), (57.6, 37.4)], 1)
    c.line(dark, [(60.8, 8.6), (60.8, 33.8)], 1)
    paint(img, inter(dark, shell), SHELL[2])


def _ridge(c, img, shell):
    top = c.mask()
    c.rect(top, 3.5, 3.5, 61.5, 6.2)
    dither(img, inter(top, shell), SHELL[0], "stripes")
    for y in (5.0, 6.0):
        groove = c.mask()
        c.line(groove, [(4.4, y), (60.4, y)], 1)
        paint(img, inter(groove, shell), SHELL[2])
    ridge = c.mask()
    c.rect(ridge, 6.5, 3.9, 20, 4.6)
    c.rect(ridge, 45, 3.9, 58, 4.6)
    paint(img, inter(ridge, shell), SHELL[0])


def _label_plate(c, img, rng, shell):
    shadow = c.mask()
    c.poly(shadow, [(9.4, 7.4), (57.4, 7.4), (58.2, 21.2), (8.6, 21.6)])
    paint(img, inter(shadow, shell), (54, 50, 38))
    plate = c.mask()
    c.poly(plate, [(8.6, 6.6), (56.2, 6.6), (56.8, 20.2), (8.1, 20.7)])
    paint(img, plate, LABEL[1])
    paint(img, inter(plate, _top_left(c.w, c.h)), LABEL[0])
    dither(img, inter(plate, _bottom_right(c.w, c.h)), LABEL[2], "dots")
    edge = c.mask()
    c.line(edge, [(8.4, 7.0), (56.0, 7.0)], 1)
    c.line(edge, [(8.4, 7.0), (8.0, 20.4)], 1)
    paint(img, inter(edge, plate), LABEL[0])
    grime = c.mask()
    c.line(grime, [(9.0, 20.2), (56.4, 19.8)], 1)
    paint(img, grime, LABEL[2])
    rim = c.mask()
    c.line(rim, [(8.6, 6.6), (56.2, 6.6), (56.8, 20.2), (8.1, 20.7), (8.6, 6.6)], 1)
    paint(img, rim, (104, 96, 76))
    for _ in range(5):
        speck = c.mask()
        sx = 9 + rng.randrange(45)
        sy = 7 + rng.randrange(12)
        c.rect(speck, sx, sy, sx + 1, sy + 1)
        paint(img, inter(speck, plate), rng.choice([LABEL[2], (150, 132, 96)]))
    return plate


def _sticker(c, img, plate, hero):
    fig, tint = _portrait(hero)
    back = c.mask()
    c.rect(back, 9.4, 7.4, 25.8, 20.0)
    paint(img, inter(back, plate), tint)
    shade = inter(minus(back, _top_left(c.w, c.h)), plate)
    dither(img, shade, tuple(max(0, v - 26) for v in tint), "checker")
    border = c.mask()
    c.line(border, [(9.4, 7.4), (25.8, 7.4), (25.8, 20.0), (9.4, 20.0), (9.4, 7.4)], 1)
    paint(img, border, (72, 64, 48))
    if fig is None:
        qx = int(round(16.0 * c.k)) - 3
        qy = int(round(9.2 * c.k))
        _text(img, qx, qy, "?", (74, 62, 46), 2)
        return
    box_x = int(round(10.0 * c.k))
    box_y = int(round(8.0 * c.k))
    box_w = int(round(25.2 * c.k)) - box_x
    box_h = int(round(19.4 * c.k)) - box_y
    fit_h = box_h
    fit_w = max(1, int(round(fig.width * (fit_h / fig.height))))
    if fit_w > box_w:
        fit_w = box_w
        fit_h = max(1, int(round(fig.height * (fit_w / fig.width))))
    small = fig.resize((fit_w, fit_h), Image.NEAREST)
    img.alpha_composite(small, (box_x + (box_w - fit_w) // 2, box_y + (box_h - fit_h) // 2))


def _scribble(c, img, plate, rng):
    for i in range(3):
        y = 9.6 + i * 3.2 + rng.uniform(-0.3, 0.3)
        end = 54.6 - (0.0 if i == 0 else 6.0 + rng.uniform(0, 6))
        pts = [(27.4, y), (33.0, y - 0.4), (40.0, y + 0.4), (47.0, y - 0.2), (end, y + 0.2)]
        scrawl = c.mask()
        c.line(scrawl, pts, 1)
        paint(img, inter(scrawl, plate), INK)
    scratch = c.mask()
    c.line(scratch, [(28.0, 18.2), (36.0, 17.4), (43.0, 18.4)], 1)
    paint(img, inter(scratch, plate), (86, 78, 60))


def _struck(c, img):
    wx = 27.6
    wy = 12.1
    x = int(round(wx * c.k))
    y = int(round(wy * c.k))
    width = _text(img, x, y, "СТЁРТО", (192, 184, 158))
    ww = width / c.k
    strike = c.mask()
    c.line(strike, [(wx - 0.9, wy + 3.2), (wx + ww * 0.45, wy + 2.8), (wx + ww - 0.8, wy + 3.7), (wx + ww + 0.7, wy + 3.1)], 1)
    c.line(strike, [(wx + 0.4, wy + 4.5), (wx + ww - 0.5, wy + 4.9)], 1)
    paint(img, strike, (32, 28, 22))


def _glue(c, img, shell, rng):
    area = c.mask()
    c.rect(area, 9.0, 7.4, 55.4, 19.8)
    dither(img, inter(area, shell), (178, 174, 152), "dots")
    for _ in range(3):
        blobm = c.mask()
        bx = rng.uniform(12, 52)
        by = rng.uniform(8.5, 18.5)
        c.blob(blobm, bx, by, rng.uniform(2.0, 4.0), rng.uniform(1.4, 3.0), rng.randrange(999), 0.8, 10)
        paint(img, inter(blobm, shell), (190, 184, 160))
    rem = c.mask()
    c.poly(rem, [(9.0, 19.6), (13.5, 18.0), (16.2, 19.8), (12.0, 20.2)])
    paint(img, inter(rem, shell), LABEL[2])
    rip = c.mask()
    c.line(rip, [(9.0, 19.8), (12.0, 19.2), (16.0, 19.9)], 1)
    paint(img, inter(rip, shell), (118, 110, 88))


def _window(c, img, rng, state):
    frame = c.mask()
    c.poly(frame, [(10.5, 20.8), (53.0, 20.8), (53.4, 32.0), (10.1, 32.2)])
    paint(img, frame, (40, 34, 26))
    glass = c.mask()
    c.poly(glass, [(11.6, 21.8), (52.0, 21.8), (52.3, 31.0), (11.2, 31.2)])
    ramp = GLASS_BRIGHT if state == "sel" else GLASS
    volume(c, [(glass, ramp)], rng)
    film = FILM_BRIGHT if state == "sel" else FILM
    band = c.mask()
    c.rect(band, 18.0, 27.2, 46.0, 30.6)
    paint(img, inter(band, glass), film[1])
    edge = c.mask()
    c.line(edge, [(18.0, 27.4), (46.0, 27.4)], 1)
    paint(img, inter(edge, glass), film[0])
    for i, cx in enumerate((20.4, 43.4)):
        pack = c.mask()
        blob(pack, cx * c.k, 26.3 * c.k, 4.5 * c.k, 4.5 * c.k, random.Random(21 + i), 0.08, 20)
        paint(img, inter(pack, glass), film[1])
        hub = c.mask()
        blob(hub, cx * c.k, 26.3 * c.k, 3.0 * c.k, 3.0 * c.k, random.Random(31 + i), 0.06, 18)
        paint(img, inter(hub, glass), HUB[0] if state == "sel" else HUB[1])
        for t in range(6):
            ang = t * 1.0472
            mn = c.mask()
            c.line(mn, [(cx + 0.9 * np.cos(ang), 26.3 + 0.9 * np.sin(ang)), (cx + 2.9 * np.cos(ang), 26.3 + 2.9 * np.sin(ang))], 1)
            paint(img, inter(mn, hub), HUB[2])
        hole = c.mask()
        blob(hole, cx * c.k, 26.3 * c.k, 1.0 * c.k, 1.0 * c.k, random.Random(41 + i), 0.1, 10)
        paint(img, hole, (30, 28, 24))
    glare = c.mask()
    c.line(glare, [(13.0, 24.4), (17.4, 23.0), (22.0, 22.6)], 1)
    paint(img, inter(glare, glass), (176, 186, 176))
    rail = c.mask()
    c.line(rail, [(10.4, 20.9), (53.1, 20.9)], 1)
    paint(img, rail, (96, 90, 74))
    if state == "lock":
        web = c.mask()
        c.line(web, [(11.4, 21.9), (17.0, 25.6), (14.0, 30.4)], 1)
        c.line(web, [(17.0, 25.6), (24.0, 24.4), (26.0, 21.9)], 1)
        c.line(web, [(51.8, 22.4), (46.0, 25.2), (49.0, 30.2)], 1)
        paint(img, inter(web, glass), (150, 148, 134))


def _bottom(c, img, shell):
    recess = c.mask()
    c.poly(recess, [(26.0, 32.2), (38.0, 32.2), (36.6, 38.4), (27.4, 38.4)])
    paint(img, inter(recess, shell), SHELL[2])
    tape = c.mask()
    c.rect(tape, 28.0, 32.8, 36.2, 34.2)
    paint(img, inter(tape, shell), FILM[1])
    lip = c.mask()
    c.line(lip, [(28.0, 32.9), (36.2, 32.9)], 1)
    paint(img, inter(lip, shell), FILM[0])
    for hx in (30.4, 34.0):
        hole = c.mask()
        c.rect(hole, hx - 1.0, 35.0, hx + 1.0, 37.2)
        paint(img, hole, (26, 24, 20))
    for x0 in (6.2, 51.4):
        tab = c.mask()
        c.rect(tab, x0, 34.6, x0 + 4.2, 37.2)
        paint(img, inter(tab, shell), SHELL[0])
        notch = c.mask()
        c.rect(notch, x0 + 0.8, 35.2, x0 + 3.4, 36.6)
        paint(img, inter(notch, shell), SHELL[2])
    grime = c.mask()
    c.rect(grime, 39.0, 34.0, 46.0, 35.0)
    dither(img, inter(grime, shell), RUST, "checker")


def _screw(c, img, x, y):
    base = c.mask()
    c.rect(base, x - 1.7, y - 1.7, x + 1.7, y + 1.7)
    paint(img, base, SCREW[2])
    inner = c.mask()
    c.rect(inner, x - 1.2, y - 1.2, x + 1.2, y + 1.2)
    paint(img, inner, SCREW[0])
    hi = c.mask()
    c.rect(hi, x - 1.0, y - 1.0, x + 1.0, y - 0.4)
    paint(img, hi, (232, 234, 226))
    cross = c.mask()
    c.rect(cross, x - 0.9, y - 0.25, x + 0.9, y + 0.25)
    c.rect(cross, x - 0.25, y - 0.9, x + 0.25, y + 0.9)
    paint(img, cross, SCREW[2])


def _screws(c, img):
    for x, y in ((8.5, 5.2), (55.5, 5.2), (8.2, 36.4), (55.8, 36.4)):
        _screw(c, img, x, y)


def _wear(c, img, shell, rng):
    for _ in range(7):
        sx = rng.uniform(5, 59)
        sy = rng.uniform(6, 37)
        ln = rng.uniform(3.0, 9.0)
        ang = rng.uniform(-0.7, 0.7)
        sc = c.mask()
        c.line(sc, [(sx, sy), (sx + ln * np.cos(ang), sy + ln * np.sin(ang))], 1)
        paint(img, inter(sc, shell), rng.choice([(182, 178, 154), (172, 168, 144)]))
    for _ in range(4):
        sx = rng.uniform(6, 58)
        sy = rng.uniform(7, 16)
        ln = rng.uniform(5.0, 13.0)
        st = c.mask()
        c.line(st, [(sx, sy), (sx + rng.uniform(-0.8, 0.8), sy + ln), (sx + rng.uniform(-1.4, 1.4), sy + ln + 3.0)], 1)
        paint(img, inter(st, shell), (56, 50, 32))
    for _ in range(3):
        mx = rng.uniform(5, 59)
        my = rng.uniform(6, 37)
        mo = c.mask()
        blob(mo, mx, my, rng.uniform(1.6, 3.0), rng.uniform(1.2, 2.4), random.Random(rng.randrange(999)), 0.9, 12)
        dither(img, inter(mo, shell), MOLD, "checker")
    for _ in range(26):
        sx = rng.uniform(4, 60)
        sy = rng.uniform(5, 38)
        px(img, int(round(sx * c.k)), int(round(sy * c.k)), rng.choice([SHELL[2], RUST, (88, 84, 66)]))


def _break(c, img, shell, plate, rng):
    crack = c.mask()
    c.line(crack, [(52.0, 8.0), (48.0, 14.0), (50.5, 20.0), (46.0, 25.0), (48.5, 30.5)], 1)
    c.line(crack, [(48.0, 14.0), (41.0, 16.5)], 1)
    c.line(crack, [(46.0, 25.0), (39.5, 27.0)], 1)
    paint(img, inter(crack, shell), (34, 30, 24))
    tear = c.mask()
    c.poly(tear, [(39.0, 6.4), (56.6, 6.4), (56.9, 20.4), (52.0, 18.6), (47.5, 20.6), (43.0, 18.2), (40.5, 20.2), (38.4, 17.4)])
    paint(img, inter(tear, plate), SHELL[1])
    shadow = c.mask()
    c.line(shadow, [(38.4, 17.4), (40.5, 20.2), (43.0, 18.2), (47.5, 20.6), (52.0, 18.6), (56.9, 20.4)], 1)
    paint(img, inter(shadow, plate), SHELL[2])
    for fy in (9.0, 12.4, 15.8):
        fiber = c.mask()
        c.line(fiber, [(39.4, fy), (44.0, fy + 0.3), (49.0, fy - 0.2), (56.0, fy + 0.2)], 1)
        paint(img, inter(fiber, plate), (156, 148, 124))
    for _ in range(6):
        sx = rng.uniform(40, 56)
        sy = rng.uniform(7, 19)
        px(img, int(round(sx * c.k)), int(round(sy * c.k)), rng.choice([SHELL[2], (88, 84, 66)]))
    fleck = c.mask()
    c.poly(fleck, [(38.4, 17.4), (41.0, 16.2), (40.5, 20.0)])
    paint(img, fleck, LABEL[2])
    chip = c.mask()
    c.poly(chip, [(54.2, 30.6), (60.0, 27.4), (61.0, 34.0), (56.6, 36.4)])
    paint(img, chip, SHELL[0])
    dither(img, chip, SHELL[2], "checker")
    shard = c.mask()
    c.poly(shard, [(56.0, 39.5), (60.5, 38.0), (62.0, 41.0), (57.5, 41.5)])
    paint(img, shard, SHELL[1])
    paint(img, inter(shard, _bottom_right(c.w, c.h)), SHELL[2])
    for i in range(4):
        sx = rng.uniform(45.0, 52.0)
        sy = rng.uniform(32.0, 36.0)
        ex = sx + rng.uniform(4.0, 12.0)
        ey = sy + rng.uniform(2.0, 5.0)
        strip = c.mask()
        c.line(strip, [(sx, sy), ((sx + ex) / 2.0, sy + rng.uniform(-2.4, 0.4)), (ex, ey)], 2)
        paint(img, strip, (146, 102, 68))
        vein = c.mask()
        c.line(vein, [(sx, sy), ((sx + ex) / 2.0, sy + rng.uniform(-2.4, 0.4)), (ex, ey)], 1)
        paint(img, vein, FILM[2])
        curl = c.mask()
        blob(curl, ex * c.k, ey * c.k, 1.4 * c.k, 1.2 * c.k, random.Random(51 + i), 0.3, 8)
        paint(img, curl, FILM[0])


def _select(c, img, shell):
    lift = Image.new("RGBA", (c.w, c.h), (255, 255, 255, 255))
    lift.putalpha(shell.point(lambda v: 30 if v else 0))
    img.alpha_composite(lift)
    d1 = dilate4(shell)
    d2 = dilate4(d1)
    d3 = dilate4(d2)
    paint(img, minus(d3, d2), SEL)
    d4 = dilate4(d3)
    paint(img, minus(d4, d3), (74, 160, 58))


def _lock(c, img, shell, rng):
    shade = Image.new("RGBA", (c.w, c.h), (8, 6, 12, 255))
    shade.putalpha(shell.point(lambda v: 104 if v else 0))
    img.alpha_composite(shade)
    for _ in range(46):
        sx = rng.uniform(3, 61)
        sy = rng.uniform(4, 38)
        px(img, int(round(sx * c.k)), int(round(sy * c.k)), rng.choice([DUST, DUST, (150, 146, 132)]))
    for _ in range(4):
        sx = rng.uniform(5, 56)
        sy = rng.uniform(6, 36)
        ln = rng.uniform(2.0, 5.0)
        lint = c.mask()
        c.line(lint, [(sx, sy), (sx + ln, sy + rng.uniform(-1.2, 1.2))], 1)
        paint(img, inter(lint, shell), DUST)
    for _ in range(3):
        mx = rng.uniform(5, 59)
        my = rng.uniform(6, 37)
        mo = c.mask()
        blob(mo, mx, my, rng.uniform(2.0, 4.5), rng.uniform(1.6, 3.4), random.Random(rng.randrange(999)), 1.0, 12)
        dither(img, inter(mo, shell), (74, 70, 62), "dots")
    _struck(c, img)


def build_one(hero, state, seed):
    c = KCanvas(WW, WH, K)
    img = c.img
    rng = random.Random(seed)
    shell = _shell(c, state)
    volume(c, [(shell, SHELL)], rng)
    _bevel(c, img, shell)
    _ridge(c, img, shell)
    plate = _label_plate(c, img, rng, shell) if state != "blank" else None
    if state == "blank":
        _glue(c, img, shell, rng)
    else:
        _sticker(c, img, plate, hero)
        if state != "lock":
            _scribble(c, img, plate, rng)
    _window(c, img, rng, state)
    _bottom(c, img, shell)
    _screws(c, img)
    _wear(c, img, shell, rng)
    if state == "scrap":
        _break(c, img, shell, plate, rng)
    img = outline(c, shell)
    if state == "sel":
        _select(c, img, shell)
    if state == "lock":
        _lock(c, img, shell, rng)
    return img


def contact(frames):
    cols = 3
    gap = 6
    tile_w = CW * 3
    tile_h = CH * 3
    rows = (len(frames) + cols - 1) // cols
    out = Image.new("RGBA", (cols * tile_w + (cols + 1) * gap, rows * tile_h + (rows + 1) * gap), (22, 22, 26, 255))
    for i, frame in enumerate(frames):
        row, col = divmod(i, cols)
        big = frame.resize((tile_w, tile_h), Image.NEAREST)
        out.alpha_composite(big, (gap + col * (tile_w + gap), gap + row * (tile_h + gap)))
    return out


def build():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PREVIEW, exist_ok=True)
    frames = []
    missing = []
    total = 0
    for i, hero in enumerate(IDS):
        if _portrait(hero)[0] is None:
            missing.append(hero)
        for j, (state, suffix) in enumerate(STATES):
            img = build_one(hero, state, SEED + i * 17 + j * 5)
            path = os.path.join(OUT, "cassette_%s%s.png" % (hero, suffix))
            img.save(path)
            frames.append(img)
            total += 1
    blank = build_one("hobo", "blank", SEED + 901)
    blank.save(os.path.join(OUT, "cassette_blank.png"))
    frames.append(blank)
    scrap = build_one("hobo", "scrap", SEED + 902)
    scrap.save(os.path.join(OUT, "cassette_scrap.png"))
    frames.append(scrap)
    total += 2
    sheet = contact(frames)
    sheet.convert("RGB").save(os.path.join(PREVIEW, "cassettes.png"))
    print("cassettes: %d png, canvas %dx%d, world %.1fx%.1f, seed %d" % (total, CW, CH, WW, WH, SEED))
    print("contact %s %s" % (os.path.join(PREVIEW, "cassettes.png"), sheet.size))
    print("без листа героя: %s" % (", ".join(missing) if missing else "нет"))


if __name__ == "__main__":
    build()
