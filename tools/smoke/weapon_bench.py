#!/usr/bin/env python3
import math, os, subprocess, sys, re
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GODOT = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot")
SOURCE = open(os.path.join(ROOT, "scripts/autoload/balance.gd"), encoding="utf-8").read()


def block(name):
    start = SOURCE.index("const " + name)
    return SOURCE[start:SOURCE.index("}", start)]


PRICES = {k: int(v) for k, v in re.findall(r'&"(\w+)": (\d+)', block("WEAPON_PRICE"))}
WEAPONS = list(PRICES)
TIERS = sys.argv[1] if len(sys.argv) > 1 else "1,3"


def run(weapon):
    env = dict(os.environ, WEAPONS=weapon, TIERS=TIERS)
    out = subprocess.run(["nice", "-n", "10", GODOT, "--headless", "--fixed-fps", "60", "--path", ROOT, "res://tools/smoke/weapon_bench.tscn"],
                         env=env, capture_output=True, text=True, timeout=900).stdout
    return [line.split()[1:] for line in out.splitlines() if line.startswith("WB ")]


with ThreadPoolExecutor(6) as pool:
    rows = [row for rows in pool.map(run, WEAPONS) for row in rows]
for r in rows:
    print("источники", r[0], r[1], r[5:])
rows = [r[:5] for r in rows]
for tier in TIERS.split(","):
    found = {r[0]: [float(x) for x in r[2:]] for r in rows if r[1] == tier}
    means = [sum(v[i] for v in found.values()) / len(found) for i in range(3)]
    score = {k: sum(w * v[i] / means[i] for i, w in enumerate((0.3, 0.25, 0.45))) for k, v in found.items()}
    price_mean = sum(PRICES[k] for k in found) / len(found)
    print(f"\nтир {tier}: средние толпа {means[0]:.0f} dps, одиночка {means[1]:.0f} dps, поток {means[2]:.1f} убийств")
    print(f"{'оружие':16} {'толпа':>7} {'один':>7} {'поток':>6} {'сила':>5} {'цена':>5} {'сила/цену':>9}")
    for k in sorted(score, key=lambda k: -score[k]):
        v = found[k]
        print(f"{k:16} {v[0]:7.0f} {v[1]:7.0f} {v[2]:6.0f} {score[k]:5.2f} {PRICES[k]:5} {score[k] * price_mean / PRICES[k]:9.2f}")
