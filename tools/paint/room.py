import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W = 3840
H = 1080
WALL_H = 760
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "hd", "ui", "room.png")
PREV_DIR = os.path.join(os.path.dirname(__file__), "..", "_preview", "room")
rng = np.random.default_rng(20261128)


def value_noise(h, w, scales, weights):
    out = np.zeros((h, w), np.float32)
    for s, wt in zip(scales, weights):
        small = rng.random((h // s + 2, w // s + 2)).astype(np.float32)
        im = Image.fromarray((small * 255).astype(np.uint8)).resize((w + s * 2, h + s * 2), Image.BICUBIC)
        out += np.asarray(im, np.float32)[:h, :w] / 255.0 * wt
    return out / sum(weights)


def blur(mask, radius):
    im = Image.fromarray((np.clip(mask, 0.0, 1.0) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im, np.float32) / 255.0


def paint(img, mask, color, alpha=1.0):
    a = np.clip(mask, 0.0, 1.0)[..., None] * alpha
    img[:] = img * (1.0 - a) + np.array(color, np.float32)[None, None, :] * a


yy, xx = np.mgrid[0:H, 0:W]

img = np.zeros((H, W, 3), np.float32)

wall = yy < WALL_H
floor = ~wall

img[wall] = np.array([58, 66, 32], np.float32)
img[floor] = np.array([46, 34, 22], np.float32)

stripe = ((xx // 46) % 2 == 0).astype(np.float32)
paint(img, stripe * wall.astype(np.float32), (52, 60, 28), 0.5)

grime = value_noise(H, W, (6, 18, 60), (0.4, 0.3, 0.3))
paint(img, grime * wall.astype(np.float32), (18, 24, 10), 0.55)
paint(img, grime * floor.astype(np.float32), (12, 8, 4), 0.5)

mold = blur((value_noise(H, W, (10, 30), (0.5, 0.5)) > 0.62).astype(np.float32), 14.0)
paint(img, mold * wall.astype(np.float32), (30, 40, 14), 0.8)
mold_floor = blur((value_noise(H, W, (14, 40), (0.5, 0.5)) > 0.66).astype(np.float32), 12.0)
paint(img, mold_floor * floor.astype(np.float32), (16, 20, 10), 0.8)

stain = np.zeros((H, W), np.float32)
for x in range(0, W, 14):
    if rng.random() >= 0.12:
        continue
    ln = int(rng.uniform(120, 420))
    y0 = int(rng.uniform(0, max(WALL_H - ln, 1)))
    stain[y0:y0 + ln, x:x + int(rng.uniform(2, 5))] = 1.0
stain = blur(stain, 3.0)
paint(img, stain * wall.astype(np.float32), (24, 28, 12), 0.7)

crack_img = Image.new("L", (W, H), 0)
cd = ImageDraw.Draw(crack_img)
for _ in range(22):
    x = float(rng.uniform(60, W - 60))
    y = float(rng.uniform(20, WALL_H - 40))
    pts = [(x, y)]
    for _ in range(int(rng.uniform(4, 9))):
        x += rng.uniform(-28, 28)
        y += rng.uniform(8, 30)
        pts.append((x, min(y, WALL_H - 2)))
    cd.line(pts, fill=255, width=int(rng.uniform(1, 3)))
crack = np.asarray(crack_img, np.float32) / 255.0
paint(img, crack, (14, 16, 8), 0.9)

seam = (np.abs(yy - WALL_H) < 3).astype(np.float32)
paint(img, seam, (20, 14, 8), 0.9)

plank_sep = ((yy - WALL_H) % 54 == 0).astype(np.float32)
paint(img, plank_sep * floor.astype(np.float32), (16, 10, 5), 0.85)

grain = value_noise(H, W, (3, 9), (0.5, 0.5))
paint(img, grain * floor.astype(np.float32), (58, 44, 28), 0.25)

for nx in range(24, W, 110):
    for ny in range(WALL_H + 8, H, 54):
        if rng.random() < 0.4:
            continue
        img[ny:ny + 3, nx:nx + 3] = np.array([10, 8, 6], np.float32)

rot = blur((value_noise(H, W, (12, 36), (0.5, 0.5)) > 0.72).astype(np.float32), 10.0)
paint(img, rot * floor.astype(np.float32), (14, 26, 10), 0.75)

win_x0, win_y0, win_x1, win_y1 = 180, 150, 520, 470
win_frame = ((xx >= win_x0) & (xx < win_x1) & (yy >= win_y0) & (yy < win_y1)).astype(np.float32)
win_inner = ((xx >= win_x0 + 22) & (xx < win_x1 - 22) & (yy >= win_y0 + 22) & (yy < win_y1 - 22)).astype(np.float32)
paint(img, win_frame * wall.astype(np.float32), (26, 20, 14), 1.0)
paint(img, win_inner, (10, 16, 26), 1.0)

win_mid_x = (win_x0 + win_x1) // 2
win_mid_y = (win_y0 + win_y1) // 2
mull_x = ((xx >= win_mid_x - 5) & (xx < win_mid_x + 5) & (yy >= win_y0 + 22) & (yy < win_y1 - 22)).astype(np.float32)
mull_y = ((yy >= win_mid_y - 5) & (yy < win_mid_y + 5) & (xx >= win_x0 + 22) & (xx < win_x1 - 22)).astype(np.float32)
paint(img, mull_x, (26, 20, 14), 1.0)
paint(img, mull_y, (26, 20, 14), 1.0)

rain_img = Image.new("L", (W, H), 0)
rd = ImageDraw.Draw(rain_img)
for _ in range(240):
    x = float(rng.uniform(win_x0 + 26, win_x1 - 26))
    y = float(rng.uniform(win_y0 + 26, win_y1 - 26))
    ln = rng.uniform(8, 26)
    rd.line([(x, y), (x - ln * 0.25, y + ln)], fill=int(rng.uniform(90, 160)), width=1)
rain = np.asarray(rain_img, np.float32) / 255.0
paint(img, rain, (60, 90, 120), 0.5)

bulb_x, bulb_y = 3300, 300
wire_img = Image.new("L", (W, H), 0)
wd = ImageDraw.Draw(wire_img)
wd.line([(bulb_x, 0), (bulb_x + 40, 120), (bulb_x - 20, 240), (bulb_x, bulb_y)], fill=255, width=4)
wire = np.asarray(wire_img, np.float32) / 255.0
paint(img, wire, (8, 8, 8), 1.0)

glow = np.sqrt((xx - bulb_x) ** 2 + (yy - bulb_y) ** 2)
glow = np.clip(1.0 - glow / 420.0, 0.0, 1.0) ** 2
paint(img, glow, (255, 214, 120), 0.5)
bulb_disc = ((xx - bulb_x) ** 2 + (yy - bulb_y) ** 2 < 24 ** 2).astype(np.float32)
paint(img, bulb_disc, (255, 236, 170), 1.0)

vig = np.clip((np.hypot(xx - W / 2, yy - H / 2) / (W / 2)) ** 1.6, 0.0, 1.0)
paint(img, vig, (0, 0, 0), 0.5)

trash_cols = [(120, 130, 60), (70, 50, 30), (150, 60, 80), (40, 60, 60), (90, 90, 90)]
for _ in range(90):
    tx = float(rng.uniform(40, W - 40))
    ty = float(rng.uniform(WALL_H + 20, H - 20))
    r = rng.uniform(4, 12)
    col = trash_cols[int(rng.integers(0, len(trash_cols)))]
    y0 = int(ty - r)
    y1 = int(ty + r)
    x0 = int(tx - r)
    x1 = int(tx + r)
    disc = ((xx[y0:y1, x0:x1] - tx) ** 2 + (yy[y0:y1, x0:x1] - ty) ** 2 < r ** 2).astype(np.float32)
    paint(img[y0:y1, x0:x1], disc, col, 0.9)

img = np.clip(img, 0, 255).astype(np.uint8)
out_img = Image.fromarray(img, "RGB").convert("RGBA")
out_img.save(OUT)

os.makedirs(PREV_DIR, exist_ok=True)
prev = out_img.resize((1280, 360), Image.LANCZOS)
prev.save(os.path.join(PREV_DIR, "room.png"))
print("room.png", out_img.size)
