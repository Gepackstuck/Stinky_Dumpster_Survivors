#!/usr/bin/env python3
"""ПРОВЕРКА ЗАВИСАНИЙ: раз в 5 минут смотрит, что конвейер жив и двигается.
Если автопилот умер — поднимает службу. Если статус не обновлялся дольше 40 минут при живом автопилоте — значит шаг завис,
перезапускает службу (обучение продолжится с сохранённого состояния, ферма начнётся заново).
Пауза и STOP уважаются: при них ничего не трогаем.
  python3 tools/bot/stallcheck.py      (запускается службой com.pomoyka.botwatch)"""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RUNS = os.path.join(ROOT, "tools", "_bot_runs")
STOP = os.path.join(HERE, "STOP")
PAUSE = os.path.join(HERE, "PAUSE")
STATUS = os.path.join(RUNS, "STATUS.md")
LOG = os.path.join(RUNS, "stall.log")
LABEL = "com.pomoyka.bottrain"
STALE_SEC = 40 * 60


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


def alive(pidfile, marker):
    try:
        pid = int(open(pidfile).read().strip())
    except Exception:
        return False
    out = subprocess.run(["ps", "-o", "command=", "-p", str(pid)], capture_output=True, text=True).stdout
    return marker in out


def bots_running():
    out = subprocess.run(["ps", "-axo", "command="], capture_output=True, text=True).stdout
    return any(("tools/bot/" + s) in out for s in ("train3.py", "surrogate.py", "balance_loop.py", "farm.py"))


def restart():
    subprocess.run(["launchctl", "kickstart", "-k", f"gui/{os.getuid()}/{LABEL}"], capture_output=True)


def main():
    if os.path.exists(STOP) or os.path.exists(PAUSE):
        return
    if not alive(os.path.join(RUNS, "autopilot.pid"), "autopilot.py"):
        log("автопилот не отвечает - поднимаю службу")
        restart()
        return
    if not bots_running():
        return   # между шагами конвейера, ждать нечего
    try:
        age = time.time() - os.path.getmtime(STATUS)
    except OSError:
        return
    if age > STALE_SEC:
        log(f"статус не обновлялся {age / 60:.0f} мин - похоже на зависание, перезапускаю службу")
        restart()


if __name__ == "__main__":
    main()
