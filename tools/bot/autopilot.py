#!/usr/bin/env python3
"""АВТОПИЛОТ БОТОВ: обучение -> (когда бот сошёлся) цикл правки баланса -> обучение на новом балансе -> ... без остановки.
Правки баланса пишутся только в tools/bot/balance_override.json и версии balance_overrides/NNN (balance.gd не трогается).
Остановить: touch tools/bot/STOP (закончит текущее поколение и выйдет). Упавшее обучение перезапускается само.
  tools/bot/launch_autopilot.sh tools/_bot_runs/train2_...   (отдельный запуск, переживает закрытие терминала)"""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
STOP = os.path.join(HERE, "STOP")
ACCEPTED = os.path.join(HERE, "balance_override.json")


def run(cmd):
    return subprocess.run([sys.executable, "-u"] + cmd, cwd=ROOT).returncode


def main():
    run_dir = os.path.abspath(sys.argv[1])
    jobs = os.environ.get("BOT_JOBS", "11")
    while not os.path.exists(STOP):
        rc = run([os.path.join(HERE, "train3.py"), "--gens", "0", "--until_converged", "--min_run_gens", "3", "--resume_dir", run_dir, "--pop", "16",
                  "--jobs", jobs, "--balance_file", ACCEPTED])
        if os.path.exists(STOP):
            break
        if rc == 10:
            print(f"[{time.strftime('%H:%M:%S')}] автопилот: бот сошёлся, цикл баланса", flush=True)
            sur = os.path.join(HERE, "surrogate_candidate.json")
            if not os.path.exists(sur) or (os.path.exists(ACCEPTED) and os.path.getmtime(sur) < os.path.getmtime(ACCEPTED)):
                print(f"[{time.strftime('%H:%M:%S')}] автопилот: строю суррогат баланса", flush=True)
                run([os.path.join(HERE, "surrogate.py"), "--jobs", jobs])
            run([os.path.join(HERE, "balance_loop.py"), "--cycles", "1", "--per_hero", "12", "--jobs", jobs])
        else:
            print(f"[{time.strftime('%H:%M:%S')}] автопилот: обучение завершилось с кодом {rc}, перезапуск через 30 с", flush=True)
            time.sleep(30)
    print("автопилот остановлен (STOP)", flush=True)


if __name__ == "__main__":
    main()
