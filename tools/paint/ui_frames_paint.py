"""Рамки интерфейса в высоком разрешении (x4 от игровых единиц): кнопки (6 цветов, обычная и выбранная), панели паузы и смерти (4), плашки волны и босса (2).
Общий вид с карточками: объёмная грязная кайма, чёрный контур, клёпки, потёки слизи. python tools/paint/ui_frames_paint.py [--export]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from frames_paint import value_noise
import frames_paint as fp

K = 4
PANEL = (30, 12, 42)
INK = (10, 8, 14)
COLORS = [(120, 255, 40), (255, 60, 230), (200, 255, 0), (0, 230, 255), (170, 70, 255), (255, 40, 60), (255, 160, 20), (150, 255, 150)]


def sdf(w, h, r):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    qx = np.abs(xx + 0.5 - w / 2) - (w / 2 - r)
    qy = np.abs(yy + 0.5 - h / 2) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def frame(wu, hu, col, ru, bu, drips, rivets, focused=False, seed=1, panel_col=PANEL, drip_len=(10, 30)):
    local = np.random.default_rng(seed)
    fp.rng = np.random.default_rng(seed + 5)
    W, H = int(wu * K), int(hu * K)
    R, BORDER, OUT_LINE, IN_LINE = ru * K, bu * K, 2 * K, K
    sd = sdf(W, H, R)
    din = -sd
    gy, gx = np.gradient(sd)
    lighting = -(gx * -0.55 + gy * -0.83)
    n1 = value_noise(H, W, (4, 8, 16, 40), (0.3, 0.3, 0.25, 0.15))
    base = np.array(col, np.float32)
    if focused:
        base = np.minimum(base * 1.18 + 25, 255)
    img = np.zeros((H, W, 4), np.float32)
    prof = np.sin(np.pi * np.clip((din - OUT_LINE) / BORDER, 0, 1))
    shade = 0.62 + 0.55 * prof + 0.35 * lighting * prof
    body = base[None, None, :] * (shade * (0.78 + 0.5 * n1))[..., None]
    body += (local.random((H, W)) < 0.012)[..., None] * -90.0 + (local.random((H, W)) < 0.008)[..., None] * 70.0
    img[..., :3] = np.clip(body, 0, 255)
    img[..., 3] = 255
    p0 = BORDER + OUT_LINE + IN_LINE
    panel = din >= p0
    vy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    vg = 1.0 - 0.45 * np.abs(vy - 0.5) * 2
    pn = value_noise(H, W, (6, 24), (0.5, 0.5))
    pcol = np.array(panel_col, np.float32)[None, None, :] * (0.7 + 0.5 * vg[..., None] + 0.25 * (pn[..., None] - 0.5))
    inner = np.clip((din - p0) / (10 * K), 0, 1)[..., None]
    img[panel, :3] = np.clip((pcol * (0.55 + 0.45 * inner))[panel], 0, 255)
    img[(din >= 0) & (din < OUT_LINE)] = [*INK, 255]
    img[(din >= BORDER + OUT_LINE) & (din < p0)] = [*INK, 255]
    img[din < 0] = 0
    img[..., 3] *= np.clip(din * 2 + 1, 0, 1)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    light_col = tuple(int(min(c * 1.25 + 30, 255)) for c in col)
    dark_col = tuple(int(c * 0.55) for c in col)
    xs = np.sort(local.uniform(BORDER + 10 * K, W - BORDER - 10 * K, drips))
    for x in xs:
        wd = local.uniform(3.2, 5.5) * K
        ln = local.uniform(*drip_len) * K
        y0 = OUT_LINE + 2
        for off, c in ((K, INK), (0, light_col)):
            d.polygon([(x - wd - off, y0), (x + wd + off, y0), (x + wd * 0.42 + off, y0 + ln), (x - wd * 0.42 - off, y0 + ln)], fill=c)
            d.ellipse([x - wd * 0.8 - off, y0 + ln - wd * 0.5 - off, x + wd * 0.8 + off, y0 + ln + wd * 1.1 + off], fill=c)
        d.polygon([(x + wd * 0.25, y0 + K), (x + wd * 0.9, y0 + K), (x + wd * 0.38, y0 + ln), (x + wd * 0.12, y0 + ln)], fill=dark_col)
        d.rounded_rectangle([x - wd * 0.5, y0 + K * 2, x - wd * 0.25, y0 + ln * 0.7], radius=2, fill=(255, 255, 255))
    mid = BORDER / 2 + OUT_LINE
    rr = min(3.2 * K, BORDER * 0.38)
    pts = [(mid + R * 0.15, mid + R * 0.15), (W - mid - R * 0.15, mid + R * 0.15), (mid + R * 0.15, H - mid - R * 0.15), (W - mid - R * 0.15, H - mid - R * 0.15)]
    if rivets:
        n = max(int((W - 2 * R) / (rivets * K)), 0)
        for i in range(1, n):
            x = R + (W - 2 * R) * i / n
            pts += [(x, H - mid)]
        m = max(int((H - 2 * R) / (rivets * K)), 0)
        for i in range(1, m):
            y = R + (H - 2 * R) * i / m
            pts += [(mid, y), (W - mid, y)]
    for (x, y) in pts:
        d.ellipse([x - rr - K, y - rr - K, x + rr + K, y + rr + K], fill=INK)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(150, 150, 162))
        d.ellipse([x - rr * 0.8, y - rr * 0.8, x + rr * 0.3, y + rr * 0.3], fill=(225, 225, 235))
        d.ellipse([x + rr * 0.1, y + rr * 0.1, x + rr * 0.75, y + rr * 0.75], fill=(80, 80, 95))
    if focused:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle([p0, p0, W - p0, H - p0], radius=max(R - BORDER // 2, 2), outline=tuple(col) + (255,), width=3 * K)
        im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(3 * K)))
    return im


def button(col, hover, seed):
    return frame(200, 28, col, 12, 4.5, 4, 0, hover, seed, (70, 28, 90) if hover else PANEL, (3, 7))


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
    pc = [COLORS[0], COLORS[1], COLORS[3], COLORS[6]]
    items["death_panels"] = sheet_cols([frame(360, 160, c, 16, 10, 16, 42, False, 60 + i, PANEL, (14, 44)) for i, c in enumerate(pc)])
    items["banners"] = sheet_cols([frame(320, 52, COLORS[2], 9, 5, 9, 0, False, 80, (24, 10, 34), (4, 11)), frame(320, 52, COLORS[5], 9, 5, 9, 0, False, 81, (36, 8, 20), (4, 11))])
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
    items["banners"].resize((items["banners"].width // 2, items["banners"].height // 2), Image.LANCZOS).save(os.path.join(out, "ui_banners.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "ui")
        for n, im in items.items():
            im.save(os.path.join(d, n + ".png"))
        print("exported", len(items))
