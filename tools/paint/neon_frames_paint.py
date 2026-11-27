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


def neon(wu, hu, col, seed, border=3.4, corner=3.0, focused=False, decor_amount=6, drip_count=4, interior=(12, 10, 16), gray=False):
    rng = np.random.default_rng(seed)
    W, H = int(wu * K), int(hu * K)
    B = border * K
    wob = gaussian_filter(rng.random((H, W)).astype(np.float32), 2.6 * K)
    wob = (wob - wob.mean()) / (wob.std() + 1e-6) * 0.55 * K
    wob2 = gaussian_filter(rng.random((H, W)).astype(np.float32), 0.7 * K)
    wob2 = (wob2 - wob2.mean()) / (wob2.std() + 1e-6) * 0.18 * K
    outer = rrect_sdf(W, H, corner * K) + wob + wob2
    OUT = 1.1 * K
    IN = 0.9 * K
    ring = (outer < -OUT) & (outer >= -(OUT + B))
    yy, xx = np.mgrid[0:H, 0:W]
    rows = (yy // int(0.8 * K)) % 2
    base = np.array(col if not gray else (225, 225, 225), np.float32)
    if focused:
        base = np.minimum(base * 1.15 + 30, 255)
    a = base
    b = base * 0.52 + (20 if not gray else 10)
    stripe = np.where(rows[..., None] == 0, a, b)
    speck = (rng.random((H, W)) < 0.03)[..., None] * rng.choice([-70, 60], size=(H, W))[..., None]
    img = np.zeros((H, W, 4), np.float32)
    img[..., :3] = np.array(interior, np.float32)[None, None, :] + (rng.random((H, W)) < 0.04)[..., None] * 14
    img[..., 3] = 255
    img[ring, :3] = np.clip(stripe + speck, 0, 255)[ring]
    img[(outer >= -(OUT + B + IN)) & (outer < -(OUT + B))] = [*INK, 255]
    img[(outer >= -OUT) & (outer < 0)] = [*INK, 255]
    img[outer >= 0] = 0
    if focused:
        glow = (outer < -(OUT + B + IN)) & (outer >= -(OUT + B + IN + 0.7 * K))
        img[glow, :3] = np.minimum(np.array(col if not gray else (230, 230, 230), np.float32) * 0.9 + 20, 255)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    small = min(1.0, hu / 40.0)
    drips(im, W, H, OUT + B, tuple(col if not gray else (230, 230, 230)), rng, drip_count, small)
    decor(im, W, H, OUT + B, rng, decor_amount, col, small)
    return im


def sheet_cols(images):
    w, h = images[0].size
    out = Image.new("RGBA", (w * len(images), h), (0, 0, 0, 0))
    for i, im in enumerate(images):
        out.alpha_composite(im, (i * w, 0))
    return out


def build():
    items = {}
    cards = Image.new("RGBA", (112 * K * 8, 150 * K * 2), (0, 0, 0, 0))
    for i, c in enumerate(COLORS):
        for row in (0, 1):
            cards.alpha_composite(neon(112, 150, c, 100 + i * 7 + row, 3.6, 4.0, bool(row), 7, 5), (i * 112 * K, row * 150 * K))
    items["card_frames"] = cards
    pc = [COLORS[1], COLORS[0], COLORS[2], COLORS[6]]
    items["death_panels"] = sheet_cols([neon(360, 160, c, 60 + i, 4.2, 5.0, False, 16, 9, (12, 9, 18)) for i, c in enumerate(pc)])
    items["banners"] = sheet_cols([neon(320, 52, COLORS[1], 80, 3.4, 3.5, False, 8, 5, (12, 9, 18)), neon(320, 52, COLORS[3], 81, 3.4, 3.5, False, 8, 5, (14, 8, 12))])
    for i, c in enumerate(COLORS[:6]):
        items["button_v%d" % i] = neon(200, 28, c, 30 + i, 2.2, 6.0, False, 3, 2)
        items["button_v%d_hover" % i] = neon(200, 28, c, 40 + i, 2.6, 6.0, True, 3, 2, (60, 26, 84))
    items["button"] = items["button_v0"]
    items["button_hover"] = items["button_v0_hover"]
    items["button_wide"] = items["button_v0"]
    items["button_wide_hover"] = items["button_v0_hover"]
    for i in range(6):
        items["hud_slot_%d" % i] = neon(20, 20, (235, 235, 235), 500 + i * 13, 2.2, 2.6, False, 1 + i % 3, 1 + (i * 2) % 4, (14, 8, 20), gray=True)
    return items


if __name__ == "__main__":
    items = build()
    out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
    items["card_frames"].crop((0, 0, 112 * K * 4, 150 * K)).resize((112 * K * 4 // 2, 150 * K // 2), Image.LANCZOS).save(os.path.join(out, "neon_cards.png"))
    items["death_panels"].crop((0, 0, 360 * K * 2, 160 * K)).resize((360 * K, 160 * K // 2), Image.LANCZOS).save(os.path.join(out, "neon_panels.png"))
    pv = Image.new("RGBA", (800, 300), (40, 30, 50, 255))
    for k, n in enumerate(("button_v0", "button_v1_hover", "button_v3")):
        pv.alpha_composite(items[n], (0, k * 114))
    pv.save(os.path.join(out, "neon_buttons.png"))
    sl = Image.new("RGBA", (84 * 6, 84), (40, 30, 50, 255))
    for i in range(6):
        sl.alpha_composite(items["hud_slot_%d" % i], (i * 84, 2))
    sl.save(os.path.join(out, "neon_slots.png"))
    items["banners"].resize((items["banners"].width // 2, items["banners"].height // 2), Image.LANCZOS).save(os.path.join(out, "neon_banners.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "ui")
        for n, im in items.items():
            im.save(os.path.join(d, n + ".png"))
        print("exported", len(items))
