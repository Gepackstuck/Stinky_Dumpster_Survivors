"""Сборка листов существ в двух плотностях (d64, d96) и дополнение манифеста.
Для каждой плотности K пишет player_hobo_<d>.png, enemy_cockroach_<d>.png, enemy_microbe_<d>.png,
enemy_spitter_<d>.png, enemy_boss_minion_<d>.png в assets/hd/sprites/ и дополняет assets/hd/manifest.json
записями sprites/<имя>_<d>.png. Остальные записи манифеста не трогает. Масштаб подбирается так, чтобы
мировой размер фигуры совпал с текущим листом: scale_new = scale_old / K; body_w и foot в мировых единицах
остаются прежними. Печатает размеры и сводку памяти (w*h*4/1048576 МБ по листу и суммарно).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image

import recipe_enemies
import recipe_hero

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
OUT = os.path.join(ROOT, "assets", "hd", "sprites")
MAN = os.path.join(ROOT, "assets", "hd", "manifest.json")
PREVIEW = os.path.join(ROOT, "tools", "_preview", "y2")
PAD = 14

DENSITIES = {"d64": 4.0 / 3.0, "d96": 2.0}

HERO_ANCHORS = {
    "head": [0.5, 0.44],
    "face": [0.5, 0.46],
    "chest": [0.5, 0.56],
    "back": [0.5, 0.54],
    "hand_l": [0.32, 0.67],
    "hand_r": [0.68, 0.65],
    "feet": [0.5, 0.77],
}

CREATURES = {
    "player_hobo": {"kind": "hero", "old_w": 48, "old_h": 56, "foot": 51, "fps": 10, "barefoot": True},
    "enemy_cockroach": {"kind": "enemy", "old_w": 44, "old_h": 32, "foot": 28, "fps": 12, "barefoot": False},
    "enemy_microbe": {"kind": "enemy", "old_w": 44, "old_h": 44, "foot": 37, "fps": 12, "barefoot": False},
    "enemy_spitter": {"kind": "enemy", "old_w": 48, "old_h": 44, "foot": 32, "fps": 12, "barefoot": False},
    "enemy_boss_minion": {"kind": "enemy", "old_w": 96, "old_h": 96, "foot": 90, "fps": 10, "barefoot": False},
}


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


def contact(name, d, img, cols, fw, fh, nrows):
    scale = 2
    out = Image.new("RGBA", (cols * fw * scale, nrows * fh * scale), (24, 24, 28, 255))
    big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    out.alpha_composite(big, (0, 0))
    os.makedirs(PREVIEW, exist_ok=True)
    out.convert("RGB").save(os.path.join(PREVIEW, "contact_%s_%s.png" % (name, d)))
    return out.size


def build():
    man = json.load(open(MAN))
    total = 0.0
    for d, k in DENSITIES.items():
        for name, spec in CREATURES.items():
            base = name
            if spec["kind"] == "hero":
                rows = recipe_hero.frames(k)
            else:
                rows = recipe_enemies.frames(base.replace("enemy_", ""), k)
            old = man.get("sprites/%s.png" % base, {})
            scale_old = float(old.get("scale", 1.15))
            scale_new = scale_old / k
            img, cols, fw, fh, meta = sheet(rows)
            img.save(os.path.join(OUT, "%s_%s.png" % (base, d)))
            walk = [padded(f) for f in rows[0][1]]
            foot_new = round((spec["foot"] * k + PAD - fh / 2.0) * scale_new, 2)
            body_w = round(figure_width(walk) * scale_new, 2)
            entry = {
                "h": cols,
                "v": len(rows),
                "scale": scale_new,
                "fps": spec["fps"],
                "body_w": body_w,
                "foot": foot_new,
                "cx": 0.0,
                "n": False,
                "pixel": True,
                "rows": meta,
                "barefoot": spec["barefoot"],
            }
            if spec["kind"] == "hero":
                entry["anchors"] = HERO_ANCHORS
            man["sprites/%s_%s.png" % (base, d)] = entry
            mb = img.width * img.height * 4 / 1048576.0
            total += mb
            cs = contact(base, d, img, cols, fw, fh, len(rows))
            print("ok %s_%s %s cell %dx%d scale=%.6f body_w=%.2f foot=%.2f mb=%.3f contact=%s" % (base, d, img.size, fw, fh, scale_new, body_w, foot_new, mb, cs))
    json.dump(man, open(MAN, "w"), indent=1, sort_keys=True)
    print("memory total=%.3f MB" % total)


if __name__ == "__main__":
    build()
