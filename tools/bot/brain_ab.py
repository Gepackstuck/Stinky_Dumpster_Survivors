#!/usr/bin/env python3
"""ПАРНЫЙ A/B ДВУХ МОЗГОВ: одинаковые сиды, герои и сложности, два разных мозга.
Отвечает на вопрос «бот действительно стал играть лучше?», а не «повезло в поколении».
  python3 tools/bot/brain_ab.py --a <папка с brain.json и policy.json> --b <папка> --pairs 48 --jobs 6
Результат: tools/_bot_runs/brain_ab_<время>/AB.md (победы, волна, фитнес, McNemar)."""
import argparse, json, math, os, statistics, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from pool import Pool, godot_cmd, ROOT
from botlib import load_runs, normalize


def mcnemar(b, c):
    """Точный двусторонний p-value: b пар, где выиграл A, c - где выиграл B."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
    ap.add_argument("--pairs", type=int, default=48); ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--dangers", default="0,1,2,3,4,5"); ap.add_argument("--skill", default="pro")
    ap.add_argument("--balance", default=None); ap.add_argument("--seed0", type=int, default=700000)
    a = ap.parse_args()
    out = os.path.join(ROOT, "tools", "_bot_runs", "brain_ab_" + time.strftime("%Y%m%d_%H%M%S"))
    da, db = os.path.join(out, "A"), os.path.join(out, "B")
    for d in (da, db):
        os.makedirs(d, exist_ok=True)
    jobs = []
    for k in range(a.pairs):
        seed = a.seed0 + k * 7 + 13
        for tag, d, src in (("A", da, a.a), ("B", db, a.b)):
            jobs.append((godot_cmd(a.skill, seed, 1, d, "all", os.path.join(src, "brain.json"), a.dangers, os.path.join(src, "policy.json"), 0.0, a.balance),
                         os.path.join(d, f"log_{seed}.log"), tag))
    Pool(f"A/B мозгов: {a.pairs} пар", a.jobs).run(jobs)

    ra, rb = load_runs(da), load_runs(db)
    normalize(ra + rb)
    pa = {r["seed"]: r for r in ra}
    pb = {r["seed"]: r for r in rb}
    seeds = sorted(set(pa) & set(pb))
    pair = [(pa[s], pb[s]) for s in seeds]
    n = len(pair)
    wa = sum(1 for x, y in pair if x["result"] == "win")
    wb = sum(1 for x, y in pair if y["result"] == "win")
    only_a = sum(1 for x, y in pair if x["result"] == "win" and y["result"] != "win")
    only_b = sum(1 for x, y in pair if y["result"] == "win" and x["result"] != "win")
    p = mcnemar(only_a, only_b)
    dwave = [y["wave"] - x["wave"] for x, y in pair]
    dfz = [y["fz"] - x["fz"] for x, y in pair]
    dhp = [statistics.mean([w.get("min_hp_ratio") or 0 for w in y["waves"]]) - statistics.mean([w.get("min_hp_ratio") or 0 for w in x["waves"]])
           for x, y in pair if x["waves"] and y["waves"]]
    se_wave = statistics.pstdev(dwave) / math.sqrt(len(dwave)) if len(dwave) > 1 else 0.0
    se_fz = statistics.pstdev(dfz) / math.sqrt(len(dfz)) if len(dfz) > 1 else 0.0

    lines = [f"# A/B мозгов: {os.path.basename(a.a)} против {os.path.basename(a.b)}",
             "", f"- пар (одинаковые сиды): {n}", f"- побед A: {wa} ({100 * wa / max(1, n):.1f}%), побед B: {wb} ({100 * wb / max(1, n):.1f}%)",
             f"- разошлись: A выиграл, B проиграл - {only_a}; наоборот - {only_b}; McNemar p = {p:.3f}",
             f"- средняя волна: B к A {statistics.mean(dwave):+.2f} (ошибка ±{1.96 * se_wave:.2f})",
             f"- фитнес (z внутри danger): B к A {statistics.mean(dfz):+.2f} (ошибка ±{1.96 * se_fz:.2f})",
             f"- минимум ХП по волнам: B к A {statistics.mean(dhp):+.3f}" if dhp else "- минимум ХП: нет данных",
             "", "| danger | пар | побед A | побед B | ср. волна A | ср. волна B |", "|---|---|---|---|---|---|"]
    for d in range(6):
        rows = [(x, y) for x, y in pair if x.get("danger") == d]
        if not rows:
            continue
        lines.append(f"| d{d} | {len(rows)} | {sum(1 for x, y in rows if x['result'] == 'win')} | {sum(1 for x, y in rows if y['result'] == 'win')} "
                     f"| {statistics.mean(x['wave'] for x, y in rows):.1f} | {statistics.mean(y['wave'] for x, y in rows):.1f} |")
    report = "\n".join(lines) + "\n"
    open(os.path.join(out, "AB.md"), "w").write(report)
    json.dump({"a": os.path.basename(a.a), "b": os.path.basename(a.b), "n": n, "win_a": wa, "win_b": wb,
               "only_a": only_a, "only_b": only_b, "p": round(p, 4),
               "dwave": round(statistics.mean(dwave), 2), "dwave_err": round(1.96 * se_wave, 2),
               "dfz": round(statistics.mean(dfz), 2), "dfz_err": round(1.96 * se_fz, 2),
               "at": time.strftime("%Y-%m-%d %H:%M")}, open(os.path.join(out, "AB.json"), "w"), ensure_ascii=False, indent=1)
    print(report)


if __name__ == "__main__":
    main()
