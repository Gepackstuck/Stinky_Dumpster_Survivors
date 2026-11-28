import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image

import build_y2
import recipe_enemies

K = 4.0 / 3.0
D = "d64"
PAD = build_y2.PAD
FLYERS = ("chaser", "wifi_ghost")
IDS = ["mega_hamster", "zakhar", "rat_queen", "roach_king", "trash_golem", "pigeon_papa", "mother_in_law", "uk", "blue_whale", "minion"]
ONLY = os.environ.get("BOSSES", "")
RECOLOR = {}
HUE_LO = 28
HUE_HI = 125
SAT_MIN = 70


_orig_xform = recipe_enemies._xform


def _xform_padded(im, sx=1.0, sy=1.0, rot=0.0, dx=0, dy=0, pivot=None):
    big = Image.new("RGBA", (im.width + PAD * 2, im.height + PAD * 2), (0, 0, 0, 0))
    big.alpha_composite(im, (PAD, PAD))
    if pivot is None:
        pivot = (im.width / 2.0 + PAD, im.height - 4 + PAD)
    else:
        pivot = (pivot[0] + PAD, pivot[1] + PAD)
    return _orig_xform(big, sx, sy, rot, dx, dy, pivot)


recipe_enemies._xform = _xform_padded


def hue_shift(im, deg):
    d = int(round(deg / 360.0 * 256))
    alpha = im.getchannel("A")
    h, sat, v = im.convert("RGB").convert("HSV").split()
    in_range = h.point(lambda x: 255 if HUE_LO <= x <= HUE_HI else 0)
    saturated = sat.point(lambda x: 255 if x >= SAT_MIN else 0)
    mask = Image.composite(in_range, Image.new("L", im.size, 0), saturated)
    shifted = h.point(lambda x: (x + d) % 256)
    h2 = Image.composite(shifted, h, mask)
    out = Image.merge("HSV", (h2, sat, v)).convert("RGB").convert("RGBA")
    out.putalpha(alpha)
    return out


def build():
    man = json.load(open(build_y2.MAN))
    ids = [e for e in IDS if (not ONLY or e in ONLY.split(","))]
    total = 0.0
    for e in ids:
        path = os.path.join(os.path.dirname(__file__), "recipe_boss_%s.py" % e)
        if not os.path.exists(path):
            print("skip", e)
            continue
        mod = importlib.import_module("recipe_boss_%s" % e)
        rows = mod.frames(K)
        if e in RECOLOR:
            rows = [(n, [hue_shift(f, RECOLOR[e]) for f in fr]) for n, fr in rows]
        raw_w = int(round(mod.OLD_W * K))
        raw_h = int(round(mod.OLD_H * K))

        def fit(f):
            extra = f.width - raw_w
            if abs(extra) <= 1:
                return build_y2.padded(f)
            if abs(extra - PAD * 2) <= 1:
                return f
            if extra > PAD * 2 + 1:
                cut = (extra - PAD * 2) // 2
                return f.crop((cut, cut, f.width - cut, f.height - cut))
            return f

        padded_rows = [(n, [fit(f) for f in fr]) for n, fr in rows]
        cols = max(len(r) for _, r in padded_rows)
        fw, fh = padded_rows[0][1][0].size
        img = Image.new("RGBA", (cols * fw, len(padded_rows) * fh), (0, 0, 0, 0))
        meta = {}
        for ri, (name, fr) in enumerate(padded_rows):
            for ci in range(cols):
                img.alpha_composite(fr[min(ci, len(fr) - 1)], (ci * fw, ri * fh))
            meta[name] = [ri, len(fr)]
        base = "enemy_boss_" + e
        old = man.get("sprites/%s.png" % base, {})
        fig_w = build_y2.figure_width(padded_rows[0][1])
        body_target = float(old.get("body_w", 84.0))
        scale_new = body_target / fig_w
        foot_new = round((mod.FOOT * K + PAD - fh / 2.0) * scale_new, 2)
        body_w = round(fig_w * scale_new, 2)
        entry = {"h": cols, "v": len(padded_rows), "scale": scale_new, "fps": old.get("fps", 10), "body_w": body_w, "foot": foot_new, "cx": 0.0, "n": False, "pixel": True,
                 "rows": meta, "barefoot": False}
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
