"""Лист «один персонаж с трёх сторон» (FLUX) -> три отдельные картинки. Фигуры ищутся по просветам фона между ними.
split(path) -> [PIL.Image слева направо]. Порядок видов (фас/бок/спина) на листе модель выбирает сама - его задают вручную после просмотра."""
import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.morphology import convex_hull_image


def split(path, n=3, pick=None):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(float)
    edge = np.concatenate([a[:8].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(edge, 0)
    fg = np.abs(a - bg).sum(2) > 60
    col = fg[: int(a.shape[0] * 0.93)].sum(0)                       # без нижней полосы: там тени под ногами сливают фигуры
    thr = max(2, int(0.01 * a.shape[0]))
    busy = col > thr
    runs, start = [], None                                           # отрезки с фигурами
    for x, b in enumerate(busy):
        if b and start is None:
            start = x
        if not b and start is not None:
            runs.append([start, x]); start = None
    if start is not None:
        runs.append([start, len(busy)])
    runs = [r for r in runs if r[1] - r[0] > 0.07 * a.shape[1]]      # мухи и брызги - не фигуры
    tall = []
    for r in runs:
        rows = np.where(fg[:, r[0]:r[1]].sum(1) > 2)[0]
        tall.append(int(rows.max() - rows.min()) if len(rows) else 0)
    if tall:
        top = max(tall)
        runs = [r for r, t in zip(runs, tall) if t >= 0.6 * top]
    if pick is not None:
        runs = [list(i) if isinstance(i, (tuple, list)) else runs[i] for i in pick]
    elif len(runs) > n and len(runs) <= n + 1 and False:
        runs = runs[:n]
    while len(runs) > n:                                             # лишние просветы внутри фигуры: склеиваем самый узкий
        gaps = [runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1)]
        i = int(np.argmin(gaps)); runs[i][1] = runs[i + 1][1]; del runs[i + 1]
    if len(runs) < n:                                                # фигуры слиплись: режем поровну
        w = a.shape[1] // n
        runs = [[i * w, (i + 1) * w] for i in range(n)]
    out = []
    for i, (x0, x1) in enumerate(runs):
        l = (runs[i - 1][1] + x0) // 2 if i > 0 else 0
        r = (x1 + runs[i + 1][0]) // 2 if i < len(runs) - 1 else a.shape[1]
        if pick is not None:
            l, r = x0, x1
        side = max(r - l, a.shape[0])
        cell = Image.new("RGB", (side, side), tuple(int(v) for v in bg))
        cell.paste(im.crop((l, 0, r, a.shape[0])), ((side - (r - l)) // 2, (side - a.shape[0]) // 2))
        out.append(strip_shadow(cell, bg))
    return out


def strip_shadow(cell, bg):
    a = np.asarray(cell.convert("RGB")).astype(int)
    h, w = a.shape[:2]
    lum = a.mean(2)
    chroma = a.max(2) - a.min(2)
    bg_lum = float(np.mean(bg))
    is_bg = np.abs(a - np.asarray(bg)).sum(2) <= 36
    band = np.zeros((h, w), bool)
    band[int(h * 0.74):] = True
    shade = (chroma < 16) & (lum >= 55) & (lum < bg_lum - 6) & band
    body = ~is_bg & ~shade & band
    body = ndimage.binary_opening(body, iterations=3)
    lab, n = ndimage.label(body)
    keep = np.zeros((h, w), bool)
    for i in range(1, n + 1):
        comp = lab == i
        if comp.sum() > 0.0006 * h * w:
            keep |= ndimage.binary_dilation(convex_hull_image(comp), iterations=max(3, int(h * 0.008)))
    drop = ndimage.binary_dilation(shade & ~keep, iterations=2) & (chroma < 20) & (lum < bg_lum + 4) & (lum >= 40) & band & ~keep
    a[drop] = np.asarray(bg, dtype=int)
    return Image.fromarray(a.astype(np.uint8))


if __name__ == "__main__":
    import sys
    for i, c in enumerate(split(sys.argv[1])):
        c.save(sys.argv[1].replace(".png", "_v%d.png" % i))
        print(c.size)
