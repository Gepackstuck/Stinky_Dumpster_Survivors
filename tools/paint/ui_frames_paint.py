"""Рамки интерфейса в высоком разрешении (x4 от игровых единиц): кнопки (6 цветов, обычная и выбранная), панели паузы и смерти (4), плашки волны и босса (2).
Общий вид с карточками: объёмная грязная кайма, чёрный контур, клёпки, потёки слизи. python tools/paint/ui_frames_paint.py [--export]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from frames_paint import value_noise
import frames_paint as fp
import gross_paint as gp

K = 4
PANEL = (30, 12, 42)
INK = (10, 8, 14)
COLORS = [(120, 255, 40), (255, 60, 230), (200, 255, 0), (0, 230, 255), (170, 70, 255), (255, 40, 60), (255, 160, 20), (150, 255, 150)]


def sdf(w, h, r):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    qx = np.abs(xx + 0.5 - w / 2) - (w / 2 - r)
    qy = np.abs(yy + 0.5 - h / 2) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def drip_sdf(W, H, x, y0, ln, r0, r1, rb):
    """Конус от (x, y0) вниз на ln: радиус сужается r0 -> r1, на конце капля rb."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((yy - y0) / ln, 0.0, 1.0)
    rad = r0 + (r1 - r0) * t
    cone = np.hypot(xx - x, yy - (y0 + t * ln)) - rad
    blob = np.hypot(xx - x, yy - (y0 + ln)) - rb
    return np.minimum(cone, blob)


def frame(wu, hu, col, ru, bu, drips, rivets, focused=False, seed=1, panel_col=PANEL, drip_len=(10, 30), gross=()):
    local = np.random.default_rng(seed)
    fp.rng = np.random.default_rng(seed + 5)
    W, H = int(wu * K), int(hu * K)
    R, B = ru * K, bu * K
    outer = sdf(W, H, R)
    inner = sdf(W, H, max(R - B * 0.6, 2)) + B   # внутренний край каймы: контур панели сдвинут внутрь на B
    inner_sdf = np.maximum(outer, -inner)
    S = inner_sdf
    mg = min(10 * K, W * 0.22)
    xs = np.sort(local.uniform(B + mg, W - B - mg, drips)) if drips else []
    ds = min(1.0, hu / 40.0)
    for x in xs:
        r0 = local.uniform(3.6, 6.2) * K * ds
        ln = local.uniform(*drip_len) * K * ds
        d = drip_sdf(W, H, x, B * 0.5, ln, r0, r0 * 0.42, r0 * 0.85)
        S = smin(S, d, 3.2 * K)
    S = np.maximum(S, outer)   # слизь не вылезает за внешний контур
    inside = -S
    gy, gx = np.gradient(gaussian(inside, 1.5 * K))
    light = np.clip(-(gx * -0.55 + gy * -0.83) * 5.0, -1, 1)
    n1 = value_noise(H, W, (4, 8, 16, 40), (0.3, 0.3, 0.25, 0.15))
    base = np.array(col, np.float32)
    if focused:
        base = np.minimum(base * 1.18 + 25, 255)
    OUT = min(2 * K, B * 0.3)
    depth = np.clip((inside - OUT) / (min(B * 0.5, 4.5 * K)), 0, 1)
    shade = 0.55 + 0.6 * np.sin(depth * np.pi / 2) + 0.28 * light * (1 - depth * 0.4)
    body = base[None, None, :] * (shade * (0.8 + 0.45 * n1))[..., None]
    body += (local.random((H, W)) < 0.01)[..., None] * -80.0 + (local.random((H, W)) < 0.006)[..., None] * 60.0
    spec = ((light > 0.45) & (inside > OUT + 1.2 * K) & (inside < OUT + 2.6 * K))[..., None] * 70.0
    body = np.clip(body + spec, 0, 255)
    img = np.zeros((H, W, 4), np.float32)
    panel_zone = (outer < -OUT) & (S > 0.0)
    vy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    vg = 1.0 - 0.45 * np.abs(vy - 0.5) * 2
    pn = value_noise(H, W, (6, 24), (0.5, 0.5))
    pcol = np.array(panel_col, np.float32)[None, None, :] * (0.7 + 0.5 * vg[..., None] + 0.25 * (pn[..., None] - 0.5))
    near = np.clip(S / (9 * K), 0, 1)[..., None]
    pcol = pcol * (0.5 + 0.5 * near)
    shadow_src = (S < 0).astype(np.float32)
    shadow = gaussian(np.roll(np.roll(shadow_src, int(2.2 * K), axis=0), int(1.2 * K), axis=1), 2.4 * K)
    pcol = pcol * (1.0 - 0.55 * shadow[..., None])
    img[..., :3] = np.where(panel_zone[..., None], pcol, body)
    img[..., 3] = 255
    line = (S >= -0.0) & (S < K * 1.1) & (outer < -OUT)
    img[line] = [*INK, 255]
    img[(outer >= -OUT) & (outer < 0)] = [*INK, 255]
    img[outer >= 0] = 0
    img[..., 3] *= np.clip(-outer * 2 + 1, 0, 1)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    for (fx, fy, rg, sg) in gross:
        gp.splat(im, fx * W, fy * H, rg * K, sg, drips=2, chunks=6)
    mid = B / 2 + OUT * 0.3
    rr = min(2.8 * K, B * 0.3)
    pts = [(mid + R * 0.2, mid + R * 0.2), (W - mid - R * 0.2, mid + R * 0.2), (mid + R * 0.2, H - mid - R * 0.2), (W - mid - R * 0.2, H - mid - R * 0.2)] if (rivets or drips) else []
    if rivets:
        n = max(int((W - 2 * R) / (rivets * K)), 0)
        pts += [(R + (W - 2 * R) * i / n, H - mid) for i in range(1, n)]
        m = max(int((H - 2 * R) / (rivets * K)), 0)
        for i in range(1, m):
            pts += [(mid, R + (H - 2 * R) * i / m), (W - mid, R + (H - 2 * R) * i / m)]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd_ = ImageDraw.Draw(sh)
    for (x, y) in pts:
        sd_.ellipse([x - rr + K * 0.8, y - rr + K * 1.2, x + rr + K * 1.6, y + rr + K * 1.8], fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(K * 0.9)))
    d = ImageDraw.Draw(im)
    for (x, y) in pts:
        d.ellipse([x - rr - K * 0.6, y - rr - K * 0.6, x + rr + K * 0.6, y + rr + K * 0.6], fill=(18, 14, 22))
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(140, 140, 154))
        d.ellipse([x - rr * 0.85, y - rr * 0.85, x + rr * 0.25, y + rr * 0.25], fill=(215, 215, 228))
        d.ellipse([x + rr * 0.15, y + rr * 0.15, x + rr * 0.8, y + rr * 0.8], fill=(78, 78, 94))
    if focused:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        p0 = int(B + OUT + K)
        ImageDraw.Draw(glow).rounded_rectangle([p0, p0, W - p0, H - p0], radius=max(R - B // 2, 2), outline=tuple(col) + (255,), width=3 * K)
        im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(3 * K)))
    return im


def gaussian(a, sigma):
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a.astype(np.float32), sigma)


def button(col, hover, seed):
    return frame(200, 28, col, 12, 7, 0, 0, hover, seed, (70, 28, 90) if hover else PANEL, (3, 7))


def sheet_cols(images):
    w, h = images[0].size
    out = Image.new("RGBA", (w * len(images), h), (0, 0, 0, 0))
    for i, im in enumerate(images):
        out.alpha_composite(im, (i * w, 0))
    return out


def build():
    items = {}
    for i, c in enumerate(COLORS[:6]):
        items["button_v%d" % i] = button(c, False, 30 + i)
        items["button_v%d_hover" % i] = button(c, True, 40 + i)
    items["button"] = items["button_v0"]
    items["button_hover"] = items["button_v0_hover"]
    items["button_wide"] = items["button_v0"]
    items["button_wide_hover"] = items["button_v0_hover"]
    cards = Image.new("RGBA", (112 * K * 8, 150 * K * 2), (0, 0, 0, 0))
    for i, c in enumerate(COLORS):
        for row in (0, 1):
            cards.alpha_composite(frame(112, 150, c, 9, 12, 6, 30, bool(row), 100 + i * 7 + row, PANEL, (5, 15), ((0.78, 0.1, 11.0, 200 + i), (0.2, 0.93, 12.0, 300 + i))), (i * 112 * K, row * 150 * K))
    items["card_frames"] = cards
    pc = [COLORS[0], COLORS[1], COLORS[3], COLORS[6]]
    items["death_panels"] = sheet_cols([frame(360, 160, c, 16, 14, 12, 60, False, 60 + i, PANEL, (5, 14), ((0.08, 0.14, 15.0, 400 + i), (0.93, 0.9, 17.0, 500 + i), (0.6, 0.05, 8.0, 600 + i))) for i, c in enumerate(pc)])
    items["banners"] = sheet_cols([frame(320, 52, COLORS[2], 9, 8, 8, 0, False, 80, (24, 10, 34), (3, 7), ((0.04, 0.45, 8.0, 700), (0.97, 0.6, 7.0, 701))), frame(320, 52, COLORS[5], 9, 8, 8, 0, False, 81, (36, 8, 20), (3, 7), ((0.04, 0.45, 8.0, 710), (0.97, 0.6, 7.0, 711)))])
    return items


if __name__ == "__main__":
    items = build()
    out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
    pv = Image.new("RGBA", (800, 112 * 4 + 20), (28, 22, 36, 255))
    for k, n in enumerate(("button_v0", "button_v0_hover", "button_v3", "button_v5_hover")):
        pv.alpha_composite(items[n], (0, k * 114))
    pv.save(os.path.join(out, "ui_buttons.png"))
    dp = items["death_panels"]
    dp.crop((0, 0, 1440 * 2, 640)).resize((1440, 320), Image.LANCZOS).save(os.path.join(out, "ui_panels.png"))
    items["card_frames"].crop((0, 0, 112 * K * 3, 150 * K)).resize((112 * K * 3 // 2, 150 * K // 2), Image.LANCZOS).save(os.path.join(out, "ui_cards.png"))
    items["banners"].resize((items["banners"].width // 2, items["banners"].height // 2), Image.LANCZOS).save(os.path.join(out, "ui_banners.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "ui")
        for n, im in items.items():
            im.save(os.path.join(d, n + ".png"))
        print("exported", len(items))
