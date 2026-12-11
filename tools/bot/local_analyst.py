"""Periodic, local-only Gemma queue. No training mutations and no model calls in HTTP.

Usage: local_analyst.py --enqueue <path relative to tools/_bot_runs>
       local_analyst.py --work --limit 2
Queued work survives restarts; interrupted inference fails without automatic retry.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

import analyst_evidence as evidence
import benchmark_local_models as ollama
from pool import mem_free_mb
from training_guard import atomic_json, digest, policy_tag

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / 'tools/_bot_runs'
STORE = RUNS / 'local_analysis'
MODEL = 'gemma4:12b-it-q4_K_M'
VERSION = 'gemma-live-v2'
MAX_QUEUE = 8
HOURLY_QUOTA = 15
ANALYSIS_INTERVAL_SEC = 240
SCHEDULER_POLL_SEC = 30
MIN_FREE_MB = 14500
SYSTEM = '''Ты анализируешь журнал игры. Ответ на русском. Факты уже рассчитаны кодом.
Верни только гипотезы, ограничения данных и предложения экспериментов.
Никаких подтверждённых причин, советов менять баланс/фитнес или намеренно получать урон.
Каждая гипотеза должна быть явно предположением, покупки и сумма урона не доказывают причину.
paths — только точные пути в journal, нумерация с нуля. Существование пути не подтверждает смысл.
Не придумывай позиции, доступность рывка/ульты, дальность, лечение или события.
Отсутствующее значение неизвестно; ноль остаётся нулём. Win/timeout/stuck не являются death.
Не повторяй facts/metrics. Используй лишь переданный ограниченный справочник.
До 3 гипотез, до 3 ограничений и до 2 конкретных проверяемых экспериментов.'''
TEXT = {'type': 'string', 'maxLength': 900}
SCHEMA = {'type': 'object', 'additionalProperties': False, 'required': ['hypotheses', 'limitations', 'experiments'], 'properties': {
    'hypotheses': {'type': 'array', 'maxItems': 3, 'items': {'type': 'object', 'additionalProperties': False,
        'required': ['text', 'paths'], 'properties': {'text': TEXT, 'paths': {'type': 'array', 'maxItems': 5, 'items': TEXT}}}},
    'limitations': {'type': 'array', 'maxItems': 3, 'items': TEXT},
    'experiments': {'type': 'array', 'maxItems': 2, 'items': TEXT}}}


def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


@contextmanager
def locked(name: str, *, blocking: bool = True):
    STORE.mkdir(parents=True, exist_ok=True)
    with (STORE / name).open('a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        yield


def read_run(relative: str) -> tuple[Path, bytes, dict]:
    path = (RUNS / relative).resolve()
    if not path.is_relative_to(RUNS.resolve()) or path.suffix != '.json' or not re.fullmatch(r'.+_s\d+_r\d+\.json', path.name):
        raise ValueError('Недопустимый путь журнала')
    if path.stat().st_size > 512_000 or time.time() - path.stat().st_mtime < 5:
        raise ValueError('Журнал слишком большой или ещё не стабилен')
    raw = path.read_bytes()
    run = json.loads(raw, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
    if not isinstance(run, dict) or run.get('result') not in ('death', 'win', 'timeout', 'stuck'):
        raise ValueError('Нет завершённого исхода')
    if not isinstance(run.get('hero'), str) or not isinstance(run.get('waves'), list) or not isinstance(run.get('wave'), int):
        raise ValueError('Неполный журнал')
    for wave in run['waves']:
        if not isinstance(wave, dict) or not isinstance(wave.get('w'), int):
            raise ValueError('Повреждённая волна')
        for key in ('dmg', 'sec', 'min_hp_ratio', 'max_hp', 'kills', 'earned'):
            if key in wave and wave[key] is not None and (isinstance(wave[key], bool) or not isinstance(wave[key], (int, float)) or not math.isfinite(wave[key])):
                raise ValueError('Неверное число в волне')
        if not isinstance(wave.get('src', {}), dict) or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in wave.get('src', {}).values()):
            raise ValueError('Неверные источники урона')
    if path.read_bytes() != raw:
        raise ValueError('Журнал изменяется')
    return path, raw, run


def kind_for(relative: str) -> str:
    parts = Path(relative).parts
    if parts[0].startswith('train2_') and len(parts) > 2:
        return 'gate' if parts[1].startswith('gate_') else 'bench' if parts[1].startswith('bench_') else 'train'
    return 'ab' if parts[0].startswith('ab_') else 'diagnostic'


def provenance(path: Path, run: dict) -> dict:
    pair = None
    if all((path.parent / name).is_file() for name in ('brain.json', 'policy.json')):
        if policy_tag(path.parent) == run.get('policy_tag'):
            pair = {name: digest(path.parent / name) for name in ('brain.json', 'policy.json')}
    match = re.match(r'g(\d+)_(c\d+)', path.parent.name)
    return {'code_sha256': run.get('experiment_code'), 'balance_sha256': run.get('experiment_balance'),
            'policy_tag': run.get('policy_tag'), 'balance_tag': run.get('balance_tag'), 'pair_sha256': pair,
            'pair_note': 'Сохранённая пара проверена по policy_tag' if pair else 'Пара неизвестна; текущие глобальные файлы не использованы',
            'hero': run.get('hero'), 'danger': run.get('danger'), 'seed': run.get('seed'), 'run': run.get('run'),
            'generation': int(match[1]) + 1 if match else None, 'candidate': match[2] if match else None,
            'explore': run.get('explore'), 'noise': run.get('noise')}


def calculated(run: dict) -> dict:
    facts = evidence.facts_for(run)
    facts['waves'] = [{k: wave.get(k) for k in ('w', 'sec', 'min_hp_ratio', 'max_hp', 'dmg', 'src', 'kills', 'earned')} for wave in run['waves']]
    facts['coverage'] = {'recorded_waves': len(run['waves']), 'final_wave': run['wave'],
                         'note': 'Суммы только записанных волн; dmg — падения HP, src — события player_hit. Это разные измерения.'}
    return facts


def enqueue(relative: str, *, retry: bool = False, trigger: str = 'manual') -> dict:
    path, raw, run = read_run(relative)
    relative = path.relative_to(RUNS.resolve()).as_posix()
    identity = sha((relative + '\0' + sha(raw) + '\0' + VERSION).encode())
    with locked('queue.lock'):
        target = STORE / (identity + '.json')
        previous = json.loads(target.read_text()) if target.exists() else None
        if previous is not None and (not retry or previous['status'] not in ('failed', 'invalid')):
            return previous
        rows = reports()
        if sum(r['status'] in ('queued', 'running') for r in rows) >= MAX_QUEUE:
            raise ValueError('Очередь заполнена (8)')
        row = {'id': identity, 'run_path': relative, 'run_sha256': sha(raw), 'version': VERSION,
               'model': MODEL, 'status': 'queued', 'created': time.time(), 'kind': kind_for(relative), 'trigger': trigger,
               'provenance': provenance(path, run), 'facts': calculated(run)}
        if previous is not None:
            row['attempt_history'] = previous.get('attempt_history', []) + [{key: previous.get(key) for key in ('status', 'error', 'started', 'finished', 'duration_sec')}]
        atomic_json(target, row)
        return row


def reports() -> list[dict]:
    result = []
    for path in STORE.glob('*.json'):
        try:
            row = json.loads(path.read_text())
            if row.get('id') == path.stem and row.get('status') in ('queued', 'running', 'ready', 'invalid', 'failed'):
                result.append(row)
        except (OSError, ValueError, AttributeError):
            pass
    return sorted(result, key=lambda row: row['created'], reverse=True)


def recent_starts(rows: list[dict]) -> list[float]:
    return [stamp for row in rows for stamp in [row.get('started', 0), *[old.get('started', 0) for old in row.get('attempt_history', [])]] if stamp and stamp > time.time()-3600]


def next_start_at(rows: list[dict]) -> float:
    starts = sorted(recent_starts(rows))
    due = starts[-1] + ANALYSIS_INTERVAL_SEC if starts else 0.0
    if len(starts) >= HOURLY_QUOTA:
        due = max(due, starts[-HOURLY_QUOTA] + 3600)
    return due


def scheduler_state() -> dict:
    try:
        return json.loads((STORE / 'schedule.json').read_text())
    except (OSError, ValueError):
        return {}


def defer(reason: str) -> None:
    atomic_json(STORE / 'schedule.json', {'checked_at': time.time(), 'note': reason})


def resource_available() -> tuple[bool, str]:
    if mem_free_mb() < MIN_FREE_MB:
        return False, f'Ждём память: нужно {MIN_FREE_MB} МБ доступной памяти'
    try:
        if ollama.request('/api/ps', timeout=5).get('models'):
            return False, 'Ждём выгрузки занятой модели'
    except Exception:
        return False, 'Ollama недоступна; следующая проверка через 30 с'
    return True, ''


def select_automatic(rows: list[dict]) -> str | None:
    # Only the newest frozen training epoch, never diagnostic/A/B directories.
    manifests = sorted(RUNS.glob('train2_*/frozen/manifest.json'), key=lambda p: p.stat().st_mtime, reverse=True)
    if not manifests:
        return None
    epoch = manifests[0].parent.parent
    frozen = json.loads(manifests[0].read_text())
    known = {(r['run_path'], r['run_sha256']) for r in rows}
    paths = sorted(epoch.rglob('*_s*_r*.json'), key=lambda p: p.stat().st_mtime, reverse=True)
    for path in paths:
        relative = path.relative_to(RUNS).as_posix()
        if kind_for(relative) not in ('train', 'gate', 'bench'):
            continue
        try:
            _, raw, run = read_run(relative)
            if (relative, sha(raw)) in known or run.get('ab') or run.get('probe'):
                continue
            if run.get('experiment_code') != frozen['code_sha256'] or run.get('experiment_balance') != frozen['balance_sha256']:
                continue
            return relative
        except (ValueError, KeyError, TypeError, OSError):
            continue
    return None


def schedule_tick() -> None:
    # Separate scheduler lock protects selection across multiple panel processes.
    with locked('scheduler.lock', blocking=False):
        rows = reports()
        if any(r['status'] == 'running' for r in rows):
            start_worker()  # worker lock protects active inference, recovers a dead one
            return
        if time.time() < next_start_at(rows):
            return
        available, reason = resource_available()
        if not available:
            defer(reason)
            return
        if not any(r['status'] == 'queued' for r in rows):
            relative = select_automatic(rows)
            if relative is None:
                defer('Нет новых завершённых забегов для анализа')
                return
            enqueue(relative, trigger='automatic')
        defer('Готов к разбору; интервал между стартами 4 минуты')
        start_worker()


def snapshot() -> dict:
    rows = reports()
    for row in rows:
        try:
            row['stale'] = row['version'] != VERSION or sha((RUNS / row['run_path']).read_bytes()) != row['run_sha256']
        except OSError:
            row['stale'] = True
    return {'model': MODEL, 'mode': 'Автоматически: один забег раз в 4 минуты; без PAUSE; выгрузка после ответа',
            'resource_note': 'Совместная работа конкурирует за память/ЦП; стоимость показана у разбора. Изменение скорости фермы требует сопоставимого контроля.',
            'counts': {state: sum(row['status'] == state for row in rows) for state in ('queued', 'running', 'ready', 'invalid', 'failed')},
            'quota_available_at': None, 'next_analysis_at': max(time.time(), next_start_at(rows)),
            'scheduler': scheduler_state(), 'interval_sec': ANALYSIS_INTERVAL_SEC,
            'reports': rows[:40]}


def resolve(run: dict, path: str) -> object:
    if not isinstance(path, str) or len(path) > 180 or not re.fullmatch(r'[A-Za-z_]\w*(?:(?:\.[A-Za-z_][\w-]*)|(?:\[\d+\]))*', path):
        raise ValueError('Недопустимый путь: ' + str(path))
    value = run
    for token in re.findall(r'[^.\[\]]+', path):
        if isinstance(value, list):
            value = value[int(token)]
        elif isinstance(value, dict):
            value = value[token]
        else:
            raise ValueError('Путь выходит за границы данных')
    return value


def validate(answer: dict, run: dict) -> dict:
    if not isinstance(answer, dict) or set(answer) != {'hypotheses', 'limitations', 'experiments'}:
        raise ValueError('Неверная схема ответа')
    def texts(values: object, limit: int) -> None:
        if not isinstance(values, list) or len(values) > limit or any(not isinstance(v, str) or not 1 <= len(v) <= 900 for v in values):
            raise ValueError('Неверный список текста')
    texts(answer['limitations'], 3)
    texts(answer['experiments'], 2)
    hypotheses = answer['hypotheses']
    if not isinstance(hypotheses, list) or len(hypotheses) > 3:
        raise ValueError('Неверный список гипотез')
    for hypothesis in hypotheses:
        if not isinstance(hypothesis, dict) or set(hypothesis) != {'text', 'paths'}:
            raise ValueError('Неверная гипотеза')
        texts([hypothesis['text']], 1)
        texts(hypothesis['paths'], 5)
        for path in hypothesis['paths']:
            resolve(run, path)
    return {'hypotheses': hypotheses, 'limitations': answer['limitations'],
            'experiments': [{'text': text, 'status': 'предложено', 'result': None} for text in answer['experiments']],
            'references': {path: resolve(run, path) for h in hypotheses for path in h['paths']},
            'reference_note': 'Проверены границы ссылок, но смысл текста моделью не доказан. Все объяснения — гипотезы.'}


def make_context(path: Path, run: dict) -> dict:
    # No draft: identifiers come only from the actual journal.
    glossary = evidence.glossary_for(run, {'items': run.get('items'), 'bought_log': run.get('bought_log'), 'waves': run.get('waves')})
    hashes = evidence.source_hashes()
    if not run.get('experiment_code'):
        raise ValueError('Неизвестна версия кода забега; справочник нельзя привязать')
    if run.get('experiment_code'):
        from training_guard import code_hash
        if code_hash() != run['experiment_code']:
            raise ValueError('Код справочника не совпадает с версией забега')
    if run.get('experiment_balance') != hashes[evidence.FROZEN]:
        raise ValueError('Нет проверенного справочника для баланса забега')
    # Bound input. Never silently truncate a journal or glossary.
    context = {'journal': run, 'calculated_facts': calculated(run), 'mechanics': glossary}
    if len(json.dumps(context, ensure_ascii=False).encode()) > 26000:
        raise ValueError('Контекст превышает бюджет; нужен отдельный краткий формат')
    schema = json.loads(json.dumps(SCHEMA))
    paths = sorted(run)
    paths += [f'waves[{i}]' for i in range(len(run['waves']))]
    paths += [f'waves[{i}].{key}' for i, wave in enumerate(run['waves']) for key in wave if re.fullmatch(r'[A-Za-z_]\w*', key)]
    paths += [f'bought_log[{i}]' for i in range(len(run.get('bought_log', [])))]
    schema['properties']['hypotheses']['items']['properties']['paths']['items'] = {'type': 'string', 'enum': paths}
    return {'context': context, 'source_sha256': hashes, 'prompt_version': VERSION, 'schema': schema, 'options': {**ollama.OPTIONS, 'num_ctx': 16384, 'num_predict': 1400}}


def run_one(row: dict) -> None:
    target = STORE / (row['id'] + '.json')
    started = time.monotonic()
    called = False
    try:
        path, raw, run = read_run(row['run_path'])
        if sha(raw) != row['run_sha256']:
            raise ValueError('Входной журнал изменён')
        protocol = make_context(path, run)
        row['protocol'] = {k: v for k, v in protocol.items() if k != 'context'}
        row['protocol']['system_sha256'] = sha(SYSTEM.encode())
        row['protocol']['context_sha256'] = sha(json.dumps(protocol['context'], sort_keys=True).encode())
        if ollama.request('/api/ps').get('models'):
            raise RuntimeError('Другая модель уже загружена; она оставлена без изменений')
        if mem_free_mb() < MIN_FREE_MB:
            raise RuntimeError(f'Недостаточно свободной памяти: требуется {MIN_FREE_MB} МБ')
        tags = ollama.request('/api/tags')['models']
        row['model_build'] = next(m['digest'] for m in tags if m['name'] == MODEL)
        row['ollama_version'] = ollama.request('/api/version')
        row['baseline'] = ollama.process_sample()
        called = True
        with ollama.MemorySampler() as sampler:
            response = ollama.request('/api/chat', {'model': MODEL, 'stream': False, 'think': False,
                'keep_alive': 0, 'format': protocol['schema'], 'options': protocol['options'],
                'messages': [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': json.dumps(protocol['context'], ensure_ascii=False, separators=(',', ':'))}]}, timeout=180)
        row['measurement'] = {'wall_sec': round(time.monotonic() - started, 2),
            'peak_ollama_rss_bytes': max((s.get('ollama_rss_bytes', 0) for s in sampler.samples), default=0),
            'bot_counts': sorted(set(s.get('bot_count', 0) for s in sampler.samples)),
            'farm_pause_sec': 0, 'farm_slowdown_pct': None,
            'note': 'Без PAUSE. RSS и длительность измерены; процент замедления обучения не установлен.'}
        row['response_counts'] = {k: response.get(k) for k in ('prompt_eval_count', 'eval_count', 'done_reason')}
        if response.get('done_reason') == 'length' or response.get('prompt_eval_count', 0) + protocol['options']['num_predict'] > protocol['options']['num_ctx']:
            raise ValueError('Ответ обрезан или переполнен контекст')
        row['raw_answer'] = response['message']['content']
        row['analysis'] = validate(json.loads(row['raw_answer']), run)
        if sha(path.read_bytes()) != row['run_sha256']:
            raise ValueError('Журнал изменился во время анализа')
        row['status'] = 'ready'
    except (ValueError, KeyError, IndexError, TypeError) as error:
        row.update(status='invalid', error=str(error))
    except Exception as error:
        row.update(status='failed', error=str(error))
    finally:
        if called:
            try:
                ollama.request('/api/generate', {'model': MODEL, 'keep_alive': 0}, timeout=30)
            except Exception as error:
                row['unload_error'] = str(error)
        row['finished'] = time.time()
        row['duration_sec'] = round(time.monotonic() - started, 2)
        atomic_json(target, row)


def work(limit: int = 2) -> None:
    try:
        with locked('worker.lock', blocking=False):
            # A lock held for the whole call means every previous running row is interrupted.
            with locked('queue.lock'):
                for row in reports():
                    if row['status'] == 'running':
                        row.update(status='failed', error='Прерванный процесс; повтор только вручную', finished=time.time())
                        atomic_json(STORE / (row['id'] + '.json'), row)
            for _ in range(min(limit, HOURLY_QUOTA)):
                with locked('queue.lock'):
                    rows = reports()
                    if time.time() < next_start_at(rows):
                        break
                    row = next((r for r in reversed(rows) if r['status'] == 'queued'), None)
                    if row is None:
                        break
                    available, reason = resource_available()
                    if not available:
                        defer(reason)
                        break
                    row.update(status='running', started=time.time(), worker_pid=os.getpid())
                    atomic_json(STORE / (row['id'] + '.json'), row)
                run_one(row)
    except BlockingIOError:
        pass


def start_worker() -> None:
    # Short-lived serial batch, never an autonomous training agent.
    STORE.mkdir(parents=True, exist_ok=True)
    with (STORE / 'worker.log').open('a') as log:
        subprocess.Popen([sys.executable, '-B', str(Path(__file__).resolve()), '--work'], cwd=ROOT,
                         stdout=log, stderr=log, start_new_session=True)


def queue_loop() -> None:
    # Periodic selection and durable queue recovery; no automatic retry of failures.
    while True:
        try:
            schedule_tick()
        except Exception as error:
            defer('Ошибка планировщика: ' + str(error))
        time.sleep(SCHEDULER_POLL_SEC)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--enqueue')
    parser.add_argument('--work', action='store_true')
    parser.add_argument('--retry', action='store_true', help='Explicitly retry failed/invalid cached analysis; quota still applies')
    parser.add_argument('--limit', type=int, default=2)
    args = parser.parse_args()
    if args.enqueue:
        print(json.dumps(enqueue(args.enqueue, retry=args.retry), ensure_ascii=False))
    if args.work:
        work(args.limit)


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    main()
