#!/usr/bin/env python3
"""ЖИВАЯ ПАНЕЛЬ БОТОВ: локальный сервер с диаграммами по всем забегам (обучение, герои, оружие, предметы, прокачка, враги, волны, сборки, баланс).
Обновляется сама каждые 5 секунд по свежим прогонам. Открыть: http://127.0.0.1:8765  (запуск: python3 tools/bot/dashboard.py)"""
import glob, json, os, re, statistics, subprocess, sys, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0, os.path.dirname(__file__))
from botlib import run_fitness, TARGET_WIN, wilson
from train import RANGES as BRAIN_RANGES, DEFAULT as BRAIN_DEFAULT
from advise import HP_TARGET
from pool import mem_free_mb
import ceiling
from dashboard_progress import build_progress
from pathlib import Path
from itertools import chain
import local_analyst
import movement_report
import balance_lab
import enemy_learning

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RUNS = os.path.join(ROOT, "tools", "_bot_runs")
PAUSE = os.path.join(ROOT, "tools", "bot", "PAUSE")
STOP = os.path.join(ROOT, "tools", "bot", "STOP")
PORT = int(os.environ.get("BOT_DASH_PORT", "8765"))
CACHE = {}
GEN_TOTAL = 144
CONV = {}
DIR_CACHE = {}
LOCK = threading.Lock()
SNAP = {"t": 0, "data": {}}


def compact(r, src):
    waves = [{"w": w["w"], "kind": w.get("kind"), "hp": w.get("min_hp_ratio"), "kills": w.get("kills", 0), "level": w.get("level"), "earned": w.get("earned", 0),
              "dmg": round(w.get("dmg", 0), 1), "src": w.get("src", {}), "dealt": w.get("dealt", {}), "kills_by": w.get("kills_by", {}), "sec": w.get("sec"),
              "weapons": w.get("weapons", [])} for w in r.get("waves", [])]
    return {"hero": r["hero"], "danger": r.get("danger", 0), "result": r["result"], "wave": r["wave"], "killer": r.get("killer", ""), "level": r.get("level", 0),
            "build": r.get("build", ""), "weapons": r.get("weapons", []), "items": r.get("items", {}), "bought_log": r.get("bought_log", []), "cards": r.get("cards", []),
            "kills_by": r.get("kills_by", {}), "dealt": r.get("dealt", {}), "waves": waves, "src": src, "fit": run_fitness(r), "game_sec": r.get("game_sec", 0),
            "ab": r.get("ab", ""), "arm": r.get("ab_arm", ""), "explore": r.get("explore", 0), "seed": r.get("seed"), "run": r.get("run"), "sets": r.get("sets", {}),
            "hp_end": r.get("hp_end_ratio", 0), "rerolls": r.get("rerolls", 0), "styles": r.get("styles", {}), "balance_tag": r.get("balance_tag", ""), "policy_tag": r.get("policy_tag", ""),
            "metrics": {"level": r.get("level"), "hp_pct": 100 * r["hp_end_ratio"] if r.get("hp_end_ratio") is not None else None,
                        "max_hp": r.get("max_hp_end"), "duration": r.get("game_sec"), "wall_duration": r.get("real_sec"), "kills": r.get("kills"),
                        "damage": sum(r["dealt"].values()) if isinstance(r.get("dealt"), dict) else None,
                        "taken": sum(w["dmg"] for w in r["waves"]) if r.get("waves") and all(isinstance(w.get("dmg"), (int, float)) for w in r["waves"]) else None,
                        "earned": sum(w["earned"] for w in r["waves"]) if r.get("waves") and all(isinstance(w.get("earned"), (int, float)) for w in r["waves"]) else None,
                        "dashes": r.get("dashes"), "ults": r.get("ults"), "rerolls": r.get("rerolls"),
                        "clean_waves": r.get("clean_waves"), "shop_visits": r.get("shop_visits")}}


def load_all():
    seen = set()
    folders = [p for p in Path(RUNS).iterdir() if p.is_dir() and p.name != "balance_lab" and not p.name.startswith("enemy_learning")] if Path(RUNS).is_dir() else []
    paths = chain(glob.glob(os.path.join(RUNS, "*_s*_r*.json")),
                  (p for folder in folders for p in glob.glob(str(folder / "**" / "*_s*_r*.json"), recursive=True)))
    for p in paths:
        if "/b_t" in p or "/b_test" in p:
            continue
        seen.add(p)
        try:
            mt = os.path.getmtime(p)
        except OSError:
            continue
        c = CACHE.get(p)
        if c and c[0] == mt:
            continue
        try:
            r = json.load(open(p))
        except Exception:
            continue
        rel = os.path.relpath(p, RUNS).split(os.sep)
        sub = rel[1] if len(rel) > 2 else ""
        if rel[0].startswith(("train2_", "train3_")):
            kind = "gate" if sub.startswith("gate_g") else "bench" if sub.startswith("bench_g") else "train"
        elif rel[0].startswith("ab_"):
            kind = "ab"
        elif rel[0].startswith("probe_"):
            kind = "probe"
        elif rel[0].startswith("surrogate_") or "_sur" in rel[0]:
            kind = "surrogate"
        else:
            kind = "farm"
        src = {"kind": kind, "dir": rel[0], "sub": sub, "mtime": mt, "path": os.path.relpath(p, RUNS)}
        CACHE[p] = (mt, compact(r, src))
    for p in list(CACHE):
        if p not in seen:
            del CACHE[p]
    return [c[1] for c in CACHE.values()]


def zscore(runs):
    by = {}
    for r in runs:
        by.setdefault(r["danger"], []).append(r["fit"])
    st = {d: (statistics.mean(v), statistics.pstdev(v) or 1.0) for d, v in by.items()}
    for r in runs:
        r["fz"] = (r["fit"] - st[r["danger"]][0]) / st[r["danger"]][1]


def pct(a, b):
    return round(100.0 * a / b, 1) if b else 0.0


def agg_basic(rs):
    w = sum(r["result"] == "win" for r in rs)
    return {"n": len(rs), "win": pct(w, len(rs)), "wave": round(statistics.mean(r["wave"] for r in rs), 2) if rs else 0, "fz": round(statistics.mean(r["fz"] for r in rs), 3) if rs else 0}


def hp_mean(rs):
    vals = [w["hp"] for r in rs for w in r["waves"] if w["w"] >= 3 and w["hp"] is not None]
    return round(statistics.mean(vals), 3) if vals else 0


def training(runs, bench_runs):
    tr = [r for r in runs if r["src"]["kind"] == "train"]
    if not tr:
        return {}
    latest = max({r["src"]["dir"] for r in tr}, key=lambda d: max(x["src"]["mtime"] for x in tr if x["src"]["dir"] == d))
    tr = [r for r in tr if r["src"]["dir"] == latest]
    gens = {}
    for r in tr:
        g = int(r["src"]["sub"].split("_")[0][1:])
        gens.setdefault(g, []).append(r)
    series = []
    for g in sorted(gens):
        rs = gens[g]
        cands = {}
        for r in rs:
            cands.setdefault(r["src"]["sub"], []).append(r)
        cw = {c: pct(sum(x["result"] == "win" for x in v), len(v)) for c, v in cands.items()}
        cond = {}
        for r in rs:
            cond.setdefault((r["seed"], r["run"]), []).append(r["result"] == "win")
        oracle = pct(sum(any(v) for v in cond.values()), len(cond))
        byd = {d: pct(sum(x["result"] == "win" for x in rs if x["danger"] == d), sum(1 for x in rs if x["danger"] == d)) for d in range(6)}
        series.append({"gen": g + 1, "n": len(rs), "win": pct(sum(r["result"] == "win" for r in rs), len(rs)), "best": max(cw.values()) if cw else 0,
                       "oracle": oracle, "wave": round(statistics.mean(r["wave"] for r in rs), 2), "fz": round(statistics.mean(r["fz"] for r in rs), 3),
                       "hp": hp_mean(rs),
                       "by_danger": byd, "cands": len(cands)})
    last = max(gens)
    cur = {}
    for r in gens[last]:
        cur.setdefault(r["src"]["sub"], []).append(r)
    cands = [{"id": c.split("_")[1], "n": len(v), "win": pct(sum(x["result"] == "win" for x in v), len(v)), "wave": round(statistics.mean(x["wave"] for x in v), 1)} for c, v in sorted(cur.items())]
    bench = []
    for sub in sorted({r["src"]["sub"] for r in bench_runs if r["src"]["dir"] == latest}):
        rs = [r for r in bench_runs if r["src"]["dir"] == latest and r["src"]["sub"] == sub]
        bench.append({"gen": int(sub.split("_g")[1]) + 1, "n": len(rs), "win": pct(sum(r["result"] == "win" for r in rs), len(rs)), "wave": round(statistics.mean(r["wave"] for r in rs), 2),
                      "hp": hp_mean(rs)})
    hist = []
    hp = os.path.join(RUNS, latest, "history.json")
    if os.path.exists(hp):
        try:
            hist = json.load(open(hp))[-12:]
        except Exception:
            pass
    probes = []
    pp = os.path.join(HERE, "probe_results.json")
    if os.path.exists(pp):
        try:
            probes = json.load(open(pp))[-12:]
        except Exception:
            pass
    bench_heroes = []
    if bench:
        sub = f"bench_g{bench[-1]['gen'] - 1:02d}"
        rs = [r for r in bench_runs if r["src"]["dir"] == latest and r["src"]["sub"] == sub]
        byh = {}
        for r in rs:
            byh.setdefault(r["hero"], []).append(r)
        bench_heroes = [{"hero": h, "n": len(v), "win": pct(sum(x["result"] == "win" for x in v), len(v)), "wave": round(statistics.mean(x["wave"] for x in v), 1)}
                        for h, v in sorted(byh.items())]
    return {"dir": latest, "series": series, "cands": cands, "gen": last + 1, "bench": bench, "bench_heroes": bench_heroes, "history": hist, "probes": probes}


def heroes(runs):
    out = {}
    for h in sorted({r["hero"] for r in runs}):
        rs = [r for r in runs if r["hero"] == h]
        row = agg_basic(rs)
        row["hero"] = h
        row["level"] = round(statistics.mean(r["level"] for r in rs), 1)
        row["by_danger"] = {d: pct(sum(x["result"] == "win" for x in rs if x["danger"] == d), sum(1 for x in rs if x["danger"] == d)) for d in range(6)}
        row["n_danger"] = {d: sum(1 for x in rs if x["danger"] == d) for d in range(6)}
        out[h] = row
    return list(out.values())


def objects(runs, kind):
    base = agg_basic(runs)
    table = {}
    for r in runs:
        ids = {w["id"] for w in r["weapons"]} if kind == "weapon" else set(r["items"].keys())
        for i in ids:
            table.setdefault(i, []).append(r)
    rows = []
    for i, rs in table.items():
        b = agg_basic(rs)
        dmg = 0.0
        if kind == "weapon":
            dmg = statistics.mean(r["dealt"].get(i, 0.0) for r in rs)
        tiers = {}
        if kind == "weapon":
            for r in rs:
                for w in r["weapons"]:
                    if w["id"] == i:
                        tiers[w["tier"]] = tiers.get(w["tier"], 0) + 1
        first = {}
        for r in rs:
            for rec in r["bought_log"]:
                if rec[1] == i:
                    first.setdefault(r["result"], []).append(rec[0])
                    break
        rows.append({"id": i, "n": b["n"], "win": b["win"], "wave": b["wave"], "dz": round(b["fz"], 3), "dmg": round(dmg), "tiers": tiers,
                     "buy_wave": round(statistics.mean([x for v in first.values() for x in v]), 1) if first else None})
    rows.sort(key=lambda x: -x["n"])
    return {"base": base, "rows": rows}


def levelups(runs):
    picks = {}
    by_wave = {}
    offered = {}
    for r in runs:
        for w, lvl, cid, tier, offers in r["cards"]:
            picks.setdefault(cid, {"n": 0, "tiers": {}})
            picks[cid]["n"] += 1
            picks[cid]["tiers"][tier] = picks[cid]["tiers"].get(tier, 0) + 1
            by_wave.setdefault(w, {})
            by_wave[w][cid] = by_wave[w].get(cid, 0) + 1
            for o in offers:
                oid = o.split(":")[0]
                offered[oid] = offered.get(oid, 0) + 1
    rows = [{"id": k, "n": v["n"], "offered": offered.get(k, 0), "tiers": v["tiers"]} for k, v in picks.items()]
    rows.sort(key=lambda x: -x["n"])
    # стат-карточки у победителей и проигравших
    win_pick, lose_pick = {}, {}
    for r in runs:
        tgt = win_pick if r["result"] == "win" else lose_pick
        for c in r["cards"]:
            tgt[c[2]] = tgt.get(c[2], 0) + 1
    nw = max(1, sum(r["result"] == "win" for r in runs))
    nl = max(1, sum(r["result"] != "win" for r in runs))
    for row in rows:
        row["per_win"] = round(win_pick.get(row["id"], 0) / nw, 2)
        row["per_lose"] = round(lose_pick.get(row["id"], 0) / nl, 2)
    return {"rows": rows, "by_wave": {str(k): v for k, v in sorted(by_wave.items())}}


def enemies(runs):
    kills, killers, hurt = {}, {}, {}
    death_wave = {}
    for r in runs:
        for k, v in r["kills_by"].items():
            kills[k] = kills.get(k, 0) + v
        if r["result"] == "death":
            killers[r["killer"] or "?"] = killers.get(r["killer"] or "?", 0) + 1
            death_wave.setdefault(r["killer"] or "?", {})
            death_wave[r["killer"] or "?"][r["wave"]] = death_wave[r["killer"] or "?"].get(r["wave"], 0) + 1
        for w in r["waves"]:
            for k, v in w["src"].items():
                hurt[k or "?"] = hurt.get(k or "?", 0) + v
    nruns = max(1, len(runs))
    names = set(kills) | set(killers) | set(hurt)
    rows = [{"id": k, "kills": kills.get(k, 0), "killer": killers.get(k, 0), "hurt": round(hurt.get(k, 0), 1), "hurt_run": round(hurt.get(k, 0) / nruns, 2), "death_wave": death_wave.get(k, {})} for k in names]
    rows.sort(key=lambda x: -(x["hurt"] + x["killer"] * 50))
    wave_death = {}
    for r in runs:
        if r["result"] == "death":
            wave_death.setdefault(r["wave"], {})
            wave_death[r["wave"]][r["danger"]] = wave_death[r["wave"]].get(r["danger"], 0) + 1
    return {"rows": rows[:60], "wave_death": {str(k): v for k, v in sorted(wave_death.items())}}


def waves(runs):
    out = {}
    for d in range(6):
        sub = [r for r in runs if r["danger"] == d]
        curve = []
        for w in range(1, 16):
            xs = [x for r in sub for x in r["waves"] if x["w"] == w and x["hp"] is not None]
            curve.append({"w": w, "hp": round(statistics.mean(x["hp"] for x in xs), 3) if len(xs) >= 3 else None,
                          "kills": round(statistics.mean(x["kills"] for x in xs), 1) if xs else None, "level": round(statistics.mean(x["level"] for x in xs if x["level"]), 1) if xs else None,
                          "earned": round(statistics.mean(x["earned"] for x in xs), 1) if xs else None, "dmg": round(statistics.mean(x["dmg"] for x in xs), 1) if xs else None,
                          "target": HP_TARGET[w - 1], "n": len(xs)})
        out[d] = curve
    return out


def builds(runs):
    wins = sorted((r for r in runs if r["result"] == "win" and r["explore"] == 0 or r["result"] == "win"), key=lambda r: -r["fit"])[:12]
    top = [{"hero": r["hero"], "danger": r["danger"], "wave": r["wave"], "fit": round(r["fit"], 1), "weapons": [f'{w["id"]}:{w["tier"]}' for w in r["weapons"]], "items": len(r["items"]),
            "level": r["level"], "hp_end": r["hp_end"], "sets": r["sets"]} for r in wins]
    cells = {}
    for r in runs:
        if r["result"] != "win" or not r["weapons"]:
            continue
        main = max(r["weapons"], key=lambda w: r["dealt"].get(w["id"], 0))["id"]
        cell = (main, r["build"])
        if cell not in cells or r["fit"] > cells[cell]["fit"]:
            cells[cell] = {"main": main, "build": r["build"], "fit": round(r["fit"], 1), "hero": r["hero"], "danger": r["danger"], "wave": r["wave"], "weapons": [f'{w["id"]}:{w["tier"]}' for w in r["weapons"]]}
    return {"top": top, "archive": sorted(cells.values(), key=lambda c: -c["fit"])[:40]}


def run_card(r, details=False):
    src = r["src"]
    match = re.match(r"g(\d+)_(c\d+)", src.get("sub", ""))
    out = {"id": ":".join(str(x) for x in (src.get("dir", ""), src.get("sub", ""), r["hero"], r["danger"], r.get("seed"), r.get("run"))),
           "hero": r["hero"], "danger": r["danger"], "wave": r["wave"], "result": r["result"], "killer": r["killer"],
           "t": src["mtime"], "level": r.get("metrics", {}).get("level", r["level"]), "generation": int(match[1]) + 1 if match else None,
           "candidate": match[2] if match else None, "weapons": [f'{w["id"]}:{w["tier"]}' for w in r["weapons"]],
           "metrics": r.get("metrics", {}), "run_path": src.get("path")}
    if details:
        received = {}
        for wave in r["waves"]:
            for source, damage in (wave.get("src") or {}).items():
                received[source] = received.get(source, 0) + damage
        out.update(items=r["items"], cards=[{"wave": c[0], "level": c[1], "id": c[2], "tier": c[3]} for c in r["cards"] if len(c) >= 4],
                   build=r["build"], fit=r["fit"], dealt=r["dealt"], received=received, seed=r.get("seed"), run=r.get("run"),
                   waves=[{k: w.get(k) for k in ("w", "hp", "kills", "level", "earned", "dmg", "sec", "src")} for w in r["waves"]])
    return out


def victory_stats(runs):
    wins = [r for r in runs if r["result"] == "win"]
    keys = ("hp_pct", "max_hp", "duration", "kills", "damage", "taken", "earned", "dashes", "ults", "rerolls", "clean_waves", "shop_visits")
    averages, metric_n = {}, {}
    for key in ("level",) + keys:
        vals = [r.get("metrics", {}).get(key) for r in wins]
        vals = [v for v in vals if isinstance(v, (int, float))]
        averages[key] = round(statistics.mean(vals), 2) if vals else None
        metric_n[key] = len(vals)
    hero_rows = []
    for hero in sorted({r["hero"] for r in runs}):
        group = [r for r in runs if r["hero"] == hero]
        count = sum(r["result"] == "win" for r in group)
        hero_rows.append({"id": hero, "n": len(group), "wins": count, "rate": pct(count, len(group))})
    danger_rows = []
    for danger in range(6):
        group = [r for r in runs if r["danger"] == danger]
        count = sum(r["result"] == "win" for r in group)
        danger_rows.append({"id": danger, "n": len(group), "wins": count, "rate": pct(count, len(group)) if group else None})
    weapons, items = {}, {}
    for r in wins:
        for wid in {w["id"] for w in r["weapons"]}:
            weapons[wid] = weapons.get(wid, 0) + 1
        for iid, copies in r["items"].items():
            if copies > 0:
                row = items.setdefault(iid, {"n": 0, "copies": 0})
                row["n"] += 1
                row["copies"] += copies
    return {"n": len(wins), "total": len(runs), "rate": pct(len(wins), len(runs)) if runs else None,
            "averages": averages, "metric_n": metric_n,
            "heroes": sorted(hero_rows, key=lambda x: (-x["wins"], x["id"])), "danger": danger_rows,
            "weapons": [{"id": k, "n": v, "share": pct(v, len(wins))} for k, v in sorted(weapons.items(), key=lambda x: (-x[1], x[0]))],
            "items": [{"id": k, **v, "share": pct(v["n"], len(wins))} for k, v in sorted(items.items(), key=lambda x: (-x[1]["n"], x[0]))],
            "recent": [run_card(r, details=True) for r in sorted(wins, key=lambda r: -r["src"]["mtime"])[:25]]}


def defeat_stats(runs):
    losses = [r for r in runs if r["result"] in ("death", "timeout", "stuck")]
    return {"n": len(losses), "total": len(runs), "rate": pct(len(losses), len(runs)) if runs else None,
            "mean_wave": round(statistics.mean(r["wave"] for r in losses), 1) if losses else None,
            "results": {key: sum(r["result"] == key for r in losses) for key in ("death", "timeout", "stuck")},
            "recent": [run_card(r, details=True) for r in sorted(losses, key=lambda r: -r["src"]["mtime"])[:25]]}


def balance():
    out = {"versions": len(glob.glob(os.path.join(HERE, "balance_overrides", "*.json"))), "override": {}, "log": "", "ab": {}}
    for name, path in (("override", os.path.join(HERE, "balance_override.json")), ("ab", os.path.join(HERE, "ab_effects.json"))):
        if os.path.exists(path):
            try:
                out[name] = json.load(open(path))
            except Exception:
                pass
    lp = os.path.join(HERE, "balance_loop_log.md")
    if os.path.exists(lp):
        out["log"] = open(lp, errors="ignore").read()[-4000:]
    out["targets"] = TARGET_WIN
    return out


def status():
    def rd(p):
        try:
            return open(p, errors="ignore").read()
        except Exception:
            return ""
    return {"status": rd(os.path.join(RUNS, "STATUS.md")), "live_tail": ""}


def parse_etime(text):
    """Секунды из формата ps etime ([[дд-]чч:]мм:сс)."""
    try:
        days = 0
        if "-" in text:
            d, text = text.split("-", 1)
            days = int(d)
        parts = [int(p) for p in text.split(":")]
        while len(parts) < 3:
            parts.insert(0, 0)
        return days * 86400 + parts[0] * 3600 + parts[1] * 60 + parts[2]
    except Exception:
        return 0


def bot_procs():
    """Какие шаги конвейера сейчас работают: по именам скриптов из tools/bot."""
    try:
        out = subprocess.run(["ps", "-axo", "pid=,etime=,command="], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return []
    found = []
    for line in out.splitlines():
        parts = line.split(None, 2)
        if len(parts) < 3:
            continue
        pid, etime, cmd = parts
        for name in ("train3.py", "surrogate.py", "balance_loop.py", "ab_rotate.py", "probe.py", "farm.py"):
            if "tools/bot/" + name in cmd:
                found.append({"pid": int(pid), "sec": parse_etime(etime), "name": name})
    return found


def new_autopilot_log():
    logs = glob.glob(os.path.join(RUNS, "autopilot*.log")) + glob.glob(os.path.join(RUNS, "botcombat.log"))
    return max(logs, key=os.path.getmtime) if logs else ""


def status_brief():
    """Короткая выжимка текущей фермы из STATUS.md: заголовок, пачки, остаток времени."""
    try:
        text = open(os.path.join(RUNS, "STATUS.md"), errors="ignore").read()
    except Exception:
        return {}
    t = re.search(r"^# (.+)$", text, re.M)
    p = re.search(r"пачек готово: (\d+)/(\d+)", text)
    left = re.search(r"осталось примерно: (\d+) мин", text)
    upd = re.search(r"обновлено: (\d\d:\d\d:\d\d)", text)
    return {"title": t.group(1) if t else "", "done": int(p.group(1)) if p else 0, "total": int(p.group(2)) if p else 0,
            "left": int(left.group(1)) if left else 0, "at": upd.group(1) if upd else ""}


def swap_pct():
    """Занятость свопа в процентах: видно, не начал ли мак уходить в своп."""
    try:
        out = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True, timeout=5).stdout
        total = re.search(r"total = ([\d.]+)M", out)
        used = re.search(r"used = ([\d.]+)M", out)
        if not total or not used or float(total.group(1)) <= 0:
            return 0
        return int(round(100 * float(used.group(1)) / float(total.group(1))))
    except Exception:
        return 0


def steps_state(active, done=()):
    """Полоса этапов: что уже пройдено, что идёт сейчас, что впереди."""
    names = ["обучение", "допуск чемпиона", "диагностика", "следующее поколение"]
    return [{"name": n, "state": "active" if n == active else ("done" if n in done else "next")} for n in names]


def now_phase():
    """Человеческим языком: что за шаг идёт, сколько сделано и что будет дальше."""
    procs = bot_procs()
    names = [p["name"] for p in procs]
    if not names:
        return {"title": "Ничего не запущено", "detail": "Автопилот простаивает или остановлен", "next": "", "eta": "", "steps": []}
    etime = {p["name"]: p["sec"] for p in procs}
    sb = status_brief()
    farm_txt = (f"{sb['title']}: {sb['done']} из {sb['total']} пачек" if sb.get("total") else "")
    if "surrogate.py" in names:
        point, runs = 0, 0
        try:
            text = open(new_autopilot_log(), errors="ignore").read()
            m = re.findall(r"точка (\d+)/16: забегов (\d+)", text)
            if m:
                point, runs = int(m[-1][0]), int(m[-1][1])
        except Exception:
            pass
        eta = ""
        if point > 1 and etime.get("surrogate.py"):
            left = etime["surrogate.py"] / point * (16 - point)
            eta = f"~{left / 3600:.1f} ч" if left > 3600 else f"~{max(1, int(left / 60))} мин"
        return {"title": "Готовим правку баланса: считаем «суррогат» - как числа баланса влияют на винрейт",
                "detail": f"Точка {point} из 16" + (f", прогонов {runs}" if runs else "") + " (на каждой точке ферма играет ~57 забегов)"
                          + (f". Сейчас {farm_txt}" if farm_txt else ""),
                "eta": eta or (f"{sb['left']} мин" if sb.get("left") else ""),
                "next": "цикл правки баланса: сравним кандидатов правок и примем/откатим, затем начнётся новая эпоха обучения",
                "steps": steps_state("суррогат баланса", ("обучение",))}
    if "balance_loop.py" in names:
        detail = ""
        try:
            text = open(os.path.join(HERE, "balance_loop_log.md"), errors="ignore").read()
            m = re.findall(r"## Цикл (\d+): кандидат ([^\s,]+), шаг x([\d.]+)", text)
            if m:
                detail = f"Цикл {m[-1][0]}: проверяем кандидата {m[-1][1]}, шаг x{m[-1][2]}"
        except Exception:
            pass
        title = "Правим баланс: проверяем кандидата правок" if detail else "Правим баланс: собираем базовую ферму (замер до правок)"
        body = detail or ("ферма ещё не играла" if not farm_txt else farm_txt)
        return {"title": title, "detail": body,
                "eta": f"{sb['left']} мин" if sb.get("left") else "",
                "next": "кандидат принимается, только если винрейт стал ближе к целям, иначе откат; затем новая эпоха обучения",
                "steps": steps_state("правка баланса", ("обучение", "суррогат баланса"))}
    if "train3.py" in names:
        if sb.get("title", "").startswith("Допуск чемпиона"):
            return {"title": "Сравниваем претендента с чемпионом", "detail": farm_txt,
                    "eta": f"{sb['left']} мин" if sb.get("left") else "",
                    "next": "Заменить чемпиона только при подтверждённом улучшении; баланс остаётся замороженным",
                    "steps": steps_state("допуск чемпиона", ("обучение",))}
        return {"title": "Учим бота: идёт поколение", "detail": "Прогоны кандидатов поколения идут по кругу" + (f". {farm_txt}" if farm_txt else ""),
                "eta": f"{sb['left']} мин" if sb.get("left") else "",
                "next": "Претендент проходит отдельное парное сравнение с сохранённым чемпионом; баланс заморожен",
                "steps": steps_state("обучение")}
    if "ab_rotate.py" in names:
        return {"title": "Проверяем силу предметов и оружия (A/B)", "detail": "Парные забеги с предметом и без на одних и тех же условиях",
                "eta": "", "next": "результат идёт в правки баланса", "steps": steps_state("правка баланса", ("обучение", "суррогат баланса"))}
    if "probe.py" in names:
        return {"title": "Ищем эксплойты бота", "detail": "Пробы: бот стоит на месте / без рывка - проверяем, не сломано ли поведение",
                "eta": "", "next": "отчёт по пробам в панели", "steps": steps_state("обучение")}
    return {"title": "Ферма забегов", "detail": farm_txt or "Прогоны по героям и сложностям", "eta": f"{sb['left']} мин" if sb.get("left") else "", "next": "", "steps": []}


def control_state():
    """Что сейчас с обучением: стоит ли пауза по кнопке, жив ли автопилот, сколько заняла локальная модель."""
    pidfile = os.path.join(RUNS, "autopilot.pid")
    try:
        pid = int(open(pidfile).read().strip())
        cmd = subprocess.run(["ps", "-o", "command=", "-p", str(pid)], capture_output=True, text=True, timeout=5).stdout
        training = "autopilot.py" in cmd
    except Exception:
        training = False
    try:
        ps = subprocess.run(["ps", "-axo", "rss=,command="], capture_output=True, text=True, timeout=10).stdout
        model_mb = sum(int(line.split(None, 1)[0]) for line in ps.splitlines() if "llama-server" in line) // 1024
        training = training or any(str(Path(ROOT)/'tools/bot/train3.py') in line and '--resume_dir' in line for line in ps.splitlines())
    except Exception:
        model_mb = 0
    active = training or bool(bot_procs())
    return {"paused": os.path.exists(PAUSE), "stop": os.path.exists(STOP), "training": training, "active": active, "model_mb": model_mb, "swap_pct": swap_pct(),
            "paused_at": (time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(PAUSE))) if os.path.exists(PAUSE) else "")}


STYLES = ["melee", "ranged", "aura", "structure"]


def read_json(path, default):
    try:
        return json.load(open(path))
    except Exception:
        return default


def dom_style(r):
    st = r.get("styles") or {}
    return max(st, key=lambda k: st[k]) if st and max(st.values()) > 0 else None


def train_dirs():
    return sorted((d for d in glob.glob(os.path.join(RUNS, "train2_2*")) if os.path.isdir(d) and os.path.exists(os.path.join(d, "cma_state.json"))), key=os.path.getmtime)


def converged_cached(d, count):
    c = CONV.get(d)
    if not c or c[0] != count:
        CONV[d] = (count, ceiling.converged(d))
    return CONV[d][1]


def gen_series(tr):
    gens = {}
    for r in tr:
        gens.setdefault(int(r["src"]["sub"].split("_")[0][1:]), []).append(r)
    return gens, [{"gen": g + 1, "n": len(rs), "win": pct(sum(x["result"] == "win" for x in rs), len(rs)), "wave": round(statistics.mean(x["wave"] for x in rs), 2),
                   "by_danger": {k: pct(sum(x["result"] == "win" for x in rs if x["danger"] == k), sum(1 for x in rs if x["danger"] == k)) for k in range(6)}} for g, rs in sorted(gens.items())]


def bench_series(bench_runs):
    out = []
    for sub in sorted({r["src"]["sub"] for r in bench_runs}):
        rs = [r for r in bench_runs if r["src"]["sub"] == sub]
        out.append({"gen": int(sub.split("_g")[1]) + 1, "n": len(rs), "win": pct(sum(x["result"] == "win" for x in rs), len(rs)), "wave": round(statistics.mean(x["wave"] for x in rs), 2)})
    return out


def trainings_list(everything):
    by = {}
    for r in everything:
        if r["src"]["kind"] in ("train", "bench"):
            by.setdefault(r["src"]["dir"], []).append(r)
    out = []
    for d in train_dirs():
        name = os.path.basename(d)
        rs = by.get(name, [])
        tr = [r for r in rs if r["src"]["kind"] == "train"]
        st = read_json(os.path.join(d, "cma_state.json"), {})
        meta = read_json(os.path.join(d, "meta.json"), {})
        _, series = gen_series(tr)
        full = [x for x in series if x["gen"] <= st.get("gen", 0)]
        bench = bench_series([r for r in rs if r["src"]["kind"] == "bench"])
        tags = [r["balance_tag"] for r in tr if r["balance_tag"]]
        m = None
        if name.rsplit("_e", 1)[-1].isdigit() and "_e" in name:
            m = int(name.rsplit("_e", 1)[-1])
        out.append({"name": name, "started": meta.get("started") or time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getctime(d))), "mtime": os.path.getmtime(d), "epoch": m,
                    "gens": len(full), "runs": len(tr), "win_first": full[0]["win"] if full else None, "win_last": round(statistics.mean(x["win"] for x in full[-3:]), 1) if full else None,
                    "wave_last": round(statistics.mean(x["wave"] for x in full[-3:]), 2) if full else None, "bench_best": max((b["win"] for b in bench), default=None),
                    "bench_last": bench[-1]["win"] if bench else None, "balance_tag": max(set(tags), key=tags.count) if tags else "",
                    "override_keys": len(meta.get("balance_override", {})), "sigma": round(st.get("sigma", 0), 4), "converged": converged_cached(d, len(tr))[0] if len(tr) else False,
                    "series": [{"gen": x["gen"], "win": x["win"], "wave": x["wave"]} for x in full], "bench": bench})
    return out


def latest_brain_ab():
    """Итог парного A/B двух мозгов: новый против старого на одинаковых сидах."""
    files = glob.glob(os.path.join(RUNS, "brain_ab_*", "AB.json"))
    if not files:
        return {}
    p = max(files, key=os.path.getmtime)
    d = read_json(p, {})
    d["file"] = os.path.basename(os.path.dirname(p))
    return d


def learning(everything, name):
    d = os.path.join(RUNS, name) if name else None
    if not d or not os.path.isdir(d):
        return {"started": False}
    st = read_json(os.path.join(d, "cma_state.json"), {})
    tr = [r for r in everything if r["src"]["dir"] == name and r["src"]["kind"] == "train"]
    bench = bench_series([r for r in everything if r["src"]["dir"] == name and r["src"]["kind"] == "bench"])
    bench_heroes = []
    if bench:
        sub = f"bench_g{bench[-1]['gen'] - 1:02d}"
        rs = [r for r in everything if r["src"]["dir"] == name and r["src"]["kind"] == "bench" and r["src"]["sub"] == sub]
        byh = {}
        for r in rs:
            byh.setdefault(r["hero"], []).append(r)
        bench_heroes = [{"hero": h, "n": len(v), "win": pct(sum(x["result"] == "win" for x in v), len(v)), "wave": round(statistics.mean(x["wave"] for x in v), 1)}
                        for h, v in sorted(byh.items())]
    gens, series = gen_series(tr)
    cur_gen = st.get("gen", 0)
    conv = converged_cached(d, len(tr))
    snaps = [read_json(p, {}) for p in sorted(glob.glob(os.path.join(d, "g*_c0", "brain.json")))]
    styles = []
    for sname in STYLES:
        used = [r for r in tr if dom_style(r) == sname]
        drift = []
        for k, (lo, hi) in BRAIN_RANGES.items():
            vals = [round((sn[f"{k}@{sname}"] - lo) / (hi - lo), 3) for sn in snaps if f"{k}@{sname}" in sn]
            if vals:
                drift.append({"k": k, "start": round(snaps[0][f"{k}@{sname}"], 2), "now": round(snaps[-1][f"{k}@{sname}"], 2), "move": round(vals[-1] - vals[0], 3), "series": vals})
        styles.append({"style": sname, "n": len(used), "win": pct(sum(r["result"] == "win" for r in used), len(used)),
                       "wave": round(statistics.mean(r["wave"] for r in used), 1) if used else 0,
                       "by_gen": [{"gen": g + 1, "win": pct(sum(x["result"] == "win" for x in rs if dom_style(x) == sname), sum(1 for x in rs if dom_style(x) == sname))}
                                  for g, rs in sorted(gens.items()) if any(dom_style(x) == sname for x in rs)],
                       "drift": sorted(drift, key=lambda x: -abs(x["move"]))[:8]})
    pol = {}
    pp = sorted(glob.glob(os.path.join(d, "g*_c0", "policy.json")))
    if pp:
        pol = read_json(pp[-1], {})
    kinds = {}
    for kind in ("weapons", "items"):
        vals = sorted((pol.get(kind) or {}).items(), key=lambda kv: -kv[1])
        kinds[kind] = {"top": vals[:6], "bottom": vals[-4:] if len(vals) > 6 else []}
    ctrl = [r for r in tr if r["src"]["sub"].endswith("_c0")]
    killers, deaths = {}, {}
    for r in ctrl:
        if r["result"] != "win":
            if r["killer"]:
                killers[r["killer"]] = killers.get(r["killer"], 0) + 1
            deaths[r["wave"]] = deaths.get(r["wave"], 0) + 1
    early = deaths.get(1, 0) + deaths.get(2, 0)
    return {"started": True, "dir": name, "gen": cur_gen + 1, "cur_n": len(gens.get(cur_gen, [])), "gen_total": GEN_TOTAL, "sigma": round(float(st["sigma"]), 4) if st.get("sigma") is not None else None, "series": series, "bench": bench, "bench_heroes": bench_heroes,
            "converged": conv[0], "why": conv[1], "reliability": reliability(d), "styles": styles, "learned": kinds, "killers": sorted(killers.items(), key=lambda kv: -kv[1])[:8], "death_waves": deaths,
            "ctrl_n": len(ctrl), "early_deaths": early, "early_pct": round(100.0 * early / max(len(ctrl), 1), 1),
            "by_danger": {k: pct(sum(x["result"] == "win" for x in tr if x["danger"] == k), sum(1 for x in tr if x["danger"] == k)) for k in range(6)}, "n": len(tr),
            "wins": sum(r["result"] == "win" for r in tr), "mtime": os.path.getmtime(d)}


def reliability(d):
    from training_guard import ChampionStore
    frozen = read_json(os.path.join(d, "frozen/manifest.json"), {})
    review = read_json(os.path.join(d, "review_status.json"), {})
    champion = {}
    try:
        _, champion = ChampionStore(d).current()
    except Exception:
        pass
    progress = []
    for path in sorted(glob.glob(os.path.join(d, "generation_*.json"))):
        g = read_json(path, {})
        gate = read_json(os.path.join(d, f"gate_g{g['gen']:04d}", "acceptance.json"), {})
        progress.append({"gen": g["gen"] + 1, "stage1_sec": g.get("stage1_sec"), "stage2_sec": g.get("stage2_sec"), "gate_sec": gate.get("elapsed_sec")})
    if review.get("status") == "running":
        folder = os.path.join(d, f"gate_g{review['generation'] - 1:04d}")
        review = {**review, "done": len(glob.glob(os.path.join(folder, "*", "pro_s*_r0.json"))),
                  "elapsed_sec": time.time() - review["started"]}
    return {"frozen": frozen, "trend": ceiling.assessment(d), "champion": champion, "review": review, "timings": progress}


def build(scope="train"):
    everything = load_all()
    bench_runs = [r for r in everything if r["src"]["kind"] == "bench"]
    runs = [r for r in everything if r["src"]["kind"] in ("train", "farm", "surrogate") and not r["ab"]]
    trainings = trainings_list(everything)
    names = [t["name"] for t in trainings]
    sel = scope[4:] if scope.startswith("dir:") else (names[-1] if names else None)
    if scope == "all":
        pass
    elif sel:
        runs = [r for r in runs if r["src"]["dir"] == sel and r["src"]["kind"] == "train"]
    base = {"targets": TARGET_WIN, "trainings": trainings, "sel": sel, "learning": learning(everything, sel), "status": status(), "now": now_phase(), "brain_ab": latest_brain_ab(),
            "farm": status_brief(), "procs": bot_procs(), "mem_mb": mem_free_mb()}
    base["progress"] = build_progress(ROOT, RUNS, everything, base["learning"])
    phase, generation = base["progress"]["phase"], base["progress"]["generation"]
    if phase["kind"] in ("train1", "train2", "gate", "bench", "ab", "probe", "transition"):
        base["now"].update(title=phase["label"] + (f' · поколение {generation["number"]}' if phase["kind"] != "transition" else ""),
                           detail=phase["title"], eta="",
                           next="Следующий шаг цикла показан в плане ниже; после проверок начнётся новое поколение")
    if not runs:
        return dict(base, total=0, wins=0, by_danger={}, recent=[], victories=victory_stats([]), defeats=defeat_stats([]), partial=True) if trainings else {"empty": True}
    zscore(runs)
    ds = {d: pct(sum(r["result"] == "win" for r in runs if r["danger"] == d), sum(1 for r in runs if r["danger"] == d)) for d in range(6)}
    recent = sorted(runs, key=lambda r: -r["src"]["mtime"])[:25]
    return dict(base, t=time.time(), scope=scope, total=len(runs), wins=sum(r["result"] == "win" for r in runs), by_danger=ds, training=training(runs, bench_runs),
                heroes=heroes(runs), weapons=objects(runs, "weapon"), items=objects(runs, "item"), levelups=levelups(runs), enemies=enemies(runs), waves=waves(runs),
                builds=builds(runs), balance=balance(), victories=victory_stats(runs), defeats=defeat_stats(runs), recent=[run_card(r) for r in recent])


def refresher():
    while True:
        try:
            with LOCK:
                SNAP["data"] = {"train": build("train"), "all": build("all")}
                SNAP["t"] = time.time()
        except Exception as e:
            SNAP["data"] = {"train": {"error": repr(e)}, "all": {"error": repr(e)}}
            print("dashboard:", repr(e), flush=True)
        time.sleep(5)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path == "/api/enemy-learning":
            try:
                body = json.dumps(enemy_learning.snapshot(), ensure_ascii=False).encode()
            except Exception as error:
                body = json.dumps({'prepared': True, 'error': str(error)}, ensure_ascii=False).encode()
            ct = "application/json; charset=utf-8"
        elif self.path == "/api/lab":
            body = json.dumps(balance_lab.snapshot(), ensure_ascii=False).encode()
            ct = "application/json; charset=utf-8"
        elif self.path == "/api/behavior":
            path = Path(RUNS, "behavior_diagnostic/snapshot.json")
            data = read_json(str(path), {})
            body = json.dumps({k: data.get(k) for k in ("created", "epoch", "by_role_outcome", "movement", "limits", "train_policy_count", "training_timeouts")}, ensure_ascii=False).encode()
            ct = "application/json; charset=utf-8"
        elif self.path.startswith("/api/movement"):
            try:
                params = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
                data = movement_report.index() if self.path.startswith("/api/movement/index") else movement_report.read(params.get("arm", [""])[0])
                body = json.dumps(data, ensure_ascii=False).encode()
            except (OSError, ValueError, KeyError) as error:
                self.send_error(404)
                return
            ct = "application/json; charset=utf-8"
        elif self.path in ("/movement.js", "/dashboard_activity.js", "/balance_lab.js", "/enemy_learning.js"):
            body = Path(HERE, self.path[1:]).read_bytes()
            ct = "text/javascript; charset=utf-8"
        elif self.path.startswith("/api/analysis"):
            body = json.dumps(local_analyst.snapshot(), ensure_ascii=False).encode()
            ct = "application/json; charset=utf-8"
        elif self.path.startswith("/api/data"):
            m = re.search(r"scope=([^&]+)", self.path)
            scope = urllib.parse.unquote(m.group(1)) if m else "train"
            if scope.startswith("dir:") and "/" not in scope:
                hit = DIR_CACHE.get(scope)
                if not hit or time.time() - hit[0] > 5:
                    with LOCK:
                        DIR_CACHE[scope] = (time.time(), build(scope))
                    hit = DIR_CACHE[scope]
                data = hit[1]
            else:
                data = SNAP["data"].get(scope, {})
            if not data:
                data = {"loading": True}
            data = dict(data)
            data["state"] = control_state()
            body = json.dumps(data, ensure_ascii=False).encode()
            ct = "application/json; charset=utf-8"
        elif self.path.startswith("/api/names"):
            path = os.path.join(HERE, "names.json")
            body = open(path, "rb").read() if os.path.exists(path) else b"{}"
            ct = "application/json; charset=utf-8"
        elif self.path.startswith("/a/"):
            rel = self.path[3:].split("?")[0]
            full = os.path.realpath(os.path.join(ROOT, "assets", rel))
            if not full.startswith(os.path.join(ROOT, "assets") + os.sep) or not os.path.isfile(full):
                self.send_response(404)
                self.end_headers()
                return
            body = open(full, "rb").read()
            ct = "image/png"
        else:
            body = open(os.path.join(HERE, "dashboard.html"), "rb").read()
            ct = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ct)
        self.send_header("Cache-Control", "no-store" if not self.path.startswith("/a/") else "max-age=3600")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path.startswith("/api/analysis"):
            # Local UI only. Reject cross-origin form submissions and oversized bodies.
            origin = self.headers.get("Origin")
            if origin and origin not in (f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}"):
                self.send_error(403)
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 2048 or self.headers.get("Content-Type") != "application/json":
                    raise ValueError("Invalid request")
                request = json.loads(self.rfile.read(size))
                row = local_analyst.enqueue(request["run_path"], retry=request.get("retry") is True)
                local_analyst.start_worker()
                body = json.dumps({"ok": True, "id": row["id"], "status": row["status"]}).encode()
            except (ValueError, KeyError, TypeError, OSError) as error:
                self.send_error(400, str(error).encode('ascii', 'replace').decode())
                return
            self.send_response(202)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
            return
        if not self.path.startswith("/api/control"):
            self.send_error(404)
            return
        m = re.search(r"cmd=(\w+)", self.path)
        cmd = m.group(1) if m else ""
        if cmd == "pause":
            open(PAUSE, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
        elif cmd == "resume":
            if os.path.exists(PAUSE):
                os.remove(PAUSE)
        elif cmd == "stop":
            open(STOP, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
        body = json.dumps({"ok": cmd in ("pause", "resume", "stop"), "cmd": cmd, "state": control_state()}, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    threading.Thread(target=local_analyst.queue_loop, daemon=True).start()
    threading.Thread(target=balance_lab.queue_loop, daemon=True).start()
    threading.Thread(target=refresher, daemon=True).start()
    print(f"панель: http://127.0.0.1:{PORT}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
