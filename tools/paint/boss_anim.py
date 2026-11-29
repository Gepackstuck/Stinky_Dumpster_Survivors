import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import recipe_enemies

ACTIONS = {
    "attack": [(1.0, 1.06, 0, -3, 0, 3), (0.97, 1.12, 0, -7, -2, 7), (0.96, 1.14, 0, -9, -3, 10), (1.1, 0.84, 0, 5, 3, -2), (1.14, 0.8, 0, 7, 2, -4), (1.06, 0.92, 0, 3, 0, 0), (1.02, 0.97, 0, 1, 0, 0), (1.0, 1.0, 0, 0, 0, 0)],
    "act2": [(1.0, 1.03, -1, -2, -3, 4), (0.97, 1.06, -3, -4, -6, 9), (0.96, 1.08, -4, -5, -8, 12), (1.04, 0.98, 4, -1, 6, 0), (1.06, 0.95, 6, 0, 8, -3), (1.03, 0.98, 3, 0, 4, 0), (1.0, 1.0, 1, 0, 1, 0), (1.0, 1.0, 0, 0, 0, 0)],
    "act3": [(0.98, 1.04, -1, -1, -3, 0), (0.96, 1.08, -2, -2, -6, 0), (0.95, 1.1, -3, -3, -8, 0), (1.06, 0.94, 3, 0, 4, 0), (1.08, 0.92, 4, 1, 5, 0), (1.04, 0.96, 2, 0, 3, 0), (1.01, 0.99, 0, 0, 1, 0), (1.0, 1.0, 0, 0, 0, 0)],
    "act4": [(1.04, 1.04, 1, -1, 1, 6), (1.1, 1.08, -1, -2, -2, 10), (1.12, 1.1, 1, -3, 2, 12), (1.12, 1.1, -1, -2, -2, 12), (1.12, 1.1, 1, -3, 2, 12), (1.1, 1.08, -1, -2, -1, 10), (1.06, 1.04, 1, -1, 1, 6), (1.0, 1.0, 0, 0, 0, 0)],
    "act5": [(1.02, 1.02, 0, -1, 0, 2), (1.0, 1.08, 0, -3, 0, 6), (0.98, 1.12, 0, -5, 0, 9), (1.08, 0.9, 0, 3, 0, 3), (1.12, 0.86, 0, 5, 0, -2), (1.06, 0.94, 0, 2, 0, 0), (1.02, 0.98, 0, 0, 0, 0), (1.0, 1.0, 0, 0, 0, 0)],
}


def rows(draw, k, width, height, foot, color, dark, acts, puddle_rx):
    pivot = (width / 2.0 * k, foot * k)
    walk = []
    for i in range(12):
        p = math.tau * i / 12
        s = math.sin(p)
        c = math.cos(p)
        im = draw(k, legs=1 if s > 0 else 0, mouth=0.15 + 0.1 * abs(s))
        im = recipe_enemies._shear_rows(im, round(s * 4))
        im = recipe_enemies._stretch_rows(im, -round(abs(c) * 3))
        walk.append(recipe_enemies._xform(im, 1.0, 1.0, 0, 0, -round(abs(s) * 3)))
    out = [("walk", walk)]
    for name in acts:
        steps = ACTIONS[name]
        frames = []
        for i, (sx, sy, dx, dy, rot, arm) in enumerate(steps):
            frames.append(recipe_enemies._xform(draw(k, legs=i % 2, mouth=1 if arm > 0 else 0, arm=arm), sx, sy, rot, dx, dy, pivot))
        out.append((name, frames))
    hurt = []
    for i, (sx, sy, dx, rot) in enumerate([(1.1, 0.92, -4, -5), (1.06, 0.95, -3, -3), (1.03, 0.98, -1, -1), (1.0, 1.0, 0, 0)]):
        hurt.append(recipe_enemies._xform(draw(k, squint=i < 3, mouth=1 if i < 2 else 0), sx, sy, rot, dx, 0, pivot))
    out.append(("hurt", hurt))
    death = []
    for i in range(14):
        if i < 5:
            death.append(recipe_enemies._xform(draw(k, squint=True, mouth=1), 1.0 + 0.03 * i, 1.0 - 0.02 * i, [-2, -4, -6, -8, -10][i], 0, i, pivot))
        elif i < 8:
            death.append(recipe_enemies._xform(draw(k, squint=True, mouth=1), 1.1 + 0.05 * (i - 5), 0.9 - 0.14 * (i - 5), -8, 0, 4 + (i - 5) * 4, pivot))
        else:
            death.append(recipe_enemies._puddle(width, height, color, dark, min(puddle_rx, 12 + (i - 8) * 5), k, 9))
    out.append(("death", death))
    return out
