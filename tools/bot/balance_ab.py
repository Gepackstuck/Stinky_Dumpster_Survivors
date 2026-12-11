#!/usr/bin/env python3
"""Парная контрольная ферма двух оверрайдов баланса: те же герои, сиды и danger.
Смотрит на ранние смерти (до 3-й волны) и напряжение по ХП на волнах 1-2.
  python3 tools/bot/balance_ab.py --a base.json --b candidate.json --reps 6 --jobs 10
  python3 tools/bot/balance_ab.py --a base.json --b candidate.json --reps 10 --max_wave 3"""
import argparse, json, math, os, statistics, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from pool import Pool, godot_cmd, ROOT
from botlib import load_runs, normalize
from train3 import TRAIN_CONDS, SEED_TRAIN, cond_seed


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def summary(rs):
    n = len(rs)
    early = [r for r in rs if r["result"] == "death" and r["wave"] <= 2]
    hp12 = [w["min_hp_ratio"] for r in rs for w in r["waves"] if w["w"] <= 2 and w.get("min_hp_ratio") is not None]
    return {"n": n, "wins": sum(r["result"] == "win" for r in rs), "wave": statistics.mean(r["wave"] for r in rs) if rs else 0.0,
            "early": len(early), "early_pct": 100.0 * len(early) / max(n, 1), "hp12": statistics.mean(hp12) if hp12 else 0.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--reps", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=10)
    ap.add_argument("--dangers", default="")
    ap.add_argument("--brain", default=os.path.join(ROOT, "tools", "bot", "brain.json"))
    ap.add_argument("--policy", default=os.path.join(ROOT, "tools", "bot", "policy.json"))
    ap.add_argument("--brain_b", default="")
    ap.add_argument("--policy_b", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--max_wave", type=int, default=0)
    a = ap.parse_args()
    out = os.path.join(ROOT, "tools", "_bot_runs", "balance_ab_" + time.strftime("%Y%m%d_%H%M%S") + (("_" + a.tag) if a.tag else ""))
    da, db = os.path.join(out, "A"), os.path.join(out, "B")
    for d in (da, db):
        os.makedirs(d, exist_ok=True)
    conds = TRAIN_CONDS
    if a.dangers:
        keep = {int(x) for x in a.dangers.split(",")}
        conds = [c for c in conds if c[1] in keep]
    jobs = []
    for rep in range(a.reps):
        for idx, (hero, danger, give) in enumerate(conds):
            seed = cond_seed(SEED_TRAIN, idx) + rep * 1000003
            extra = ((f"--give={give}",) if give else ()) + ((f"--max_wave={a.max_wave}",) if a.max_wave else ())
            for tag, d, ov, br, pl in (("A", da, a.a, a.brain, a.policy), ("B", db, a.b, a.brain_b or a.brain, a.policy_b or a.policy)):
                jobs.append((godot_cmd("pro", seed, 1, d, hero, br, str(danger), pl, 0.0, ov, extra),
                             os.path.join(d, f"log_{seed}.log"), tag))
    Pool(f"Контроль баланса: {a.reps} повторов x {len(conds)} условий", a.jobs).run(jobs)

    ra, rb = load_runs(da), load_runs(db)
    normalize(ra + rb)
    pa, pb = {r["seed"]: r for r in ra}, {r["seed"]: r for r in rb}
    seeds = sorted(set(pa) & set(pb))
    pair = [(pa[s], pb[s]) for s in seeds]
    sa, sb = summary(ra), summary(rb)
    only_early_a = sum(1 for x, y in pair if x["result"] == "death" and x["wave"] <= 2 and not (y["result"] == "death" and y["wave"] <= 2))
    only_early_b = sum(1 for x, y in pair if y["result"] == "death" and y["wave"] <= 2 and not (x["result"] == "death" and x["wave"] <= 2))
    p = mcnemar(only_early_a, only_early_b)
    dw = [y["wave"] - x["wave"] for x, y in pair]
    se = statistics.pstdev(dw) / math.sqrt(len(dw)) if len(dw) > 1 else 0.0
    lines = [f"# Контроль баланса: {os.path.basename(a.a)} против {os.path.basename(a.b)}", "",
             f"- пар (одинаковые сиды): {len(pair)}",
             f"- прогоны остановлены после волны {a.max_wave} (победы не считаются)" if a.max_wave else "- полные забеги",
             f"- A: побед {sa['wins']}/{sa['n']}, ср. волна {sa['wave']:.2f}, ранних смертей {sa['early']} ({sa['early_pct']:.1f}%), ХП волн 1-2 {sa['hp12']:.2f}",
             f"- B: побед {sb['wins']}/{sb['n']}, ср. волна {sb['wave']:.2f}, ранних смертей {sb['early']} ({sb['early_pct']:.1f}%), ХП волн 1-2 {sb['hp12']:.2f}",
             f"- разошлись по ранней смерти: A умер, B выжил - {only_early_a}; наоборот - {only_early_b}; McNemar p = {p:.3f}",
             f"- средняя волна: B к A {statistics.mean(dw):+.2f} (ошибка ±{1.96 * se:.2f})", "",
             "| danger | пар | ранних A | ранних B | ср. волна A | ср. волна B |",
             "|---|---|---|---|---|---|"]
    for d in sorted({x["danger"] for x, y in pair}):
        rows = [(x, y) for x, y in pair if x["danger"] == d]
        ea = sum(1 for x, y in rows if x["result"] == "death" and x["wave"] <= 2)
        eb = sum(1 for x, y in rows if y["result"] == "death" and y["wave"] <= 2)
        lines.append(f"| d{d} | {len(rows)} | {ea} | {eb} | {statistics.mean(x['wave'] for x, y in rows):.1f} | {statistics.mean(y['wave'] for x, y in rows):.1f} |")
    report = "\n".join(lines) + "\n"
    open(os.path.join(out, "AB.md"), "w").write(report)
    json.dump({"file_a": os.path.basename(a.a), "file_b": os.path.basename(a.b), "n": len(pair), "a": sa, "b": sb,
               "only_early_a": only_early_a, "only_early_b": only_early_b, "p": round(p, 4),
               "dwave": round(statistics.mean(dw), 2), "dwave_err": round(1.96 * se, 2),
               "at": time.strftime("%Y-%m-%d %H:%M")}, open(os.path.join(out, "AB.json"), "w"), ensure_ascii=False, indent=1)
    print(report)


if __name__ == "__main__":
    main()
