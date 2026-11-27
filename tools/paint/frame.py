"""Кадр-эталон боя в Paint-стиле: пол, реквизит у краёв, герой, толпа, снаряды, XP, HUD. 480x270, показ x4.
python tools/paint/frame.py -> tools/_preview/paint/frame.png (x4) и frame_1x.png"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont

import sprites as S
from gen_art import BLACK, BLUE, CYAN, GREEN, PINK, RED, WHITE, YELLOW

W, H = 480, 270
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def text(img, xy, s, size=10, fill=(232, 232, 232, 255), outline=BLACK):
    f = ImageFont.truetype(FONT, size)
    d = ImageDraw.Draw(img)
    x, y = xy
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
        d.text((x + dx, y + dy), s, font=f, fill=outline + (255,))
    d.text((x, y), s, font=f, fill=fill)


def put(canvas, im, x, y, flip=False):
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    canvas.alpha_composite(im, (int(x - im.width // 2), int(y - im.height)))


def build(seed=4):
    rng = random.Random(seed)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    tile = S.ground()
    for x in range(0, W, tile.width):
        for y in range(0, H, tile.height):
            c.alpha_composite(tile, (x, y))
    # мусор и пятна на полу: приглушённо, редко
    for i in range(16):
        b = S.trash_bits(i)
        faded = b.copy()
        faded.putalpha(faded.getchannel("A").point(lambda v: int(v * 0.55)))
        c.alpha_composite(faded, (rng.randrange(8, W - 20), rng.randrange(40, H - 14)))
    for i in range(6):
        sp = S.splat_red(i, rng.randint(7, 12))
        sp.putalpha(sp.getchannel("A").point(lambda v: int(v * 0.45)))
        c.alpha_composite(sp, (rng.randrange(10, W - 30), rng.randrange(50, H - 20)))
    ents = []
    # реквизит по краям
    for (x, y, k) in ((70, 46, "dumpster"), (392, 38, "tires"), (22, 190, "tires"), (440, 218, "dumpster"), (230, 34, "tires")):
        ents.append((y, getattr(S, k)(), x, False, 0, 0.9))
    hero_x, hero_y = 214, 142
    # враги
    squids = [(300, 118), (336, 150), (318, 182), (372, 128), (262, 206)]
    microbes = [(284, 84), (348, 98), (400, 168), (356, 214), (176, 214)]
    flies = [(262, 62), (330, 66), (396, 96), (150, 96), (126, 170), (300, 156)]
    for i, (x, y) in enumerate(squids):
        ents.append((y, S.squid(i % 2), x, x > hero_x, 0, 0.8))
    for i, (x, y) in enumerate(microbes):
        ents.append((y, S.microbe(i % 2), x, x > hero_x, 0, 0.9))
    for i, (x, y) in enumerate(flies):
        ents.append((y, S.fly(i % 2), x, x > hero_x, 12, 0.7))
    ents.append((hero_y, S.hobo(0), hero_x, False, 0, 0.85))
    ents.sort(key=lambda e: e[0])
    for (y, im, x, flip, lift, sw) in ents:
        sh = S.shadow(int(im.width * sw), 6)
        c.alpha_composite(sh, (int(x - sh.width // 2), int(y - 3)))
        put(c, im, x, y - lift, flip)
    # XP, монеты
    for (x, y, k) in ((250, 160, "xp"), (270, 176, "xp"), (232, 190, "coin"), (300, 140, "xp"), (180, 120, "coin"), (344, 176, "xp"), (260, 100, "xp")):
        im = getattr(S, k)()
        c.alpha_composite(im, (x, y))
    # снаряды героя
    for (x, y) in ((246, 126), (270, 118), (258, 134)):
        c.alpha_composite(S.bullet(), (x, y))
    for (x, y) in ((286, 122), (254, 146)):
        s2 = S.seed()
        c.alpha_composite(s2, (x, y))
    # снаряды врагов
    for (x, y) in ((232, 128), (200, 170)):
        c.alpha_composite(S.spit(), (x, y))
    # кресты спавна
    for (x, y) in ((120, 130), (130, 60), (420, 140)):
        c.alpha_composite(S.cross(), (x, y))
    # цифры урона
    for (x, y, v, crit) in ((304, 96, "12", False), (338, 128, "9", False), (372, 108, "24!", True), (320, 164, "7", False)):
        text(c, (x, y), v, 12 if crit else 9, YELLOW + (255,) if crit else WHITE + (255,))
    # HUD
    d = ImageDraw.Draw(c)
    d.rectangle([5, 5, 100, 15], fill=BLACK + (255,))
    d.rectangle([7, 7, 74, 13], fill=RED + (255,))
    for x in range(8, 74, 2):
        d.point((x, 8), fill=(255, 120, 140, 255))
    text(c, (106, 4), "18/22", 9, (255, 230, 230, 255))
    d.rectangle([5, 19, 100, 27], fill=BLACK + (255,))
    d.rectangle([7, 21, 52, 25], fill=GREEN + (255,))
    text(c, (106, 18), "УР. 3", 9, GREEN + (255,))
    c.alpha_composite(S.coin(), (5, 31))
    text(c, (18, 31), "118", 10, YELLOW + (255,))
    text(c, (214, 3), "ВОЛНА 2/15", 10)
    text(c, (232, 15), "21", 16)
    for i in range(4):
        x = 398 + i * 20
        d.rectangle([x, 5, x + 17, 22], fill=(20, 14, 10, 255), outline=(150, 150, 158, 255))
        if i < 3:
            c.alpha_composite(S.bullet(), (x + 3, 11))
    return c


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
    os.makedirs(out, exist_ok=True)
    f = build()
    f.convert("RGB").save(os.path.join(out, "frame_1x.png"))
    f.resize((W * 4, H * 4), Image.NEAREST).convert("RGB").save(os.path.join(out, "frame.png"))
    print("frame ok")
