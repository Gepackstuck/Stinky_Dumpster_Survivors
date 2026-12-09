#!/usr/bin/env python3
"""СУРРОГАТ БАЛАНСА: планирует эксперимент (латинский гиперкуб по 8 общим ручкам баланса, ±25%), гоняет ферму в каждой точке, по всем забегам
строит модель «ручки -> шанс победы по danger» (логистическая регрессия с ридж-штрафом) и ищет значения ручек, дающие целевые винрейты.
Выход: tools/bot/surrogate_candidate.json ({"knobs": {имя: ln-множитель относительно принятого оверрайда}}) и SURROGATE.md. Кандидата проверяет balance_loop.py на ферме.
  python3 tools/bot/surrogate.py --points 16 --per_hero 3 --jobs 11"""
import argparse, glob, json, math, os, random, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from botlib import load_runs, TARGET_WIN
from pool import ROOT

HERE = os.path.dirname(os.path.abspath(__file__))
ACCEPTED = os.path.join(HERE, "balance_override.json")
KNOBS = ["WAVE_HP_GROWTH", "WAVE_DAMAGE_GROWTH", "BOSS_HP_MULT", "ENEMY_DAMAGE_MULT", "ENEMY_HP_MULT", "WAVE_HP_QUAD", "WAVE_DAMAGE_QUAD", "WAVE_ENEMIES_PER_WAVE"]
SPAN = 0.25


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-max(-30, min(30, z))))


def latin(points, dims, rng):
    cols = []
    for _ in range(dims):
        perm = list(range(points)); rng.shuffle(perm)
        cols.append([(p + rng.random()) / points for p in perm])
    return [[math.log(1 - SPAN) + (math.log(1 + SPAN) - math.log(1 - SPAN)) * cols[d][i] for d in range(dims)] for i in range(points)]


def fit(rows, ridge=2.0, iters=2500, lr=0.15):
    nk = len(KNOBS)
    a = [0.0] * 6
    b = [0.0] * nk
    n = len(rows)
    for _ in range(iters):
        ga = [0.0] * 6
        gb = [0.0] * nk
        for x, d, y in rows:
            p = sigmoid(a[d] + sum(b[k] * x[k] for k in range(nk)))
            e = p - y
            ga[d] += e
            for k in range(nk):
                gb[k] += e * x[k]
        for d in range(6):
            a[d] -= lr * ga[d] / n
        for k in range(nk):
            b[k] -= lr * (gb[k] / n + ridge * b[k] / n)
    return a, b


def solve(a, b, rng, reg=0.05):
    nk = len(KNOBS)
    lo, hi = math.log(1 - SPAN), math.log(1 + SPAN)

    def loss(x):
        return sum((sigmoid(a[d] + sum(b[k] * x[k] for k in range(nk))) - TARGET_WIN[d]) ** 2 for d in range(6)) + reg * sum(v * v for v in x)
    best = [0.0] * nk
    bl = loss(best)
    for _ in range(20000):
        cand = [min(hi, max(lo, v + rng.gauss(0, 0.04))) for v in best] if rng.random() < 0.7 else [rng.uniform(lo, hi) for _ in range(nk)]
        cl = loss(cand)
        if cl < bl:
            best, bl = cand, cl
    return best, bl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--points", type=int, default=16); ap.add_argument("--per_hero", type=int, default=3); ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    rng = random.Random(int(time.time()))
    design = latin(a.points, len(KNOBS), rng)
    base = json.load(open(ACCEPTED)) if os.path.exists(ACCEPTED) else {}
    stamp = time.strftime("%Y%m%d_%H%M%S")
    work = os.path.join(ROOT, "tools", "_bot_runs", f"surrogate_{stamp}")
    os.makedirs(work)
    rows = []
    for j, x in enumerate(design):
        ov = json.loads(json.dumps(base))
        for k, name in enumerate(KNOBS):
            cur = ov.get(name, {"mul": 1.0})
            cur = cur if isinstance(cur, dict) else {"mul": 1.0}
            ov[name] = {"mul": cur.get("mul", 1.0) * math.exp(x[k])}
        path = os.path.join(work, f"design_{j:02d}.json")
        json.dump(ov, open(path, "w"))
        tag = f"sur{stamp}_{j:02d}"
        subprocess.run([sys.executable, "-u", os.path.join(HERE, "farm.py"), "--plan", f"pro={a.per_hero}", "--per_hero", "--jobs", str(a.jobs), "--balance", path, "--tag", tag], cwd=ROOT, stdout=subprocess.DEVNULL)
        d = sorted(glob.glob(os.path.join(ROOT, "tools", "_bot_runs", f"*_{tag}")))[-1]
        for r in load_runs(d):
            rows.append((x, r.get("danger", 0), 1.0 if r["result"] == "win" else 0.0))
        print(f"точка {j + 1}/{a.points}: забегов {len(rows)}", flush=True)
    al, bl_ = fit(rows)
    x, loss = solve(al, bl_, rng)
    pred0 = [sigmoid(al[d]) for d in range(6)]
    pred1 = [sigmoid(al[d] + sum(bl_[k] * x[k] for k in range(len(KNOBS)))) for d in range(6)]
    json.dump({"knobs": {n: round(v, 4) for n, v in zip(KNOBS, x)}, "t": time.time()}, open(os.path.join(HERE, "surrogate_candidate.json"), "w"), indent=1)
    lines = ["# Суррогат баланса", "", f"Точек {a.points}, забегов {len(rows)}", "", "| Ручка | Влияние на логит победы (на 1.0 ln-множителя) | Предложенный множитель |", "|---|---|---|"]
    lines += [f"| {n} | {bl_[k]:+.2f} | x{math.exp(x[k]):.3f} |" for k, n in enumerate(KNOBS)]
    lines += ["", "| Danger | Сейчас | Предсказание после | Цель |", "|---|---|---|---|"] + [f"| {d} | {pred0[d] * 100:.0f}% | {pred1[d] * 100:.0f}% | {TARGET_WIN[d] * 100:.0f}% |" for d in range(6)]
    open(os.path.join(work, "SURROGATE.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
