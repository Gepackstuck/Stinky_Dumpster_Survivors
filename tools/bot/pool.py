#!/usr/bin/env python3
"""Пул процессов ботов с защитой процессора и живым статусом.
- Не даёт свободному ЦП упасть ниже MIN_IDLE: при нехватке ставит процессы на паузу (SIGSTOP), потом продолжает (SIGCONT).
- Новые процессы стартуют, только если свободно с запасом.
- Пишет прогресс в консоль и в tools/_bot_runs/STATUS.md (смотреть: cat tools/_bot_runs/STATUS.md)."""
import os, re, signal, subprocess, time, threading

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GODOT = os.environ.get("GODOT", os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot"))
STATUS = os.path.join(ROOT, "tools", "_bot_runs", "STATUS.md")
DAY_IDLE = float(os.environ.get("BOT_MIN_IDLE", "10"))     # % свободного ЦП: ниже ставим ботов на паузу, выше MIN+3 запускаем новых (10-13%)
NIGHT_IDLE = DAY_IDLE                                          # ночью так же, как днём (решение пользователя 2026-12-09)


def min_idle():
    """Порог свободного ЦП по часам: ночью тише."""
    t = time.localtime()
    minutes = t.tm_hour * 60 + t.tm_min
    return NIGHT_IDLE if minutes < 8 * 60 + 30 else DAY_IDLE


MIN_IDLE = DAY_IDLE   # для статуса (обновляется в цикле)
JOB_LIMIT_SEC = float(os.environ.get("BOT_JOB_LIMIT", "3000"))
START_IDLE = MIN_IDLE + 3
START_FREE_MB = float(os.environ.get("BOT_MIN_FREE_MB", "2500"))
HARD_FREE_MB = float(os.environ.get("BOT_HARD_FREE_MB", "1200"))
MODEL_LIMIT_MB = int(os.environ.get("BOT_MODEL_LIMIT_MB", "4000"))
JOB_MEM_MB = float(os.environ.get("BOT_JOB_MEM_MB", "420"))
MEM_RESERVE_MB = float(os.environ.get("BOT_MEM_RESERVE_MB", "2500"))
PAUSE = os.path.join(ROOT, "tools", "bot", "PAUSE")


def model_rss_mb():
    """Сколько памяти заняла локальная модель (ollama/llama-server): пока она загружена, машина душит обучение."""
    try:
        out = subprocess.run(["ps", "-axo", "rss=,command="], capture_output=True, text=True, timeout=10).stdout
        return sum(int(line.split(None, 1)[0]) for line in out.splitlines() if "llama-server" in line) // 1024
    except Exception:
        return 0


def swap_ratio():
    """Доля занятого свопа: если система уже ушла в своп, пачек надо меньше."""
    try:
        out = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True, timeout=5).stdout
        total = re.search(r"total = ([\d.]+)M", out)
        used = re.search(r"used = ([\d.]+)M", out)
        if not total or not used or float(total.group(1)) <= 0:
            return 0.0
        return float(used.group(1)) / float(total.group(1))
    except Exception:
        return 0.0


def mem_jobs_limit(mem, max_jobs, reserve):
    """Сколько пачек пускает память: каждая пачка Godot занимает около JOB_MEM_MB."""
    return max(1, min(max_jobs, int((mem - reserve) // JOB_MEM_MB)))


def wait_pause(stop_file=None):
    """Ждёт снятия паузы, поставленной кнопкой на панели. True, если стояли на паузе."""
    if not os.path.exists(PAUSE):
        return False
    print(f"[{time.strftime('%H:%M:%S')}] пауза по кнопке, жду продолжения", flush=True)
    while os.path.exists(PAUSE):
        if stop_file and os.path.exists(stop_file):
            return False
        time.sleep(2)
    print(f"[{time.strftime('%H:%M:%S')}] пауза снята, продолжаю", flush=True)
    return True


def cpu_idle():
    """Свободный ЦП в % (по системе в целом, как в «Мониторинге системы»)."""
    try:
        out = subprocess.run(["top", "-l", "2", "-n", "0", "-s", "1"], capture_output=True, text=True, timeout=10).stdout
        m = re.findall(r"([\d.]+)% idle", out)
        return float(m[-1]) if m else 50.0
    except Exception:
        return 50.0


def mem_free_mb():
    """Доступная память в МБ (свободная + неактивная + очищаемая): при нехватке система снимает процессы, это видно в статусе."""
    try:
        out = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=5).stdout
        page = re.search(r"page size of (\d+) bytes", out)
        if not page:
            return 0
        pages = 0
        for key in ("Pages free", "Pages inactive", "Pages speculative", "Pages purgeable"):
            m = re.search(key + r":\s+(\d+)\.", out)
            pages += int(m.group(1)) if m else 0
        return pages * int(page.group(1)) // (1024 * 1024)
    except Exception:
        return 0


def godot_cmd(skill, seed, runs, out, heroes="all", brain=None, danger="0,1,2,3,4,5", policy=None, explore=0.0, balance=None, extra=()):
    cmd = ["nice", "-n", "15", GODOT, "--headless", "--fixed-fps", "60", "--path", ROOT, "res://tools/bot/bot_runner.tscn", "--",
           f"--skill={skill}", f"--seed={seed}", f"--runs={runs}", f"--heroes={heroes}", f"--out={out}", f"--dangers={danger}"]
    if brain:
        cmd.append(f"--brain={brain}")
    if policy:
        cmd.append(f"--policy={policy}")
    if explore:
        cmd.append(f"--explore={explore}")
    if balance:
        cmd.append(f"--balance={balance}")
        from pathlib import Path
        manifest = Path(balance).parent / "manifest.json"
        if manifest.exists() and Path(balance).parent.name == "frozen":
            from training_guard import verify
            frozen = verify(manifest)
            cmd.extend([f"--experiment_balance={frozen['balance_sha256']}", f"--experiment_code={frozen['code_sha256']}"])
    cmd.extend(extra)
    if os.environ.get("BOT_ART"):
        cmd.append("--art=" + os.environ["BOT_ART"])
    return cmd


class Pool:
    """jobs: список (cmd, log_path, label). progress(done, total) -> строка для статуса (по желанию)."""

    def __init__(self, title, max_jobs=4, extra_status=None):
        self.title, self.max_jobs, self.extra = title, max_jobs, extra_status
        self.t0 = time.time()

    def _write_status(self, done, total, running, paused, idle, note=""):
        el = time.time() - self.t0
        eta = self._eta(done, total)
        lines = [f"# {self.title}", "",
                 f"- обновлено: {time.strftime('%H:%M:%S')}",
                 f"- пачек готово: {done}/{total} ({100 * done // max(total, 1)}%)",
                 f"- идёт процессов: {running}, на паузе: {paused}",
                 f"- свободно ЦП: {idle:.0f}% (порог {MIN_IDLE:.0f}%)",
                 f"- доступно памяти: {mem_free_mb()} МБ",
                 f"- прошло: {el / 60:.0f} мин, осталось примерно: {eta / 60:.0f} мин"]
        if self.extra:
            lines += ["", self.extra()]
        if note:
            lines += ["", note]
        os.makedirs(os.path.dirname(STATUS), exist_ok=True)
        open(STATUS, "w").write("\n".join(lines) + "\n")

    def _eta(self, done, total):
        """Остаток по последним завершённым пачкам: после пауз и перезапусков общий счёт врёт."""
        marks = self._marks
        if len(marks) >= 2:
            per = (marks[-1] - marks[0]) / (len(marks) - 1)
            return per * (total - done)
        el = time.time() - self.t0
        return (el / done * (total - done)) if done else 0

    def run(self, jobs):
        queue = list(jobs)
        total = len(queue)
        running = []   # [proc, label, paused, started, cmd, log]
        done = 0
        self._marks = []
        last_print = 0
        idle = cpu_idle()
        while queue or running:
            paused_by_button = os.path.exists(PAUSE)
            model_mb = model_rss_mb()
            model_busy = model_mb > MODEL_LIMIT_MB
            halted = paused_by_button
            for item in running[:]:
                if not halted and item[0].poll() is None and time.time() - item[3] > JOB_LIMIT_SEC:
                    print(f"зависла пачка {item[1]}, снимаю", flush=True)
                    item[0].kill(); item[0].wait()
                if item[0].poll() is not None:
                    running.remove(item); done += 1
                    self._marks.append(time.time())
                    if len(self._marks) > 12:
                        del self._marks[0]
            if halted:
                # Пауза освобождает память: недоделанные пачки снимаются и вернутся в очередь, прогресс готовых сохраняется.
                for item in running[:]:
                    try:
                        item[0].kill(); item[0].wait()
                    except Exception:
                        pass
                    running.remove(item)
                    queue.insert(0, (item[4], item[5], item[1]))
                self._write_status(done, total, 0, 0, idle, "ПАУЗА по кнопке (tools/bot/PAUSE): процессы сняты, память освобождена; недоделанные пачки пойдут заново после продолжения")
                if time.time() - last_print > 20:
                    last_print = time.time()
                    print(f"[{time.strftime('%H:%M:%S')}] {self.title}: пауза, процессы сняты, {done}/{total} пачек готово", flush=True)
                time.sleep(2)
                continue
            idle = cpu_idle()
            mem = mem_free_mb()
            global MIN_IDLE, START_IDLE
            MIN_IDLE = min_idle(); START_IDLE = MIN_IDLE + 3
            active = [r for r in running if not r[2]]
            paused = [r for r in running if r[2]]
            low_mem = mem < START_FREE_MB
            sw = swap_ratio()
            reserve = MEM_RESERVE_MB + (1000 if model_busy else 0)
            limit = mem_jobs_limit(mem, self.max_jobs, reserve)
            if sw > 0.92 or (sw > 0.75 and mem < 8000):
                limit = max(1, limit // 2)   # своп сам по себе не повод тормозить: держим лимит, пока память реально есть
            note = f"память: хватает на {limit} пачек (доступно {mem:.0f} МБ" + (f", модель {model_mb} МБ" if model_busy else "") + (f", своп {100 * sw:.0f}%" if sw > 0.5 else "") + ")"
            if idle < MIN_IDLE and active:
                active[-1][2] = True; os.kill(active[-1][0].pid, signal.SIGSTOP)
            elif mem < HARD_FREE_MB and active:
                active[-1][2] = True; os.kill(active[-1][0].pid, signal.SIGSTOP)
                note = f"мало памяти ({mem:.0f} МБ), пачки на паузе"
            elif idle > START_IDLE and not low_mem and paused:
                paused[0][2] = False; os.kill(paused[0][0].pid, signal.SIGCONT)
            elif idle > START_IDLE and not low_mem and queue and len(active) < limit and not paused:
                cmd, log, label = queue.pop(0)
                running.append([subprocess.Popen(cmd, stdout=open(log, "w"), stderr=subprocess.STDOUT), label, False, time.time(), cmd, log])
            elif low_mem and not active and queue:
                note = f"мало памяти ({mem:.0f} МБ), новые пачки не стартуют"
            n_paused = sum(1 for r in running if r[2])
            self._write_status(done, total, len(running) - n_paused, n_paused, idle, note)
            if time.time() - last_print > 20:
                last_print = time.time()
                el = time.time() - self.t0
                eta = f", осталось ~{el / done * (total - done) / 60:.0f} мин" if done else ""
                print(f"[{time.strftime('%H:%M:%S')}] {self.title}: {done}/{total} пачек, процессов {len(running) - n_paused} (+{n_paused} на паузе), свободно ЦП {idle:.0f}%, памяти {mem:.0f} МБ, пачек до {limit}{eta}", flush=True)
                if self.extra:
                    print("    " + self.extra().replace("\n", "\n    "), flush=True)
            time.sleep(2)
        self._write_status(done, total, 0, 0, idle, "ГОТОВО")
