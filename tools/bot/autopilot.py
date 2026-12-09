#!/usr/bin/env python3
"""АВТОПИЛОТ БОТОВ: обучение -> (когда бот сошёлся) цикл правки баланса -> обучение на новом балансе -> ... без остановки.
Правки баланса пишутся только в tools/bot/balance_override.json и версии balance_overrides/NNN (balance.gd не трогается).
Остановить: touch tools/bot/STOP (закончит текущее поколение и выйдет). Упавшее обучение перезапускается само.
  tools/bot/launch_autopilot.sh tools/_bot_runs/train2_...   (отдельный запуск, переживает закрытие терминала)"""
import glob, json, os, re, socket, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ceiling

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
STOP = os.path.join(HERE, "STOP")
ACCEPTED = os.path.join(HERE, "balance_override.json")
DASH_PORT = int(os.environ.get("BOT_DASH_PORT", "8765"))
DASH_URL = f"http://127.0.0.1:{DASH_PORT}/"


def run(cmd):
    return subprocess.run([sys.executable, "-u"] + cmd, cwd=ROOT).returncode


def dash_alive():
    try:
        with socket.create_connection(("127.0.0.1", DASH_PORT), timeout=1):
            return True
    except OSError:
        return False


def keep_dashboard():
    opened = False
    stamp = os.path.join(ROOT, "tools", "_bot_runs", ".panel_opened")
    while not os.path.exists(STOP):
        if not dash_alive():
            subprocess.Popen([sys.executable, "-u", os.path.join(HERE, "dashboard.py")], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             stdin=subprocess.DEVNULL, start_new_session=True)
            for _ in range(20):
                time.sleep(0.5)
                if dash_alive():
                    break
        fresh = os.path.exists(stamp) and time.time() - os.path.getmtime(stamp) < 1800
        if not opened and dash_alive():
            opened = True
            if not fresh:
                subprocess.run(["open", DASH_URL])
                open(stamp, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
                print(f"[{time.strftime('%H:%M:%S')}] автопилот: панель {DASH_URL} открыта в браузере", flush=True)
        time.sleep(20)


def main():
    base = os.path.abspath(sys.argv[1])
    jobs = os.environ.get("BOT_JOBS", "11")
    threading.Thread(target=keep_dashboard, daemon=True).start()
    epochs = [int(m.group(1)) for d in glob.glob(base + "_e*") for m in [re.fullmatch(r"_e(\d+)", os.path.basename(d)[len(os.path.basename(base)):])] if m]
    epoch = max(epochs, default=0)
    while not os.path.exists(STOP):
        run_dir = f"{base}_e{epoch}" if epoch else base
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
            epoch += 1
        else:
            print(f"[{time.strftime('%H:%M:%S')}] автопилот: обучение завершилось с кодом {rc}, перезапуск через 30 с", flush=True)
            time.sleep(30)
    print("автопилот остановлен (STOP)", flush=True)


if __name__ == "__main__":
    main()
