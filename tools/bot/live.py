#!/usr/bin/env python3
"""Живой статус ботов: каждые 5 секунд переписывает tools/bot/LIVE.md (на месте, без переименований - редакторы подхватывают).
Показывает статус пула, итоги поколений, текущее поколение по кандидатам и последние завершённые забеги.
  python3 tools/bot/live.py        (или смотреть в терминале: tail -f tools/bot/LIVE.md)"""
import glob, json, os, re, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUNS = os.path.join(ROOT, "tools", "_bot_runs")
LIVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LIVE.md")


def latest(pattern):
    items = glob.glob(os.path.join(RUNS, pattern))
    return max(items, key=os.path.getmtime) if items else None


def read(path):
    try:
        return open(path, errors="ignore").read()
    except Exception:
        return ""


def build():
    out = [f"# Живой статус ботов  ({time.strftime('%d.%m %H:%M:%S')})", ""]
    status = read(os.path.join(RUNS, "STATUS.md")).strip()
    out += [status, ""]
    log = latest("train2_*.log")
    if log:
        gens = [l for l in read(log).splitlines() if l.startswith("поколение")]
        out += ["## Итоги поколений (лидер в z-оценках внутри danger, побед среди всех кандидатов)", *("- " + g for g in gens[-15:]), ""]
    run_dir = latest("train2_*")
    run_dir = latest("train2_2*") if run_dir and run_dir.endswith(".log") else run_dir
    recent = []
    if run_dir and os.path.isdir(run_dir):
        gen_dirs = sorted(glob.glob(os.path.join(run_dir, "g*_c*")))
        if gen_dirs:
            cur = os.path.basename(gen_dirs[-1]).split("_")[0]
            out += [f"## Текущее поколение {cur}: забегов по кандидатам", "| Кандидат | Готово забегов | Побед | Средняя волна |", "|---|---|---|---|"]
            for d in [x for x in gen_dirs if os.path.basename(x).startswith(cur)]:
                rs = []
                for p in glob.glob(os.path.join(d, "*_s*_r*.json")):
                    try:
                        rs.append(json.load(open(p)))
                    except Exception:
                        pass
                avg = sum(r["wave"] for r in rs) / len(rs) if rs else 0
                out.append(f"| {os.path.basename(d).split('_')[1]} | {len(rs)} | {sum(r['result'] == 'win' for r in rs)} | {avg:.1f} |")
        for p in glob.glob(os.path.join(run_dir, "**", "*_s*_r*.json"), recursive=True):
            recent.append((os.path.getmtime(p), p))
    else:
        for p in glob.glob(os.path.join(RUNS, "*", "*_s*_r*.json")):
            recent.append((os.path.getmtime(p), p))
    out += ["", "## Последние завершённые забеги"]
    for _, p in sorted(recent)[-15:][::-1]:
        try:
            r = json.load(open(p))
        except Exception:
            continue
        out.append(f"- {time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p)))} {r['hero']} danger {r.get('danger', 0)} волна {r['wave']} {r['result']} убийца {r.get('killer') or '-'}")
    return "\n".join(out) + "\n"


def main():
    open(os.path.join(RUNS, "live.pid"), "w").write(str(os.getpid()))
    while True:
        try:
            with open(LIVE, "w") as f:
                f.write(build())
        except Exception as e:
            print("live:", e)
        time.sleep(5)


if __name__ == "__main__":
    main()
