#!/usr/bin/env python3
"""ЦИКЛ БАЛАНСА С ПРОВЕРКОЙ. Для каждого цикла: ферма на текущем (принятом) оверрайде -> advise.py строит кандидат -> ферма кандидата на ТЕХ ЖЕ
сидах/героях/danger -> сравнение с целями по danger (интервалы Уилсона) -> принять или откатить (и уменьшить шаг).
Оверрайды версиями: tools/bot/balance_overrides/balance_override_NNN.json; принятый копируется в tools/bot/balance_override.json.
  python3 tools/bot/balance_loop.py --cycles 3 --per_hero 6 --jobs 8 --max_step 1.0
Бот в ферме играет финальным мозгом (tools/bot/brain.json, policy.json) без шума цен."""
import argparse, glob, json, math, os, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from botlib import load_runs, wilson, TARGET_WIN
import ceiling
from pool import ROOT

HERE = os.path.dirname(os.path.abspath(__file__))
VERS = os.path.join(HERE, "balance_overrides")
ACCEPTED = os.path.join(HERE, "balance_override.json")
STATE = os.path.join(HERE, "balance_loop_state.json")


def farm(tag, override, a):
    cmd = [sys.executable, "-u", os.path.join(HERE, "farm.py"), "--plan", f"pro={a.per_hero}", "--per_hero", "--jobs", str(a.jobs), "--dangers", a.dangers, "--tag", tag]
    if override:
        cmd += ["--balance", override]
    subprocess.run(cmd, check=True)
    return sorted(glob.glob(os.path.join(ROOT, "tools", "_bot_runs", f"*_{tag}")))[-1]


def score(d):
    """Сумма |победы - цель| по danger с весом числа забегов (меньше = ближе к цели) и подробности."""
    runs = load_runs(d)
    total, n_all, rows = 0.0, 0, []
    for dg in sorted({r.get("danger", 0) for r in runs}):
        sub = [r for r in runs if r.get("danger", 0) == dg]
        wins = sum(r["result"] == "win" for r in sub)
        lo, hi = wilson(wins, len(sub))
        target = TARGET_WIN.get(dg, 0.5)
        miss = 0.0 if lo <= target <= hi else min(abs(lo - target), abs(hi - target))
        total += miss * len(sub)
        n_all += len(sub)
        rows.append(f"d{dg}: {wins}/{len(sub)} ({wins / len(sub) * 100:.0f}%, {lo * 100:.0f}-{hi * 100:.0f}%) цель {target * 100:.0f}%")
    return total / max(n_all, 1), rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycles", type=int, default=3); ap.add_argument("--per_hero", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=8); ap.add_argument("--dangers", default="0,1,2,3,4,5")
    ap.add_argument("--max_step", type=float, default=None); ap.add_argument("--tag", default="loop")
    ap.add_argument("--force", action="store_true", help="не проверять, что обучение бота сошлось")
    a = ap.parse_args()
    run_dir = ceiling.latest_run_dir()
    if run_dir:
        ok, why = ceiling.converged(run_dir)
        print(f"обучение бота ({os.path.basename(run_dir)}): {'сошлось' if ok else 'ЕЩЁ УЧИТСЯ'}; {why}")
        if not ok and not a.force:
            sys.exit("отказ: бот ещё учится, правки баланса по нему были бы правками под тупость бота (--force, чтобы всё равно запустить)")
    os.makedirs(VERS, exist_ok=True)
    existing = sorted(glob.glob(os.path.join(VERS, "balance_override_*.json")))
    version = int(existing[-1][-8:-5]) if existing else 0
    if not os.path.exists(ACCEPTED):
        json.dump({}, open(ACCEPTED, "w"))
    if not existing:
        shutil.copy(ACCEPTED, os.path.join(VERS, "balance_override_000.json"))
    log = [f"# Цикл баланса {time.strftime('%Y-%m-%d %H:%M')}\n"]
    base_dir = farm(f"{a.tag}_base", ACCEPTED, a)
    base_score, base_rows = score(base_dir)
    log += ["Базовая ферма: " + base_dir, *("- " + r for r in base_rows), f"Невязка с целями: {base_score:.3f}\n"]
    step = a.max_step if a.max_step is not None else (json.load(open(STATE))["step"] if os.path.exists(STATE) else 1.0)
    for cycle in range(1, a.cycles + 1):
        version += 1
        cand = os.path.join(VERS, f"balance_override_{version:03d}.json")
        shutil.copy(ACCEPTED, cand)
        subprocess.run([sys.executable, os.path.join(HERE, "advise.py"), base_dir, "--override", cand, "--max_step", str(step)], check=True, stdout=subprocess.DEVNULL)
        sur_path = os.path.join(HERE, "surrogate_candidate.json")
        if os.path.exists(sur_path):
            sur = json.load(open(sur_path))["knobs"]
            ov, acc = json.load(open(cand)), json.load(open(ACCEPTED))
            for name, x in sur.items():
                cur = acc.get(name, {"mul": 1.0})
                cur = cur if isinstance(cur, dict) else {"mul": 1.0}
                ov[name] = {"mul": round(cur.get("mul", 1.0) * math.exp(step * x), 4)}
            json.dump(ov, open(cand, "w"), indent=1, ensure_ascii=False)
        new_dir = farm(f"{a.tag}_c{cycle}", cand, a)
        new_score, new_rows = score(new_dir)
        better = new_score < base_score - 0.005
        log += [f"## Цикл {cycle}: кандидат {os.path.basename(cand)}, шаг x{step:.2f}", *("- " + r for r in new_rows),
                f"Невязка {base_score:.3f} -> {new_score:.3f}: {'ПРИНЯТО' if better else 'ОТКАТ'}\n"]
        if better:
            shutil.copy(cand, ACCEPTED)
            base_dir, base_score = new_dir, new_score
        else:
            step *= 0.5
        json.dump({"step": min(1.0, step * 1.5) if better else step}, open(STATE, "w"))
        open(os.path.join(HERE, "balance_loop_log.md"), "a").write("\n".join(log) + "\n")
        print("\n".join(log[-8:]), flush=True)
        log = []
    print("готово, журнал tools/bot/balance_loop_log.md")


if __name__ == "__main__":
    main()
