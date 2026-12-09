#!/usr/bin/env python3
"""АНАЛИЗ -> ПРАВКИ БАЛАНСА. Берёт забеги обученных ботов, находит слишком лёгкие волны, имбовых и слабых героев, предметы и оружие,
и дописывает множители в оверрайд-файл (по умолчанию tools/bot/balance_override.json), который читает бот (--balance=) и Balance.apply_overrides.
Формат оверрайда: {"ИМЯ": число | {"mul": x}, "ITEMS/id/mods/stat": {"mul": x}, ...}. Множители накапливаются, шаг за цикл ограничен.
  python3 tools/bot/advise.py <папка_с_забегами> [<ещё папка> ...] [--override path] [--win_target 0.65]"""
import argparse, glob, json, math, os, statistics, sys
sys.path.insert(0, os.path.dirname(__file__))
from train2 import run_fitness
from pool import ROOT

HP_TARGET = [0.85, 0.82, 0.8, 0.78, 0.74, 0.7, 0.65, 0.6, 0.56, 0.52, 0.48, 0.44, 0.4, 0.36, 0.3]   # желаемый средний минимум ХП по волнам (напряжение растёт)
ITEMS_SRC = os.path.join(ROOT, "scripts", "autoload", "balance.gd")


def load(dirs):
    rs = []
    for d in dirs:
        for p in glob.glob(os.path.join(d, "**", "*_s*_r*.json"), recursive=True):
            try:
                r = json.load(open(p))
            except Exception:
                continue
            r["fit"] = run_fitness(r)
            rs.append(r)
    return rs


def hero_adjust(rs):
    hm = {}
    for r in rs:
        hm.setdefault(r["hero"], []).append(r["fit"])
    hmean = {h: statistics.mean(v) for h, v in hm.items()}
    return hmean


def effects(rs, ids_of, hero_mean, min_n=8, shrink=10.0, passes=4):
    """Цена объекта в единицах фитнеса при прочих равных: бэкфиттинг по присутствию, поправка на героя."""
    res = {r_i: r["fit"] - hero_mean[r["hero"]] for r_i, r in enumerate(rs)}
    members = {}
    for i, r in enumerate(rs):
        for x in ids_of(r):
            members.setdefault(x, []).append(i)
    members = {k: v for k, v in members.items() if len(v) >= min_n}
    eff = {k: 0.0 for k in members}
    for _ in range(passes):
        for k, idx in members.items():
            partial = statistics.mean(res[i] - sum(eff[o] for o in ids_of(rs[i]) if o in eff and o != k) for i in idx)
            eff[k] = partial * len(idx) / (len(idx) + shrink)
    return eff, {k: len(v) for k, v in members.items()}


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def mul(ov, key, factor, lo=0.5, hi=2.0):
    cur = ov.get(key, {"mul": 1.0})
    cur = cur if isinstance(cur, dict) else {"mul": 1.0}
    ov[key] = {"mul": round(clamp(cur["mul"] * factor, lo, hi), 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--override", default=os.path.join(ROOT, "tools", "bot", "balance_override.json"))
    ap.add_argument("--win_target", type=float, default=0.65)
    ap.add_argument("--out", default=None)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    rs = load(a.dirs)
    if len(rs) < 30:
        sys.exit(f"мало забегов: {len(rs)}")
    ov = json.load(open(a.override)) if os.path.exists(a.override) else {}
    notes = []
    win = sum(r["result"] == "win" for r in rs) / len(rs)
    notes.append(f"Забегов {len(rs)}, побед {win * 100:.0f}% (цель {a.win_target * 100:.0f}%), средняя волна {statistics.mean(r['wave'] for r in rs):.1f}")

    wave_hp = {}
    wave_n = {}
    for r in rs:
        for w in r["waves"]:
            wave_hp.setdefault(w["w"], []).append(w["min_hp_ratio"])
    notes.append("\n## Напряжение по волнам (средний минимум ХП, цель)\n| Волна | Сейчас | Цель | Правка урона |\n|---|---|---|---|")
    arr_dmg = ov.get("WAVE_EARLY_DAMAGE", None)
    base_len = 15
    dmg_mul = (arr_dmg or {}).get("mul_list", [1.0] * base_len) if isinstance(arr_dmg, dict) else [1.0] * base_len
    for w in range(1, 16):
        if w not in wave_hp or len(wave_hp[w]) < 8:
            continue
        cur = statistics.mean(wave_hp[w])
        tgt = HP_TARGET[w - 1]
        f = clamp(1.0 + 1.2 * (tgt - cur) * -1.0, 0.88, 1.15) if False else clamp(1.0 + 1.0 * (cur - tgt), 0.9, 1.15)
        dmg_mul[w - 1] = round(clamp(dmg_mul[w - 1] * f, 0.5, 3.0), 4)
        notes.append(f"| {w} | {cur:.2f} | {tgt:.2f} | x{f:.2f} |")
    ov["WAVE_EARLY_DAMAGE"] = {"mul_list": dmg_mul}

    step = clamp(1.0 + (win - a.win_target) * 0.5, 0.9, 1.12)
    for k in ("WAVE_HP_GROWTH", "WAVE_DAMAGE_GROWTH", "BOSS_HP_MULT", "ENEMY_DAMAGE_MULT"):
        mul(ov, k, step ** (0.5 if k.startswith("WAVE_") else 1.0), 0.5, 3.0)
    notes.append(f"\nОбщая жёсткость: шаг x{step:.3f} к росту HP/урона волн, HP боссов и урону врагов")

    hmean = hero_adjust(rs)
    hwins = {}
    for r in rs:
        hwins.setdefault(r["hero"], []).append(1.0 if r["result"] == "win" else 0.0)
    gm = statistics.mean(r["fit"] for r in rs)
    gsd = statistics.pstdev(r["fit"] for r in rs) or 1.0
    notes.append("\n## Герои (фитнес относительно среднего, побед)\n| Герой | Забегов | Фитнес | Побед | Правка |\n|---|---|---|---|---|")
    for h, fs in sorted(hmean.items(), key=lambda kv: -kv[1]):
        n = len(hwins[h])
        z = (hmean[h] - gm) / gsd * math.sqrt(n) / 2
        act = ""
        if n >= 8 and abs(z) > 1.0:
            factor = 1.0 - 0.06 * clamp(z, -2, 2)
            for stat in ("damage", "max_hp", "armor", "attack_speed", "speed", "crit", "regen", "dodge"):
                pass
            ov.setdefault("_hero_scale", {})[h] = round(ov.get("_hero_scale", {}).get(h, 1.0) * factor, 4)
            act = f"сила героя x{factor:.2f}"
        notes.append(f"| {h} | {n} | {hmean[h] - gm:+.2f} | {sum(hwins[h]) / n * 100:.0f}% | {act} |")

    for title, ids_of, prefix in (("Предметы", lambda r: list(r["items"].keys()), "ITEMS"), ("Оружие", lambda r: sorted({w["id"] for w in r["weapons"]}), "WEAPONS")):
        eff, cnt = effects(rs, ids_of, hmean)
        notes.append(f"\n## {title}: вклад в фитнес (сдвиг к нулю при малой выборке)\n| Что | Забегов | Вклад | Правка |\n|---|---|---|---|")
        for k, v in sorted(eff.items(), key=lambda kv: -kv[1]):
            z = v / gsd
            act = ""
            if abs(z) > 0.18:
                factor = 1.0 - 0.25 * clamp(z, -0.6, 0.6)
                ov.setdefault("_scale", {}).setdefault(prefix, {})
                ov["_scale"][prefix][k] = round(clamp(ov["_scale"][prefix].get(k, 1.0) * factor, 0.4, 2.0), 4)
                act = f"сила x{factor:.2f}"
            notes.append(f"| {k} | {cnt[k]} | {v:+.2f} | {act} |")
    text = "\n".join(notes)
    out = a.out or os.path.join(a.dirs[0], "ADVISE.md")
    open(out, "w").write(text)
    if not a.dry:
        json.dump(ov, open(a.override, "w"), indent=1, ensure_ascii=False)
    print(text[:3000])
    print("\nоверрайд:", a.override, "(dry)" if a.dry else "")


if __name__ == "__main__":
    main()
