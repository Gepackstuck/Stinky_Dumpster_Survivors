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


import neon_frames_paint as nf


def bar_under(col, seed, splats):
    return nf.neon(72, 10, col, seed, 1.5, 3.0, False, 2, 1, (10, 8, 14), vary=False)


def bar_fill(seed, bits, bubbles=5, wu=68, hu=6):
    """Заливка полоски: плоские полосы двух серых (потом красится тинтом), кривой край, тёмные кусочки; без глянца."""
    rng = np.random.default_rng(seed)
    W, H = wu * K, hu * K
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wob = gaussian_filter(rng.random((H, W)).astype(np.float32), 1.4 * K)
    wob = (wob - wob.mean()) / (wob.std() + 1e-6) * 0.35 * K
    qx = np.abs(xx + 0.5 - W / 2) - (W / 2 - 2 * K)
    qy = np.abs(yy + 0.5 - H / 2) - (H / 2 - 1.5 * K)
    sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - 1.5 * K + wob
    rows = (yy // int(0.8 * K)) % 2
    col = np.where(rows == 0, 240, 188).astype(np.float32)
    col = col * (1 - 0.1 * (rng.random((H, W)) < 0.05))
    img = np.zeros((H, W, 4), np.float32)
    img[..., 0] = img[..., 1] = img[..., 2] = col
    img[..., 3] = 255
    img[sd >= 0] = 0
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    for _ in range(bits):
        x = rng.uniform(3 * K, W - 3 * K)
        y = rng.uniform(H * 0.25, H * 0.8)
        rw, rh = rng.uniform(0.8, 1.8) * K, rng.uniform(0.6, 1.2) * K
        c = int(rng.uniform(110, 150))
        d.ellipse([x - rw, y - rh, x + rw, y + rh], fill=(c, c, c, 255))
    for _ in range(bubbles):
        x = rng.uniform(3 * K, W - 3 * K)
        y = rng.uniform(H * 0.3, H * 0.7)
        r = rng.uniform(0.4, 0.8) * K
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, 255), width=max(K // 3, 1))
    return im


def heart():
    """Сердце-орган в стиле первой версии: плоский красный, кривой чёрный контур, дизеринг на тени, белый блик, вены, капля."""
    W = H = 14 * K
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    S = np.hypot(xx - W * 0.33, yy - H * 0.38) - W * 0.28
    S = uf.smin(S, np.hypot(xx - W * 0.67, yy - H * 0.38) - W * 0.28, W * 0.1)
    tri = np.maximum(np.abs(xx - W / 2) * 0.9 + (yy - H * 0.35) * 0.55 - W * 0.36, -(yy - H * 0.3))
    S = uf.smin(S, tri, W * 0.1)
    wob = gaussian_filter(rng.random((H, W)).astype(np.float32), 1.5 * K)
    S = S + (wob - wob.mean()) / (wob.std() + 1e-6) * 0.35 * K
    gy, gx = np.gradient(gaussian_filter(-S, 1.8 * K))
    light = -(gx * -0.55 + gy * -0.83)
    img = np.zeros((H, W, 4), np.float32)
    img[..., :3] = (222, 28, 52)
    shadow = (light < -0.05) & (((xx + yy) // (K * 0.5)) % 2 == 0)
    img[shadow, :3] = (120, 8, 30)
    img[..., 3] = 255
    img[(S >= -1.1 * K) & (S < 1.0 * K)] = [*INK, 255]
    img[S >= 1.0 * K] = 0
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    d.ellipse([W * 0.2, H * 0.2, W * 0.36, H * 0.34], fill=(255, 220, 226, 255))
    gp.veins(im, W * 0.34, H * 0.3, W * 0.5, H * 0.78, 3, 3, (110, 6, 26))
    gp.veins(im, W * 0.7, H * 0.3, W * 0.56, H * 0.72, 4, 2, (110, 6, 26))
    d.polygon([(W * 0.43, H * 0.88), (W * 0.5, H * 0.88), (W * 0.47, H * 1.0)], fill=(200, 10, 40, 255))
    return im


def badge():
    im = nf.neon(32, 14, nf.COLORS[4], 91, 1.6, 3.0, False, 2, 2, (20, 10, 28), vary=False)
    gp.eyeball(im, 2.3 * K, 2.4 * K, 2.2 * K, 93, (0.5, 0.3))
    return im


def build():
    return {
        "hud_hp_under": bar_under((255, 50, 70), 70, ()),
        "hud_hp_fill": bar_fill(73, 5),
        "hud_xp_under": bar_under((170, 255, 30), 74, ()),
        "hud_xp_fill": bar_fill(76, 8),
        "hud_heart": heart(),
        "hud_badge": badge(),
        "hud_boss_under": nf.neon(320, 14, nf.COLORS[3], 120, 1.6, 4.0, False, 9, 6, (14, 6, 10), vary=False),
        "hud_boss_fill": bar_fill(121, 24, 16, 316, 10),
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

    base = items["hud_hp_under"].copy()
    base.alpha_composite(items["hud_hp_fill"].convert("RGBA"), (2 * K, 2 * K))
    pv.alpha_composite(base, (6, y + 10))
    pv.save(os.path.join(out, "hud.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "ui")
        for n, im in items.items():
            im.save(os.path.join(d, n + ".png"))
        print("exported", len(items))
