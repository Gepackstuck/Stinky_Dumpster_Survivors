"""HUD в высоком разрешении (x4): полоски ХП и опыта с блевотой на концах, сердце-орган с венами, значок уровня с глазом, рамка слота оружия.
Новые файлы hud_*.png в assets/hd/ui (не подменяют старые: их используют экран смерти и другие). python tools/paint/hud_paint.py [--export]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.dirname(__file__))
import gross_paint as gp
import ui_frames_paint as uf

K = 4
INK = (10, 8, 14)


def bar_under(col, seed, splats):
    return uf.frame(72, 10, col, 5, 2.6, 0, 0, False, seed, (20, 8, 28), (3, 6), splats)


def bar_fill(seed, bits, bubbles=5):
    rng = np.random.default_rng(seed)
    W, H = 68 * K, 6 * K
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    R = H / 2
    qx = np.abs(xx + 0.5 - W / 2) - (W / 2 - R)
    qy = np.abs(yy + 0.5 - H / 2)
    sd = np.hypot(np.maximum(qx, 0), np.maximum(qy - 0 + 0, 0)) - R
    sd = np.hypot(np.maximum(qx, 0), qy) - R if False else sd
    inside = -sd
    n = gaussian_filter(rng.random((H, W)).astype(np.float32), 1.6) * 2.2
    vy = (yy / H)
    shade = 0.78 + 0.28 * (1 - vy) - 0.22 * vy + 0.18 * (n - 1.1)
    col = np.clip(shade * 235, 0, 255)
    img = np.zeros((H, W, 4), np.float32)
    img[..., 0] = img[..., 1] = img[..., 2] = col
    img[..., 3] = 255
    img[..., 3] *= np.clip(inside * 1.5, 0, 1)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    for _ in range(bits):
        x = rng.uniform(R, W - R)
        y = rng.uniform(H * 0.25, H * 0.8)
        rw, rh = rng.uniform(1.0, 2.2) * K, rng.uniform(0.7, 1.4) * K
        c = int(rng.uniform(120, 175))
        d.ellipse([x - rw, y - rh, x + rw, y + rh], fill=(c, c, c, 255))
    for _ in range(bubbles):
        x = rng.uniform(R, W - R)
        y = rng.uniform(H * 0.3, H * 0.75)
        r = rng.uniform(0.5, 1.1) * K
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, 220), width=max(K // 3, 1))
        d.ellipse([x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2], fill=(255, 255, 255, 255))
    gloss = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gloss).rounded_rectangle([R * 0.6, 0.5 * K, W - R * 0.6, 1.8 * K], radius=K, fill=(255, 255, 255, 120))
    im = Image.alpha_composite(im, gloss.filter(ImageFilter.GaussianBlur(K * 0.5)))
    return im


def heart():
    W = H = 14 * K
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    S = np.hypot(xx - W * 0.33, yy - H * 0.38) - W * 0.27
    S = uf.smin(S, np.hypot(xx - W * 0.67, yy - H * 0.38) - W * 0.27, W * 0.1)
    tri = np.maximum(np.abs(xx - W / 2) * 0.9 + (yy - H * 0.35) * 0.55 - W * 0.34, -(yy - H * 0.3))
    S = uf.smin(S, tri, W * 0.1)
    for ax in (W * 0.42, W * 0.6):
        S = uf.smin(S, np.maximum(np.abs(xx - ax) - W * 0.06, np.maximum(-(yy - 0.03 * H), yy - H * 0.3)), W * 0.03)
    inside = -S
    gy, gx = np.gradient(gaussian_filter(inside, 1.8 * K))
    light = np.clip(-(gx * -0.55 + gy * -0.83) * 5.0, -1, 1)
    depth = np.clip(inside / (3.2 * K), 0, 1)
    base = np.array((214, 26, 48), np.float32)
    dark = np.array((92, 6, 28), np.float32)
    col = dark + (base - dark) * np.sin(depth * np.pi / 2)[..., None] + np.clip(light, 0, 1)[..., None] * 70 * depth[..., None]
    n = gaussian_filter(rng.random((H, W)).astype(np.float32), 1.2) * 2
    col = col * (0.85 + 0.3 * n)[..., None]
    img = np.zeros((H, W, 4), np.float32)
    img[..., :3] = np.clip(col, 0, 255)
    img[..., 3] = 255
    img[(S >= -K * 1.1) & (S < K * 1.1)] = [*INK, 255]
    img[S >= K * 1.1] = 0
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    gp.veins(im, W * 0.3, H * 0.25, W * 0.5, H * 0.75, 3, 3, (120, 8, 28))
    gp.veins(im, W * 0.68, H * 0.28, W * 0.56, H * 0.7, 4, 2, (120, 8, 28))
    d.ellipse([W * 0.2, H * 0.22, W * 0.34, H * 0.34], fill=(255, 190, 200, 255))
    d.line([(W * 0.46, H * 0.9), (W * 0.46, H * 0.99)], fill=(150, 8, 30), width=K * 2)
    return im


def badge():
    im = uf.frame(32, 14, uf.COLORS[2], 6, 2.6, 2, 0, False, 91, (28, 12, 38), (3, 6), ((0.93, 0.55, 5.0, 92),))
    gp.eyeball(im, 2.3 * K, 2.4 * K, 2.2 * K, 93, (0.5, 0.3))
    return im


SLOT_SHAPES = [
    (None, 4, 2.6, 2, 0),
    (uf.shape_octagon, 0, 2.8, 2, 8),
    (uf.shape_circle, 0, 2.6, 2, 8),
    (uf.shape_hex, 0, 2.6, 1, 6),
    (uf.shape_torn, 0, 2.4, 2, 5),
    (uf.shape_teeth, 0, 2.6, 0, 6),
]


def slot(i):
    shape, r, b, drips, bolts = SLOT_SHAPES[i]
    return uf.frame(20, 20, (235, 235, 235), r, b, drips, 0, False, 95 + i, (18, 8, 26), (3, 6), shape=shape, bolts=bolts)


def build():
    return {
        "hud_hp_under": bar_under((190, 210, 40), 70, ((0.01, 0.62, 3.4, 71), (0.995, 0.35, 2.8, 72))),
        "hud_hp_fill": bar_fill(73, 5),
        "hud_xp_under": bar_under((120, 255, 40), 74, ((0.995, 0.6, 3.2, 75),)),
        "hud_xp_fill": bar_fill(76, 8),
        "hud_heart": heart(),
        "hud_badge": badge(),
        **{"hud_slot_%d" % i: slot(i) for i in range(6)},
    }


if __name__ == "__main__":
    items = build()
    out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
    pv = Image.new("RGBA", (800, 560), (46, 38, 58, 255))
    y = 6
    for n in ("hud_hp_under", "hud_hp_fill", "hud_xp_under", "hud_xp_fill"):
        pv.alpha_composite(items[n], (6, y))
        y += items[n].height + 8
    pv.alpha_composite(items["hud_heart"], (320, 6))
    pv.alpha_composite(items["hud_badge"], (320, 90))
    for i in range(6):
        pv.alpha_composite(items["hud_slot_%d" % i], (6 + i * 90, 300))
    base = items["hud_hp_under"].copy()
    base.alpha_composite(items["hud_hp_fill"].convert("RGBA"), (2 * K, 2 * K))
    pv.alpha_composite(base, (6, y + 10))
    pv.save(os.path.join(out, "hud.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "ui")
        for n, im in items.items():
            im.save(os.path.join(d, n + ".png"))
        print("exported", len(items))
