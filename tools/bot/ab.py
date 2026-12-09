#!/usr/bin/env python3
"""ПАРНЫЙ A/B ПРЕДМЕТОВ И ОРУЖИЯ: один герой, сид и danger, в одном забеге предмет выдан на старте, в другом нет (рандомизация без ошибки выжившего).
  python3 tools/bot/ab.py --ids item:sandwich,weapon:lighter --pairs 8 --jobs 6      # все предметы и оружие: --ids all
Результат: <папка>/AB.md и tools/bot/ab_effects.json ({"item:id": {"dz", "n", ...}}), его читает advise.py (--ab)."""
import argparse, json, os, statistics, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from pool import Pool, godot_cmd, ROOT
from botlib import load_runs, normalize

META = json.load(open(os.path.join(os.path.dirname(__file__), "meta.json")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="all"); ap.add_argument("--pairs", type=int, default=8); ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--dangers", default="0,1,2,3,4,5"); ap.add_argument("--balance", default=None); ap.add_argument("--skill", default="pro")
    ap.add_argument("--seed0", type=int, default=500); ap.add_argument("--tag", default="")
    a = ap.parse_args()
    ids = [f"item:{i}" for i in META["items"]] + [f"weapon:{w}" for w in META["weapons"]] if a.ids == "all" else a.ids.split(",")
    out = os.path.join(ROOT, "tools", "_bot_runs", "ab_" + time.strftime("%Y%m%d_%H%M%S") + (("_" + a.tag) if a.tag else ""))
    jobs = []
    for ident in ids:
        d = os.path.join(out, ident.replace(":", "_"))
        os.makedirs(d)
        for k in range(a.pairs):
            seed = a.seed0 + k
            jobs.append((godot_cmd(a.skill, seed, 2, d, "all", None, a.dangers, None, 0.0, a.balance, (f"--ab={ident}",)), os.path.join(d, f"log_{seed}.log"), ident))
    Pool(f"A/B: {len(ids)} объектов x {a.pairs} пар", a.jobs).run(jobs)
    effects, lines = {}, ["# A/B: что даёт предмет/оружие при прочих равных (z = разница фитнеса в пределах danger)\n", "| Что | Пар | Победы с / без | Δ z | Δ ХП мин | Δ волна |", "|---|---|---|---|---|---|"]
    all_runs = []
    per = {}
    for ident in ids:
        rs = load_runs(os.path.join(out, ident.replace(":", "_")))
        per[ident] = rs
        all_runs += rs
    normalize(all_runs)
    for ident, rs in per.items():
        pairs = {}
        for r in rs:
            pairs.setdefault((r["seed"], r["run"] // 2), {})[r["ab_arm"]] = r
        diffs = [(p["with"], p["without"]) for p in pairs.values() if "with" in p and "without" in p]
        if not diffs:
            continue
        dz = statistics.mean(w["fz"] - n["fz"] for w, n in diffs)
        ww = sum(w["result"] == "win" for w, _ in diffs)
        nw = sum(n["result"] == "win" for _, n in diffs)
        hp = statistics.mean(statistics.mean(x["min_hp_ratio"] for x in w["waves"]) - statistics.mean(x["min_hp_ratio"] for x in n["waves"]) for w, n in diffs if w["waves"] and n["waves"])
        wv = statistics.mean(w["wave"] - n["wave"] for w, n in diffs)
        effects[ident] = {"dz": round(dz, 3), "n": len(diffs), "win_with": ww, "win_without": nw, "hp": round(hp, 3), "wave": round(wv, 2)}
        lines.append(f"| {ident} | {len(diffs)} | {ww} / {nw} | {dz:+.2f} | {hp:+.2f} | {wv:+.1f} |")
    open(os.path.join(out, "AB.md"), "w").write("\n".join(lines) + "\n")
    path = os.path.join(ROOT, "tools", "bot", "ab_effects.json")
    old = json.load(open(path)) if os.path.exists(path) else {}
    old.update(effects)
    json.dump(old, open(path, "w"), indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
