#!/usr/bin/env python3
"""ОБУЧЕНИЕ БОТА v2: эволюция всего - манёвров (brain.json) и закупки/карточек/оружия/рерроллов (policy.json) -
плюс обучение «цены» каждого предмета и оружия (policy.json: items, weapons) по исходам забегов.
  python3 tools/bot/train2.py --gens 12 --pop 10 --runs 12 --jobs 8 --tag a
Фитнес забега: победа, пройденные волны, доля ХП (насколько неубиваем), скорость убоя босса; нормируется внутри каждого danger.
Все кандидаты поколения играют одинаковых героев/сиды/danger."""
import argparse, glob, itertools, json, os, random, sys, time, statistics, copy
sys.path.insert(0, os.path.dirname(__file__))
from pool import Pool, godot_cmd, ROOT
from train import RANGES as BRAIN_RANGES, DEFAULT as BRAIN_DEFAULT
from botlib import load_runs, normalize, mean_by_danger
import ceiling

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


def update_values(runs, genome, lr, explore, min_n=10, shrink=10.0):
    """Цена предмета/оружия по рандомизированному шуму цен (оценка наклона, как в эволюционных стратегиях): шум назначается
    случайно, поэтому нет ошибки выжившего («кто дольше живёт, тот больше купил»). Поправка на героя и число визитов в Ларёк."""
    if len(runs) < 40 or explore <= 0:
        return
    hero_mean = {}
    for r in runs:
        hero_mean.setdefault(r["hero"], []).append(r["fz"])
    hero_mean = {h: statistics.mean(v) for h, v in hero_mean.items()}
    visits = [r.get("shop_visits", 0) for r in runs]
    vm = statistics.mean(visits)
    res_all = [r["fz"] - hero_mean[r["hero"]] for r in runs]
    var_v = statistics.pvariance(visits) or 1.0
    slope_v = sum((v - vm) * (x - statistics.mean(res_all)) for v, x in zip(visits, res_all)) / len(runs) / var_v
    for kind in ("items", "weapons"):
        samples = {}
        for r, x, v in zip(runs, res_all, visits):
            for ident, nz in r.get("noise", {}).get(kind, {}).items():
                samples.setdefault(ident, []).append((nz, x - slope_v * (v - vm)))
        for ident, pts in samples.items():
            n = len(pts)
            if n < min_n:
                continue
            mn = statistics.mean(p[0] for p in pts)
            mr = statistics.mean(p[1] for p in pts)
            var_n = sum((p[0] - mn) ** 2 for p in pts) / n or 1.0
            slope = sum((p[0] - mn) * (p[1] - mr) for p in pts) / n / var_n
            effect = slope * explore
            step = lr * explore * max(-1.0, min(1.0, effect / 0.15)) * n / (n + shrink)
            cur = genome[kind].get(ident, 0.0)
            genome[kind][ident] = max(-25.0, min(25.0, cur * 0.92 + step))


def write_genome(g, brain_path, policy_path):
    json.dump({k: round(v, 3) for k, v in g["brain"].items()}, open(brain_path, "w"), indent=1)
    json.dump({"params": {k: round(v, 4) for k, v in g["params"].items()}, "items": {k: round(v, 3) for k, v in g["items"].items()},
               "weapons": {k: round(v, 3) for k, v in g["weapons"].items()}}, open(policy_path, "w"), indent=1)


def read_genome(d):
    g = {"brain": {**BRAIN_DEFAULT, **json.load(open(os.path.join(d, "brain.json")))}, "params": dict(POLICY_DEFAULTS), "items": {}, "weapons": {}}
    pj = json.load(open(os.path.join(d, "policy.json")))
    g["params"].update(pj.get("params", {})); g["items"] = pj.get("items", {}); g["weapons"] = pj.get("weapons", {})
    return g


def chunk_done(d, skill, seed, count):
    return all(os.path.exists(os.path.join(d, f"{skill}_s{seed}_r{j}.json")) for j in range(count))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gens", type=int, default=12, help="0 = бесконечно, пока не появится файл tools/bot/STOP"); ap.add_argument("--pop", type=int, default=10)
    ap.add_argument("--runs", type=int, default=12); ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--seed", type=int, default=11); ap.add_argument("--dangers", default="0,1,2,3,4,5")
    ap.add_argument("--explore", type=float, default=4.0); ap.add_argument("--lr", type=float, default=0.6)
    ap.add_argument("--tag", default=""); ap.add_argument("--balance", default=None)
    ap.add_argument("--resume", action="store_true", help="стартовать от текущих brain.json/policy.json")
    ap.add_argument("--resume_dir", default=None, help="продолжить прерванное обучение из папки train2_...: уже сделанные забеги не повторяются")
    ap.add_argument("--skill", default="pro")
    ap.add_argument("--min_run_gens", type=int, default=0, help="с --until_converged: не выходить, пока в этом запуске не сыграно столько поколений")
    ap.add_argument("--until_converged", action="store_true", help="выйти с кодом 10, когда обучение сошлось (для автопилота)")
    ap.add_argument("--balance_file", default=None, help="оверрайд баланса, перечитывается каждое поколение (пустой {} = без оверрайда)")
    a = ap.parse_args()
    rng = random.Random(a.seed + (int(time.time()) if a.resume_dir else 0))
    base = {"brain": {**BRAIN_DEFAULT, **(json.load(open(BRAIN)) if os.path.exists(BRAIN) else {})}, "params": dict(POLICY_DEFAULTS), "items": {}, "weapons": {}}
    if (a.resume or a.resume_dir) and os.path.exists(POLICY):
        pj = json.load(open(POLICY))
        base["params"].update(pj.get("params", {})); base["items"] = pj.get("items", {}); base["weapons"] = pj.get("weapons", {})
    if a.resume_dir:
        run_dir = os.path.abspath(a.resume_dir)
    else:
        run_dir = os.path.join(ROOT, "tools", "_bot_runs", "train2_" + time.strftime("%Y%m%d_%H%M%S") + (("_" + a.tag) if a.tag else ""))
        os.makedirs(run_dir)
    pop = [base] + [mutate(base, 0.25, rng) for _ in range(a.pop - 1)]
    pool_runs = []
    history = []
    key = lambda g: json.dumps([[k, round(v, 2)] for k, v in sorted(g["brain"].items())] + [[k, round(v, 2)] for k, v in sorted(g["params"].items())])
    evals = {}
    shared = {"items": base["items"], "weapons": base["weapons"]}
    stop_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "STOP")
    chunk_file = os.path.join(run_dir, "chunking.json")
    if os.path.exists(chunk_file):
        single_from = json.load(open(chunk_file))["single_from"]
    else:
        single_from = len({os.path.basename(d).split("_")[0] for d in glob.glob(os.path.join(run_dir, "g*_c*"))})
        json.dump({"single_from": single_from}, open(chunk_file, "w"))
    gens_run = 0
    for gen in itertools.count():
        if a.gens and gen >= a.gens:
            break
        existing = sorted(glob.glob(os.path.join(run_dir, f"g{gen:02d}_c*")), key=lambda x: int(x.rsplit("_c", 1)[1]))
        if existing:
            pop = [read_genome(d) for d in existing]
            for g in pop:
                g["items"], g["weapons"] = shared["items"], shared["weapons"]
        per_proc = 1 if gen >= single_from else max(1, a.runs // 3)
        balance = None
        if a.balance_file and os.path.exists(a.balance_file) and json.load(open(a.balance_file)):
            balance = a.balance_file
        elif a.balance:
            balance = a.balance
        dirs = []
        for i, g in enumerate(pop):
            d = existing[i] if existing else os.path.join(run_dir, f"g{gen:02d}_c{i}")
            if not existing:
                os.makedirs(d)
                write_genome(g, os.path.join(d, "brain.json"), os.path.join(d, "policy.json"))
            dirs.append(d)

        def missing_jobs():
            out = []
            for i, d in enumerate(dirs):
                for k in range(0, a.runs, per_proc):
                    seed = 1000 * gen + k + 1
                    count = min(per_proc, a.runs - k)
                    if not chunk_done(d, a.skill, seed, count):
                        out.append((godot_cmd(a.skill, seed, count, d, "all", os.path.join(d, "brain.json"), a.dangers,
                                              os.path.join(d, "policy.json"), a.explore, balance), os.path.join(d, f"log_{seed}.log"), f"c{i}"))
            return out

        status = lambda: "Обучение v2:\n" + "\n".join("- " + h for h in history[-10:])
        for attempt in range(3):
            jobs = missing_jobs()
            if not jobs:
                break
            Pool(f"Обучение v2: поколение {gen + 1}/{a.gens or "∞"}" + (f" (повтор {attempt})" if attempt else ""), a.jobs, status).run(jobs)
        per_cand = [load_runs(d) for d in dirs]
        normalize([r for rs in per_cand for r in rs])
        gen_wins = 0
        gen_total = 0
        for i, rs in enumerate(per_cand):
            fit = mean_by_danger(rs) if rs else -9.0
            wins = sum(r["result"] == "win" for r in rs)
            e = evals.setdefault(key(pop[i]), {"g": pop[i], "fits": [], "wins": 0, "n": 0})
            e["fits"].append(fit); e["wins"] += wins; e["n"] += len(rs)
            gen_wins += wins
            gen_total += len(rs)
            pool_runs += rs
        ranked = sorted((evals[key(g)] for g in pop), key=lambda e: -statistics.mean(e["fits"]))
        top = ranked[0]
        line = (f"поколение {gen + 1}: лидер {statistics.mean(top['fits']):+.2f}z (побед {top['wins']}/{top['n']}), медиана "
                f"{statistics.median(statistics.mean(e['fits']) for e in ranked):+.2f}z, побед за поколение {gen_wins}/{gen_total}")
        print(line, flush=True); history.append(line)
        champ = max((e for e in evals.values() if len(e["fits"]) >= 2), key=lambda e: statistics.mean(e["fits"]), default=top)
        best = champ["g"]
        update_values(pool_runs[-4 * a.pop * a.runs:], best, a.lr, a.explore)
        shared = {"items": best["items"], "weapons": best["weapons"]}
        write_genome(best, BRAIN, POLICY)
        pool_runs = pool_runs[-3000:]
        json.dump(pool_runs, open(os.path.join(run_dir, "pool_runs.json"), "w"))
        if os.path.exists(stop_file):
            print("найден tools/bot/STOP: останавливаюсь после этого поколения", flush=True)
            break
        gens_run += 1
        if a.until_converged and gens_run >= a.min_run_gens:
            ok, why = ceiling.converged(run_dir)
            print(f"сходимость: {why}", flush=True)
            if ok:
                print("обучение сошлось, выхожу для правки баланса", flush=True)
                sys.exit(10)
        if os.path.isdir(os.path.join(run_dir, f"g{gen + 1:02d}_c0")):
            continue
        elite = [e["g"] for e in ranked[: max(2, a.pop // 4)]]
        rate = 0.25 * (1 - gen / a.gens) + 0.05 if a.gens else 0.07
        pop = elite + [mutate(cross(rng.choice(elite), rng.choice(elite), rng), rate, rng) for _ in range(a.pop - len(elite))]
        for g in pop:
            g["items"], g["weapons"] = shared["items"], shared["weapons"]
    open(os.path.join(run_dir, "TRAIN.md"), "w").write("\n".join(history) + "\n")
    print("готово: brain.json и policy.json обновлены", flush=True)


if __name__ == "__main__":
    main()
