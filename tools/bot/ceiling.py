#!/usr/bin/env python3
"""ПОТОЛОК БОТА: не упирается ли винрейт в тупость бота, а не в сложность игры. По забегам обучения (в поколении все кандидаты играют одни и те же
условия: герой, сид, danger):
- оракул: доля условий, где выиграл ХОТЯ БЫ ОДИН кандидат (если оракул сильно выше среднего - бот вариативен и недоигрывает);
- лучшая тройка кандидатов поколения;
- тренд: растёт ли винрейт популяции от поколения к поколению (пока растёт, бот ещё учится и ему нельзя доверять баланс).
  python3 tools/bot/ceiling.py [папка_train2_...]    -> печать; функция converged() нужна balance_loop.py"""
import glob, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(__file__))
from pool import ROOT


def gens(run_dir):
    out = {}
    for d in sorted(glob.glob(os.path.join(run_dir, "g*_c*"))):
        g = int(os.path.basename(d).split("_")[0][1:])
        cand = os.path.basename(d).split("_")[1]
        rs = []
        for p in glob.glob(os.path.join(d, "*_s*_r*.json")):
            try:
                rs.append(json.load(open(p)))
            except Exception:
                pass
        out.setdefault(g, {})[cand] = rs
    return out


def gen_tag(cands):
    tags = [r.get("balance_tag", "") for rs in cands.values() for r in rs]
    return max(set(tags), key=tags.count) if tags else ""


def report(run_dir):
    G = gens(run_dir)
    lines, pop_rates, tags = [], [], []
    for g in sorted(G):
        cands = G[g]
        full = [c for c, rs in cands.items() if rs]
        if len(full) < 2:
            continue
        cond = {}
        for c, rs in cands.items():
            for r in rs:
                cond.setdefault((r["seed"], r["run"]), {})[c] = r["result"] == "win"
        complete = {k: v for k, v in cond.items() if len(v) >= len(full) - 1}
        if not complete:
            continue
        mean = statistics.mean(statistics.mean(v.values()) for v in complete.values())
        oracle = statistics.mean(1.0 if any(v.values()) else 0.0 for v in complete.values())
        per = sorted((statistics.mean(1.0 if cond[k].get(c) else 0.0 for k in complete if c in cond[k]) for c in full), reverse=True)
        top3 = statistics.mean(per[:3])
        pop_rates.append(mean)
        tags.append(gen_tag(cands))
        lines.append(f"поколение {g + 1}: средняя доля побед {mean * 100:.0f}%, лучшая тройка {top3 * 100:.0f}%, оракул (хоть один выиграл) {oracle * 100:.0f}%, условий {len(complete)}")
    tail = 0
    for t in reversed(tags):
        if t != tags[-1]:
            break
        tail += 1
    return lines, pop_rates[len(pop_rates) - tail:] if tags else []


def converged(run_dir, min_gens=8, window=4, eps=0.015):
    result = assessment(run_dir, min_gens, window, eps)
    return result["status"] == "plateau", result["why"]


def assessment(run_dir, min_gens=8, window=4, eps=0.015):
    from training_guard import read, trend
    samples, identity, last_gen = [], None, None
    for path in sorted(glob.glob(os.path.join(run_dir, "generation_*.json"))):
        record = read(path)
        current = (record["balance_sha256"], record["code_sha256"], record["protocol"])
        if current != identity or (last_gen is not None and record["gen"] != last_gen + 1):
            samples = []
        identity, last_gen = current, record["gen"]
        samples.append(record["condition_rates"])
    return trend(samples, min_gens, window, eps)


def latest_run_dir():
    ds = [d for d in glob.glob(os.path.join(ROOT, "tools", "_bot_runs", "train2_2*")) if os.path.isdir(d)]
    return max(ds, key=os.path.getmtime) if ds else None


if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else latest_run_dir()
    lines, _ = report(d)
    print("\n".join(lines))
    print(converged(d))
