"""Сборка Paint-спрайтов в assets/hd/sprites/*.png + манифест (формат игры). python tools/paint/build.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image

import chars
import enemies2
import enemies3
import heroes
import companions_paint
import items_paint
import projectiles_paint
import structures_paint
import weapons_paint
import bosses_paint
import sprites as S
import poop_pickup

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
OUT = os.path.join(ROOT, "assets", "hd", "sprites")
MAN = os.path.join(ROOT, "assets", "hd", "manifest.json")
SCALE = 1.15
PAD = 14   # поля вокруг кадра: падения и лужи при смерти не обрезаются


def padded(im):
    out = Image.new("RGBA", (im.width + PAD * 2, im.height + PAD * 2), (0, 0, 0, 0))
    out.alpha_composite(im, (PAD, PAD))
    return out


def sheet(rows):
    rows = [(n, [padded(f) for f in fr]) for n, fr in rows]
    cols = max(len(r) for _, r in rows)
    fw, fh = rows[0][1][0].size
    out = Image.new("RGBA", (cols * fw, len(rows) * fh), (0, 0, 0, 0))
    meta = {}
    for ri, (name, frames) in enumerate(rows):
        for ci in range(cols):
            out.alpha_composite(frames[min(ci, len(frames) - 1)], (ci * fw, ri * fh))
        meta[name] = [ri, len(frames)]
    return out, cols, fw, fh, meta


def figure_width(frames):
    xs = []
    for f in frames:
        bb = f.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        if bb:
            xs.append(bb[2] - bb[0])
    return max(xs)


def emit(man, name, rows, fps, foot_px, lift=0.0, scale=SCALE, barefoot=False):
    img, cols, fw, fh, meta = sheet(rows)
    img.save(os.path.join(OUT, name + ".png"))
    walk = [padded(f) for f in rows[0][1]]
    man["sprites/%s.png" % name] = {"h": cols, "v": len(rows), "scale": scale, "fps": fps, "body_w": round(figure_width(walk) * scale, 2), "n": False, "pixel": True,
                                    "foot": round((foot_px + PAD - fh / 2) * scale + lift, 2), "cx": 0.0, "rows": meta, "barefoot": barefoot}
    print("ok", name, img.size, "frames", cols, "x", len(rows))


def single(man, name, im):
    im.save(os.path.join(OUT, name + ".png"))
    man["sprites/%s.png" % name] = {"h": 1, "v": 1, "scale": 1.0, "pixel": True, "generic": True}
    print("ok", name, im.size)


if __name__ == "__main__":
    man = json.load(open(MAN))
    hero_rows = []
    for v in ("side", "back", "front"):
        hero_rows.append((v, [chars.hero_walk(v, i) for i in range(8)]))
    for v in ("side", "back", "front"):
        hero_rows.append(("idle_" + v, [chars.hero_idle(v, i) for i in range(8)]))
    emit(man, "player_hobo", hero_rows, 10, chars.OY + 40, barefoot=True)
    emit(man, "enemy_microbe", [("walk", [chars.microbe_walk(i) for i in range(8)]), ("attack", [chars.microbe_attack(i) for i in range(6)]),
                                ("hurt", [chars.microbe_hurt(i) for i in range(3)]), ("death", [chars.microbe_death(i) for i in range(8)])], 12, 37)
    emit(man, "enemy_squid_gopnik", [("walk", [chars.squid_walk(i) for i in range(8)]), ("attack", [chars.squid_attack(i) for i in range(6)]),
                                     ("hurt", [chars.squid_hurt(i) for i in range(3)]), ("death", [chars.squid_death(i) for i in range(8)])], 12, chars.SOY + 40)
    emit(man, "enemy_chaser", [("walk", [chars.fly_walk(i) for i in range(8)]), ("attack", [chars.fly_attack(i) for i in range(6)]),
                               ("hurt", [chars.fly_hurt(i) for i in range(3)]), ("death", [chars.fly_death(i) for i in range(8)])], 14, 32, lift=10.0)
    for name, (fn, kind, col, dk, rx, foot) in enemies2.ENEMIES.items():
        c = enemies2.cycles(fn, kind, col, dk, rx)
        emit(man, "enemy_" + name, [("walk", c["walk"]), ("attack", c["attack"]), ("hurt", c["hurt"]), ("death", c["death"])], 12, foot, lift=10.0 if kind == "float" else 0.0)
    for name, (fn, kind, col, dk, rx, foot) in enemies3.ENEMIES.items():
        c = enemies2.cycles(fn, kind, col, dk, rx)
        emit(man, "enemy_" + name, [("walk", c["walk"]), ("attack", c["attack"]), ("hurt", c["hurt"]), ("death", c["death"])], 12, foot)
    for hero, spec in heroes.SPECS.items():
        rows = [(v, [heroes.walk(spec, v, i) for i in range(8)]) for v in ("side", "back", "front")] + [("idle_" + v, [heroes.idle(spec, v, i) for i in range(8)]) for v in ("side", "back", "front")]
        emit(man, "player_" + hero, rows, 10, heroes.FOOT, barefoot=True)
    rows = [(v, [heroes.slime_walk(v, i) for i in range(8)]) for v in ("side", "back", "front")] + [("idle_" + v, [heroes.slime_idle(v, i) for i in range(8)]) for v in ("side", "back", "front")]
    emit(man, "player_slime", rows, 10, heroes.FOOT, barefoot=True)
    for bname, (fn, acts, col, dk, ww, sc, fly) in bosses_paint.BOSSES.items():
        c = bosses_paint.boss_cycles(fn, acts, col, dk, fly)
        names = ["walk"] + ["attack" if j == 0 else "act%d" % (j + 1) for j in range(len(acts))] + ["hurt", "death"]
        fpx = figure_width(c["walk"])
        emit(man, "enemy_" + bname, [(n, c[n]) for n in names], 10, fn().size[1] - 6, lift=10.0 if fly else 0.0, scale=ww / fpx)
    from PIL import Image as _I
    ICONS = os.path.join(ROOT, "assets", "hd", "icons")
    os.makedirs(ICONS, exist_ok=True)
    for wid, fn in weapons_paint.HELD.items():
        im = fn()
        im.save(os.path.join(OUT, "held_%s.png" % wid))
        man["sprites/held_%s.png" % wid] = {"h": 1, "v": 1, "scale": 1.0, "pixel": True, "paint": True}
        im.resize((im.width * 2, im.height * 2), _I.NEAREST).save(os.path.join(ICONS, "perk_w_%s.png" % wid))
    for iid, fn in items_paint.ITEMS.items():
        im = fn()
        im.resize((im.width * 2, im.height * 2), _I.NEAREST).save(os.path.join(ICONS, "item_%s.png" % iid))
    for name, fn in weapons_paint.PROJ.items():
        single(man, name, fn())
    for name, fn in {**projectiles_paint.PROJ, **projectiles_paint.letters()}.items():
        single(man, name, fn())
    for name, fn in {**companions_paint.SHEETS, **structures_paint.SHEETS}.items():
        single(man, name, fn())
    single(man, "projectile", S.bullet())
    single(man, "proj_seed", S.seed())
    single(man, "proj_spit", S.spit())
    json.dump(man, open(MAN, "w"), indent=1, sort_keys=True)
    poop_pickup.main()
