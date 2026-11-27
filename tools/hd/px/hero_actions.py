"""Детали героев: точки на теле (координаты в картинке 768x768 после обрезки) и сценарии жестов. Список жестов и эффектов - docs/HERO_DETAILS.md."""
import math

DETAILS = {
    "punk": {"back": {"erase": [(180, 708, 600, 768), (180, 690, 250, 768), (505, 690, 600, 768), (330, 640, 420, 706)]}, "side": {"erase": [(170, 690, 252, 768), (252, 710, 640, 768), (505, 690, 640, 768)]}},
    "janitor": {"side": {"erase": [(140, 590, 238, 745), (568, 650, 620, 730)]}},
    "squid": {
        "side": {"erase": [(175, 180, 225, 252)], "tip": (216, 270), "mouth": (296, 262)},
        "front": {"limb": {"box": (236, 366, 312, 652), "grip": (270, 430), "wrist": (22.0, -15.0), "shoulder": (338.0, 322.0), "l1": 54.0, "l2": 54.0, "width": 46, "over": {"box": (286, 196, 430, 420), "blue": 18, "red": 8}}},
    },
}


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def squid_drag(i, n):
    t = i / n
    lean = _smooth(t / 0.3) * (1.0 - _smooth((t - 0.55) / 0.2))
    glow = 1.0 + 1.3 * lean
    puff = (t - 0.5) / 0.5 if t > 0.5 else 0.0
    return {"upper": (2.6 * lean, 0.0, -2.0 * lean, 1.0 + 0.01 * lean), "ember": glow, "smoke": 1.0 + 0.6 * lean, "puff": puff}


def squid_drink(i, n):
    t = i / n
    up = _smooth(t / 0.26) * (1.0 - _smooth((t - 0.74) / 0.26))
    tip = _smooth((t - 0.14) / 0.2) * (1.0 - _smooth((t - 0.66) / 0.18))
    gulp = math.sin(t * math.tau * 3.0) * 2.5 * tip
    theta = 120.0 * tip + gulp
    ct, st = math.cos(math.radians(theta)), math.sin(math.radians(theta))
    neck = (-8.0, -58.0)
    n_rot = (neck[0] * ct - neck[1] * st, neck[0] * st + neck[1] * ct)
    mouth = (316.0, 228.0)
    drink_grip = (mouth[0] - n_rot[0], mouth[1] - n_rot[1])
    rest = (270.0, 430.0)
    bulge = -44.0 * math.sin(math.pi * up)
    grip = (rest[0] + (drink_grip[0] - rest[0]) * up + bulge, rest[1] + (drink_grip[1] - rest[1]) * up)
    lean = 2.2 * up
    return {"upper": (lean, 0.0, -1.5 * up, 1.0), "limb": (grip, theta, up > 0.12), "ember": 1.0, "smoke": 1.0, "puff": 0.0}


ACTIONS = {
    "squid": {
        "drag": {"view": "side", "frames": 18, "fn": squid_drag},
        "drink": {"view": "front", "frames": 26, "fn": squid_drink},
    },
}


VIEWS = ("side", "back", "front")
GREEN = (120, 220, 40)
RED = (190, 20, 24)
BROWN = (110, 70, 24)

LAYER1 = {
    "hobo": [{"type": "flies", "pt": "head", "count": 5, "radius": 14.0}, {"type": "drip", "pt": "chest", "color": GREEN, "off": (0, -20), "only": ("front", "side")}],
    "clerk": [{"type": "flies", "pt": "head", "count": 2, "radius": 9.0}, {"type": "drip", "pt": "face", "color": RED, "off": (0, 50), "only": ("front", "side")}],
    "janitor": [{"type": "flies", "pt": "head", "count": 2, "radius": 10.0}, {"type": "drip", "pt": "hip", "color": BROWN, "off": (0, 120), "only": ("front", "side")}],
    "uncle_vitya": [{"type": "flies", "pt": "head", "count": 3, "radius": 10.0}, {"type": "drip", "pt": "belly", "color": GREEN, "off": (-30, 20), "only": ("front", "side")}],
    "blogger": [{"type": "glow", "pt": "head", "color": (255, 110, 200), "radius": 3, "off": (0, -10), "rate": 1.5}, {"type": "flies", "pt": "face", "count": 2, "radius": 8.0}],
    "courier": [{"type": "flies", "pt": "chest", "count": 3, "radius": 12.0, "off": (-40, -80)}, {"type": "drip", "pt": "hip", "color": BROWN, "off": (60, 0), "only": ("side",)}],
    "student": [{"type": "drip", "pt": "face", "color": (230, 190, 90), "off": (0, 40), "only": ("front", "side")}, {"type": "glow", "pt": "face", "color": (255, 60, 60), "radius": 2, "rate": 2.5, "only": ("front", "side")}],
    "plumber": [{"type": "drip", "pt": "hip", "color": BROWN, "off": (0, 140), "only": ("front", "side")}, {"type": "flies", "pt": "head", "count": 3, "radius": 12.0}],
    "dacha": [{"type": "flies", "pt": "head", "count": 3, "radius": 14.0}, {"type": "drip", "pt": "belly", "color": RED, "off": (30, 90), "only": ("front", "side")}],
    "cat": [{"type": "flies", "pt": "chest", "count": 4, "radius": 14.0}, {"type": "glow", "pt": "face", "color": (255, 220, 40), "radius": 2, "rate": 0.8, "only": ("front", "side")}],
    "shawarma": [{"type": "drip", "pt": "belly", "color": (170, 90, 20), "off": (0, 80), "only": ("front", "side")}, {"type": "flies", "pt": "head", "count": 4, "radius": 14.0}],
    "guard": [{"type": "flies", "pt": "head", "count": 2, "radius": 10.0}, {"type": "drip", "pt": "hip", "color": (70, 120, 60), "off": (0, 100), "only": ("front", "side")}],
    "skater": [{"type": "drip", "pt": "hip", "color": GREEN, "off": (0, 130), "only": ("front", "side")}, {"type": "glow", "pt": "face", "color": (255, 40, 40), "radius": 2, "rate": 1.2, "only": ("front", "side")}],
    "gopnik_jock": [{"type": "glow", "pt": "chest", "color": (230, 190, 40), "radius": 2, "rate": 1.0, "off": (0, -40), "only": ("front",)}, {"type": "flies", "pt": "head", "count": 2, "radius": 10.0}],
    "granny": [{"type": "flies", "pt": "head", "count": 2, "radius": 10.0}, {"type": "glow", "pt": "belly", "color": (230, 190, 40), "radius": 2, "rate": 0.7, "only": ("front",)}],
    "pigeon": [{"type": "glow", "pt": "face", "color": (255, 30, 30), "radius": 2, "rate": 1.4, "only": ("front", "side")}, {"type": "flies", "pt": "belly", "count": 3, "radius": 12.0}],
    "slime": [{"type": "drip", "pt": "belly", "color": GREEN, "off": (0, 120), "only": ("front", "side")}, {"type": "flies", "pt": "head", "count": 4, "radius": 14.0}],
    "punk": [{"type": "glow", "pt": "face", "color": (255, 40, 40), "radius": 2, "rate": 1.0, "only": ("front", "side")}],
}


def merged():
    out = {}
    for hero in set(DETAILS) | set(LAYER1):
        out[hero] = {}
        for v in VIEWS:
            spec = dict(DETAILS.get(hero, {}).get(v, {}))
            fx = [{k: val for k, val in e.items() if k != "only"} for e in LAYER1.get(hero, []) if v in e.get("only", VIEWS)]
            if fx:
                spec["fx"] = spec.get("fx", []) + fx
            out[hero][v] = spec
    return out


def belch(i, n):
    t = i / n
    lean = _smooth(t / 0.25) * (1.0 - _smooth((t - 0.45) / 0.25))
    puff = (t - 0.3) / 0.5 if 0.3 < t < 0.8 else 0.0
    return {"upper": (-2.2 * lean, 0.0, -2.5 * lean, 1.0 + 0.018 * lean), "ember": 1.0, "smoke": 1.0, "puff": puff}


def generic_acts(hero):
    if hero in ACTIONS:
        return ACTIONS[hero]
    return {"belch": {"view": "front", "frames": 20, "fn": belch}}
