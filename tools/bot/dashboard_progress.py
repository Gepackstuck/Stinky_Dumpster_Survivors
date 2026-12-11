import ast
import datetime
import glob
import inspect
import json
import os
import re
import statistics
import subprocess
import time

import ceiling
from train3 import BENCH_CONDS, SEED_TRAIN, TRAIN_CONDS, cond_seed


LABELS = {"train1": "Отбор кандидатов", "train2": "Проверка выживших", "bench": "Контроль чемпиона",
          "ab": "A/B предметов и оружия", "probe": "Проверка эксплойтов", "surrogate": "Замер вариантов баланса",
          "gate": "Допуск чемпиона", "balance": "Проверка правки баланса", "farm": "Ферма забегов", "transition": "Подготовка следующего шага"}
_CACHE = {}


def read_json(path, default):
    try:
        with open(path) as source:
            return json.load(source)
    except (OSError, ValueError):
        return default


def cli_defaults(path):
    try:
        stamp = os.path.getmtime(path)
        key = (path, stamp)
        if key in _CACHE:
            return _CACHE[key]
        with open(path) as source:
            tree = ast.parse(source.read())
        out = {}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute) or node.func.attr != "add_argument":
                continue
            names = [arg.value for arg in node.args if isinstance(arg, ast.Constant) and isinstance(arg.value, str)]
            for kw in node.keywords:
                if kw.arg == "default":
                    try:
                        for name in names:
                            out[name] = ast.literal_eval(kw.value)
                    except (ValueError, TypeError):
                        pass
        _CACHE[key] = out
        return out
    except (OSError, SyntaxError):
        return {}


def option(command, name, default=None):
    match = re.search(r"(?:^|\s)" + re.escape(name) + r"(?:=|\s+)(.*?)(?=\s+--|$)", command)
    if not match:
        return default
    value = match[1].strip().strip('"\'')
    return value.split(" res://", 1)[0] if name == "--path" else value


def elapsed_seconds(value):
    days, _, clock = value.partition("-")
    if not clock:
        days, clock = "0", days
    nums = [int(x) for x in clock.split(":")]
    return int(days) * 86400 + sum(n * 60 ** i for i, n in enumerate(reversed(nums)))


def process_snapshot(root):
    key = ("processes", root)
    cached = _CACHE.get(key)
    if cached and time.time() - cached[0] < 2:
        return cached[1]
    try:
        text = subprocess.run(["ps", "-axo", "pid=,ppid=,etime=,stat=,command="], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    rows = []
    for line in text.splitlines():
        fields = line.split(None, 4)
        if len(fields) < 5:
            continue
        pid, parent, elapsed, state, command = fields
        bot = re.search(re.escape(os.path.join(root, "tools", "bot")) + r"/([\w]+\.py)(?:\s|$)", command)
        worker = "res://tools/bot/bot_runner.tscn" in command and option(command, "--path") == root
        if not bot and not worker:
            continue
        try:
            rows.append({"pid": int(pid), "parent": int(parent), "elapsed_sec": elapsed_seconds(elapsed), "paused": state.startswith("T"),
                         "name": "worker" if worker else bot[1], "command": command})
        except ValueError:
            continue
    _CACHE[key] = (time.time(), rows)
    return rows


def phase_kind(title):
    value = title.lower()
    if "допуск чемпиона" in value:
        return "gate"
    if "a/b" in value:
        return "ab"
    if "контрольный набор" in value:
        return "bench"
    if "поколение" in value and "этап 1" in value:
        return "train1"
    if "поколение" in value and "этап 2" in value:
        return "train2"
    if "эксплойт" in value or "проб" in value:
        return "probe"
    return "farm"


def parse_status(text, modified, now):
    def number(pattern):
        match = re.search(pattern, text)
        return int(match[1]) if match else None
    title = re.search(r"^# (.+)$", text, re.M)
    return {"title": title[1] if title else "", "done": number(r"пачек готово: (\d+)/"), "total": number(r"пачек готово: \d+/(\d+)"),
            "running": number(r"идёт процессов: (\d+)"), "paused": number(r"на паузе: (\d+)"),
            "elapsed_sec": (number(r"прошло: (\d+) мин") or 0) * 60,
            "reported_eta_sec": (number(r"осталось примерно: (\d+) мин") or 0) * 60,
            "limit": number(r"хватает на (\d+) пачек"), "cpu_idle": number(r"свободно ЦП: (\d+)%"),
            "updated_at": modified, "stale": now - modified > 45,
            "note": next((line for line in text.splitlines() if line.startswith(("память:", "мало памяти", "ПАУЗА"))), "")}


def parse_segments(text, anchor):
    marks, cursor = [], anchor + 5
    for line in reversed(text.splitlines()):
        match = re.match(r"\[(\d\d:\d\d:\d\d)\] (.+): (\d+)/(\d+) пачек", line)
        if not match:
            continue
        date = datetime.datetime.fromtimestamp(cursor).date()
        stamp = datetime.datetime.combine(date, datetime.time.fromisoformat(match[1])).timestamp()
        if stamp > cursor + 5:
            stamp = datetime.datetime.combine(date - datetime.timedelta(days=1), datetime.time.fromisoformat(match[1])).timestamp()
        cursor = stamp
        marks.append({"at": stamp, "title": match[2], "done": int(match[3]), "total": int(match[4])})
    segments = []
    for mark in reversed(marks):
        previous = segments[-1] if segments else None
        if not previous or mark["title"] != previous["title"] or mark["total"] != previous["total"] or mark["done"] < previous["marks"][-1]["done"]:
            if previous:
                previous["ended_at"] = mark["at"]
            segments.append({"title": mark["title"], "kind": phase_kind(mark["title"]), "total": mark["total"], "started_at": mark["at"], "ended_at": None, "marks": []})
        segments[-1]["marks"].append(mark)
    return segments


def read_segments(runs_dir):
    paths = glob.glob(os.path.join(runs_dir, "autopilot*.log")) + glob.glob(os.path.join(runs_dir, "botcombat.log"))
    if not paths:
        return []
    path = max(paths, key=os.path.getmtime)
    key = ("log", path, os.path.getmtime(path), os.path.getsize(path))
    if key in _CACHE:
        return _CACHE[key]
    try:
        with open(path, "rb") as source:
            source.seek(max(0, os.path.getsize(path) - 2_000_000))
            text = source.read().decode(errors="replace")
        rows = parse_segments(text, os.path.getmtime(path))
    except OSError:
        return []
    for old in [old for old in _CACHE if old[0] == "log"]:
        del _CACHE[old]
    _CACHE[key] = rows
    return rows


def estimate_eta(marks, now, done, total, blocked=False):
    if blocked:
        return {"seconds": None, "reason": "Оценка остановлена: пауза или нет свежего статуса", "rate": None, "samples": 0}
    if total is not None and done is not None and done >= total:
        return {"seconds": 0, "reason": "Пачки этого шага завершены", "rate": None, "samples": 0}
    changes = []
    for mark in marks:
        if not changes or mark["done"] > changes[-1]["done"]:
            changes.append(mark)
    if len(changes) < 4 or changes[-1]["done"] - changes[0]["done"] < 3:
        return {"seconds": None, "reason": "Ждём несколько завершённых пачек: разгон ещё искажает скорость", "rate": None, "samples": max(0, len(changes) - 1)}
    window = changes[-10:]
    span = now - window[0]["at"]
    delta = window[-1]["done"] - window[0]["done"]
    if span < 30 or delta <= 0 or done is None or total is None:
        return {"seconds": None, "reason": "Недостаточно времени для измерения скорости", "rate": None, "samples": delta}
    rate = delta / span
    return {"seconds": round(max(0, total - done) / rate), "rate": round(rate * 3600, 2), "samples": delta,
            "reason": f"По последним {delta} завершениям пачек; ожидание и ресурсные паузы входят во время"}


def owner_for(processes):
    for name in ("ab.py", "probe.py", "farm.py", "train3.py"):
        rows = [p for p in processes if p["name"] == name]
        if rows:
            return min(rows, key=lambda p: p["pid"])
    return None


def generation_plan(root, records, name, state, meta, phase, command, ab_command):
    defaults = cli_defaults(os.path.join(root, "tools", "bot", "train3.py"))
    ab_defaults = cli_defaults(os.path.join(root, "tools", "bot", "ab_rotate.py"))
    completed = int(state.get("gen", 0))
    match = re.search(r"(?:поколение|поколения) (\d+)", phase["title"])
    number = int(match[1]) if match else max(1, completed if phase["kind"] == "ab" else completed + 1)
    pop = int(option(command, "--pop", meta.get("pop", defaults.get("--pop", 16))))
    keep = 1 + max(2, (pop - 1) // 2)
    cond1, cond2 = TRAIN_CONDS[:6], TRAIN_CONDS[6:12]
    train = [r for r in records if r["src"]["dir"] == name and re.fullmatch(rf"g{number-1:02d}_c\d+", r["src"].get("sub", ""))]
    expected1, expected2 = pop * len(cond1), keep * len(cond2)
    seeds1 = {cond_seed(SEED_TRAIN, i) for i in range(len(cond1))}
    seeds2 = {cond_seed(SEED_TRAIN, i) for i in range(6, 6 + len(cond2))}
    n1, n2 = sum(r.get("seed") in seeds1 for r in train), sum(r.get("seed") in seeds2 for r in train)
    bench_every = int(option(command, "--bench_every", defaults.get("--bench_every", 1)))
    probe_every = int(option(command, "--probe_every", defaults.get("--probe_every", 8)))
    bench_total = len(BENCH_CONDS) if bench_every and number % bench_every == 0 else 0
    bench_n = sum(r["src"]["dir"] == name and r["src"].get("sub") == f"bench_g{number-1:02d}" for r in records)
    objects = int(option(ab_command, "--batch", ab_defaults.get("--batch", 12)))
    pairs = int(option(ab_command, "--pairs", ab_defaults.get("--pairs", 6)))
    steps = [{"kind": "train1", "label": LABELS["train1"], "done": n1, "total": expected1, "explanation": f"{pop} кандидатов × {len(cond1)} условий"},
             {"kind": "train2", "label": LABELS["train2"], "done": n2, "total": expected2, "explanation": f"{keep} выживших × {len(cond2)} дополнительных условий"}]
    frozen = os.path.isfile(os.path.join(root, "tools", "_bot_runs", name, "frozen", "manifest.json"))
    gate_plan = read_json(os.path.join(root, "tools", "_bot_runs", name, f"gate_g{number-1:04d}", "plan.json"), {})
    if frozen or phase["kind"] == "gate":
        gate_sub = f"gate_g{number-1:04d}"
        gate_n = sum(r["src"]["dir"] == name and r["src"].get("sub") == gate_sub for r in records)
        gate_total = 2 * len(gate_plan["conditions"]) if gate_plan.get("conditions") else 2 * len(BENCH_CONDS) * 6
        steps.append({"kind":"gate", "label":LABELS["gate"], "done":gate_n, "total":gate_total,
                      "explanation":"Сохранённый чемпион и претендент, все герои и сложности на контрольных сидах"})
    if bench_total:
        steps += [{"kind": "bench", "label": LABELS["bench"], "done": bench_n, "total": bench_total, "explanation": "По одному забегу на героя"},
                  {"kind": "ab", "label": LABELS["ab"], "done": phase["runs_done"] if phase["kind"] == "ab" else None,
                   "total": phase["runs_total"] if phase["kind"] == "ab" else objects * pairs * 2,
                   "explanation": f"{objects} объектов × {pairs} пар × 2 забега"}]
    if frozen:
        steps = [step for step in steps if step["kind"] != "ab"]
    if not frozen and probe_every and number % probe_every == 0:
        steps.append({"kind": "probe", "label": LABELS["probe"], "done": None, "total": None, "explanation": "Дополнительная проверка по расписанию"})
    active_idx = next((i for i, step in enumerate(steps) if step["kind"] == phase["kind"]), -1)
    for i, step in enumerate(steps):
        step["state"] = "active" if i == active_idx else "done" if active_idx > i or (step["total"] and step["done"] is not None and step["done"] >= step["total"]) else "next"
    return {"number": number, "trained": completed, "next": number + 1, "population": pop, "survivors": keep,
            "training_done": len(train), "training_total": expected1 + expected2, "steps": steps}


def build_progress(root, runs_dir, records, learning, now=None, processes=None, status_text=None, status_mtime=None, segments=None):
    now = time.time() if now is None else now
    processes = process_snapshot(root) if processes is None else processes
    status_path = os.path.join(runs_dir, "STATUS.md")
    if status_text is None:
        try:
            with open(status_path) as source:
                status_text = source.read()
            status_mtime = os.path.getmtime(status_path)
        except OSError:
            status_text, status_mtime = "", 0
    pool = parse_status(status_text, status_mtime or 0, now)
    train_proc = next((p for p in processes if p["name"] == "train3.py"), None)
    resume_dir = option(train_proc["command"], "--resume_dir") if train_proc else None
    name = os.path.basename(resume_dir) if resume_dir and os.path.dirname(resume_dir) == runs_dir else learning.get("dir", "")
    directory = os.path.join(runs_dir, name)
    state, meta = read_json(os.path.join(directory, "cma_state.json"), {}), read_json(os.path.join(directory, "meta.json"), {})
    try:
        epoch_start = datetime.datetime.fromisoformat(meta["started"]).timestamp()
    except (KeyError, ValueError, TypeError):
        epoch_start = None
    segments = read_segments(runs_dir) if segments is None else segments
    history = [s for s in segments if epoch_start is None or s["started_at"] >= epoch_start - 5]
    owner = owner_for(processes)
    workers = [p for p in processes if p["name"] == "worker" and owner and p["parent"] == owner["pid"]]
    names = {p["name"] for p in processes}
    kind = phase_kind(pool["title"])
    expected_kind = {"ab.py": "ab", "probe.py": "probe", "farm.py": "farm"}.get(owner["name"] if owner else "")
    mismatch = bool(expected_kind and expected_kind != kind)
    if mismatch:
        kind = expected_kind
    if not owner or (owner["name"] == "train3.py" and kind == "ab"):
        kind = "transition"
    if kind == "farm":
        kind = "surrogate" if "surrogate.py" in names else "balance" if "balance_loop.py" in names else "farm"
    segment = history[-1] if history and history[-1]["title"] == pool["title"] and not mismatch else None
    manual_pause = os.path.exists(os.path.join(root, "tools", "bot", "PAUSE"))
    resource_window = read_json(os.path.join(runs_dir, 'local_analysis/memory_window.json'), {})
    analysis_wait = bool(resource_window.get('active') and resource_window.get('expires_at', 0) > now)
    blocked = manual_pause or analysis_wait or pool["stale"] or not owner or mismatch or bool(workers and all(p["paused"] for p in workers))
    valid_pool = not mismatch and kind != "transition"
    title = pool["title"] if valid_pool else LABELS[kind]
    started = segment["started_at"] if segment and valid_pool else now - owner["elapsed_sec"] if owner and expected_kind else now - pool["elapsed_sec"] if valid_pool and not pool["stale"] else None
    active_marks = list(segment["marks"]) if segment and valid_pool else []
    if active_marks and not pool["stale"] and pool["done"] is not None and pool["updated_at"] >= active_marks[-1]["at"] and pool["done"] >= active_marks[-1]["done"]:
        active_marks.append({"at": pool["updated_at"], "done": pool["done"], "total": pool["total"]})
    eta = estimate_eta(active_marks, now, pool["done"] if valid_pool else None, pool["total"] if valid_pool else None, blocked)
    phase = {"kind": kind, "label": LABELS[kind], "title": title, "started_at": started, "elapsed_sec": round(now - started) if started else None,
             "done": pool["done"] if valid_pool else None, "total": pool["total"] if valid_pool else None,
             "eta": eta, "finish_at": now + eta["seconds"] if eta["seconds"] is not None else None,
             "running": sum(not p["paused"] for p in workers), "paused": sum(p["paused"] for p in workers), "limit": pool["limit"],
             "cpu_idle": pool["cpu_idle"],
             "manual_pause": manual_pause, "analysis_wait": analysis_wait, "stale": pool["stale"], "updated_at": pool["updated_at"], "note": pool["note"],
             "runs_done": None, "runs_total": None, "runs_per_batch": None}
    attempt = re.search(r"\(повтор (\d+)\)", title)
    phase["attempt"] = int(attempt[1]) if attempt else 0
    output_dirs = {option(p["command"], "--out") for p in workers} - {None}
    active_root = None
    for output in sorted(output_dirs):
        relative = os.path.relpath(output, runs_dir)
        if not relative.startswith(".."):
            active_root = relative.split(os.sep)[0]
            break
    if not active_root and owner and kind in ("ab", "farm", "surrogate", "balance"):
        candidates = []
        pattern = "ab_*" if kind == "ab" else "[0-9]*"
        for path in glob.glob(os.path.join(runs_dir, pattern)):
            stamp = re.search(r"(\d{8}_\d{6})", os.path.basename(path))
            if stamp:
                try:
                    delta = abs(datetime.datetime.strptime(stamp[1], "%Y%m%d_%H%M%S").timestamp() - (now - owner["elapsed_sec"]))
                    if delta < 90:
                        candidates.append((delta, os.path.basename(path)))
                except ValueError:
                    pass
        if candidates:
            active_root = min(candidates)[1]
    ab_proc = next((p for p in processes if p["name"] == "ab_rotate.py"), None)
    generation = generation_plan(root, records, name, state, meta, phase, train_proc["command"] if train_proc else "", ab_proc["command"] if ab_proc else "")
    generation["linked"] = bool(train_proc and kind in ("train1", "train2", "gate", "bench", "ab", "probe"))
    if kind in ("train1", "train2", "gate", "bench"):
        step = next(s for s in generation["steps"] if s["kind"] == kind)
        phase.update(runs_done=step["done"], runs_total=step["total"], runs_per_batch=1)
    elif active_root:
        phase_records = [r for r in records if r["src"]["dir"] == active_root]
        per_job = {int(option(p["command"], "--runs", 1)) for p in workers}
        per_batch = next(iter(per_job)) if len(per_job) == 1 else 2 if kind == "ab" else None
        phase.update(runs_done=len(phase_records), runs_total=pool["total"] * per_batch if valid_pool and pool["total"] is not None and per_batch else None, runs_per_batch=per_batch)
        if kind == "ab":
            for step in generation["steps"]:
                if step["kind"] == "ab":
                    step.update(done=phase["runs_done"], total=phase["runs_total"])
    phase["incomplete_results"] = bool(valid_pool and phase["total"] and phase["done"] >= phase["total"] and phase["runs_total"] and phase["runs_done"] is not None and phase["runs_done"] < phase["runs_total"])
    if phase["incomplete_results"]:
        eta.update(seconds=None, reason="Пачки завершены, но не все результаты записаны: возможен повтор", rate=None)
        phase["finish_at"] = None
    worker_rows = []
    for p in workers:
        command = p["command"]
        output, seed = option(command, "--out", ""), option(command, "--seed")
        matching = [r for r in records if (os.path.dirname(os.path.join(runs_dir, r["src"]["path"])) if r["src"].get("path") else os.path.join(runs_dir, r["src"]["dir"], r["src"].get("sub", ""))) == output and str(r.get("seed")) == seed]
        count = int(option(command, "--runs", 1))
        worker_rows.append({"id": p["pid"], "seed": seed, "target": option(command, "--ab"), "hero": option(command, "--heroes"),
                            "candidate": os.path.basename(output) if re.fullmatch(r"g\d+_c\d+", os.path.basename(output)) else None,
                            "done": len(matching), "total": count, "elapsed_sec": p["elapsed_sec"], "paused": p["paused"]})
    relevant = [r for r in records if active_root and r["src"]["dir"] == active_root]
    if kind in ("train1", "train2"):
        indexes = range(0, min(6, len(TRAIN_CONDS))) if kind == "train1" else range(6, min(12, len(TRAIN_CONDS)))
        seeds = {cond_seed(SEED_TRAIN, i) for i in indexes}
        relevant = [r for r in records if r["src"]["dir"] == name and re.fullmatch(rf'g{generation["number"]-1:02d}_c\d+', r["src"].get("sub", "")) and r.get("seed") in seeds]
    elif kind == "bench":
        relevant = [r for r in records if r["src"]["dir"] == name and r["src"].get("sub") == f'bench_g{generation["number"]-1:02d}']
    last_result = max((r["src"]["mtime"] for r in relevant), default=None)
    phase["last_result_at"] = last_result
    wall = [r.get("metrics", {}).get("wall_duration") for r in relevant]
    wall = [v for v in wall if isinstance(v, (int, float)) and v > 0]
    phase["median_run_sec"] = round(statistics.median(wall), 1) if wall else None
    durations = {}
    history_rows = []
    for segment in history:
        end = segment.get("ended_at")
        if end:
            duration = end - segment["started_at"]
            durations.setdefault(segment["kind"], []).append(duration)
            history_rows.append({"title": segment["title"], "kind": segment["kind"], "started_at": segment["started_at"], "ended_at": end, "elapsed_sec": duration,
                                 "done": segment["marks"][-1]["done"], "total": segment["marks"][-1]["total"]})
    for step in generation["steps"]:
        values = durations.get(step["kind"], [])
        step["typical_sec"] = round(statistics.median(values[-5:])) if values else None
        step["samples"] = len(values[-5:])
    missing, next_eta = [], eta["seconds"]
    after_current = False
    for step in generation["steps"]:
        if step["state"] == "active":
            after_current = True
        elif after_current and step["state"] == "next":
            if step["typical_sec"] is None:
                missing.append(step["label"])
            elif next_eta is not None:
                next_eta += step["typical_sec"]
    generation["next_eta_sec"] = next_eta if after_current and not missing else None
    generation["missing_estimates"] = missing
    generation["epoch_elapsed_sec"] = round(now - epoch_start) if epoch_start else None
    generation["min_gens"] = inspect.signature(ceiling.converged).parameters["min_gens"].default
    raw_plan_files = glob.glob(os.path.join(directory, f'g{generation["number"]-1:02d}_c*', "brain.json"))
    gen_start = min((os.path.getmtime(p) for p in raw_plan_files), default=None)
    generation["elapsed_sec"] = round(now - gen_start) if gen_start else None
    wall = [r.get("metrics", {}).get("wall_duration") for r in records if r["src"]["dir"] == name and r["src"]["kind"] == "train"]
    wall = [v for v in wall if isinstance(v, (int, float)) and v > 0]
    generation["median_run_sec"] = round(statistics.median(wall), 1) if wall else None
    return {"as_of": now, "epoch_name": name, "phase": phase, "generation": generation, "workers": worker_rows,
            "history": history_rows[-12:], "series": [{"at": m["at"], "done": m["done"]} for m in active_marks][-100:]}
