#!/usr/bin/env python3
"""Сторож обучения: раз в 30 с проверяет по pid-файлам, живы ли автопилот и живой статус, и поднимает упавшее.
Останавливается вместе с обучением по файлу tools/bot/STOP.
  tools/bot/watchdog.py <папка обучения>   (запускается из launch_autopilot.sh отдельной сессией)"""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RUNS = os.path.join(ROOT, "tools", "_bot_runs")
STOP = os.path.join(HERE, "STOP")
AUTOPILOT_PID = os.path.join(RUNS, "autopilot.pid")
LIVE_PID = os.path.join(RUNS, "live.pid")
WATCHDOG_PID = os.path.join(RUNS, "watchdog.pid")
LOG = os.path.join(RUNS, "watchdog.log")
LAUNCH = os.path.join(HERE, "launch_autopilot.sh")


def log(msg):
    os.makedirs(RUNS, exist_ok=True)
    with open(LOG, "a") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")


def alive(pidfile, marker):
    """Живой ли процесс из pid-файла: сверяем ещё и командную строку, чтобы не спутать с чужим pid."""
    try:
        pid = int(open(pidfile).read().strip())
    except Exception:
        return False
    out = subprocess.run(["ps", "-o", "command=", "-p", str(pid)], capture_output=True, text=True).stdout
    return marker in out


def main():
    run_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join("tools", "_bot_runs", "train2_" + time.strftime("%Y%m%d_%H%M%S"))
    os.makedirs(RUNS, exist_ok=True)
    open(WATCHDOG_PID, "w").write(str(os.getpid()))
    log(f"сторож следит за {run_dir}")
    while not os.path.exists(STOP):
        if not alive(AUTOPILOT_PID, "autopilot.py"):
            log("автопилот не отвечает, поднимаю")
            subprocess.Popen([LAUNCH, run_dir], cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        if not alive(LIVE_PID, "live.py"):
            log("живой статус не отвечает, поднимаю")
            subprocess.Popen(["caffeinate", "-i", sys.executable, "-u", "tools/bot/live.py"], cwd=ROOT,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        time.sleep(30)
    log("STOP, сторож выходит")


if __name__ == "__main__":
    main()
