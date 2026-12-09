#!/usr/bin/env python3
"""АНАЛИЗ -> ПРАВКИ БАЛАНСА. Вход: прогоны ОДНОГО финального мозга без шума цен (explore=0), сделанные farm.py. Пул тренировки подавать нельзя
(мутанты и шум занижают винрейт): скрипт откажется. Дописывает множители в оверрайд (tools/bot/balance_override.json), который читает бот (--balance=)
и Balance.apply_overrides. Предметы/оружие/герои, зависящие от умения игрока (питомцы, структуры, пёс, ульта, лужи), не правятся, а выводятся в «ручную проверку».
  python3 tools/bot/advise.py <папка_с_забегами> [...] [--override путь] [--ab ab_effects.json] [--dry]"""
import argparse, json, math, os, statistics, sys
sys.path.insert(0, os.path.dirname(__file__))
from botlib import load_runs, normalize, wilson, TARGET_WIN, mean_by_danger
from pool import ROOT

HP_TARGET = [0.85, 0.82, 0.8, 0.78, 0.74, 0.7, 0.65, 0.6, 0.56, 0.52, 0.48, 0.44, 0.4, 0.36, 0.3]
META = json.load(open(os.path.join(os.path.dirname(__file__), "meta.json")))


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def effects(rs, ids_of, hero_mean, visits_slope, vm, min_n=8, shrink=10.0, passes=4):
    """Вклад в фитнес (z) при прочих равных: бэкфиттинг по присутствию, поправка на героя и число визитов в Ларёк."""
    res = [r["fz"] - hero_mean[r["hero"]] - visits_slope * (r.get("shop_visits", 0) - vm) for r in rs]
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


def set_mul(ov, key, factor, lo, hi):
    cur = ov.get(key, {"mul": 1.0})
    ov[key] = {"mul": round(clamp(cur["mul"] * factor, lo, hi), 4)}


def check_input(rs):
    if any(r.get("explore", 0) > 0 for r in rs):
        sys.exit("отказ: в наборе есть забеги с explore > 0 (пул тренировки); нужен farm.py с финальным мозгом")
    if len({r.get("policy_tag") for r in rs}) > 1:
        sys.exit("отказ: в наборе смесь разных мозгов/политик")
    if len({r.get("balance_tag") for r in rs}) > 1:
        sys.exit("отказ: в наборе смесь разных версий баланса")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--override", default=os.path.join(ROOT, "tools", "bot", "balance_override.json"))
    ap.add_argument("--ab", default=None)
    ap.add_argument("--max_step", type=float, default=1.0, help="множитель размера шага (лимит правок за цикл)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    rs = normalize(load_runs(*a.dirs))
    if len(rs) < 30:
        sys.exit(f"мало забегов: {len(rs)}")
    check_input(rs)
    ov = json.load(open(a.override)) if os.path.exists(a.override) else {}
    notes = [f"# Рекомендации по балансу ({len(rs)} забегов, мозг {rs[0].get('policy_tag')})\n"]

    notes.append("## Сложность: победы и смерти по danger\n| Danger | Забегов | Побед | Интервал 95% | Цель | Медиана волны смерти | Главные убийцы |\n|---|---|---|---|---|---|---|")
    gaps = []
    for d in sorted({r.get("danger", 0) for r in rs}):
        sub = [r for r in rs if r.get("danger", 0) == d]
        wins = sum(r["result"] == "win" for r in sub)
        lo, hi = wilson(wins, len(sub))
        deaths = [r for r in sub if r["result"] == "death"]
        med = statistics.median(r["wave"] for r in deaths) if deaths else "-"
        killers = {}
        for r in deaths:
            killers[r["killer"] or "?"] = killers.get(r["killer"] or "?", 0) + 1
        top = ", ".join(f"{k} {v}" for k, v in sorted(killers.items(), key=lambda kv: -kv[1])[:3])
        target = TARGET_WIN.get(d, 0.5)
        gaps.append((wins / len(sub) - target, len(sub)))
        notes.append(f"| {d} | {len(sub)} | {wins / len(sub) * 100:.0f}% | {lo * 100:.0f}-{hi * 100:.0f}% | {target * 100:.0f}% | {med} | {top} |")
    gap = sum(g * n for g, n in gaps) / sum(n for _, n in gaps)

    notes.append("\n## Напряжение по волнам: средний минимум ХП, по danger\n| Волна | " + " | ".join(f"d{d}" for d in sorted({r.get('danger', 0) for r in rs})) + " | Цель | Правка урона |\n|---|" + "---|" * (len({r.get('danger', 0) for r in rs}) + 2))
    dmg_mul = ov.get("WAVE_EARLY_DAMAGE", {}).get("mul_list", [1.0] * 15)
    for w in range(1, 16):
        cells = []
        for d in sorted({r.get("danger", 0) for r in rs}):
            vals = [x["min_hp_ratio"] for r in rs if r.get("danger", 0) == d for x in r["waves"] if x["w"] == w]
            cells.append(f"{statistics.mean(vals):.2f}" if len(vals) >= 3 else "-")
        pooled = [x["min_hp_ratio"] for r in rs for x in r["waves"] if x["w"] == w]
        if len(pooled) < 12:
            notes.append(f"| {w} | " + " | ".join(cells) + " | - | - |")
            continue
        factor = clamp(1.0 + (statistics.mean(pooled) - HP_TARGET[w - 1]), 0.9, 1.15)
        factor = 1.0 + (factor - 1.0) * a.max_step
        dmg_mul[w - 1] = round(clamp(dmg_mul[w - 1] * factor, 0.5, 3.0), 4)
        notes.append(f"| {w} | " + " | ".join(cells) + f" | {HP_TARGET[w - 1]:.2f} | x{factor:.2f} |")
    ov["WAVE_EARLY_DAMAGE"] = {"mul_list": dmg_mul}

    step = 1.0 + clamp(gap * 0.5, -0.1, 0.12) * a.max_step
    for k in ("WAVE_HP_GROWTH", "WAVE_DAMAGE_GROWTH", "BOSS_HP_MULT", "ENEMY_DAMAGE_MULT"):
        set_mul(ov, k, step ** (0.5 if k.startswith("WAVE_") else 1.0), 0.5, 3.0)
    notes.append(f"\nОбщая жёсткость: разрыв с целью {gap * 100:+.0f} п.п. -> шаг x{step:.3f} (рост HP/урона волн, HP боссов, урон врагов)")

    hero_mean = {}
    for r in rs:
        hero_mean.setdefault(r["hero"], []).append(r["fz"])
    hero_n = {h: len(v) for h, v in hero_mean.items()}
    hero_mean = {h: statistics.mean(v) for h, v in hero_mean.items()}
    visits = [r.get("shop_visits", 0) for r in rs]
    vm = statistics.mean(visits)
    var_v = statistics.pvariance(visits) or 1.0
    res0 = [r["fz"] - hero_mean[r["hero"]] for r in rs]
    mr = statistics.mean(res0)
    slope_v = sum((v - vm) * (x - mr) for v, x in zip(visits, res0)) / len(rs) / var_v

    notes.append("\n## Герои (фитнес z относительно среднего, победы)\n| Герой | Забегов | z | Побед | Правка |\n|---|---|---|---|---|")
    for h in sorted(hero_mean, key=lambda x: -hero_mean[x]):
        sub = [r for r in rs if r["hero"] == h]
        n = len(sub)
        z = hero_mean[h] * math.sqrt(n)
        act = ""
        if n >= 8 and abs(z) > 1.5:
            factor = 1.0 - 0.06 * clamp(z / 2, -2, 2) * a.max_step
            ov.setdefault("_hero_scale", {})[h] = round(clamp(ov.get("_hero_scale", {}).get(h, 1.0) * factor, 0.4, 2.0), 4)
            act = f"сила героя x{factor:.2f}"
        elif n < 8:
            act = "мало забегов"
        notes.append(f"| {h} | {n} | {hero_mean[h]:+.2f} | {sum(r['result'] == 'win' for r in sub) / n * 100:.0f}% | {act} |")

    ab = json.load(open(a.ab)) if a.ab and os.path.exists(a.ab) else {}
    manual = []
    for title, ids_of, prefix, manual_set in (
            ("Предметы", lambda r: list(r["items"].keys()), "ITEMS", set(META["manual_items"])),
            ("Оружие", lambda r: sorted({w["id"] for w in r["weapons"]}), "WEAPONS", set(META["manual_weapons"]))):
        eff, cnt = effects(rs, ids_of, hero_mean, slope_v, vm)
        notes.append(f"\n## {title}: вклад в фитнес z (поправка на героя и визиты в Ларёк; A/B приоритетнее)\n| Что | Забегов | Вклад | Источник | Правка |\n|---|---|---|---|---|")
        for k in sorted(set(eff) | {x.split(':', 1)[1] for x in ab if x.startswith(prefix.lower()[:-1] + ":")}, key=lambda x: -eff.get(x, 0)):
            key_ab = ("item:" if prefix == "ITEMS" else "weapon:") + k
            if key_ab in ab and ab[key_ab]["n"] >= 8:
                v, src, n = ab[key_ab]["dz"], "A/B", ab[key_ab]["n"]
                strength = 1.0
            else:
                v, src, n = eff.get(k, 0.0), "присутствие", cnt.get(k, 0)
                strength = 0.5
            if k in manual_set:
                manual.append(f"{prefix.lower()}:{k} ({v:+.2f}, {src}, n={n})")
                notes.append(f"| {k} | {n} | {v:+.2f} | {src} | ручная проверка |")
                continue
            act = ""
            if abs(v) > 0.18:
                factor = 1.0 - 0.25 * clamp(v, -0.6, 0.6) * strength * a.max_step
                ov.setdefault("_scale", {}).setdefault(prefix, {})
                ov["_scale"][prefix][k] = round(clamp(ov["_scale"][prefix].get(k, 1.0) * factor, 0.4, 2.0), 4)
                act = f"сила x{factor:.2f}"
            notes.append(f"| {k} | {n} | {v:+.2f} | {src} | {act} |")
    notes.append("\n## Ручная проверка (зависят от умения игрока, бот их оценивает слепо; автоматически не правятся)\n" + ("\n".join("- " + m for m in manual) or "- пусто"))

    text = "\n".join(notes)
    out = a.out or os.path.join(a.dirs[0], "ADVISE.md")
    open(out, "w").write(text)
    if not a.dry:
        json.dump(ov, open(a.override, "w"), indent=1, ensure_ascii=False)
    print(text[:2500])
    print("\nоверрайд:", a.override, "(dry, файл не записан)" if a.dry else "")
    return ov


if __name__ == "__main__":
    main()
