"""Разбор записи jitter_probe: сдвиг фона между кадрами (фазовая корреляция) и ровность скорости.
python tools/smoke/jitter_probe.py <папка> -> строка метрик: std сдвига по x, y (px экрана), CV скорости на кадр, CV скорости с поправкой на время кадра."""
import csv
import glob
import os
import sys

import numpy as np
from PIL import Image


def gray(p):
    a = np.asarray(Image.open(p).convert("L"), dtype=np.float32)
    h, w = a.shape
    a = a - a.mean()
    a[h // 2 - 70:h // 2 + 70, w // 2 - 60:w // 2 + 60] = 0.0   # герой стоит на месте - его маскируем, считаем только фон
    k = np.fft.fftshift(np.fft.fft2(a))
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(yy - h / 2, xx - w / 2)
    k *= (r > 6) & (r < 60)   # полоса частот: без виньетки и без зерна
    return np.fft.ifft2(np.fft.ifftshift(k)).real.astype(np.float32)


def shift(a, b):
    h, w = a.shape
    win = np.outer(np.hanning(h), np.hanning(w))
    fa, fb = np.fft.fft2(a * win), np.fft.fft2(b * win)
    r = fa * np.conj(fb)
    r /= np.abs(r) + 1e-9
    c = np.fft.ifft2(r).real
    c = np.fft.fftshift(c)
    cy, cx = h // 2, w // 2
    sub = c[cy - 12:cy + 13, cx - 12:cx + 13]
    y, x = np.unravel_index(np.argmax(sub), sub.shape)
    y = min(max(y, 1), sub.shape[0] - 2)
    x = min(max(x, 1), sub.shape[1] - 2)

    def para(m, c, p):
        den = m - 2 * c + p
        return 0.0 if abs(den) < 1e-12 else 0.5 * (m - p) / den

    fx = x + para(sub[y, x - 1], sub[y, x], sub[y, x + 1])
    fy = y + para(sub[y - 1, x], sub[y, x], sub[y + 1, x])
    return float(fx - 12), float(fy - 12)
    y, x = np.unravel_index(np.argmax(c), c.shape)
    def sub(v, n, arr_idx):
        return v if v < n // 2 else v - n
    dy, dx = sub(y, h, 0), sub(x, w, 1)
    return float(dx), float(dy)


def main(folder):
    rows = list(csv.reader(open(os.path.join(folder, "times.csv"))))
    t = np.array([float(r[1]) for r in rows]) / 1e6
    files = sorted(glob.glob(os.path.join(folder, "f_*.png")))
    frames = [gray(f) for f in files]
    d = []
    for a, b in zip(frames[:-1], frames[1:]):
        d.append(shift(a[:, :], b[:, :]))
    d = np.array(d)
    dt = np.diff(t)
    speed = np.hypot(d[:, 0], d[:, 1])
    ok = dt > 0
    print("кадров", len(d), "средний dt %.2f мс" % (dt.mean() * 1000), "fps %.0f" % (1 / dt.mean()))
    print("сдвиг на кадр: dx %.2f±%.2f dy %.2f±%.2f px" % (d[:, 0].mean(), d[:, 0].std(), d[:, 1].mean(), d[:, 1].std()))
    print("CV скорости на кадр %.3f" % (speed.std() / max(speed.mean(), 1e-6)))
    v = speed[ok] / dt[ok]
    print("CV скорости по времени %.3f" % (v.std() / max(v.mean(), 1e-6)))
    print("нулевых сдвигов: %d из %d" % ((speed < 0.5).sum(), len(speed)))
    tt = (t[1:] - t[0])
    for axis, name in ((0, "x"), (1, "y")):
        pos = np.cumsum(d[:, axis])
        a, b = np.polyfit(tt, pos, 1)
        res = pos - (a * tt + b)
        print("траектория %s: скорость %.1f px/с, отклонение от прямой: std %.2f px, макс %.2f px" % (name, a, res.std(), np.abs(res).max()))


main(sys.argv[1])
