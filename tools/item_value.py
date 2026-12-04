#!/usr/bin/env python3
import os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SOURCE = open(os.path.join(ROOT, "scripts/autoload/balance.gd"), encoding="utf-8").read()
POINT = {"damage": 2.4, "attack_speed": 2.0, "max_hp": 2.4, "armor": 8.0, "dodge": 2.2, "speed": 1.6, "regen": 6.0, "crit": 2.6, "pickup": 0.3}
COST = {"damage": 1.6, "attack_speed": 1.4, "max_hp": 1.6, "armor": 5.0, "dodge": 1.4, "speed": 1.2, "regen": 3.0, "crit": 1.6, "pickup": 0.2}
FX = {"pets": 24, "dogs": 30, "pigeons": 30, "turrets": 30, "mines": 8, "lamps": 36, "mortars": 40, "ghost_drunk": 28, "ghost_granny": 30,
      "burn": 0.7, "coin_bonus": 1.1, "explode": 1.6, "lifesteal": 4.0, "repel": 1.0, "thorns": 2.0, "block": 12, "drunk": 0.8, "bash": 0.8,
      "crit_coin": 0.35, "combo": 4.0, "stash": 0.8, "crown": 1.0, "slow_field": 8, "still_regen": 6, "discount": 2.0,
      "set_kitchen": 14, "set_household": 14, "set_guns": 14, "set_fire": 14, "set_stinky": 14, "set_prison": 14,
      "hp_drain": -22, "enemy_haste": -1.2, "dash_cost": -14, "no_regen": -8}
SKIP = {"dash_shoes", "lottery_ticket"}


def items():
    start = SOURCE.index("const ITEMS: Dictionary")
    body = SOURCE[start:SOURCE.index("\n}", start)]
    for line in body.splitlines():
        found = re.match(r'\s*&"(\w+)": \{(.*)\},', line)
        if found and found[1] not in SKIP:
            yield found[1], found[2]


def pairs(text, key):
    found = re.search(r'"%s": \{(.*?)\}' % key, text)
    return {k: float(v) for k, v in re.findall(r'&"(\w+)": (-?[\d.]+)', found[1])} if found else {}


def value(text):
    total = sum(v * (POINT if v > 0 else COST)[k] for k, v in pairs(text, "mods").items())
    return total + sum(FX.get(k, 0) * v for k, v in pairs(text, "fx").items())


rows = []
for name, text in items():
    price = int(re.search(r'"price": (\d+)', text)[1])
    tier = int(re.search(r'"tier": (\d)', text)[1])
    if price:
        rows.append((value(text) / price, name, tier, price, value(text), '"cursed": true' in text))
for ratio, name, tier, price, worth, cursed in sorted(rows, reverse=True):
    print(f"{name:20} тир {tier} цена {price:3} польза {worth:6.1f} польза/цена {ratio:5.2f}{' проклятый' if cursed else ''}")
