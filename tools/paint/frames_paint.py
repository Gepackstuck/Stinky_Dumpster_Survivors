"""Рамки карточек (перки, Ларёк) в высоком разрешении: лист 8 цветов x 2 ряда (обычная, выбранная), клетка 112x150 игровых единиц, рисуется в x4.
Слизь с потёками, клёпки, объёмная грязная кайма, чёрный контур. python tools/paint/frames_paint.py [--export]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

K = 4
W, H = 112 * K, 150 * K
R = 9 * K
OUT_LINE = 2 * K
BORDER = 9 * K
IN_LINE = 1 * K
COLORS = [(120, 255, 40), (255, 60, 230), (200, 255, 0), (0, 230, 255), (170, 70, 255), (255, 40, 60), (255, 160, 20), (150, 255, 150)]
PANEL = (30, 12, 42)
rng = np.random.default_rng(11)


def value_noise(h, w, scales, weights):
    out = np.zeros((h, w), np.float32)
    for s, wt in zip(scales, weights):
        small = rng.random((h // s + 2, w // s + 2)).astype(np.float32)
        im = Image.fromarray((small * 255).astype(np.uint8)).resize((w + s * 2, h + s * 2), Image.BICUBIC)
        out += np.asarray(im, np.float32)[:h, :w] / 255.0 * wt
    return out / sum(weights)


def sdf_rrect(w, h, r):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    qx = np.abs(xx + 0.5 - w / 2) - (w / 2 - r)
    qy = np.abs(yy + 0.5 - h / 2) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def frame(col, focused, seed):
    local = np.random.default_rng(seed)
    sd = sdf_rrect(W, H, R)
    din = -sd
    gy, gx = np.gradient(sd)
    lighting = -(gx * -0.55 + gy * -0.83)
    n1 = value_noise(H, W, (4, 8, 16, 40), (0.3, 0.3, 0.25, 0.15))
    base = np.array(col, np.float32)
    if focused:
        base = np.minimum(base * 1.18 + 25, 255)
    img = np.zeros((H, W, 4), np.float32)
    ring = (din >= OUT_LINE) & (din < BORDER + OUT_LINE)
    prof = np.sin(np.pi * np.clip((din - OUT_LINE) / BORDER, 0, 1))
    shade = 0.62 + 0.55 * prof + 0.35 * lighting * prof
    grime = 0.78 + 0.5 * n1
    body = base[None, None, :] * (shade * grime)[..., None]
    dark = (local.random((H, W)) < 0.012)[..., None] * -90.0
    light = (local.random((H, W)) < 0.008)[..., None] * 70.0
    body = np.clip(body + dark + light, 0, 255)
    img[..., :3] = body
    img[..., 3] = 255
    panel = (din >= BORDER + OUT_LINE + IN_LINE)
    vy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    vg = 1.0 - 0.45 * np.abs(vy - 0.5) * 2
    pn = value_noise(H, W, (6, 24), (0.5, 0.5))
    pcol = np.array(PANEL, np.float32)[None, None, :] * (0.7 + 0.5 * vg[..., None] + 0.25 * (pn[..., None] - 0.5))
    inner = np.clip((din - (BORDER + OUT_LINE + IN_LINE)) / (10 * K), 0, 1)[..., None]
    pcol = pcol * (0.55 + 0.45 * inner)
    img[panel, :3] = np.clip(pcol[panel], 0, 255)
    outline = (din >= 0) & (din < OUT_LINE)
    img[outline] = [10, 8, 14, 255]
    inline = (din >= BORDER + OUT_LINE) & (din < BORDER + OUT_LINE + IN_LINE)
    img[inline] = [10, 8, 14, 255]
    img[din < 0] = 0
    a = np.clip(din * 2 + 1, 0, 1)
    img[..., 3] = img[..., 3] * a
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    light_col = tuple(int(min(c * 1.25 + 30, 255)) for c in col)
    dark_col = tuple(int(c * 0.55) for c in col)
    xs = np.sort(local.uniform(BORDER + 10 * K, W - BORDER - 10 * K, 6))
    for x in xs:
        wd = local.uniform(4.0, 6.5) * K
        ln = local.uniform(10, 30) * K
        y0 = OUT_LINE + 2
        for off, c in ((K, (10, 8, 14)), (0, light_col)):
            d.polygon([(x - wd * 1.0 - off, y0), (x + wd * 1.0 + off, y0), (x + wd * 0.42 + off, y0 + ln), (x - wd * 0.42 - off, y0 + ln)], fill=c)
            d.ellipse([x - wd * 0.8 - off, y0 + ln - wd * 0.5 - off, x + wd * 0.8 + off, y0 + ln + wd * 1.1 + off], fill=c)
        d.polygon([(x + wd * 0.25, y0 + K), (x + wd * 0.9, y0 + K), (x + wd * 0.38, y0 + ln), (x + wd * 0.12, y0 + ln)], fill=dark_col)
        d.rounded_rectangle([x - wd * 0.5, y0 + K * 2, x - wd * 0.25, y0 + ln * 0.7], radius=2, fill=(255, 255, 255))
    cx = [BORDER / 2 + OUT_LINE, W - BORDER / 2 - OUT_LINE]
    cy = [BORDER / 2 + OUT_LINE, H - BORDER / 2 - OUT_LINE]
    pts = [(x, y) for x in cx for y in cy] + [(W / 2, cy[1]), (cx[0], H / 2), (cx[1], H / 2), (cx[0], H * 0.28), (cx[1], H * 0.28), (cx[0], H * 0.72), (cx[1], H * 0.72)]
    rr = 3.2 * K
    for (x, y) in pts:
        d.ellipse([x - rr - K, y - rr - K, x + rr + K, y + rr + K], fill=(10, 8, 14))
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(150, 150, 162))
        d.ellipse([x - rr * 0.8, y - rr * 0.8, x + rr * 0.3, y + rr * 0.3], fill=(225, 225, 235))
        d.ellipse([x + rr * 0.1, y + rr * 0.1, x + rr * 0.75, y + rr * 0.75], fill=(80, 80, 95))
    if focused:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.rounded_rectangle([OUT_LINE + BORDER + IN_LINE, OUT_LINE + BORDER + IN_LINE, W - OUT_LINE - BORDER - IN_LINE, H - OUT_LINE - BORDER - IN_LINE], radius=R - BORDER // 2, outline=tuple(col) + (255,), width=3 * K)
        glow = glow.filter(ImageFilter.GaussianBlur(3 * K))
        im = Image.alpha_composite(im, glow)
    return im


def sheet():
    out = Image.new("RGBA", (W * len(COLORS), H * 2), (0, 0, 0, 0))
    for i, c in enumerate(COLORS):
        for row in (0, 1):
            out.alpha_composite(frame(c, bool(row), 100 + i * 7 + row), (i * W, row * H))
    return out


if __name__ == "__main__":
    sh = sheet()
    prev = sh.resize((sh.width // 4, sh.height // 4), Image.LANCZOS)
    prev.save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "card_frames.png"))
    sh.crop((0, 0, W * 3, H)).resize((W * 3 // 2, H // 2), Image.LANCZOS).save(os.path.join(os.path.dirname(__file__), "..", "_preview", "paint", "card_frames_zoom.png"))
    if "--export" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "ui")
        sh.save(os.path.join(d, "card_frames.png"))
        print("exported", sh.size)
