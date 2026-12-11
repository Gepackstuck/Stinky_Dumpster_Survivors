"""Resumable paired control farm. Training seeds are never used here."""
import hashlib
from pathlib import Path
import time

from botlib import load_runs
from pool import godot_cmd
from training_guard import ChampionStore, atomic_json, compare, digest, read, verify


def review(run_dir, candidate, gen, heroes, jobs, run_pool, status):
    run_dir, candidate = Path(run_dir), Path(candidate)
    frozen = verify(run_dir / "frozen/manifest.json")
    balance = run_dir / "frozen/balance.json"
    store = ChampionStore(run_dir)
    champion, champion_meta = store.current()
    output = run_dir / f"gate_g{gen:04d}"
    output.mkdir(exist_ok=True)
    report_path = output / "acceptance.json"
    if report_path.exists():
        return read(report_path)
    # Persist the opponent identity before launching any jobs or publishing.
    plan_path = output / "plan.json"
    conditions = [(910000 + i * 17, hero, danger) for i, (hero, danger) in enumerate((h, d) for h in heroes for d in range(6))]
    if not plan_path.exists():
        atomic_json(plan_path, {"champion": str(champion), "candidate": str(candidate), "conditions": conditions,
                                "hashes": {str(p): digest(p) for source in (champion, candidate) for p in (source / "brain.json", source / "policy.json")},
                                "started": time.time(), "generation": gen, "frozen": frozen})
    plan = read(plan_path)
    champion = Path(plan["champion"])
    if str(candidate) != plan["candidate"] or plan["frozen"] != frozen:
        raise RuntimeError("Gate protocol changed during resume")
    conditions = [tuple(c) for c in plan["conditions"]]
    def check_files():
        if any(digest(path) != value for path, value in plan["hashes"].items()):
            raise RuntimeError("Gate brain/policy changed during control")
    check_files()
    def make():
        pending = []
        for arm, source in (("A", champion), ("B", candidate)):
            folder = output / arm
            folder.mkdir(exist_ok=True)
            for seed, hero, danger in conditions:
                path = folder / f"pro_s{seed}_r0.json"
                if path.exists():
                    continue
                pending.append((godot_cmd("pro", seed, 1, str(folder), hero, str(source / "brain.json"), str(danger),
                                          str(source / "policy.json"), 0.0, str(balance)), str(folder / f"log_{seed}.log"), "gate-" + arm))
        return pending
    atomic_json(run_dir / "review_status.json", {"status": "running", "generation": gen + 1, "expected": len(conditions), "started": plan["started"]})
    run_pool(f"Допуск чемпиона: поколение {gen + 1}, {len(conditions)} пар", make, jobs, status)
    verify(run_dir / "frozen/manifest.json")
    check_files()
    result = compare(load_runs(output / "A"), load_runs(output / "B"), conditions, champion, candidate, frozen,
                     hashlib.md5(balance.read_bytes()).hexdigest()[:10])
    # Sum alpha across unlimited generations <= .05; avoid repeated testing wins.
    alpha = 0.05 / ((gen + 1) * (gen + 2))
    if result["status"] == "pending_threshold":
        result["accepted"] = result["win_b"] > result["win_a"] and result["p"] < alpha
        result["status"] = "improvement" if result["accepted"] else "regression" if result["win_b"] < result["win_a"] and result["p"] < alpha else "inconclusive"
    result.update({"alpha": alpha, "generation": gen + 1, "elapsed_sec": time.time() - plan["started"],
                   "champion": str(champion), "candidate": str(candidate), "conditions": [list(c) for c in conditions], "frozen": frozen})
    # If interrupted after pointer publication, the candidate hashes identify the
    # already committed version, so recovery does not promote it a second time.
    current, meta = store.current()
    already_saved = all(meta["hashes"][name] == digest(candidate / name) for name in ("brain.json", "policy.json"))
    if result["accepted"] and not already_saved:
        store.save(candidate, frozen, result)
    atomic_json(report_path, result)
    atomic_json(run_dir / "review_status.json", result)
    return result
