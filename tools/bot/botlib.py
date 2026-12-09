"""Общие функции ботов: фитнес забега, загрузка, нормировка по danger, интервал Уилсона, цели побед."""
import glob, json, math, os, statistics

TARGET_WIN = {0: 0.60, 1: 0.36, 2: 0.22, 3: 0.13, 4: 0.08, 5: 0.05}   # решение пользователя 2026-12-09: danger 0 - 60%, danger 5 - 5%; промежуточные - геометрически


def run_fitness(r):
    ws = [w for w in r["waves"] if w["w"] >= 3]
    hp = statistics.mean(w["min_hp_ratio"] for w in ws) if ws else 0.0
    win = r["result"] == "win"
    last = r["waves"][-1] if r["waves"] else {"sec": 0}
    progress = 1.0 if win else min(1.0, last.get("sec", 0) / 90.0)
    boss_speed = max(0.0, 1.0 - last.get("sec", 90) / 90.0) if win else 0.0
    return 6.0 * win + (r["wave"] - 1) + progress + 4.0 * hp + 2.0 * boss_speed + 0.5 * r.get("hp_end_ratio", 0)


def load_runs(*dirs):
    out = []
    for d in dirs:
        for p in glob.glob(os.path.join(d, "**", "*_s*_r*.json"), recursive=True):
            try:
                r = json.load(open(p))
            except Exception:
                continue
            r["fit"] = run_fitness(r)
            out.append(r)
    return out


def normalize(runs):
    """fz: фитнес в единицах стандартного отклонения внутри своего danger (высокая сложность не обесценивает результат)."""
    by = {}
    for r in runs:
        by.setdefault(r.get("danger", 0), []).append(r["fit"])
    stat = {d: (statistics.mean(v), statistics.pstdev(v) or 1.0) for d, v in by.items()}
    for r in runs:
        m, sd = stat[r.get("danger", 0)]
        r["fz"] = (r["fit"] - m) / sd
    return runs


def mean_by_danger(runs, key="fz"):
    """Среднее по уровням danger с равным весом уровня."""
    by = {}
    for r in runs:
        by.setdefault(r.get("danger", 0), []).append(r[key])
    return statistics.mean(statistics.mean(v) for v in by.values()) if by else 0.0


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)
