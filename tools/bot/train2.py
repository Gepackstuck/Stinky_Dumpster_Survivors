#!/usr/bin/env python3
"""ОБУЧЕНИЕ БОТА v2: эволюция всего - манёвров (brain.json) и закупки/карточек/оружия/рерроллов (policy.json) -
плюс обучение «цены» каждого предмета и оружия (policy.json: items, weapons) по исходам забегов.
  python3 tools/bot/train2.py --gens 12 --pop 10 --runs 12 --jobs 8 --tag a
Фитнес забега: победа, пройденные волны, доля ХП (насколько неубиваем), скорость убоя босса. Все кандидаты поколения играют одинаковых героев/сиды."""
import argparse, json, os, random, sys, time, glob, statistics, math, copy
sys.path.insert(0, os.path.dirname(__file__))
from pool import Pool, godot_cmd, ROOT
from train import RANGES as BRAIN_RANGES, DEFAULT as BRAIN_DEFAULT

BRAIN = os.path.join(ROOT, "tools", "bot", "brain.json")
POLICY = os.path.join(ROOT, "tools", "bot", "policy.json")
POLICY_DEFAULTS = json.load(open(os.path.join(os.path.dirname(__file__), "policy_defaults.json")))
SPECIAL = {"card_tier_k": (0.0, 1.0), "safety_w9": (0.0, 0.5), "safety_w12": (0.0, 0.5), "wp_keep_off": (0.0, 1.0), "wp_swap_mult": (1.0, 3.0),
           "wp_weak_skip": (0.3, 1.2), "rr_cap": (1.0, 25.0), "rr_below": (0.0, 25.0), "rr_min_wave": (1.0, 6.0), "rr_reserve": (0.0, 80.0),
           "rr_wave": (0.0, 15.0), "lock_min": (0.0, 25.0), "cb_other": (0.0, 3.0), "it_build_scale": (0.0, 3.0), "it_shoes": (0.0, 100.0)}


def prange(k, v):
    if k in SPECIAL:
        return SPECIAL[k]
    if k.startswith("bw_"):
        return (0.0, 4.0)
    if v > 0:
        return (0.0, max(v * 3.0, 1.0))
    if v < 0:
        return (min(v * 3.0, -1.0), 0.0)
    return (-5.0, 15.0)


PRANGES = {k: prange(k, v) for k, v in POLICY_DEFAULTS.items()}


def mutate(g, rate, rng, p_each=0.25):
    c = copy.deepcopy(g)
    for k, (lo, hi) in BRAIN_RANGES.items():
        if rng.random() < p_each:
            c["brain"][k] = min(hi, max(lo, c["brain"][k] + rng.gauss(0, (hi - lo) * rate)))
    for k, (lo, hi) in PRANGES.items():
        if rng.random() < p_each:
            c["params"][k] = min(hi, max(lo, c["params"][k] + rng.gauss(0, (hi - lo) * rate)))
    return c


def cross(a, b, rng):
    return {"brain": {k: (a["brain"][k] if rng.random() < 0.5 else b["brain"][k]) for k in BRAIN_RANGES},
            "params": {k: (a["params"][k] if rng.random() < 0.5 else b["params"][k]) for k in PRANGES},
            "items": a["items"], "weapons": a["weapons"]}


def run_fitness(r):
    ws = [w for w in r["waves"] if w["w"] >= 3]
    hp = statistics.mean(w["min_hp_ratio"] for w in ws) if ws else 0.0
    win = r["result"] == "win"
    last = r["waves"][-1] if r["waves"] else {"sec": 0}
    progress = 1.0 if win else min(1.0, last.get("sec", 0) / 90.0)
    boss_speed = max(0.0, 1.0 - last.get("sec", 90) / 90.0) if win else 0.0
    return 6.0 * win + (r["wave"] - 1) + progress + 4.0 * hp + 2.0 * boss_speed + 0.5 * r.get("hp_end_ratio", 0)


def load_runs(d):
    return [json.load(open(p)) for p in glob.glob(os.path.join(d, "*_s*_r*.json"))]


def update_values(history_runs, genome, lr, min_n=6, shrink=8.0):
    """Цена предмета/оружия: насколько забеги с ним лучше забегов без него (со сдвигом к нулю при малой выборке)."""
    if len(history_runs) < 40:
        return
    mean_f = statistics.mean(r["fit"] for r in history_runs)
    for kind, key in (("items", "items"), ("weapons", "weapons")):
        with_f = {}
        for r in history_runs:
            ids = set(r[key].keys()) if kind == "items" else {w["id"] for w in r["weapons"]}
            for i in ids:
                with_f.setdefault(i, []).append(r["fit"])
        for i, fs in with_f.items():
            if len(fs) < min_n:
                continue
            effect = (statistics.mean(fs) - mean_f) * len(fs) / (len(fs) + shrink)
            cur = genome[kind].get(i, 0.0)
            genome[kind][i] = max(-25.0, min(25.0, cur * 0.85 + lr * effect))


def write_genome(g, brain_path, policy_path):
    json.dump({k: round(v, 3) for k, v in g["brain"].items()}, open(brain_path, "w"), indent=1)
    json.dump({"params": {k: round(v, 4) for k, v in g["params"].items()}, "items": {k: round(v, 3) for k, v in g["items"].items()},
               "weapons": {k: round(v, 3) for k, v in g["weapons"].items()}}, open(policy_path, "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gens", type=int, default=12); ap.add_argument("--pop", type=int, default=10)
    ap.add_argument("--runs", type=int, default=12); ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--seed", type=int, default=11); ap.add_argument("--danger", type=int, default=1)
    ap.add_argument("--explore", type=float, default=4.0); ap.add_argument("--lr", type=float, default=0.6)
    ap.add_argument("--tag", default=""); ap.add_argument("--balance", default=None)
    ap.add_argument("--resume", action="store_true"); ap.add_argument("--skill", default="pro")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    base = {"brain": {**BRAIN_DEFAULT, **(json.load(open(BRAIN)) if os.path.exists(BRAIN) else {})}, "params": dict(POLICY_DEFAULTS), "items": {}, "weapons": {}}
    if a.resume and os.path.exists(POLICY):
        pj = json.load(open(POLICY))
        base["params"].update(pj.get("params", {})); base["items"] = pj.get("items", {}); base["weapons"] = pj.get("weapons", {})
    run_dir = os.path.join(ROOT, "tools", "_bot_runs", "train2_" + time.strftime("%Y%m%d_%H%M%S") + (("_" + a.tag) if a.tag else ""))
    os.makedirs(run_dir)
    pop = [base] + [mutate(base, 0.25, rng) for _ in range(a.pop - 1)]
    pool_runs = []
    history = []
    key = lambda g: json.dumps([sorted(g["brain"].items()), sorted(g["params"].items())])
    evals = {}
    per_proc = max(1, a.runs // 3)
    for gen in range(a.gens):
        jobs, dirs = [], []
        for i, g in enumerate(pop):
            d = os.path.join(run_dir, f"g{gen:02d}_c{i}")
            os.makedirs(d)
            write_genome(g, os.path.join(d, "brain.json"), os.path.join(d, "policy.json"))
            dirs.append(d)
            for k in range(0, a.runs, per_proc):
                seed = 1000 * gen + k + 1
                jobs.append((godot_cmd(a.skill, seed, min(per_proc, a.runs - k), d, "all", os.path.join(d, "brain.json"), a.danger,
                                       os.path.join(d, "policy.json"), a.explore, a.balance), os.path.join(d, f"log_{seed}.log"), f"c{i}"))
        status = lambda: "Обучение v2:\n" + "\n".join("- " + h for h in history[-10:])
        Pool(f"Обучение v2: поколение {gen + 1}/{a.gens}", a.jobs, status).run(jobs)
        for i, d in enumerate(dirs):
            rs = load_runs(d)
            for r in rs:
                r["fit"] = run_fitness(r)
            fit = statistics.mean(r["fit"] for r in rs) if rs else -1.0
            wins = sum(r["result"] == "win" for r in rs)
            e = evals.setdefault(key(pop[i]), {"g": pop[i], "fits": [], "wins": 0, "n": 0})
            e["fits"].append(fit); e["wins"] += wins; e["n"] += len(rs)
            pool_runs += rs
        ranked = sorted((evals[key(g)] for g in pop), key=lambda e: -statistics.mean(e["fits"]))
        top = ranked[0]
        allr = [r for r in pool_runs if r["skill"] == a.skill]
        line = (f"поколение {gen + 1}: лидер {statistics.mean(top['fits']):.2f} (побед {top['wins']}/{top['n']}), медиана "
                f"{statistics.median(statistics.mean(e['fits']) for e in ranked):.2f}, побед всего за поколение "
                f"{sum(e['wins'] for e in ranked) if False else sum(1 for r in pool_runs[-a.pop * a.runs:] if r['result'] == 'win')}/{a.pop * a.runs}")
        print(line, flush=True); history.append(line)
        champ = max((e for e in evals.values() if len(e["fits"]) >= 2), key=lambda e: statistics.mean(e["fits"]), default=top)
        best = champ["g"]
        update_values(pool_runs, best, a.lr)
        write_genome(best, BRAIN, POLICY)
        elite = [e["g"] for e in ranked[: max(2, a.pop // 4)]]
        for g in elite:
            g["items"], g["weapons"] = best["items"], best["weapons"]
        rate = 0.25 * (1 - gen / max(1, a.gens)) + 0.05
        pop = elite + [mutate(cross(rng.choice(elite), rng.choice(elite), rng), rate, rng) for _ in range(a.pop - len(elite))]
        for g in pop:
            g["items"], g["weapons"] = best["items"], best["weapons"]
        json.dump(pool_runs[-3000:], open(os.path.join(run_dir, "pool_runs.json"), "w"))
    open(os.path.join(run_dir, "TRAIN.md"), "w").write("\n".join(history) + "\n")
    print("готово: brain.json и policy.json обновлены")


if __name__ == "__main__":
    main()
