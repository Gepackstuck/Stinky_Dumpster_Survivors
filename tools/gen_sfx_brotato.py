"""Звуки игры заново, в духе Brotato: короткие, сухие, плотные; без музыкальных «нот убийства», пердежа и шёпота. Музыка (assets/music) не трогается.
python3 tools/gen_sfx_brotato.py  -> assets/sfx/*.wav (старые удаляются)"""
import glob
import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "sfx")
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(SR * sec)) / SR


def env(n, attack=0.002, decay=0.1, curve=3.0):
    x = np.arange(n) / SR
    a = np.minimum(x / max(attack, 1e-4), 1.0)
    return a * np.exp(-curve * x / max(decay, 1e-3))


def lp(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    out = np.zeros_like(x)
    s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s
        out[i] = s
    return out


def hp(x, cutoff):
    return x - lp(x, cutoff)


def noise(sec):
    return rng.uniform(-1, 1, int(SR * sec))


def glide(sec, f0, f1, curve=1.0):
    x = t(sec)
    f = f0 + (f1 - f0) * (x / sec) ** curve
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def square(sec, f0, f1=None, duty=0.5):
    f1 = f0 if f1 is None else f1
    x = t(sec)
    f = f0 + (f1 - f0) * (x / sec)
    ph = (np.cumsum(f) / SR) % 1.0
    return np.where(ph < duty, 1.0, -1.0)


def saw(sec, f0, f1=None):
    f1 = f0 if f1 is None else f1
    x = t(sec)
    f = f0 + (f1 - f0) * (x / sec)
    ph = (np.cumsum(f) / SR) % 1.0
    return 2 * ph - 1


def tone(sec, f, decay=0.12, wave_="sine"):
    base = {"sine": glide(sec, f, f), "sq": square(sec, f) * 0.6, "saw": saw(sec, f) * 0.6}[wave_]
    return base * env(len(base), 0.003, decay)


def mix(*parts, length=None):
    n = max(len(p) for p in parts) if length is None else length
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p[:n]
    return out


def late(x, sec):
    return np.concatenate([np.zeros(int(SR * sec)), x])


def delay(x, sec, gain):
    d = int(SR * sec)
    out = np.zeros(len(x) + d)
    out[:len(x)] += x
    out[d:] += x * gain
    return out


def save(name, x, peak=0.9):
    x = np.asarray(x, dtype=np.float64)
    x = x - x.mean()
    m = np.abs(x).max()
    if m > 0:
        x = x / m * peak
    fade = min(int(SR * 0.004), len(x) // 4)
    x[-fade:] *= np.linspace(1, 0, fade)
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def pop(sec=0.14, f0=260, f1=70, nz=0.45, nz_dec=0.03, decay=0.07):
    n = int(SR * sec)
    body = glide(sec, f0, f1, 0.5) * env(n, 0.001, decay)
    click = lp(hp(noise(sec), 400), 5000) * env(n, 0.0005, nz_dec) * nz
    return body + click


def gun(sec=0.16, f0=200, f1=55, crack=0.9, decay=0.07, cut=6000):
    n = int(SR * sec)
    thump = glide(sec, f0, f1, 0.4) * env(n, 0.001, decay)
    snap = lp(hp(noise(sec), 700), cut) * env(n, 0.0003, 0.02) * crack
    return thump + snap


def swoosh(sec=0.16, f0=500, f1=2200, gain=1.0):
    n = int(SR * sec)
    x = noise(sec)
    out = np.zeros(n)
    steps = 6
    for k in range(steps):
        a, b = int(n * k / steps), int(n * (k + 1) / steps)
        f = f0 + (f1 - f0) * k / steps
        out[a:b] = hp(lp(x[a:b], f * 1.6), f * 0.5)
    e = np.sin(np.pi * np.arange(n) / n) ** 1.5
    return out * e * gain


def arp(notes, step=0.07, wave_="sq", decay=0.09):
    out = np.zeros(int(SR * (step * len(notes) + 0.25)))
    for i, f in enumerate(notes):
        s = tone(step + 0.2, f, decay, wave_)
        a = int(SR * step * i)
        out[a:a + len(s)] += s[:len(out) - a]
    return out


C5, E5, G5, C6, E6, G6 = 523.25, 659.25, 783.99, 1046.5, 1318.5, 1568.0


def variants(name, fn, count):
    for k in range(count):
        save(name if k == 0 else "%s_%d" % (name, k + 1), fn(k))



def tick(sec=0.06, cut=3500, dec=0.02):
    n = int(SR * sec)
    return hp(noise(sec), cut) * env(n, 0.0003, dec, 3.0)


def thump(sec=0.2, f0=130, f1=45):
    n = int(SR * sec)
    return glide(sec, f0, f1, 0.5) * env(n, 0.001, sec * 0.5)


def rise(sec=0.3, f0=300, f1=2400, gain=0.7):
    n = int(SR * sec)
    return swoosh(sec, f0, f1, gain) * np.linspace(0.3, 1.0, n)



from scipy.signal import lfilter, butter


def bq(x, kind, f, order=2):
    f = min(max(f, 20.0), SR * 0.45)
    b, a = butter(order, f / (SR / 2), btype=kind)
    return lfilter(b, a, x)


def sweep_lp(x, f0, f1, block=256):
    out = np.zeros_like(x)
    zi = None
    n = len(x)
    for i in range(0, n, block):
        f = f0 * (f1 / f0) ** (i / max(n, 1))
        b, a = butter(2, min(f, SR * 0.45) / (SR / 2))
        if zi is None:
            zi = np.zeros(max(len(a), len(b)) - 1)
        seg, zi = lfilter(b, a, x[i:i + block], zi=zi)
        out[i:i + block] = seg
    return out / (out.std() + 1e-9) * 0.6   # узкая полоса шума тише широкой: выравниваем, чтобы низ не пропадал


def expenv(n, tau, attack=0.0005):
    x = np.arange(n) / SR
    return np.minimum(x / attack, 1.0) * np.exp(-x / tau)


def echo(x, taps):
    out = np.zeros(len(x) + int(SR * max(d for d, g in taps)) + 1)
    out[:len(x)] += x
    for d, g in taps:
        k = int(SR * d)
        out[k:k + len(x)] += bq(x, "low", 2500) * g
    return out


def gunshot(boom=95, crack_tau=0.012, body_tau=0.07, tail=0.35, power=1.0, bright=9000, echo_taps=((0.045, 0.35), (0.11, 0.2))):
    n = int(SR * (0.1 + tail))
    crack = bq(noise(n / SR), "high", 700) * expenv(n, crack_tau, 0.0002) * 0.8
    body = sweep_lp(noise(n / SR), bright, 350) * expenv(n, body_tau, 0.0003) * 1.1
    thud = np.sin(2 * np.pi * np.cumsum(boom * (0.45 + 0.55 * np.exp(-np.arange(n) / SR / 0.05))) / SR) * expenv(n, 0.09, 0.0004) * 0.9
    hiss = sweep_lp(noise(n / SR), 3000, 200) * expenv(n, tail * 0.45, 0.01) * 0.18
    x = (crack + body + thud * power + hiss)
    return echo(x, list(echo_taps)) if echo_taps else x


def boom_sound(sec=1.0, depth=55):
    n = int(SR * sec)
    rumble = sweep_lp(noise(sec), 2500, 60) * expenv(n, sec * 0.35, 0.001) * 1.2
    thud = np.sin(2 * np.pi * np.cumsum(depth * (0.5 + 1.8 * np.exp(-np.arange(n) / SR / 0.12))) / SR) * expenv(n, 0.3, 0.001) * 1.3
    crack = bq(noise(sec), "high", 900) * expenv(n, 0.018, 0.0002) * 0.5
    debris = bq(noise(sec), "high", 2500) * expenv(n, sec * 0.5, 0.02) * (np.random.default_rng(3).random(n) < 0.04) * 1.5
    return rumble + thud + crack * 0.8 + debris


def slap(sec=0.12, low=170, wet=0.6):
    n = int(SR * sec)
    snap = bq(noise(sec), "high", 1200) * expenv(n, 0.01, 0.0002) * 0.9
    body = sweep_lp(noise(sec), 3500, 300) * expenv(n, 0.035, 0.0003)
    thud = np.sin(2 * np.pi * np.cumsum(low * (0.5 + 0.5 * np.exp(-np.arange(n) / SR / 0.03))) / SR) * expenv(n, 0.05, 0.0004) * 1.1
    return snap * wet + body + thud


def metal(freqs, sec=0.5, tau=0.18, hit=0.7):
    n = int(SR * sec)
    out = np.zeros(n)
    for i, f in enumerate(freqs):
        out += np.sin(2 * np.pi * f * np.arange(n) / SR) * expenv(n, tau / (1 + i * 0.4), 0.0003) / (1 + i * 0.5)
    return out + bq(noise(sec), "high", 2000) * expenv(n, 0.01, 0.0002) * hit


def pluck(f, sec=0.4, damp=0.996):
    n = int(SR * sec)
    p = max(int(SR / f), 2)
    buf = np.random.default_rng(int(f)).uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = damp * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out


def build():
    for f in glob.glob(os.path.join(OUT, "*.wav")) + glob.glob(os.path.join(OUT, "*.wav.import")):
        os.remove(f)
    variants("shoot", lambda k: gun(0.14, 220 - k * 25, 60, 0.8, 0.06), 3)
    variants("swing", lambda k: swoosh(0.15 + k * 0.02, 450 + k * 120, 2000 + k * 300), 2)
    def meat(k):
        n = int(SR * 0.11)
        thump = glide(0.11, 190 - k * 25, 70, 0.5) * env(n, 0.001, 0.05)
        wet = lp(hp(noise(0.11), 300), 2200) * env(n, 0.0008, 0.035) * 0.7
        return thump * 1.1 + wet
    variants("hit", meat, 3)
    save("hit_crit", mix(pop(0.12, 340, 100, 0.8, 0.02, 0.06), tone(0.12, 1250, 0.03, "sq") * 0.25))
    def death(k):
        n = int(SR * 0.28)
        squelch = lp(noise(0.28), 1400 - k * 250) * env(n, 0.002, 0.09, 2.5) * (0.6 + 0.4 * np.sin(2 * np.pi * (22 + k * 6) * t(0.28)))
        drop = glide(0.28, 340 - k * 40, 60, 0.6) * env(n, 0.001, 0.14)
        return squelch * 0.9 + drop + hp(noise(0.28), 2500) * env(n, 0.0005, 0.01) * 0.3
    variants("enemy_death", death, 3)
    variants("player_hurt", lambda k: lp(saw(0.2, 230 - k * 30, 95), 1400) * env(int(SR * 0.2), 0.002, 0.1) + noise(0.2) * env(int(SR * 0.2), 0.0005, 0.02) * 0.4, 2)
    variants("pickup", lambda k: mix(sweep_lp(noise(0.09), 1600 - k * 200, 250) * expenv(int(SR * 0.09), 0.03, 0.002) * 0.9, glide(0.09, 330 - k * 30, 170, 0.6) * expenv(int(SR * 0.09), 0.04, 0.001)), 2)
    save("level_up", mix(rise(0.35, 250, 2600, 0.8), late(thump(0.25, 160, 50), 0.28), late(tick(0.15, 2500, 0.06), 0.3)))
    variants("buy", lambda k: mix(thump(0.09, 280 - k * 30, 130), late(sweep_lp(noise(0.14), 2600, 450) * expenv(int(SR * 0.14), 0.05, 0.001) * 0.8, 0.05)), 2)
    save("ui_move", sweep_lp(noise(0.03), 1400, 400) * expenv(int(SR * 0.03), 0.01, 0.001) * 0.9)
    save("ui_select", mix(tick(0.04, 1800, 0.015), late(thump(0.08, 300, 150), 0.02)))
    save("wave_horn", lp(mix(saw(0.5, 196), saw(0.5, 294) * 0.7, saw(0.5, 147) * 0.5), 1800) * np.minimum(np.arange(int(SR * 0.5)) / (SR * 0.06), 1.0) * np.exp(-3.2 * t(0.5)))
    save("dash", swoosh(0.18, 300, 3000, 1.0) + glide(0.18, 160, 420) * 0.15 * env(int(SR * 0.18), 0.01, 0.08))
    n = int(SR * 0.8)
    save("death", lp(saw(0.8, 380, 55), 900) * env(n, 0.004, 0.45, 2.0) + glide(0.8, 90, 30) * env(n, 0.002, 0.5) * 0.7)
    save("win", mix(thump(0.3, 150, 50), late(thump(0.3, 150, 50), 0.22), late(thump(0.5, 140, 40), 0.44), late(rise(0.5, 400, 3000, 0.7), 0.44), late(tick(0.4, 1800, 0.2), 0.44)))
    save("combo", glide(0.3, 600, 1900, 1.5) * env(int(SR * 0.3), 0.005, 0.2) * 0.6 + glide(0.3, 1200, 3800, 1.5) * env(int(SR * 0.3), 0.005, 0.15) * 0.3)
    n = int(SR * 0.6)
    save("explosion", lp(noise(0.6), 900) * env(n, 0.001, 0.25, 3.0) + glide(0.6, 100, 30) * env(n, 0.001, 0.3) * 1.2 + hp(noise(0.6), 2000) * env(n, 0.0005, 0.03) * 0.4)
    n = int(SR * 0.9)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 14 * t(0.9))
    save("boss_roar", lp(saw(0.9, 95, 62), 700) * am * np.sin(np.pi * np.arange(n) / n) ** 0.6)
    save("warn", mix(lp(saw(0.18, 110, 100), 700) * expenv(int(SR * 0.18), 0.09, 0.003), late(lp(saw(0.18, 110, 100), 700) * expenv(int(SR * 0.18), 0.09, 0.003), 0.2)))
    n = int(SR * 0.3)
    save("lightning", hp(noise(0.3), 1500) * env(n, 0.0005, 0.12, 4.0) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 60 * t(0.3)))))
    save("truck_horn", lp(mix(saw(0.45, 330), saw(0.45, 415)), 1500) * np.minimum(np.arange(int(SR * 0.45)) / (SR * 0.02), 1.0) * np.exp(-2.5 * t(0.45)))
    save("roulette_tick", tick(0.025, 3000, 0.01))
    save("roulette_win", mix(rise(0.25, 400, 2800, 0.7), late(tick(0.2, 4000, 0.08), 0.22)))
    save("streak_break", glide(0.25, 520, 140) * env(int(SR * 0.25), 0.002, 0.14) * 0.8)
    save("jackpot", mix(*[late(tick(0.08, 4000 + 400 * (i % 4), 0.03), 0.06 * i) for i in range(10)], rise(0.6, 300, 3000, 0.5)))
    save("item", mix(tick(0.05, 3500, 0.02), late(rise(0.18, 600, 2600, 0.6), 0.04)))
    save("coins", mix(*[late(sweep_lp(noise(0.06), 2200, 400) * expenv(int(SR * 0.06), 0.02, 0.001) * 0.8, 0.055 * i) for i in range(4)]))
    save("splat_pile", pop(0.18, 160, 50, 0.7, 0.06, 0.09))
    save("scratch", hp(noise(0.12), 2500) * env(int(SR * 0.12), 0.002, 0.05))
    save("slip", glide(0.22, 900, 250) * env(int(SR * 0.22), 0.005, 0.12) * 0.7)
    save("pipe", mix(glide(0.25, 180, 90) * env(int(SR * 0.25), 0.003, 0.12), lp(noise(0.25), 800) * env(int(SR * 0.25), 0.002, 0.05) * 0.5))
    n = int(SR)
    buzz = saw(1.0, 190) * 0.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * t(1.0))) + lp(noise(1.0), 1800) * 0.4
    save("flies_loop", lp(buzz, 2500) * 0.6, 0.5)
    def fart(k):
        d = 0.22 + k * 0.1
        n = int(SR * d)
        return lp(saw(d, 120 - k * 14, 62), 760) * (0.65 + 0.35 * np.sign(np.sin(2 * np.pi * (36 + k * 9) * t(d)))) * env(n, 0.01, d * 0.8, 2.0) + lp(noise(d), 640) * env(n, 0.005, d * 0.6) * 0.3
    variants("fart", fart, 3)
    def burp(k):
        d = 0.3 + k * 0.06
        n = int(SR * d)
        return lp(saw(d, 150 - k * 12, 85 - k * 8), 900) * (0.7 + 0.3 * np.sin(2 * np.pi * (24 + k * 5) * t(d))) * np.sin(np.pi * np.arange(n) / n) ** 0.7
    variants("burp", burp, 3)
    save("poop_splat", lp(noise(0.2), 1200) * env(int(SR * 0.2), 0.002, 0.08, 2.5) + glide(0.2, 130, 50) * env(int(SR * 0.2), 0.001, 0.1))
    weapons = {
        "pipe_gun": gun(0.28, 150, 45, 1.0, 0.1, 4000), "mosin": delay(gun(0.3, 260, 50, 1.2, 0.09, 7000), 0.06, 0.25), "crossbow": mix(tone(0.15, 140, 0.05, "saw") * 0.6, swoosh(0.12, 1200, 3000, 0.5)),
        "slingshot": mix(glide(0.12, 900, 300) * env(int(SR * 0.12), 0.002, 0.04) * 0.7, swoosh(0.1, 800, 2000, 0.4)), "lighter": mix(hp(noise(0.05), 3000) * env(int(SR * 0.05), 0.0005, 0.015) * 0.7, swoosh(0.12, 300, 900, 0.5)),
        "blowtorch": lp(hp(noise(0.14), 1200), 6000) * env(int(SR * 0.14), 0.01, 0.1, 2.0) * 0.8, "spray_can": hp(noise(0.1), 3500) * env(int(SR * 0.1), 0.005, 0.07, 2.0) * 0.6,
        "laser_pointer": glide(0.09, 2200, 700) * env(int(SR * 0.09), 0.001, 0.04) * 0.6, "extension_cord": hp(noise(0.12), 1500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 120 * t(0.12)))) * env(int(SR * 0.12), 0.001, 0.06) * 0.7,
        "syringe": pop(0.08, 700, 300, 0.3, 0.01, 0.03), "condensed_milk": mix(glide(0.14, 400, 160) * env(int(SR * 0.14), 0.003, 0.07), lp(noise(0.14), 1500) * env(int(SR * 0.14), 0.003, 0.05) * 0.5),
        "rotten_cheese": pop(0.14, 200, 80, 0.5, 0.04, 0.07), "bottle": mix(tone(0.2, 2400, 0.06) * 0.5, tone(0.2, 3300, 0.05) * 0.3, hp(noise(0.2), 3000) * env(int(SR * 0.2), 0.0005, 0.02) * 0.5),
        "tin_bomb": gun(0.2, 120, 50, 0.4, 0.09, 2500), "frying_pan": mix(tone(0.3, 420, 0.18) * 0.6, tone(0.3, 1130, 0.12) * 0.4, hp(noise(0.3), 1500) * env(int(SR * 0.3), 0.0005, 0.02) * 0.4),
        "rolling_pin": pop(0.12, 180, 90, 0.8, 0.02, 0.06), "shovel": mix(tone(0.25, 300, 0.12) * 0.5, tone(0.25, 790, 0.08) * 0.4, hp(noise(0.25), 1200) * env(int(SR * 0.25), 0.0005, 0.02) * 0.5),
        "mop": mix(swoosh(0.14, 300, 1200, 0.6), pop(0.1, 160, 90, 0.5, 0.02, 0.05) * 0.6),
        "plunger": glide(0.14, 300, 120) * env(int(SR * 0.14), 0.003, 0.07) + lp(noise(0.14), 900) * env(int(SR * 0.14), 0.001, 0.02) * 0.5, "slipper": hp(lp(noise(0.1), 4500), 900) * env(int(SR * 0.1), 0.0005, 0.03) + glide(0.1, 260, 140) * env(int(SR * 0.1), 0.001, 0.04) * 0.5,
        "sock": pop(0.1, 150, 70, 0.3, 0.03, 0.05), "shiv": mix(swoosh(0.08, 1500, 4000, 0.6), pop(0.07, 600, 300, 0.7, 0.01, 0.02)),
    }
    for name, x in weapons.items():
        save("w_" + name, x)

    shots = {
        "shoot": [gunshot(120, 0.010, 0.05, 0.25, 0.8, 8000, ((0.04, 0.25),)), gunshot(105, 0.011, 0.055, 0.25, 0.8, 7000, ((0.04, 0.25),)), gunshot(135, 0.009, 0.045, 0.22, 0.8, 9000, ((0.035, 0.22),))],
    }
    for k, x in enumerate(shots["shoot"]):
        save("shoot" if k == 0 else "shoot_%d" % (k + 1), x)
    save("explosion", boom_sound(1.1, 50))
    variants("hit", lambda k: slap(0.12, 170 - k * 20, 0.6), 3)
    save("hit_crit", mix(slap(0.18, 130, 1.0), metal([1800, 2650], 0.18, 0.05, 0.4) * 0.5))
    def death2(k):
        n = int(SR * 0.45)
        splat = sweep_lp(noise(0.45), 2800 - k * 400, 150) * expenv(n, 0.12, 0.0005) * 1.1
        pop = np.sin(2 * np.pi * np.cumsum(260 * (0.3 + 0.7 * np.exp(-np.arange(n) / SR / 0.04))) / SR) * expenv(n, 0.1, 0.0004)
        drip = bq(noise(0.45), "high", 1500) * expenv(n, 0.02, 0.0003) * 0.5
        return splat + pop + drip
    variants("enemy_death", death2, 3)
    def hurt(k):
        n = int(SR * 0.3)
        return slap(0.3, 110 - k * 10, 0.7) + lp(saw(0.3, 200 - k * 30, 90), 1000) * expenv(n, 0.1, 0.002) * 0.7
    variants("player_hurt", hurt, 2)
    wp = {
        "pipe_gun": gunshot(70, 0.016, 0.1, 0.55, 1.3, 7000, ((0.06, 0.4), (0.14, 0.25), (0.24, 0.12))),
        "mosin": gunshot(100, 0.008, 0.06, 0.8, 1.0, 12000, ((0.09, 0.5), (0.2, 0.35), (0.34, 0.2))),
        "crossbow": mix(pluck(180, 0.35) * 0.9, swoosh(0.18, 800, 3500, 0.6) * 0.8, thump(0.08, 220, 90) * 0.7),
        "slingshot": mix(pluck(520, 0.14, 0.99) * 0.8, swoosh(0.14, 1000, 3200, 0.7), tick(0.02, 4000, 0.01)),
        "lighter": mix(tick(0.03, 5000, 0.008) * 1.2, sweep_lp(noise(0.3), 5000, 900) * expenv(int(SR * 0.3), 0.1, 0.02) * 0.6),
        "blowtorch": bq(noise(0.22), "band", 1800) * expenv(int(SR * 0.22), 0.12, 0.015) * 0.9 if False else sweep_lp(noise(0.22), 6000, 1500) * expenv(int(SR * 0.22), 0.11, 0.015),
        "spray_can": bq(noise(0.12), "high", 4500) * expenv(int(SR * 0.12), 0.06, 0.005) * 0.8,
        "laser_pointer": glide(0.14, 3000, 400, 1.0) * expenv(int(SR * 0.14), 0.05, 0.001) * 0.8 + glide(0.14, 6000, 800, 1.0) * expenv(int(SR * 0.14), 0.03, 0.001) * 0.3,
        "extension_cord": mix(bq(noise(0.2), "high", 1800) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 100 * t(0.2)))) * expenv(int(SR * 0.2), 0.08, 0.001), tick(0.01, 6000, 0.004) * 1.2),
        "syringe": mix(bq(noise(0.08), "high", 3000) * expenv(int(SR * 0.08), 0.02, 0.001), thump(0.06, 500, 200) * 0.4),
        "condensed_milk": mix(slap(0.18, 150, 0.2) * 0.8, sweep_lp(noise(0.2), 1800, 300) * expenv(int(SR * 0.2), 0.07, 0.003) * 0.9),
        "rotten_cheese": mix(slap(0.14, 120, 0.3), sweep_lp(noise(0.2), 900, 200) * expenv(int(SR * 0.2), 0.09, 0.005) * 0.6),
        "bottle": mix(metal([2300, 3100, 4200, 5200], 0.35, 0.1, 1.0) * 0.5, bq(noise(0.4), "high", 3500) * expenv(int(SR * 0.4), 0.09, 0.0002) * (np.random.default_rng(5).random(int(SR * 0.4)) < 0.05) * 1.3),
        "tin_bomb": mix(thump(0.2, 120, 45) * 1.0, metal([430, 880, 1350], 0.4, 0.15, 0.5) * 0.6),
        "frying_pan": metal([420, 1150, 1980, 2900], 0.7, 0.3, 1.0),
        "rolling_pin": mix(slap(0.14, 150, 0.9), swoosh(0.1, 400, 1400, 0.4)),
        "shovel": mix(metal([300, 790, 1450], 0.5, 0.15, 1.0) * 0.9, slap(0.1, 110, 0.4)),
        "mop": mix(swoosh(0.16, 300, 1200, 0.7), slap(0.12, 160, 0.3) * np.concatenate([np.zeros(int(SR * 0.07)), np.ones(int(SR * 0.05))]) if False else late(slap(0.1, 160, 0.3), 0.06)),
        "plunger": mix(thump(0.14, 260, 70), sweep_lp(noise(0.16), 2000, 300) * expenv(int(SR * 0.16), 0.06, 0.003) * 0.8, late(tick(0.03, 1500, 0.015), 0.1)),
        "slipper": mix(slap(0.1, 200, 0.8), swoosh(0.1, 500, 1800, 0.5)),
        "sock": mix(slap(0.1, 140, 0.15), sweep_lp(noise(0.1), 1200, 300) * expenv(int(SR * 0.1), 0.04, 0.003)),
        "shiv": mix(swoosh(0.09, 2000, 5000, 0.8), bq(noise(0.08), "high", 3500) * expenv(int(SR * 0.08), 0.02, 0.0003) * 0.8, slap(0.08, 220, 0.5) * 0.7),
    }
    for name, x in wp.items():
        save("w_" + name, x)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build()
    print(len(glob.glob(os.path.join(OUT, "*.wav"))), "файлов")
