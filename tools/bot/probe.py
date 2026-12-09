#!/usr/bin/env python3
"""ПОИСК ЭКСПЛОЙТОВ: бот с текущим мозгом играет вырожденно (afk - стоит на месте, только закупается; nodash - без рывка) на фиксированных условиях.
Если afk выигрывает заметную долю забегов - дыра в игре (можно пройти не играя). Результаты: tools/bot/probe_results.json."""
import argparse, glob, json, os, sys, time, statistics
sys.path.insert(0, os.path.dirname(__file__))
from pool import Pool, godot_cmd, ROOT

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11); ap.add_argument("--modes", default="afk,nodash"); ap.add_argument("--runs", type=int, default=36)
    a = ap.parse_args()
    bal = os.path.join(HERE, "balance_override.json")
    balance = bal if os.path.exists(bal) and json.load(open(bal)) else None
    results = json.load(open(os.path.join(HERE, "probe_results.json"))) if os.path.exists(os.path.join(HERE, "probe_results.json")) else []
    for mode in a.modes.split(","):
        out = os.path.join(ROOT, "tools", "_bot_runs", f"probe_{time.strftime('%Y%m%d_%H%M%S')}_{mode}")
        os.makedirs(out)
        jobs = [(godot_cmd("pro", s, 1, out, "all", None, "0,1,2,3,4,5", None, 0.0, balance, (f"--probe={mode}",)), os.path.join(out, f"log_{s}.log"), mode) for s in range(90001, 90001 + a.runs)]
        Pool(f"Проба {mode}", a.jobs).run(jobs)
        rs = [json.load(open(p)) for p in glob.glob(os.path.join(out, "*_s*_r*.json"))]
        by = {d: [r for r in rs if r.get("danger") == d] for d in range(6)}
        row = {"t": time.strftime("%Y-%m-%d %H:%M"), "mode": mode, "n": len(rs), "win": round(100 * sum(r["result"] == "win" for r in rs) / max(len(rs), 1), 1),
               "wave": round(statistics.mean(r["wave"] for r in rs), 2) if rs else 0,
               "by_danger": {d: round(100 * sum(r["result"] == "win" for r in v) / max(len(v), 1), 1) for d, v in by.items()}}
        results.append(row)
        json.dump(results, open(os.path.join(HERE, "probe_results.json"), "w"), ensure_ascii=False, indent=1)
        print(row, flush=True)


if __name__ == "__main__":
    main()
