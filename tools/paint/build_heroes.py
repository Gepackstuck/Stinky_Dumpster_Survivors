import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image

import importlib
import build_y2
import gen_art
import heroes
import heroes_k

K = 4.0 / 3.0
D = "d64"
RIM = (80, 255, 60)
PAD = build_y2.PAD
ONLY = os.environ.get("HEROES", "")


def rim_frame(im):
    alpha = im.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    edge = gen_art.minus(gen_art.dilate4(alpha), alpha)
    out = gen_art.new_img(*im.size)
    gen_art.paint(out, edge, RIM)
    out.alpha_composite(im)
    return out


def recipe_frames(hero):
    path = os.path.join(os.path.dirname(__file__), "recipe_hero_%s.py" % hero)
    if not os.path.exists(path):
        return None
    mod = importlib.import_module("recipe_hero_%s" % hero)
    return mod.frames(K)


def frames_for(hero):
    rec = recipe_frames(hero)
    if rec is not None:
        return rec
    if hero == "slime":
        rows = [(v, [heroes.slime_walk(v, i) for i in range(8)]) for v in ("side", "back", "front")]
        rows += [("idle_" + v, [heroes.slime_idle(v, i) for i in range(8)]) for v in ("side", "back", "front")]
    else:
        spec = heroes.SPECS[hero]
        rows = [(v, [heroes.walk(spec, v, i) for i in range(8)]) for v in ("side", "back", "front")]
        rows += [("idle_" + v, [heroes.idle(spec, v, i) for i in range(8)]) for v in ("side", "back", "front")]
    return rows


def build():
    heroes_k.install(K)
    man = json.load(open(build_y2.MAN))
    ids = list(heroes.SPECS.keys()) + ["slime"]
    if ONLY:
        ids = [h for h in ids if h in ONLY.split(",")]
    total = 0.0
    for hero in ids:
        rows = frames_for(hero)
        has_recipe = os.path.exists(os.path.join(os.path.dirname(__file__), "recipe_hero_%s.py" % hero))
        padded_rows = []
        for name, fr in rows:
            padded_rows.append((name, [(build_y2.padded(f) if has_recipe else rim_frame(build_y2.padded(f))) for f in fr]))
        cols = max(len(r) for _, r in padded_rows)
        fw, fh = padded_rows[0][1][0].size
        img = Image.new("RGBA", (cols * fw, len(padded_rows) * fh), (0, 0, 0, 0))
        meta = {}
        for ri, (name, fr) in enumerate(padded_rows):
            for ci in range(cols):
                img.alpha_composite(fr[min(ci, len(fr) - 1)], (ci * fw, ri * fh))
            meta[name] = [ri, len(fr)]
        base = "player_" + hero
        old = man.get("sprites/%s.png" % base, {})
        scale_old = float(old.get("scale", 1.15))
        scale_new = scale_old / K
        foot_new = round((heroes.FOOT * K + PAD - fh / 2.0) * scale_new, 2)
        body_w = round(build_y2.figure_width(padded_rows[0][1]) * scale_new, 2)
        entry = {"h": cols, "v": len(padded_rows), "scale": scale_new, "fps": 10, "body_w": body_w, "foot": foot_new, "cx": 0.0, "n": False, "pixel": True,
                 "rows": meta, "barefoot": True, "anchors": build_y2.HERO_ANCHORS}
        man["sprites/%s_%s.png" % (base, D)] = entry
        img.save(os.path.join(build_y2.OUT, "%s_%s.png" % (base, D)))
        mb = img.width * img.height * 4 / 1048576.0
        total += mb
        build_y2.contact(base, D, img, cols, fw, fh, len(padded_rows))
        print("ok %s_%s %s scale=%.4f body_w=%.2f foot=%.2f mb=%.2f" % (base, D, img.size, scale_new, body_w, foot_new, mb))
    json.dump(man, open(build_y2.MAN, "w"), indent=1, sort_keys=True)
    print("total mb=%.2f" % total)


if __name__ == "__main__":
    build()
