"""Проба гибрида: окружение из текущей детальной рисовки (пол, реквизит), существа, снаряды и HUD - Paint-стиль.
python tools/paint/frame_hybrid.py -> tools/_preview/paint/frame_hybrid.png"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageEnhance

import frame as F
import sprites as S

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
W, H = F.W, F.H


def env_tone(im, bright=0.78, sat=0.8):
    im = im.convert("RGBA")
    a = im.getchannel("A")
    rgb = ImageEnhance.Color(im.convert("RGB")).enhance(sat)
    rgb = ImageEnhance.Brightness(rgb).enhance(bright)
    out = rgb.convert("RGBA")
    out.putalpha(a)
    return out


def scaled(im, world_w):
    k = world_w / im.width
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.NEAREST)


def build(seed=4, bright=0.78, sat=0.8):
    rng = random.Random(seed)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    tile = Image.open(os.path.join(ROOT, "assets/hd/sprites/ground_tile.png")).convert("RGBA")
    tile = env_tone(tile.resize((128, 128), Image.NEAREST), bright, sat)
    for x in range(0, W, 128):
        for y in range(0, H, 128):
            c.alpha_composite(tile, (x, y))
    props = json.load(open(os.path.join(ROOT, "assets/hd/props.json")))
    place = [("container", 70, 56), ("lamp", 330, 46), ("tires", 410, 62), ("car_wreck", 440, 236), ("trash_pile", 40, 210), ("fridge", 235, 40), ("bones", 120, 250)]
    ents = []
    for name, x, y in place:
        im = Image.open(os.path.join(ROOT, "assets/hd/props/%s.png" % name)).convert("RGBA")
        im = env_tone(scaled(im, props[name]["world_w"]), bright, sat)
        ents.append((y, im, x, False, 0, 0.9))
    hero_x, hero_y = 214, 142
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
        if im.width >= 40 and im.height >= 40 and lift == 0 and (x, y) not in [(hero_x, hero_y)] and im.width > 44:
            F.put(c, im, x, y, flip)
            continue
        sh = S.shadow(int(im.width * sw), 6)
        c.alpha_composite(sh, (int(x - sh.width // 2), int(y - 3)))
        F.put(c, im, x, y - lift, flip)
    for (x, y, k) in ((250, 160, "xp"), (270, 176, "xp"), (232, 190, "coin"), (300, 140, "xp"), (180, 120, "coin"), (344, 176, "xp"), (260, 100, "xp")):
        c.alpha_composite(getattr(S, k)(), (x, y))
    for (x, y) in ((246, 126), (270, 118), (258, 134)):
        c.alpha_composite(S.bullet(), (x, y))
    for (x, y) in ((286, 122), (254, 146)):
        c.alpha_composite(S.seed(), (x, y))
    for (x, y) in ((232, 128), (200, 170)):
        c.alpha_composite(S.spit(), (x, y))
    for (x, y) in ((120, 130), (130, 60), (420, 140)):
        c.alpha_composite(S.cross(), (x, y))
    base = F.build(seed)
    hud = base.crop((0, 0, W, 34))
    c.alpha_composite(hud, (0, 0)) if False else None
    from PIL import ImageDraw
    d = ImageDraw.Draw(c)
    d.rectangle([5, 5, 100, 15], fill=(10, 10, 10, 255))
    d.rectangle([7, 7, 74, 13], fill=(255, 0, 51, 255))
    d.rectangle([5, 19, 100, 27], fill=(10, 10, 10, 255))
    d.rectangle([7, 21, 52, 25], fill=(57, 255, 20, 255))
    F.text(c, (106, 4), "18/22", 9, (255, 230, 230, 255))
    F.text(c, (106, 18), "УР. 3", 9, (57, 255, 20, 255))
    c.alpha_composite(S.coin(), (5, 31))
    F.text(c, (18, 31), "118", 10, (247, 255, 0, 255))
    F.text(c, (214, 3), "ВОЛНА 2/15", 10)
    F.text(c, (232, 15), "21", 16)
    for (x, y, v, crit) in ((304, 96, "12", False), (338, 128, "9", False), (372, 108, "24!", True), (320, 164, "7", False)):
        F.text(c, (x, y), v, 12 if crit else 9, (247, 255, 0, 255) if crit else (232, 232, 232, 255))
    return c


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
    f = build()
    f.resize((W * 4, H * 4), Image.NEAREST).convert("RGB").save(os.path.join(out, "frame_hybrid.png"))
    print("ok")
