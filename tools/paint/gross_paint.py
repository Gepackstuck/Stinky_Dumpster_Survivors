"""Мерзость для рамок интерфейса: лужи и брызги блевотины с кусками (морковка, кукуруза, горох, мясо), потёки желчи, глазные яблоки, кровавые прожилки.
Рисуется поверх готовой рамки RGBA (x4 от игровых единиц). Используют ui_frames_paint.py и hud_paint.py."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

K = 4
INK = (10, 8, 14)
BILE = (176, 196, 38)
DBILE = (104, 128, 18)
LBILE = (232, 244, 120)
CHUNKS = [(255, 132, 22), (255, 226, 72), (236, 122, 150), (122, 222, 62), (240, 240, 220)]


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def splat(img, cx, cy, r, seed, drips=2, chunks=6, scale=1.0, bile=BILE):
    """Лужа блевотины с центром (cx, cy) и радиусом r (в пикселях x4), с кусками и потёками вниз."""
    rng = np.random.default_rng(seed)
    r = r * scale
    pad = int(r * 3.4)
    size = int(r * 4 + pad)
    W = H = size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ox, oy = W / 2, H * 0.36
    S = np.hypot(xx - ox, yy - oy) - r * 0.8
    for _ in range(6):
        a = rng.uniform(0, np.pi * 2)
        d = rng.uniform(0.3, 0.9) * r
        S = _smin(S, np.hypot(xx - (ox + np.cos(a) * d), yy - (oy + np.sin(a) * d * 0.7)) - r * rng.uniform(0.35, 0.62), r * 0.5)
    tips = []
    for _ in range(drips):
        x = ox + rng.uniform(-0.7, 0.7) * r
        ln = r * rng.uniform(1.0, 2.0)
        y0 = oy + r * 0.3
        t = np.clip((yy - y0) / ln, 0.0, 1.0)
        rad = r * 0.22 * (1 - t * 0.6)
        cone = np.hypot(xx - x, yy - (y0 + t * ln)) - rad
        blob = np.hypot(xx - x, yy - (y0 + ln)) - r * 0.2
        S = _smin(S, np.minimum(cone, blob), r * 0.35)
        tips.append((x, y0 + ln))
    inside = -S
    from scipy.ndimage import gaussian_filter
    gy, gx = np.gradient(gaussian_filter(inside, r * 0.12))
    light = np.clip(-(gx * -0.55 + gy * -0.83) * 4.0, -1, 1)
    depth = np.clip(inside / (r * 0.55), 0, 1)
    base = np.array(bile, np.float32)
    dark = np.array(DBILE, np.float32)
    lit = np.array(LBILE, np.float32)
    col = dark + (base - dark) * np.sin(depth * np.pi / 2)[..., None]
    col = col + (lit - base) * np.clip(light, 0, 1)[..., None] * 0.7 * depth[..., None]
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = np.clip(col, 0, 255)
    out[..., 3] = 255
    edge = (S >= -K * 1.2) & (S < K * 1.1)
    out[edge] = [*INK, 255]
    out[S >= K * 1.1] = 0
    out[..., 3] *= np.clip(-(S - K * 1.1) * 1.5, 0, 1)
    win = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(win)
    ys, xs = np.where(S < -r * 0.25)
    for _ in range(chunks):
        if len(xs) == 0:
            break
        i = rng.integers(len(xs))
        x, y = float(xs[i]), float(ys[i])
        c = CHUNKS[rng.integers(len(CHUNKS))]
        rw, rh = rng.uniform(0.16, 0.3) * r, rng.uniform(0.12, 0.24) * r
        d.ellipse([x - rw - K * 0.8, y - rh - K * 0.8, x + rw + K * 0.8, y + rh + K * 0.8], fill=INK)
        d.ellipse([x - rw, y - rh, x + rw, y + rh], fill=c)
        d.ellipse([x - rw * 0.7, y - rh * 0.8, x - rw * 0.1, y - rh * 0.2], fill=tuple(min(v + 70, 255) for v in c))
    for _ in range(int(chunks * 1.5)):
        x = ox + rng.uniform(-2.2, 2.2) * r
        y = oy + rng.uniform(0.2, 2.2) * r
        if x < 2 or y < 2 or x > W - 2 or y > H - 2:
            continue
        rr = rng.uniform(0.04, 0.1) * r
        d.ellipse([x - rr - K * 0.5, y - rr - K * 0.5, x + rr + K * 0.5, y + rr + K * 0.5], fill=INK)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=bile)
    sh = Image.new("RGBA", win.size, (0, 0, 0, 0))
    sh.putalpha(win.getchannel("A").point(lambda v: int(v * 0.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(K * 1.6))
    sh_img = Image.new("RGBA", win.size, (0, 0, 0, 0))
    sh_img.paste((0, 0, 0, 255), (int(K * 1.4), int(K * 2.0)), sh.getchannel("A"))
    img.alpha_composite(sh_img, (int(cx - ox), int(cy - oy)))
    img.alpha_composite(win, (int(cx - ox), int(cy - oy)))


def eyeball(img, cx, cy, r, seed, look=(0.3, 0.2)):
    """Глазное яблоко с кровавыми прожилками: r - радиус в пикселях x4."""
    rng = np.random.default_rng(seed)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r - K, cy - r - K, cx + r + K, cy + r + K], fill=INK)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(246, 238, 226))
    d.ellipse([cx - r * 0.95, cy - r * 0.95, cx + r * 0.2, cy + r * 0.2], fill=(255, 252, 244))
    for _ in range(7):
        a = rng.uniform(0, np.pi * 2)
        pts = [(cx + np.cos(a) * r * 0.95, cy + np.sin(a) * r * 0.95)]
        for t in (0.75, 0.55):
            pts.append((cx + np.cos(a + rng.uniform(-0.25, 0.25)) * r * t, cy + np.sin(a + rng.uniform(-0.25, 0.25)) * r * t))
        d.line(pts, fill=(210, 30, 50), width=max(K // 2, 1))
    px, py = cx + look[0] * r * 0.5, cy + look[1] * r * 0.5
    d.ellipse([px - r * 0.46, py - r * 0.46, px + r * 0.46, py + r * 0.46], fill=(40, 180, 40))
    d.ellipse([px - r * 0.22, py - r * 0.22, px + r * 0.22, py + r * 0.22], fill=(8, 6, 10))
    d.ellipse([px - r * 0.38, py - r * 0.38, px - r * 0.12, py - r * 0.12], fill=(255, 255, 255))


def veins(img, x0, y0, x1, y1, seed, branches=3, color=(200, 24, 44)):
    rng = np.random.default_rng(seed)
    d = ImageDraw.Draw(img)
    pts = [(x0 + (x1 - x0) * t / 10 + rng.uniform(-1, 1) * K * 1.2, y0 + (y1 - y0) * t / 10 + rng.uniform(-1, 1) * K * 1.2) for t in range(11)]
    d.line(pts, fill=color, width=K, joint="curve")
    for _ in range(branches):
        i = rng.integers(2, 9)
        bx, by = pts[i]
        ex, ey = bx + rng.uniform(-1, 1) * K * 6, by + rng.uniform(-1, 1) * K * 6
        d.line([(bx, by), ((bx + ex) / 2 + rng.uniform(-1, 1) * K, (by + ey) / 2), (ex, ey)], fill=color, width=max(K // 2, 1))
