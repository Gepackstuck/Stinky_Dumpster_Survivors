import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from PIL import Image
from scipy import ndimage

import bake
import rig as rig1
import rig2

RAW = "tools/_hd_raw/fx/"
UI = os.path.join(bake.ROOT, "assets", "hd", "icons")
BIG = 64
WEAPON_PICK = {
    "blowtorch": 1, "bottle": 3, "condensed_milk": 1, "crossbow": 1, "extension_cord": 2, "frying_pan": 1, "laser_pointer": 2, "lighter": 1, "mop": 1,
    "mosin": 4, "pipe_gun": 1, "plunger": 2, "rolling_pin": 1, "rotten_cheese": 1, "shiv": 1, "shovel": 1, "slingshot": 3, "slipper": 1, "sock": 2,
    "spray_can": 1, "syringe": 1, "tin_bomb": 2,
}


KEEP_RED = {"blowtorch", "spray_can"}


def drop_puddles(cut):
    rgb = cut[..., :3]
    solid = cut[..., 3] > 0.4
    red = solid & (rgb[..., 0] > rgb[..., 1] * 1.9) & (rgb[..., 0] > rgb[..., 2] * 1.9) & (rgb[..., 0] > 0.28)
    red = ndimage.binary_opening(red, iterations=2)
    lab, n = ndimage.label(red)
    if n == 0:
        return cut
    sizes = ndimage.sum(red, lab, range(1, n + 1))
    area = float(solid.sum())
    out = cut.copy()
    for i in range(n):
        if sizes[i] > 0.035 * area:
            blob = ndimage.binary_dilation(lab == i + 1, iterations=3)
            out[blob, 3] = 0.0
    keep, kn = ndimage.label(out[..., 3] > 0.4)
    if kn > 1:
        ks = ndimage.sum(out[..., 3] > 0.4, keep, range(1, kn + 1))
        out[keep != 1 + int(np.argmax(ks)), 3] = 0.0
    return out


def square(cut):
    ys, xs = np.where(cut[..., 3] > 0.4)
    cut = cut[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    side = int(max(cut.shape[:2]) * 1.1)
    out = np.zeros((side, side, 4), np.float32)
    oy, ox = (side - cut.shape[0]) // 2, (side - cut.shape[1]) // 2
    out[oy:oy + cut.shape[0], ox:ox + cut.shape[1]] = cut
    img = Image.fromarray((out * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS)
    return np.asarray(img).astype(np.float32) / 255.0


def build(src, name, clean=True):
    cut = rig1.cutout(src, 512, 0.02)
    sq = square(drop_puddles(cut) if clean else cut)
    pal = rig2.grade_palette(rig2.make_palette(sq, BIG, 22), 1.25, 0.72)
    px = rig2.pixelize(sq, BIG, pal, rim=0.5, lift_dark=0.45)
    solid = px[..., 3] > 0
    ring = ndimage.binary_dilation(solid, iterations=1) & ~solid
    px[ring] = (236, 226, 204, 255)
    os.makedirs(UI, exist_ok=True)
    Image.fromarray(px).save(os.path.join(UI, name + ".png"))


def weapons(only):
    for wid, n in WEAPON_PICK.items():
        src = "%sweapon_%s_%d.png" % (RAW, wid, n)
        if (only and wid not in only) or not os.path.exists(src):
            continue
        build(src, "perk_w_" + wid, wid not in KEEP_RED)
        print("icon", wid)


def items(only):
    import bible
    for iid in bible.ITEMS:
        src = "%sitem_%s.png" % (RAW, iid)
        if (only and iid not in only) or not os.path.exists(src):
            continue
        build(src, "item_" + iid)
        print("icon", iid)


if __name__ == "__main__":
    kind = sys.argv[1]
    only = sys.argv[2:]
    if kind == "weapons":
        weapons(only)
    else:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
        items(only)
