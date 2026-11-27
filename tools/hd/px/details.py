"""Эффекты на готовых пиксельных кадрах героя (uint8 RGBA, F x F): дым, тление, клубы выдоха. Всё считается по фазе 0..1, поэтому петля бесшовная."""
import math

import numpy as np

SMOKE = (206, 200, 192)
EMBER = ((150, 36, 18), (236, 96, 26), (255, 176, 66), (255, 236, 160))


def put(frame, x, y, color, alpha=255):
    h, w = frame.shape[:2]
    xi, yi = int(math.floor(x)), int(math.floor(y))
    if 0 <= xi < w and 0 <= yi < h and alpha >= frame[yi, xi, 3]:
        frame[yi, xi, :3] = color
        frame[yi, xi, 3] = alpha


def disc(frame, x, y, r, color, fade):
    top = int(math.floor(r)) + 1
    for dy in range(-top, top + 1):
        for dx in range(-top, top + 1):
            if dx * dx + dy * dy > r * r + 0.3:
                continue
            gx, gy = int(math.floor(x)) + dx, int(math.floor(y)) + dy
            if fade < 0.18 and (gx + gy) % 2:
                continue
            if fade < 0.4 and (gx * 3 + gy * 5) % 4 == 0:
                continue
            shade = 0.55 + 0.45 * fade
            put(frame, gx, gy, tuple(int(c * shade) for c in color), 225)


def smoke(frame, x, y, phase, count=16, rise=22.0, drift=-5.0, grow=3.6, seed=1, power=1.0):
    rng = np.random.default_rng(seed)
    jitter = rng.random(count)
    for k in range(count):
        age = (phase + k / count) % 1.0
        px = x + drift * age + math.sin((age * 1.6 + jitter[k]) * math.tau) * 2.6 * age
        py = y - rise * age * power
        disc(frame, px, py, 1.1 + grow * age, SMOKE, 1.0 - age)


def ember(frame, x, y, phase, power=1.0, radius=1):
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau * 2.0)
    level = min(3, int((0.35 + 0.65 * pulse) * power * 3.2))
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            edge = abs(dx) + abs(dy)
            tone = max(0, level - edge)
            put(frame, x + dx, y + dy, EMBER[tone], 255 if edge <= radius else 200)
    if power > 1.2:
        put(frame, x - radius - 1, y, EMBER[1], 150)
        put(frame, x, y - radius - 1, EMBER[1], 150)


def puff(frame, x, y, t, count=14, spread=20.0, up=12.0, seed=3, color=SMOKE):
    if t <= 0.0 or t >= 1.0:
        return
    rng = np.random.default_rng(seed)
    angles = rng.random(count) * 1.7 - 1.45
    dist = 0.55 + rng.random(count) * 0.45
    for k in range(count):
        px = x + math.cos(angles[k]) * spread * dist[k] * t * -1.0
        py = y + math.sin(angles[k]) * spread * 0.55 * dist[k] * t - up * t
        disc(frame, px, py, 1.6 + 4.6 * t, color, 1.0 - t * 0.9)


def flies(frame, x, y, phase, count=3, radius=9.0, seed=5):
    rng = np.random.default_rng(seed)
    for k in range(count):
        mult = 1 + int(rng.integers(0, 3))
        a = (phase * mult + k / count + float(rng.random())) * math.tau
        r = radius * (0.6 + 0.4 * float(rng.random()))
        px = x + math.cos(a) * r
        py = y + math.sin(a * 2.0) * r * 0.45
        for ddx in (0, 1):
            for ddy in (0, 1):
                put(frame, px + ddx, py + ddy, (18, 14, 12), 255)
        put(frame, px - 1, py - 1, (190, 190, 200), 200)
        put(frame, px + 2, py - 1, (190, 190, 200), 200)


def drip(frame, x, y, phase, color=(120, 220, 40), fall=14.0, count=2, seed=7):
    rng = np.random.default_rng(seed)
    for k in range(count):
        age = (phase + k / count + float(rng.random()) * 0.3) % 1.0
        dy = fall * age * age
        stretch = 2 if age > 0.35 else 1
        for s in range(stretch + 1):
            for wx in (0, 1):
                put(frame, x + k * 3 - count + wx, y + dy + s, color, 255 if age < 0.85 else 140)


def glow(frame, x, y, phase, color=(255, 70, 40), radius=2, rate=1.0):
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau * rate)
    for dx in range(-radius - 1, radius + 2):
        for dy in range(-radius - 1, radius + 2):
            d = math.hypot(dx, dy)
            if d > radius + 0.6:
                continue
            k = max(0.0, 1.0 - d / (radius + 0.8)) * (0.45 + 0.55 * pulse)
            if k < 0.25:
                continue
            tone = tuple(int(min(255, c * (0.55 + 0.6 * k))) for c in color)
            put(frame, x + dx, y + dy, tone, int(120 + 135 * k))


def sparkle(frame, x, y, phase, color=(255, 240, 200), rate=2.0):
    k = 0.5 + 0.5 * math.sin(phase * math.tau * rate)
    if k < 0.7:
        return
    put(frame, x, y, color, 255)
    put(frame, x - 1, y, color, 180)
    put(frame, x + 1, y, color, 180)
    put(frame, x, y - 1, color, 180)
    put(frame, x, y + 1, color, 180)
