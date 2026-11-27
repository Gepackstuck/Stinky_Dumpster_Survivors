"""Рамки интерфейса в духе первой версии: тонкий неон с полосатой штриховкой, кривые края, чёрная середина, редкие мелкие детали (цветочки, кости, ростки, черви, зубы, потёки с кусочком блевотины).
Разрешение x4 от игровых единиц, но рисовка небрежная, «от руки». python tools/paint/neon_frames_paint.py [--export]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.dirname(__file__))
import gross_paint as gp

K = 4
INK = (10, 8, 14)
COLORS = [(255, 40, 160), (170, 255, 30), (30, 150, 255), (255, 50, 70), (255, 235, 20), (190, 70, 255), (255, 150, 20), (60, 255, 190)]
BILE = (176, 196, 38)


def rrect_sdf(W, H, R):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    qx = np.abs(xx + 0.5 - W / 2) - (W / 2 - R)
    qy = np.abs(yy + 0.5 - H / 2) - (H / 2 - R)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - R


def decor(im, W, H, B, rng, amount, col, small=1.0):
    d = ImageDraw.Draw(im)
    n = int(amount)
    for _ in range(n):
        side = rng.integers(4)
        t = rng.uniform(0.08, 0.92)
        if side == 0:
            x, y = W * t, B * 0.55
        elif side == 1:
            x, y = W * t, H - B * 0.55
        elif side == 2:
            x, y = B * 0.55, H * t
        else:
            x, y = W - B * 0.55, H * t
        kind = rng.choice(["flower", "bone", "sprout", "worm", "tooth", "chunk"])
        r = K * rng.uniform(0.7, 1.1) * (0.55 + 0.45 * small)
        if kind == "flower":
            d.ellipse([x - r - K * 0.4, y - r - K * 0.4, x + r + K * 0.4, y + r + K * 0.4], fill=INK)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 240, 232))
            d.ellipse([x - r * 0.35, y - r * 0.35, x + r * 0.35, y + r * 0.35], fill=(250, 220, 40))
        elif kind == "bone":
            dx, dy = (r * 1.8, 0) if side < 2 else (0, r * 1.8)
            d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=INK, width=int(r * 1.5) + K)
            d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=(240, 240, 232), width=int(r * 1.5))
            for sx in (-1, 1):
                d.ellipse([x + sx * dx - r * 0.9, y + sx * dy - r * 0.9, x + sx * dx + r * 0.9, y + sx * dy + r * 0.9], fill=(240, 240, 232), outline=INK)
        elif kind == "sprout":
            d.line([(x, y + r), (x + rng.uniform(-1, 1) * K, y - r * 2.4)], fill=(110, 64, 28), width=max(K // 2, 2))
            d.ellipse([x - r * 0.8, y - r * 3.2, x + r * 0.2, y - r * 2.2], fill=(80, 220, 40))
            d.ellipse([x + r * 0.1, y - r * 3.4, x + r * 1.1, y - r * 2.4], fill=(80, 220, 40))
        elif kind == "worm":
            pts = [(x + i * r * 0.7, y + np.sin(i * 1.4) * r * 0.7) for i in range(-3, 4)] if side < 2 else [(x + np.sin(i * 1.4) * r * 0.7, y + i * r * 0.7) for i in range(-3, 4)]
            d.line(pts, fill=INK, width=int(r * 0.9) + K)
            d.line(pts, fill=(255, 90, 170), width=int(r * 0.9))
            d.ellipse([pts[-1][0] - r * 0.4, pts[-1][1] - r * 0.4, pts[-1][0] + r * 0.4, pts[-1][1] + r * 0.4], fill=(255, 150, 200))
        elif kind == "tooth":
            d.polygon([(x - r, y - r), (x + r, y - r), (x, y + r * 1.6)], fill=(245, 245, 235), outline=INK)
        else:
            gp.splat(im, x, y, r * 1.2, int(rng.integers(1 << 20)), drips=0, chunks=2, bile=BILE)


def drips(im, W, H, B, col, rng, count, small=1.0):
    d = ImageDraw.Draw(im)
    light = tuple(int(min(c * 1.15 + 20, 255)) for c in col)
    for _ in range(count):
        x = rng.uniform(B * 1.5, W - B * 1.5)
        ln = rng.uniform(2.5, 8.5) * K * small
        wd = rng.uniform(0.7, 1.3) * K * (0.6 + 0.4 * small)
        y0 = B * 0.85
        d.polygon([(x - wd * 1.3, y0), (x + wd * 1.3, y0), (x + wd * 0.5, y0 + ln), (x - wd * 0.5, y0 + ln)], fill=INK)
        d.polygon([(x - wd, y0), (x + wd, y0), (x + wd * 0.35, y0 + ln), (x - wd * 0.35, y0 + ln)], fill=light)
        d.ellipse([x - wd * 0.95 - 1, y0 + ln - wd * 0.7, x + wd * 0.95 + 1, y0 + ln + wd * 1.2], fill=INK)
        d.ellipse([x - wd * 0.7, y0 + ln - wd * 0.5, x + wd * 0.7, y0 + ln + wd * 0.9], fill=light)


def shape_outer(W, H, rng, big):
    """Внешний контур с разными углами: скруглённый, срезанный, с выемкой; радиусы у каждого угла свои."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H / 2
    px, py = xx + 0.5 - cx, yy + 0.5 - cy
    hx, hy = W / 2 - 1, H / 2 - 1
    kinds = rng.choice(["round", "small", "cut", "notch"], size=4, p=[0.3, 0.25, 0.25, 0.2] if big else [0.45, 0.3, 0.15, 0.1])
    base_r = float(rng.uniform(2.5, 6.5)) * K if big else float(rng.uniform(1.5, 3.5)) * K
    rad = np.array([base_r * (1.0 if k == "round" else 0.3 if k == "small" else 0.2 if k == "cut" else 0.2) for k in kinds], np.float32)
    quad = (px >= 0).astype(np.int32) + (py >= 0).astype(np.int32) * 2   # 0 tl, 1 tr, 2 bl, 3 br
    R = rad[quad]
    qx = np.abs(px) - (hx - R)
    qy = np.abs(py) - (hy - R)
    sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - R
    cut = np.array([float(rng.uniform(3, 6)) * K if k == "cut" else -1e9 for k in kinds], np.float32)[quad]
    sd = np.maximum(sd, (np.abs(px) + np.abs(py) - (hx + hy - cut)) * 0.7071)
    for qi, k in enumerate(kinds):
        if k == "notch":
            ccx = -hx if qi % 2 == 0 else hx
            ccy = -hy if qi < 2 else hy
            sd = np.maximum(sd, -(np.hypot(px - ccx, py - ccy) - float(rng.uniform(2.2, 4.0)) * K * (1 if big else 0.6)))
    return sd


def inner_box(W, H, ml, mt, mr, mb, rad):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = (ml + W - mr) / 2, (mt + H - mb) / 2
    hx, hy = (W - mr - ml) / 2, (H - mb - mt) / 2
    qx = np.abs(xx + 0.5 - cx) - (hx - rad)
    qy = np.abs(yy + 0.5 - cy) - (hy - rad)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rad


def knots_and_roots(im, W, H, B, rng, col):
    """Тёмные узлы-стыки по углам и коричневые корешки с зелёными ростками: как у рамок первой версии."""
    d = ImageDraw.Draw(im)
    for (x, y) in [(B * 0.6, B * 0.6), (W - B * 0.6, B * 0.6), (B * 0.6, H - B * 0.6), (W - B * 0.6, H - B * 0.6)]:
        if rng.random() < 0.55:
            r = K * rng.uniform(1.1, 1.8)
            d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=INK)
            rr = r * 0.45
            d.polygon([(x, y - rr), (x + rr, y), (x, y + rr), (x - rr, y)], fill=tuple(int(v) for v in col))
    for _ in range(int(rng.integers(2, 6))):
        side = rng.integers(4)
        t = rng.uniform(0.05, 0.95)
        x, y = [(W * t, B * 0.5), (W * t, H - B * 0.5), (B * 0.5, H * t), (W - B * 0.5, H * t)][side]
        r = K * rng.uniform(0.9, 1.5)
        d.ellipse([x - r - K * 0.4, y - r * 1.3 - K * 0.4, x + r + K * 0.4, y + r * 1.3 + K * 0.4], fill=INK)
        d.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=(112, 66, 30))
        d.ellipse([x - r * 0.5, y - r * 0.9, x - r * 0.1, y - r * 0.4], fill=(160, 100, 50))
        for sx in (-0.5, 0.0, 0.5):
            d.line([(x + sx * r, y - r * 1.2), (x + sx * r * 1.4, y - r * 2.2)], fill=(80, 220, 40), width=max(K // 2, 2))


def neon(wu, hu, col, seed, border=3.4, corner=3.0, focused=False, decor_amount=6, drip_count=4, interior=(12, 10, 16), gray=False, vary=True):
    """vary: форма (углы, неравные стороны) и штриховка (строки, столбцы, диагональ) зависят от seed - каждый вариант выглядит иначе."""
    rng = np.random.default_rng(seed)
    W, H = int(wu * K), int(hu * K)
    B = border * K
    big = hu >= 40
    wob = gaussian_filter(rng.random((H, W)).astype(np.float32), 2.6 * K)
    wscale = 0.3 + 0.7 * min(1.0, hu / 40.0)   # у мелких рамок кривизна меньше
    wob = (wob - wob.mean()) / (wob.std() + 1e-6) * 0.55 * K * wscale
    wob2 = gaussian_filter(rng.random((H, W)).astype(np.float32), 0.7 * K)
    wob2 = (wob2 - wob2.mean()) / (wob2.std() + 1e-6) * 0.18 * K
    OUT = 1.1 * K
    IN = 0.9 * K
    if vary:
        outer = shape_outer(W, H, rng, big) + wob + wob2
        m = [B * float(rng.uniform(0.72 if big else 0.8, 1.12 if big else 1.0)) for _ in range(4)]
        inner = inner_box(W, H, OUT + m[0], OUT + m[1], OUT + m[2], OUT + m[3], float(rng.uniform(0.5, 2.2)) * K)
    else:
        outer = rrect_sdf(W, H, corner * K) + wob + wob2
        inner = None
    yy, xx = np.mgrid[0:H, 0:W]
    pat = rng.choice(["h", "h", "v", "d"]) if vary else "h"
    sz = max(int(rng.uniform(0.65, 1.05) * K), 2)
    if pat == "h":
        rows = (yy // sz) % 2
    elif pat == "v":
        rows = (xx // sz) % 2
    else:
        rows = ((xx + yy) // (sz * 2)) % 2
    base = np.array(col if not gray else (225, 225, 225), np.float32)
    if focused:
        base = np.minimum(base * 1.15 + 30, 255)
    a = base
    if vary and not gray and rng.random() < 0.45:   # двухцветная штриховка, как у части рамок первой версии
        b = np.array(COLORS[(COLORS.index(tuple(col)) + int(rng.integers(2, 6))) % len(COLORS)] if tuple(col) in COLORS else col, np.float32) * 0.85
    else:
        b = base * 0.52 + (20 if not gray else 10)
    stripe = np.where(rows[..., None] == 0, a, b)
    speck = (rng.random((H, W)) < 0.03)[..., None] * rng.choice([-70, 60], size=(H, W))[..., None]
    img = np.zeros((H, W, 4), np.float32)
    img[..., :3] = np.array(interior, np.float32)[None, None, :] + (rng.random((H, W)) < 0.04)[..., None] * 14
    img[..., 3] = 255
    if inner is None:
        ring = (outer < -OUT) & (outer >= -(OUT + B))
        inline = (outer >= -(OUT + B + IN)) & (outer < -(OUT + B))
        glow = (outer < -(OUT + B + IN)) & (outer >= -(OUT + B + IN + 0.7 * K))
    else:
        ring = (outer < -OUT) & (inner > 0)
        inline = (inner <= 0) & (inner > -IN) & (outer < -OUT)
        glow = (inner <= -IN) & (inner > -IN - 0.7 * K) & (outer < -OUT)
        ring = ring & ~inline
    img[ring, :3] = np.clip(stripe + speck, 0, 255)[ring]
    img[inline] = [*INK, 255]
    img[(outer >= -OUT) & (outer < 0)] = [*INK, 255]
    img[outer >= 0] = 0
    if focused:
        img[glow, :3] = np.minimum(np.array(col if not gray else (230, 230, 230), np.float32) * 0.9 + 20, 255)
    if vary and inner is not None and rng.random() < 0.6 and big:   # тонкая контрастная линия внутри каймы
        acc = np.array(COLORS[int(rng.integers(len(COLORS)))], np.float32)
        thin = (inner <= -IN) & (inner > -IN - 0.45 * K) & (outer < -OUT)
        img[thin, :3] = acc
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    small = min(1.0, hu / 40.0)
    drips(im, W, H, OUT + B, tuple(col if not gray else (230, 230, 230)), rng, drip_count, small)
    decor(im, W, H, OUT + B, rng, decor_amount, col, small)
    if vary and big:
        knots_and_roots(im, W, H, OUT + B, rng, col)
    return im


def sheet_cols(images):
    w, h = images[0].size
    out = Image.new("RGBA", (w * len(images), h), (0, 0, 0, 0))
    for i, im in enumerate(images):
        out.alpha_composite(im, (i * w, 0))
    return out


CARD_VARIANTS = 16
PANEL_VARIANTS = 8
BANNER_NORMAL = 4
BANNER_BOSS = 2
BUTTON_VARIANTS = 12
SLOT_VARIANTS = 6


def grid(images, cols, w, h):
    rows = (len(images) + cols - 1) // cols
    out = Image.new("RGBA", (w * cols, h * rows), (0, 0, 0, 0))
    for i, im in enumerate(images):
        out.alpha_composite(im, ((i % cols) * w, (i // cols) * h))
    return out


def build():
    items = {}
    cw, ch = 112 * K, 150 * K
    sets = []
    for g in range(CARD_VARIANTS // 8):
        for row in (0, 1):
            sets.append([neon(112, 150, COLORS[i % 8], 100 + g * 997 + i * 7 + row * 3 + (i % 8) * 0, 3.6, 4.0, bool(row), 7, 5) for i in range(8)])
    cards = Image.new("RGBA", (cw * 8, ch * len(sets)), (0, 0, 0, 0))
    for r, imgs in enumerate(sets):
        for i, im in enumerate(imgs):
            cards.alpha_composite(im, (i * cw, r * ch))
    items["card_frames"] = cards
    pc = [COLORS[1], COLORS[0], COLORS[2], COLORS[6], COLORS[4], COLORS[7], COLORS[3], COLORS[5]]
    items["death_panels"] = grid([neon(360, 160, c, 60 + i * 11, 4.2, 5.0, False, 16, 9, (12, 9, 18)) for i, c in enumerate(pc)], 4, 360 * K, 160 * K)
    ban = [neon(320, 52, COLORS[(1 + i * 3) % 8], 80 + i * 5, 3.4, 3.5, False, 8, 5, (12, 9, 18)) for i in range(BANNER_NORMAL)]
    ban += [neon(320, 52, COLORS[3 if i == 0 else 0], 190 + i * 5, 3.4, 3.5, False, 8, 5, (14, 8, 12)) for i in range(BANNER_BOSS)] + [neon(320, 52, COLORS[3], 300, 3.4, 3.5, False, 8, 5, (14, 8, 12)), neon(320, 52, COLORS[0], 301, 3.4, 3.5, False, 8, 5, (14, 8, 12))]
    items["banners"] = grid(ban, 4, 320 * K, 52 * K)
    for i in range(BUTTON_VARIANTS):
        c = COLORS[i % 8]
        items["button_v%d" % i] = neon(200, 28, c, 30 + i * 7, 2.2, 6.0, False, 3, 2)
        items["button_v%d_hover" % i] = neon(200, 28, c, 40 + i * 7, 2.6, 6.0, True, 3, 2, (60, 26, 84))
    items["button"] = items["button_v0"]
    items["button_hover"] = items["button_v0_hover"]
    items["button_wide"] = items["button_v0"]
    items["button_wide_hover"] = items["button_v0_hover"]
    for i in range(SLOT_VARIANTS):
        items["hud_slot_%d" % i] = neon(20, 20, (235, 235, 235), 500 + i * 13, 2.2, 2.6, False, 1 + i % 3, 1 + (i * 2) % 4, (14, 8, 20), gray=True, vary=False)
    return items


if __name__ == "__main__":
    items = build()
    out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
    items["card_frames"].crop((0, 0, 112 * K * 8, 150 * K * 4)).resize((112 * K * 8 // 3, 150 * K * 4 // 3), Image.LANCZOS).save(os.path.join(out, "neon_cards.png"))
    items["death_panels"].resize((items["death_panels"].width // 3, items["death_panels"].height // 3), Image.LANCZOS).save(os.path.join(out, "neon_panels.png"))
    pv = Image.new("RGBA", (800, 300), (40, 30, 50, 255))
    for k, n in enumerate(("button_v0", "button_v1_hover", "button_v3")):
        pv.alpha_composite(items[n], (0, k * 114))
    pv.save(os.path.join(out, "neon_buttons.png"))
    sl = Image.new("RGBA", (84 * 6, 84), (40, 30, 50, 255))
    for i in range(6):
        sl.alpha_composite(items["hud_slot_%d" % i], (i * 84, 2))
    sl.save(os.path.join(out, "neon_slots.png"))
    items["banners"].resize((items["banners"].width // 3, items["banners"].height // 3), Image.LANCZOS).save(os.path.join(out, "neon_banners.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "ui")
        import json
        man_path = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "manifest.json")
        man = json.load(open(man_path))
        for n, im in items.items():
            im.save(os.path.join(d, n + ".png"))
            if n.startswith("button") or n in ("card_frames", "death_panels", "banners"):
                man["ui/%s.png" % n] = {"h": 1, "v": 1, "scale": 1.0, "pixel": True}
        json.dump(man, open(man_path, "w"), indent=1, sort_keys=True)
        print("exported", len(items))
