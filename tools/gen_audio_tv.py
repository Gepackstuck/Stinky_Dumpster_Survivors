"""Звуки телевизора и кассеты для блока Ы4 (tools/_venv/py/bin/python tools/gen_audio_tv.py).
Пишет только свои файлы assets/sfx/tv_*.wav, tape_*.wav, console_grab.wav, остальные звуки не трогает."""
import glob
import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sfx")
rng = np.random.default_rng(2007)
NAMES = [
    "tv_on", "tv_off", "tv_hit", "tv_hit_2", "tv_hit_3", "tv_hum",
    "tape_insert", "tape_load", "tape_chew", "tape_eject", "tape_rewind", "tape_stop",
    "tape_rattle", "tape_rattle_2", "tape_rattle_3", "console_grab", "room_step", "room_sit",
]


def n_of(sec):
    return max(int(round(sec * SR)), 1)


def tt(n):
    return np.arange(n) / SR


def noise(sec):
    return rng.uniform(-1, 1, n_of(sec))


def pow2(n):
    return 1 << int(np.ceil(np.log2(max(n, 2))))


def filt(x, lo=None, hi=None, order=2):
    n = len(x)
    m = pow2(2 * n)
    f = np.fft.rfftfreq(m, 1 / SR)
    h = np.ones_like(f)
    if hi:
        h *= 1 / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        h *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(np.fft.rfft(x, m) * h, m)[:n]


def expenv(n, tau, attack=0.002):
    x = tt(n)
    return np.minimum(x / max(attack, 1e-6), 1.0) * np.exp(-x / max(tau, 1e-6))


def glide(sec, f0, f1, tau=None, curve=1.0):
    n = n_of(sec)
    x = tt(n)
    if tau is None:
        f = f0 + (f1 - f0) * (x / sec) ** curve
    else:
        f = f1 + (f0 - f1) * np.exp(-x / tau)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def square(sec, f):
    return np.sign(np.sin(2 * np.pi * f * tt(n_of(sec))))


def tone(sec, f, tau, attack=0.001):
    n = n_of(sec)
    return np.sin(2 * np.pi * f * tt(n)) * expenv(n, tau, attack)


def mix(*parts, length=None):
    n = max(len(p) for p in parts) if length is None else length
    out = np.zeros(n)
    for p in parts:
        e = min(len(p), n)
        out[:e] += p[:e]
    return out


def stack(parts, length):
    out = np.zeros(n_of(length))
    for t0, x in parts:
        s = n_of(t0)
        e = min(s + len(x), len(out))
        if e > s:
            out[s:e] += x[:e - s]
    return out


def tick(sec=0.02, lo=2000, hi=9000, tau=0.003, attack=0.0002):
    n = n_of(sec)
    return filt(noise(sec), lo=lo, hi=hi) * expenv(n, tau, attack)


def thump(sec=0.1, f0=150, f1=55, tau=0.05, attack=0.0006):
    n = n_of(sec)
    return glide(sec, f0, f1, tau=tau * 0.35) * expenv(n, tau, attack)


def crackle(sec, density=40, lo=1500, hi=9000, gain=0.4, tau=0.002):
    n = n_of(sec)
    out = np.zeros(n)
    for _ in range(max(int(density * sec), 1)):
        s = tick(0.006, lo, hi, tau)
        p = int(rng.integers(0, max(n - len(s), 1)))
        out[p:p + len(s)] += s[:n - p] * rng.uniform(0.3, 1.0) * gain
    return out


def clack(sec=0.05, res=(520, 900), tau=0.018, hit=1.0):
    n = n_of(sec)
    x = tt(n)
    body = np.zeros(n)
    for i, f in enumerate(res):
        body += np.sin(2 * np.pi * f * x) * np.exp(-x / (tau * (1 + 0.6 * i))) / (1 + i)
    return body * hit + thump(sec, 240, 100, tau) + tick(sec, 1500, 8000, tau * 0.3) * 0.6


def prepare(x, peak, loop):
    x = np.asarray(x, dtype=np.float64)
    x = x - x.mean()
    m = np.abs(x).max()
    if m > 0:
        x = x / m * peak
    if not loop:
        k = min(n_of(0.003), len(x) // 4)
        if k > 0:
            x[:k] *= np.linspace(0.0, 1.0, k)
            x[-k:] *= np.linspace(1.0, 0.0, k)
    return x


def write(name, x):
    pcm = (np.clip(x, -1.0, 1.0) * 32767).astype(np.int16)
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def save(name, x, peak=0.8, loop=False):
    y = prepare(x, peak, loop)
    write(name, y)
    rms = float(np.sqrt(np.mean(y ** 2)))
    seam = float(abs(y[-1] - y[0]))
    print("%-14s %5.2f s  peak %.3f  rms %.3f  seam %.5f" % (name, len(y) / SR, float(np.abs(y).max()), rms, seam))
    return y


def tv_on():
    d = 0.9
    n = n_of(d)
    x = tt(n)
    relay = mix(thump(0.1, 130, 45, 0.03), tick(0.05, 1000, 9000, 0.006))
    f = 600 + (9000 - 600) * (1 - np.exp(-x / 0.2))
    ph = 2 * np.pi * np.cumsum(f) / SR
    squeal = (np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * expenv(n, 0.32, 0.02)
    snow = filt(noise(0.8), lo=1200, hi=7000) * expenv(n_of(0.8), 0.4, 0.01)
    discharge = crackle(0.22, 60, 1800, 9000, 0.5) * expenv(n_of(0.22), 0.06, 0.001)
    c1 = tick(0.03, 900, 7000, 0.006)
    c2 = tick(0.03, 800, 8000, 0.007)
    out = stack([(0.0, relay), (0.0, squeal * 0.5), (0.02, discharge), (0.0, snow * 0.45), (0.30, c1 * 0.9), (0.45, c2 * 0.9)], d)
    save("tv_on", out, 0.82)


def tv_off():
    d = 0.7
    n = n_of(d)
    x = tt(n)
    f = 300 + (9000 - 300) * np.exp(-x / 0.18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    fall = (np.sin(ph) + 0.2 * np.sin(2 * ph)) * expenv(n, 0.26, 0.004)
    down = thump(0.22, 120, 30, 0.07)
    beep = tone(0.14, 1150, 0.02, 0.002)
    out = stack([(0.0, fall * 0.75), (0.08, down), (0.30, beep * 0.5)], d)
    save("tv_off", out, 0.8)


def tv_hit(k):
    d = 0.16 + 0.02 * k
    n = n_of(d)
    x = tt(n)
    am = 0.3 + 0.7 * np.sign(np.sin(2 * np.pi * (60 + 15 * k) * x))
    nz = filt(noise(d), lo=800 + 250 * k, hi=6000) * am
    buzz = filt(square(d, 120 + 35 * k), hi=4000) * 0.35
    body = (nz * 0.8 + buzz) * expenv(n, 0.05, 0.0008)
    out = body + tick(d, 1500, 9000, 0.012) * 0.6
    save("tv_hit" if k == 0 else "tv_hit_%d" % (k + 1), out, 0.85)


def tv_hum():
    d = 4.0
    n = n_of(d)
    extra = n_of(0.5)
    m = n + extra
    x = tt(m)
    hum = np.zeros(m)
    for f, a in ((50, 1.0), (100, 0.42), (150, 0.22), (200, 0.09)):
        hum += a * np.sin(2 * np.pi * f * x + rng.uniform(0.0, 2 * np.pi))
    static = filt(noise(m / SR), lo=250, hi=2600) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * x))
    y = hum + static * 0.05
    y = y + stack([(0.7, tick(0.03, 1500, 7000, 0.004)), (1.9, crackle(0.05, 30, 2000, 8000, 0.5)), (3.05, tick(0.02, 1000, 6000, 0.003))], m / SR)
    loop_fade = n_of(0.05)
    out = y[:n].copy()
    w = np.linspace(0.0, 1.0, loop_fade)
    out[:loop_fade] = y[n:n + loop_fade] * (1 - w) + y[:loop_fade] * w
    save("tv_hum", out, 0.35, loop=True)


def tape_insert():
    d = 0.55
    slide_n = n_of(0.32)
    slide = filt(noise(0.32), lo=1000, hi=3000) * np.sin(np.pi * np.arange(slide_n) / slide_n) ** 1.3
    clunk = mix(thump(0.14, 130, 50, 0.04), tick(0.06, 700, 6000, 0.008))
    m_n = n_of(0.17)
    mx = tt(m_n)
    mf = 90 + 90 * (mx / 0.17) ** 1.5
    mph = 2 * np.pi * np.cumsum(mf) / SR
    motor = (np.sin(mph) + 0.35 * np.sin(2 * mph)) * expenv(m_n, 0.5, 0.02)
    out = stack([(0.0, slide * 0.55), (0.30, clunk), (0.38, motor * 0.6)], d)
    save("tape_insert", out, 0.8)


def tape_load():
    d = 1.0
    n = n_of(d)
    x = tt(n)
    wob = 1 + 0.02 * np.sin(2 * np.pi * 4.5 * x) + 0.012 * np.sin(2 * np.pi * 11.0 * x)
    ph = 2 * np.pi * np.cumsum(120 * wob) / SR
    hum = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.18 * np.sin(3 * ph)) * np.minimum(x / 0.06, 1.0) * (1 - 0.25 * np.clip((x - 0.85) / 0.15, 0, 1))
    ticks = np.zeros(n)
    t0 = 0.02
    while t0 < 0.8:
        s = tick(0.012, 2500, 8000, 0.002)
        p = n_of(t0)
        e = min(p + len(s), n)
        ticks[p:e] += s[:e - p] * (0.6 - 0.45 * (t0 / 0.8))
        t0 += (1 / 27.0) * rng.uniform(0.85, 1.15)
    stop = mix(tick(0.05, 800, 7000, 0.006), thump(0.08, 150, 60, 0.03))
    out = stack([(0.0, hum * 0.5), (0.0, ticks * 0.5), (0.92, stop)], d)
    save("tape_load", out, 0.8)


def tape_chew():
    d = 1.4
    n = n_of(d)
    x = tt(n)
    saw_mod = 0.5 + 0.5 * (2 * ((x * 16) % 1.0) - 1)
    grind = filt(noise(d), lo=600, hi=4200) * saw_mod * np.minimum(x / 0.03, 1.0) * np.clip((1.1 - x) / 0.2, 0, 1) * 0.5
    wet = np.zeros(n)
    for t0 in (0.22, 0.55, 0.9):
        wd = 0.2
        wn = n_of(wd)
        s = glide(wd, 320, 90, tau=0.05) * 0.5 + filt(noise(wd), lo=150, hi=900) * expenv(wn, 0.08, 0.01) * 0.6
        p = n_of(t0)
        e = min(p + wn, n)
        wet[p:e] += s[:e - p]
    mf = 40 + 120 * np.exp(-x / 0.6)
    mph = 2 * np.pi * np.cumsum(mf) / SR
    motor = (np.sin(mph) + 0.4 * np.sin(2 * mph)) * 0.35 * (1 - 0.3 * np.clip((x - 1.2) / 0.2, 0, 1))
    tear = crackle(0.14, 90, 1200, 9000, 0.9) * expenv(n_of(0.14), 0.03, 0.0005)
    out = stack([(0.0, grind), (0.0, wet * 0.7), (0.0, motor), (1.22, tear)], d)
    save("tape_chew", out, 0.85)


def tape_eject():
    d = 0.6
    spring = mix(tick(0.04, 900, 8000, 0.006), thump(0.1, 180, 70, 0.03))
    ring = clack(0.12, (1350, 2150), 0.03) * 0.5
    slide_n = n_of(0.25)
    slide = filt(noise(0.25), lo=1000, hi=3200) * np.sin(np.pi * np.arange(slide_n) / slide_n) ** 1.2
    stop = mix(thump(0.12, 100, 45, 0.05), tick(0.05, 500, 4000, 0.01))
    out = stack([(0.0, spring), (0.01, ring), (0.12, slide * 0.5), (0.45, stop * 0.8)], d)
    save("tape_eject", out, 0.8)


def tape_rewind():
    d = 1.6
    n = n_of(d)
    x = tt(n)
    f = 300 + (1800 - 300) * (x / 1.4) ** 0.8
    ph = 2 * np.pi * np.cumsum(f) / SR
    whine = (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph))
    whine = whine * np.minimum(x / 0.08, 1.0) * np.clip((1.45 - x) / 0.15, 0, 1) * 0.5
    ticks = np.zeros(n)
    t0 = 0.05
    while t0 < 1.4:
        s = tick(0.01, 3000, 9000, 0.0015)
        p = n_of(t0)
        e = min(p + len(s), n)
        ticks[p:e] += s[:e - p] * (0.35 + 0.25 * (t0 / 1.4))
        t0 += 1 / 45.0
    brake = glide(0.18, 900, 250, tau=0.06) * expenv(n_of(0.18), 0.07, 0.003) * 0.6
    out = stack([(0.0, whine), (0.0, ticks), (1.38, brake), (1.42, thump(0.15, 90, 40, 0.05) * 0.6)], d)
    save("tape_rewind", out, 0.82)


def tape_stop():
    d = 0.15
    a = clack(0.06, (600, 1150), 0.012)
    b = clack(0.06, (420, 940), 0.014)
    out = stack([(0.0, a), (0.045, b * 0.9)], d)
    save("tape_stop", out, 0.85)


def tape_rattle(k):
    d = 0.25
    base = 420 + 140 * k
    out = np.zeros(n_of(d))
    for i, t0 in enumerate((0.0, 0.07 + 0.008 * k, 0.14 + 0.015 * k)):
        res = (min(base + 45 * i, 860), min(base * 1.2 + 30 * i, 900))
        s = clack(0.07, res, 0.016 + 0.003 * k, hit=1.0 - 0.2 * i)
        p = n_of(t0)
        e = min(p + len(s), len(out))
        out[p:e] += s[:e - p]
    save("tape_rattle" if k == 0 else "tape_rattle_%d" % (k + 1), out, 0.85)


def console_grab():
    d = 0.3
    bump = thump(0.16, 160, 55, 0.05)
    squeak_n = n_of(0.2)
    sx = tt(squeak_n)
    sf = 1500 + 500 * np.sin(2 * np.pi * 7 * sx)
    sph = 2 * np.pi * np.cumsum(sf) / SR
    squeak = (np.sin(sph) + 0.3 * np.sin(2 * sph)) * np.sin(np.pi * sx / 0.2) ** 1.5 * 0.25
    grab = filt(noise(0.1), lo=800, hi=4000) * expenv(n_of(0.1), 0.03, 0.002) * 0.4
    out = stack([(0.0, bump), (0.0, grab), (0.06, squeak)], d)
    save("console_grab", out, 0.8)


def room_step():
    d = 0.3
    heel = thump(0.14, 110, 48, 0.035)
    grit = filt(noise(0.16), lo=300, hi=2600) * expenv(n_of(0.16), 0.03, 0.004)
    board = glide(0.18, 210, 150) * expenv(n_of(0.18), 0.05, 0.02)
    save("room_step", stack([(0.0, heel), (0.015, grit * 0.35), (0.06, board * 0.18)], d), 0.7)


def room_sit():
    d = 0.8
    drop = thump(0.3, 90, 32, 0.09)
    cloth = filt(noise(0.35), lo=200, hi=1500) * expenv(n_of(0.35), 0.09, 0.02)
    spring = glide(0.5, 520, 300) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt(n_of(0.5)))) * expenv(n_of(0.5), 0.16, 0.01)
    save("room_sit", stack([(0.0, drop), (0.02, cloth * 0.4), (0.1, spring * 0.16)], d), 0.75)


def build():
    tv_on()
    tv_off()
    for k in range(3):
        tv_hit(k)
    tv_hum()
    tape_insert()
    tape_load()
    tape_chew()
    tape_eject()
    tape_rewind()
    tape_stop()
    for k in range(3):
        tape_rattle(k)
    console_grab()
    room_step()
    room_sit()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build()
    made = [os.path.join(OUT, name + ".wav") for name in NAMES]
    missing = [p for p in made if not os.path.exists(p)]
    print("сделано:", len(made) - len(missing), "из", len(NAMES), "  всего wav в assets/sfx:", len(glob.glob(os.path.join(OUT, "*.wav"))))
    if missing:
        print("не хватает:", missing)
