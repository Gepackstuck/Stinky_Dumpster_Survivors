"""Temporary memory window for local analysis, without killing game processes.

Stop only this project's Python launchers; existing Godot games keep running.
A separate recovery process restores launchers if the owner dies or times out.
PAUSE/STOP and foreign apps/models are never changed.
"""
from __future__ import annotations
import argparse
import fcntl
from contextlib import contextmanager
import json
import os
import re
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid

from pool import mem_free_mb
from training_guard import ROOT, atomic_json

STATE = ROOT / 'tools/_bot_runs/local_analysis/memory_window.json'
MAX_WAIT_SEC = 300
LEASE_SEC = 900
HEADROOM_MB = 512


class MemoryPending(RuntimeError):
    """No inference started; the same queued input can be attempted later."""


@contextmanager
def state_lock():
    STATE.parent.mkdir(parents=True,exist_ok=True)
    with STATE.with_suffix('.lock').open('a') as handle:
        fcntl.flock(handle,fcntl.LOCK_EX)
        yield


def processes() -> dict[int, dict]:
    output = subprocess.check_output(['ps','-axo','pid=,ppid=,stat=,lstart=,command='], text=True)
    rows = {}
    for line in output.splitlines():
        parts = line.strip().split(None, 8)
        if len(parts) != 9:
            continue
        pid, parent, state = parts[:3]
        if not pid.isdigit() or not parent.isdigit():
            continue
        rows[int(pid)] = {'pid':int(pid), 'parent':int(parent), 'state':state,
                          'birth':' '.join(parts[3:8]), 'command':parts[8]}
    return rows


def same_process(saved: dict, rows: dict[int, dict]) -> bool:
    current = rows.get(saved['pid'])
    return bool(current and current['birth'] == saved['birth'])


def is_launcher(row: dict) -> bool:
    command = row['command']
    # Match the executable script argument, not shell/rg strings containing it.
    args=command.split()
    if not args or not re.fullmatch(r'python(?:[0-9]+(?:\.[0-9]+)*)?',Path(args[0]).name.lower()):
        return False
    scripts=[ROOT/'tools/bot'/name for name in ('autopilot.py','train3.py','train2.py')]
    scripts.append(ROOT/'tools/_bot_runs/balance_lab/project/tools/bot/train3.py')
    if any(str(path) in args[1:] for path in scripts):return True
    lab_root=ROOT/'tools/_bot_runs/balance_lab/versions'
    return any(Path(arg).is_relative_to(lab_root) and arg.endswith('/project/tools/bot/train3.py') for arg in args[1:])


def state() -> dict:
    try:
        return json.loads(STATE.read_text())
    except (OSError,ValueError):
        return {}


def release(token: str) -> None:
    with state_lock():
        saved = state()
        if saved.get('token') != token or not saved.get('active'):
            return
        rows = processes()
        errors = []
        for launcher in reversed(saved.get('launchers', [])):
            if same_process(launcher, rows):
                try:
                    os.kill(launcher['pid'],signal.SIGCONT)
                except ProcessLookupError:
                    pass
                except OSError as error:
                    errors.append(str(error))
        saved.update(active=False,phase='released',released_at=time.time(),release_errors=errors)
        atomic_json(STATE,saved)


def manually_stopped() -> bool:
    return any((ROOT/'tools/bot'/name).exists() for name in ('PAUSE','STOP'))


def recover() -> None:
    saved = state()
    if not saved.get('active'):
        return
    rows = processes()
    if not same_process(saved['owner'],rows) or time.time() >= saved['expires_at'] or manually_stopped():
        release(saved['token'])


def watchdog(token: str) -> None:
    while True:
        saved=state()
        if saved.get('token')!=token or not saved.get('active'):
            return
        recover()
        time.sleep(2)


def start_watchdog(token: str) -> None:
    subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),'--watch',token],
                     stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)


@contextmanager
def memory_window(required_mb: int):
    recover()
    if manually_stopped():
        raise MemoryPending('Ручная пауза/STOP: ожидаем возобновления фермы')
    rows=processes()
    owner=rows[os.getpid()]
    token=uuid.uuid4().hex
    launchers=[r for r in rows.values() if is_launcher(r) and 'T' not in r['state']]
    launchers.sort(key=lambda row: 'autopilot.py' not in row['command'])
    lease={'token':token,'active':True,'owner':{'pid':owner['pid'],'birth':owner['birth']},
           'expires_at':time.time()+LEASE_SEC,'started_at':time.time(),'launchers':[],
           'phase':'waiting','required_mb':required_mb,'initial_free_mb':mem_free_mb()}
    with state_lock():
        if state().get('active'):
            raise MemoryPending('Окно памяти уже занято')
        atomic_json(STATE,lease)
    try:
        # Recovery is ready before the first SIGSTOP, including hard owner failure.
        start_watchdog(token)
        for launcher in launchers:
            current=processes()
            if not same_process(launcher,current) or 'T' in current[launcher['pid']]['state']:
                continue
            with state_lock():
                if state().get('token')!=token or not state().get('active'):
                    raise MemoryPending('Окно памяти отменено')
                lease['launchers'].append({'pid':launcher['pid'],'birth':launcher['birth']})
                atomic_json(STATE,lease)  # persist intent before signalling
                try:
                    os.kill(launcher['pid'],signal.SIGSTOP)
                except ProcessLookupError:
                    pass
        deadline=time.monotonic()+MAX_WAIT_SEC
        while True:
            if manually_stopped() or state().get('token')!=token or not state().get('active'):
                raise MemoryPending('Подготовка памяти отменена; состояние фермы восстановлено')
            free=mem_free_mb()
            lease.update(free_mb=free,wait_sec=round(time.time()-lease['started_at'],2))
            with state_lock():
                if state().get('token')!=token or not state().get('active'):
                    raise MemoryPending('Окно памяти отменено')
                atomic_json(STATE,lease)
            # Headroom reduces the race with still-running games/other apps.
            if free >= required_mb+HEADROOM_MB or (not lease['launchers'] and free >= required_mb):
                break
            if not lease['launchers'] or time.monotonic() >= deadline:
                raise MemoryPending(f'Ждём память: доступно {free} МБ, нужно {required_mb} МБ + {HEADROOM_MB} МБ запаса; новая попытка по расписанию')
            time.sleep(2)
        lease.update(phase='analysis',ready_free_mb=free,ready_at=time.time())
        with state_lock():
            if state().get('token')!=token or not state().get('active'):
                raise MemoryPending('Окно памяти отменено')
            atomic_json(STATE,lease)
        yield lease
    finally:
        release(token)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--watch',required=True)
    watchdog(parser.parse_args().watch)
