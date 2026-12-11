"""Frozen experiments and crash-safe, versioned brain/policy champions."""
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads(Path(path).read_text())


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".write-")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def code_hash(root=ROOT):
    files = [root / "project.godot"]
    for folder in ("scripts", "scenes", "tools/bot"):
        files += [p for p in (root / folder).rglob("*") if p.suffix in (".gd", ".tscn", ".tres", ".gdshader")]
    h = hashlib.sha256()
    for p in sorted(files):
        h.update(str(p.relative_to(root)).encode() + b"\0" + p.read_bytes())
    return h.hexdigest()


def freeze(run_dir, source):
    """Keep the exact applied override bytes; code identity covers base constants too."""
    folder = Path(run_dir) / "frozen"
    manifest = folder / "manifest.json"
    if manifest.exists():
        verify(manifest)
        return read(manifest)
    folder.mkdir(parents=True, exist_ok=True)
    source_bytes = Path(source).read_bytes() if source else b"{}"
    json.loads(source_bytes)
    (folder / "balance.json").write_bytes(source_bytes)
    data = {"mode": "frozen", "balance_sha256": digest(folder / "balance.json"),
            "project_root": str(ROOT),
            "code_sha256": code_hash(), "created": time.time(),
            "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()}
    atomic_json(manifest, data)
    return data


def verify(manifest):
    manifest = Path(manifest)
    data = read(manifest)
    if digest(manifest.parent / "balance.json") != data["balance_sha256"] or code_hash(Path(data.get('project_root', ROOT))) != data["code_sha256"]:
        raise RuntimeError("Frozen balance/game code changed; start a new experiment")
    return data


def policy_tag(folder):
    folder = Path(folder)
    return hashlib.md5((folder / "policy.json").read_bytes() + (folder / "brain.json").read_bytes()).hexdigest()[:10]


class ChampionStore:
    """The pointer is the sole commit point: readers never combine two versions."""
    def __init__(self, run_dir):
        self.root = Path(run_dir) / "champions"

    def current(self):
        pointer = read(self.root / "current.json")
        folder = self.root / pointer["version"]
        data = read(folder / "manifest.json")
        for name in ("brain.json", "policy.json"):
            if digest(folder / name) != data["hashes"][name]:
                raise RuntimeError("Champion file integrity failure")
        return folder, data

    def save(self, source, frozen, acceptance, initial=False):
        if not initial and not acceptance.get("accepted"):
            raise ValueError("Unconfirmed candidate cannot replace champion")
        version = f"v{time.time_ns()}"
        folder = self.root / version
        folder.mkdir(parents=True)
        for name in ("brain.json", "policy.json"):
            atomic_json(folder / name, read(Path(source) / name))
        data = {"version": version, "created": time.time(), "initial": initial,
                "label": "Исходный эталон; улучшение ещё не доказано" if initial else "Подтверждённый рост выживания; побед ещё нет" if acceptance.get('acceptance_endpoint')=='survival' else "Подтверждённое улучшение",
                "frozen": frozen, "acceptance": acceptance,
                "hashes": {name: digest(folder / name) for name in ("brain.json", "policy.json")}}
        atomic_json(folder / "manifest.json", data)
        atomic_json(self.root / "current.json", {"version": version})
        return self.current()


def compare(arm_a, arm_b, conditions, folder_a, folder_b, frozen, balance_tag, min_pairs=48):
    """Reject missing, duplicate, mistagged or mismatched actual records."""
    from brain_ab import mcnemar
    result = {"accepted": False, "status": "insufficient_data", "n": 0, "expected": len(conditions)}
    expected = {(seed, hero, danger) for seed, hero, danger in conditions}
    arms = []
    for records, folder in ((arm_a, folder_a), (arm_b, folder_b)):
        mapped = {}
        for r in records:
            key = (r.get("seed"), r.get("hero"), r.get("danger"))
            if (key not in expected or key in mapped or r.get("run") != 0 or r.get("skill") != "pro"
                    or r.get("explore") != 0 or r.get("policy_tag") != policy_tag(folder)
                    or r.get("balance_tag") != balance_tag or r.get("result") not in ("win", "death")
                    or r.get("experiment_balance") != frozen["balance_sha256"]
                    or r.get("experiment_code") != frozen["code_sha256"]):
                return {**result, "status": "invalid_pairs"}
            mapped[key] = r
        arms.append(mapped)
    if set(arms[0]) != expected or set(arms[1]) != expected or len(expected) < min_pairs:
        return result
    pairs = [(arms[0][key], arms[1][key]) for key in sorted(expected)]
    a = sum(x["result"] == "win" for x, y in pairs)
    b = sum(y["result"] == "win" for x, y in pairs)
    only_a = sum(x["result"] == "win" and y["result"] != "win" for x, y in pairs)
    only_b = sum(y["result"] == "win" and x["result"] != "win" for x, y in pairs)
    p = mcnemar(only_a, only_b)
    # A hard game can produce zero wins in both arms. A predeclared secondary
    # endpoint uses the existing fitness on independent pairs, never training
    # results. This proves survival progress, not mastery or a playable balance.
    survival = survival_evidence(pairs)
    # Sequential generations spend a summable alpha budget (set by the caller).
    return {**result, "n": len(pairs), "win_a": a, "win_b": b, "only_a": only_a,
            "only_b": only_b, "p": p, "status": "pending_threshold",
            "survival": survival}


def survival_evidence(pairs):
    try:
        from botlib import run_fitness
        deltas = [run_fitness(y)-run_fitness(x) for x,y in pairs]
        positive = sum(v > 1e-8 for v in deltas)
        negative = sum(v < -1e-8 for v in deltas)
        discordant = positive+negative
        sign_p = min(1.0, sum(math.comb(discordant,k) for k in range(positive,discordant+1)) / 2**discordant) if discordant else 1.0
        early_delta = statistics.mean(int(y['wave']<=2)-int(x['wave']<=2) for x,y in pairs)
        per_danger = {str(d):statistics.mean(run_fitness(y)-run_fitness(x) for x,y in pairs if x['danger']==d) for d in {x['danger'] for x,y in pairs}}
        per_hero = {h:statistics.mean(run_fitness(y)-run_fitness(x) for x,y in pairs if x['hero']==h) for h in {x['hero'] for x,y in pairs}}
        if not all(math.isfinite(v) for v in deltas):raise ValueError('Nonfinite fitness')
        return {'available':True,'gain':statistics.mean(deltas),'sign_p':sign_p,'positive':positive,'negative':negative,
                'wave_gain':statistics.mean(y['wave']-x['wave'] for x,y in pairs),
                'early_death_delta':early_delta,'by_danger':per_danger,'by_hero':per_hero}
    except (KeyError,ValueError,TypeError):
        return {'available':False}


def gate_decision(result, alpha):
    """Split the sequential error budget over win and zero-win survival endpoints."""
    if result.get('status') != 'pending_threshold':return result
    survival=result.get('survival',{})
    win_improved=result['win_b']>result['win_a'] and result['p']<alpha/2
    progress=(result.get('n',0)>=48 and result['win_a']==result['win_b']==0 and survival.get('gain',0)>=.5 and survival.get('wave_gain',0)>=.5
              and survival.get('sign_p',1)<alpha/2 and survival.get('early_death_delta',1)<=0
              and min(survival.get('by_danger',{'?':-99}).values())>=-.25
              and min(survival.get('by_hero',{'?':-99}).values())>=-.5)
    accepted=win_improved or progress
    return {**result,'accepted':accepted,'endpoint_alpha':alpha/2,'acceptance_endpoint':'wins' if win_improved else 'survival' if progress else None,
            'status':'survival_improvement' if progress else 'improvement' if win_improved else 'regression' if result['win_b']<result['win_a'] and result['p']<alpha/2 else 'inconclusive'}


def trend(samples, min_gens=8, window=4, eps=0.015):
    result = {"status": "insufficient_data", "generations": len(samples), "minimum": max(min_gens, 2 * window),
              "why": "Недостаточно завершённых сопоставимых поколений"}
    if len(samples) < max(min_gens, 2 * window):
        return result
    before, recent = samples[-2 * window:-window], samples[-window:]
    keys = set(before[0])
    if len(keys) < 6 or any(set(s) != keys for s in before + recent):
        return result
    deltas = [statistics.mean(s[k] for s in recent) - statistics.mean(s[k] for s in before) for k in sorted(keys)]
    delta = statistics.mean(deltas)
    # Conditions, not correlated candidates, are the sampling units. Conservative
    # t critical value for >=6 conditions; an exact repeated seed is still diagnostic.
    half = 2.571 * statistics.stdev(deltas) / math.sqrt(len(deltas))
    lo, hi = delta - half, delta + half
    status = "improvement" if lo > eps else "regression" if hi < -eps else "plateau" if lo >= -eps and hi <= eps else "insufficient_data"
    labels = {"improvement": "Улучшение", "regression": "Регрессия", "plateau": "Плато текущего поиска", "insufficient_data": "Изменение неотличимо от шума"}
    return {**result, "status": status, "delta": delta, "interval": [lo, hi], "conditions": len(keys),
            "why": f"{labels[status]}: {100 * delta:+.1f} п.п., интервал [{100 * lo:+.1f}; {100 * hi:+.1f}]. Плато не доказывает силу бота."}
