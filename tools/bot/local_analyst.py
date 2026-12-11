"""Periodic, local-only Gemma queue. No training mutations and no model calls in HTTP.

Usage: local_analyst.py --enqueue <path relative to tools/_bot_runs>
       local_analyst.py --work --limit 1
Queued work survives restarts; interrupted inference fails without automatic retry.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager, ExitStack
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
import lab_metrics
import analysis_resources as resources
import benchmark_local_models as ollama
from pool import mem_free_mb
from training_guard import atomic_json, digest, policy_tag

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / 'tools/_bot_runs'
STORE = RUNS / 'local_analysis'
MODEL = 'gemma4:12b-it-q4_K_M'
VERSION = 'gemma-live-v7-coevolution'
MAX_QUEUE = 8
HOURLY_QUOTA = 9
ANALYSIS_INTERVAL_SEC = 420
SCHEDULER_POLL_SEC = 30
# Two measured calls peaked at 9059/9150 MiB RSS. Keep >4 GiB beyond
# measured inference, plus the memory-window headroom, without waiting forever
# after every game has already drained.
MIN_FREE_MB = 13500
SYSTEM = '''Ты анализируешь журнал игры. Ответ на русском. Факты уже рассчитаны кодом.
Верни только гипотезы, ограничения данных и предложения экспериментов.
Никаких подтверждённых причин, советов менять фитнес или намеренно получать урон.
Если передан numeric_research, предлагай однофакторный эксперимент только с разрешённым параметром: HP/скорость/урон врага, размер группы, cooldown/урон оружия и другие переданные numeric_knobs. Это эксперимент, не совет сразу публиковать баланс.
Каждая гипотеза должна быть явно предположением, покупки и сумма урона не доказывают причину.
paths — только точные пути в journal, нумерация с нуля. Существование пути не подтверждает смысл.
Не придумывай позиции, доступность рывка/ульты, дальность, лечение или события.
Отсутствующее значение неизвестно; ноль остаётся нулём. Win/timeout/stuck не являются death.
Не повторяй facts/metrics. Используй лишь переданный ограниченный справочник.
laboratory_feedback — отдельные контрольные выборки, не причины этого забега. Не предлагай уже выполненные одинаковые проверки как новые. Непринятое изменение не является успешным.
До 3 гипотез, до 3 ограничений и до 2 конкретных проверяемых экспериментов.'''
SYSTEM += '''\nПри наличии tactical_research анализируй и ошибки бота, и разнообразие врагов.
Предлагай проверку одного поведения с парным контролем, а не повышение HP/урона/скорости.
В эксперименте укажи подходящий разрешённый ключ lead, flank, cooldown, mix или recovery.
Не называй подбор параметров изобретением нового кода. Новые механики опиши как задачу для гейм-дизайнера.
human_observations — отдельные человеческие забеги; их нельзя смешивать с результатом бота.
Оценки score — эвристики; интерес и читаемость требуют ручной игры.'''
SYSTEM += '''\nДля ошибок бота в эксперименте можно указать один существующий ключ:
danger_pad, proj_w, crowd_w, boss_w, early_pad, dash_save, dash_low_hp,
dash_melee_dist, dash_proj_dist, low_hp_pad. Это предложение области поиска,
не готовые веса и не доказательство ошибки. Параметры, которых нет в списке, не выдумывай.'''
SYSTEM += '''\nlead/flank/cooldown/mix/recovery управляют ВРАГАМИ, не ботом-игроком.
Не объясняй ими ошибки движения бота. lead — упреждение врагом движения игрока;
flank — боковое смещение врага; recovery — неподвижное окно врага после выпада.
dodge — шанс избежать попадания, а не скорость или манёвренность. Статистика
попаданий завершённых выпадов не включает обычные контакты и не измеряет все атаки.
Начинай эксперимент с «Враги:» или «Бот:», затем разрешённый ключ и проверяемый исход.'''
TEXT = {'type': 'string', 'maxLength': 500}
SCHEMA = {'type': 'object', 'additionalProperties': False, 'required': ['hypotheses', 'limitations', 'experiments'], 'properties': {
    'hypotheses': {'type': 'array', 'maxItems': 3, 'items': {'type': 'object', 'additionalProperties': False,
        'required': ['text', 'paths'], 'properties': {'text': TEXT, 'paths': {'type': 'array', 'maxItems': 5, 'items': TEXT}}}},
    'limitations': {'type': 'array', 'maxItems': 3, 'items': TEXT},
    'experiments': {'type': 'array', 'maxItems': 2, 'items': TEXT}}}
SCHEMA['properties']['limitations']['items'] = {'type':'string', 'maxLength':220}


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
    if parts[0]=='balance_lab':return 'balance_research'
    if parts[0] == 'enemy_learning':
        return 'enemy_research'
    if parts[0].startswith(('train2_', 'train3_')) and len(parts) > 2:
        return 'gate' if parts[1].startswith('gate_') else 'bench' if parts[1].startswith('bench_') else 'train'
    return 'ab' if parts[0].startswith('ab_') else 'diagnostic'


def provenance(path: Path, run: dict) -> dict:
    pair = None
    if all((path.parent / name).is_file() for name in ('brain.json', 'policy.json')):
        if policy_tag(path.parent) == run.get('policy_tag'):
            pair = {name: digest(path.parent / name) for name in ('brain.json', 'policy.json')}
    research = RUNS/'enemy_learning'
    import balance_lab
    numeric=balance_lab.analysis_inputs(path,run)
    if numeric:
        pair={name+'.json':digest(source) for name,source in numeric['pair'].items()}
    if path.is_relative_to(research/'experiments') and (research/'manifest.json').exists():
        from training_guard import policy_tag
        manifest = json.loads((research/'manifest.json').read_text())
        if run.get('policy_tag') != policy_tag(research):
            raise ValueError('Несогласованный противник лаборатории')
        pair = {name: digest(research/name) for name in ('brain.json', 'policy.json')}
        if pair != {name:manifest['inputs'][name] for name in pair}:
            raise ValueError('Входы лаборатории изменены')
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
            row['attempt_history'] = previous.get('attempt_history', []) + [{key: previous.get(key) for key in ('status', 'error', 'started', 'inference_started', 'finished', 'duration_sec')}]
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
    stamps = []
    for row in rows:
        # A resource deferral has not contacted the model. Never spend the
        # seven-minute inference interval merely waiting for RAM.
        current = row.get('inference_started') or (0 if row.get('last_resource_wait_at') else row.get('started', 0))
        stamps += [current, *[old.get('inference_started') or old.get('started', 0) for old in row.get('attempt_history', [])]]
    return [stamp for stamp in stamps if stamp and stamp > time.time()-3600]


def next_start_at(rows: list[dict]) -> float:
    starts = sorted(recent_starts(rows))
    due = starts[-1] + ANALYSIS_INTERVAL_SEC if starts else 0.0
    # The 7-minute gap itself caps new calls at nine/hour; do not retroactively
    # impose a 30-minute lockout for calls made under the old four-minute mode.
    return due


def scheduler_state() -> dict:
    try:
        return json.loads((STORE / 'schedule.json').read_text())
    except (OSError, ValueError):
        return {}


def defer(reason: str) -> None:
    atomic_json(STORE / 'schedule.json', {'checked_at': time.time(), 'note': reason})


def resource_available() -> tuple[bool, str]:
    if resources.manually_stopped():
        return False, 'Ручная пауза/STOP: ожидаем возобновления фермы'
    try:
        if ollama.request('/api/ps', timeout=5).get('models'):
            return False, 'Ждём выгрузки занятой модели'
    except Exception:
        return False, 'Ollama недоступна; следующая проверка через 30 с'
    return True, ''


def select_automatic(rows: list[dict]) -> str | None:
    # Alternate newest combat-bot observations with tactical experiments. Old
    # frozen1 reports must not starve current-code enemy research.
    import enemy_learning
    research = RUNS / 'enemy_learning'
    if (research / 'manifest.json').exists():
        manifest = enemy_learning.check(research)
        known = {(r['run_path'], r['run_sha256']) for r in rows}
        combat = sorted(RUNS.glob('train2_*combat*/frozen/manifest.json'), key=lambda p:p.stat().st_mtime, reverse=True)
        lab_paths = list((research/'experiments').rglob('pro_s*_r0.json'))
        import balance_lab
        numeric=balance_lab.active_base(RUNS/'balance_lab')
        numeric_paths=list((numeric/'experiments').rglob('pro_s*_r0.json')) if (numeric/'manifest.json').exists() else []
        bot_paths = list(combat[0].parent.parent.rglob('pro_s*_r0.json')) if combat else []
        prefer_bot = bool(rows and rows[0].get('kind') == 'enemy_research')
        groups=(bot_paths,numeric_paths,lab_paths) if prefer_bot else (lab_paths,numeric_paths,bot_paths)
        if rows and rows[0].get('kind')=='balance_research':groups=(bot_paths,lab_paths,numeric_paths)
        elif rows and rows[0].get('kind') in ('train','gate','bench'):groups=(numeric_paths,lab_paths,bot_paths)
        for paths in groups:
            for path in sorted(paths, key=lambda p:p.stat().st_mtime, reverse=True):
                try:
                    relative = path.relative_to(RUNS).as_posix()
                    _, raw, run = read_run(relative)
                    if path.is_relative_to(numeric/'experiments'):
                        if (relative,sha(raw)) not in known and balance_lab.analysis_inputs(path,run):return relative
                        continue
                    expected = manifest['code_sha256'] if path.is_relative_to(research) else manifest['source_code']
                    if (relative, sha(raw)) not in known and run.get('experiment_code') == expected and run.get('experiment_balance') == manifest['inputs']['balance.json']:
                        return relative
                except (OSError, ValueError, KeyError):
                    continue
        return None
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
    # Recover abandoned resource windows even during the seven-minute cooldown.
    resources.recover()
    # Separate scheduler lock protects selection across multiple panel processes.
    with locked('scheduler.lock', blocking=False):
        rows = reports()
        if any(r['status'] == 'running' for r in rows):
            defer('Gemma анализирует журнал; новые запросы ждут завершения')
            start_worker()  # worker lock protects active inference, recovers a dead one
            return
        if time.time() < next_start_at(rows):
            defer('Ожидаем следующий разбор по интервалу 7 минут')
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
        defer('Журнал в очереди; ожидаем старт и ресурсное окно Gemma')
        start_worker()


def snapshot() -> dict:
    rows = reports()
    window = resources.state()
    allowed_codes=set()
    try:
        import balance_lab
        for manifest_path in (RUNS/'enemy_learning/manifest.json', balance_lab.active_base(RUNS/'balance_lab')/'manifest.json'):
            if manifest_path.exists():
                m=json.loads(manifest_path.read_text())
                allowed_codes.update(v for v in (m.get('source_code'),m.get('code_sha256'),m.get('source_frozen',{}).get('code_sha256')) if v)
    except (OSError,ValueError):pass
    for row in rows:
        row['display_status'] = 'preparing' if row['status'] == 'running' and not row.get('inference_started') else row['status']
        try:
            row['stale'] = row['version'] != VERSION or sha((RUNS / row['run_path']).read_bytes()) != row['run_sha256']
        except OSError:
            row['stale'] = True
        row['archived'] = row['version']!=VERSION or row['stale'] or bool(allowed_codes and row.get('provenance',{}).get('code_sha256') not in allowed_codes)
    current = [r for r in rows if not r['archived']]
    archived = [r for r in rows if r['archived']]
    scheduler = scheduler_state()
    if any(r['status'] == 'running' for r in current):
        note = 'Подготовка RAM; модель ещё не запущена' if any(r['display_status']=='preparing' for r in current) else 'Gemma анализирует журнал; новые запросы ждут завершения'
        scheduler = {**scheduler, 'note':note}
    return {'model': MODEL, 'version': VERSION, 'mode': 'Автоматически: один раз в 7 минут; перед разбором освобождаем память; после выгрузки возобновляем запуски',
            'resource_note': f'Порог RAM {MIN_FREE_MB} МБ + запас окна. Новые пачки временно не запускаются; текущие игры продолжаются. Ждём память до 5 минут, затем Gemma и выгрузка. PAUSE не используем. Задержка обучения указана в разборе.',
            'counts': {state: sum(row['display_status'] == state for row in current) for state in ('queued', 'preparing', 'running', 'ready', 'invalid', 'failed')},
            'archive_counts': {state: sum(row['status'] == state for row in archived) for state in ('queued', 'running', 'ready', 'invalid', 'failed')},
            'quota_available_at': None, 'next_analysis_at': max(time.time(), next_start_at(rows)),
            'scheduler': scheduler, 'interval_sec': ANALYSIS_INTERVAL_SEC, 'required_free_mb': MIN_FREE_MB, 'memory_window': window,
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
    def texts(values: object, limit: int, max_length: int = 500) -> None:
        if not isinstance(values, list) or len(values) > limit or any(not isinstance(v, str) or not 1 <= len(v) <= max_length for v in values):
            raise ValueError('Неверный список текста')
        if len(set(v.strip().casefold() for v in values)) != len(values):
            raise ValueError('Повторяющийся текст модели; ответ не допущен к обучению')
        if any(len(token) > 80 for v in values for token in v.split()):
            raise ValueError('Нечитаемый длинный токен модели; ответ не допущен к обучению')
    texts(answer['limitations'], 3, 220)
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
    texts([h['text'] for h in hypotheses], 3)
    return {'hypotheses': hypotheses, 'limitations': answer['limitations'],
            'experiments': [{'text': text, 'status': 'предложено', 'result': None} for text in answer['experiments']],
            'references': {path: resolve(run, path) for h in hypotheses for path in h['paths']},
            'reference_note': 'Проверены границы ссылок, но смысл текста моделью не доказан. Все объяснения — гипотезы.'}


def make_context(path: Path, run: dict) -> dict:
    import balance_lab
    numeric=balance_lab.analysis_inputs(path,run)
    if numeric:
        base=numeric['base'];manifest=numeric['manifest']
        glossary=evidence.glossary_for(run,run,root=base/'project',override_path=numeric['balance'])
        context={'journal':run,'calculated_facts':calculated(run),'mechanics':glossary,
                 'numeric_research':{'spec':numeric['plan'].get('spec'),'arm':numeric['arm'],
                    'numeric_knobs':manifest.get('parameters',{}),'target_win_rates':manifest['targets'],
                    'overrides':json.loads(numeric['balance'].read_text()),
                    'limits':'Fixed opponent per experiment; accepted variants train a separate bot and pass 2x2 before the next laboratory version. Fun is not proven.'}}
        # Bound the catalog, keep complete actual journal and relevant weapon stats.
        context['numeric_research']['numeric_knobs']['weapons']={k:v for k,v in manifest.get('parameters',{}).get('weapons',{}).items() if k in {w['id'] for w in run.get('weapons',[])}}
        if len(json.dumps(context,ensure_ascii=False).encode())>26000:raise ValueError('Numeric context exceeds budget')
        return {'context':context,'source_sha256':{'code':manifest['code_sha256'],'balance':digest(numeric['balance'])},
                'prompt_version':VERSION,'schema':journal_schema(run),'options':{**ollama.OPTIONS,'repeat_penalty':1.12,'num_ctx':16384,'num_predict':1400}}
    import enemy_learning
    base = RUNS / 'enemy_learning'
    if (base/'manifest.json').exists():
        manifest = enemy_learning.check(base)
        research = path.is_relative_to(base/'experiments')
        expected = manifest['code_sha256'] if research else manifest['source_code']
        if run.get('experiment_code') == expected and run.get('experiment_balance') == manifest['inputs']['balance.json']:
            project = base/'project' if research else ROOT
            from training_guard import code_hash
            if code_hash(project) != expected:
                raise ValueError('Combat source code changed')
            glossary = evidence.glossary_for(run, run, root=project, override_path=base/'balance.json')
            context = {'journal': run, 'calculated_facts': calculated(run), 'mechanics': glossary,
                       'tactical_research': {'bounds': enemy_learning.BOUNDS, 'objective': 'Diverse, avoidable pressure; not player kill maximization',
                                             'profile': run['waves'][-1].get('director', {}).get('profile'),
                                             'metrics': enemy_learning.metrics([run])},
                       'human_observations': read_human_context(base)}
            lab = enemy_learning.snapshot(base)
            context['tactical_feedback'] = [{'id':c['id'], 'profile':c['profile'],
                'screen':c['screen'], 'confirm':c['confirm']} for c in lab['candidates']][-6:]
            if len(json.dumps(context, ensure_ascii=False).encode()) > 26000:
                raise ValueError('Контекст боевой лаборатории превышает бюджет')
            return {'context': context, 'source_sha256': {'code': expected, 'balance': manifest['inputs']['balance.json']},
                    'prompt_version': VERSION, 'schema': journal_schema(run), 'options': {**ollama.OPTIONS, 'repeat_penalty': 1.12, 'num_ctx': 16384, 'num_predict': 1400}}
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
    feedback_note=None
    feedback=lab_metrics.analyst_feedback(RUNS/'balance_lab',run)
    if feedback:
        context['laboratory_feedback']=feedback
        if len(json.dumps(context,ensure_ascii=False).encode())>26000:
            context.pop('laboratory_feedback')
            feedback_note='Optional laboratory feedback omitted; complete journal preserved within context budget'
        else:hashes['laboratory_snapshot']=feedback['snapshot_sha256']
    schema = journal_schema(run)
    return {'context': context, 'feedback_note':feedback_note, 'source_sha256': hashes, 'prompt_version': VERSION, 'schema': schema, 'options': {**ollama.OPTIONS, 'num_ctx': 16384, 'num_predict': 1400}}


def journal_schema(run: dict) -> dict:
    schema = json.loads(json.dumps(SCHEMA))
    paths = sorted(run)
    paths += [f'waves[{i}]' for i in range(len(run['waves']))]
    paths += [f'waves[{i}].{key}' for i, wave in enumerate(run['waves']) for key in wave if re.fullmatch(r'[A-Za-z_]\w*', key)]
    paths += [f'bought_log[{i}]' for i in range(len(run.get('bought_log', [])))]
    schema['properties']['hypotheses']['items']['properties']['paths']['items'] = {'type': 'string', 'enum': paths}
    return schema


def read_human_context(base: Path) -> dict:
    data = json.loads((base/'human.json').read_text())
    return {'created': data['created'], 'limits': data['limits'], 'runs': [
        {k:r.get(k) for k in ('hero','danger','wave','killer','kills','max_hp','last_hits')} for r in data['runs']]}


def run_one(row: dict) -> None:
    target = STORE / (row['id'] + '.json')
    started = time.monotonic()
    called = False
    stack=ExitStack()
    reservation=None
    try:
        path, raw, run = read_run(row['run_path'])
        if sha(raw) != row['run_sha256']:
            raise ValueError('Входной журнал изменён')
        protocol = make_context(path, run)
        row['protocol'] = {k: v for k, v in protocol.items() if k != 'context'}
        row['protocol']['system_sha256'] = sha(SYSTEM.encode())
        row['protocol']['context_sha256'] = sha(json.dumps(protocol['context'], sort_keys=True).encode())
        if ollama.request('/api/ps').get('models'):
            raise resources.MemoryPending('Другая модель уже загружена; ожидаем её выгрузки')
        tags = ollama.request('/api/tags')['models']
        row['model_build'] = next(m['digest'] for m in tags if m['name'] == MODEL)
        row['ollama_version'] = ollama.request('/api/version')
        reservation=stack.enter_context(resources.memory_window(MIN_FREE_MB))
        row['memory_before_mb']=mem_free_mb()
        if row['memory_before_mb'] < MIN_FREE_MB:
            raise resources.MemoryPending(f'Память изменилась: доступно {row["memory_before_mb"]} МБ; ожидаем следующего окна')
        row['baseline'] = ollama.process_sample()
        row['inference_started']=time.time()
        row['resource_protocol']='memory_window_v1'
        row.pop('wait_reason',None)
        atomic_json(target,row)
        inference_clock=time.monotonic()
        called = True
        with ollama.MemorySampler() as sampler:
            response = ollama.request('/api/chat', {'model': MODEL, 'stream': False, 'think': False,
                'keep_alive': 0, 'format': protocol['schema'], 'options': protocol['options'],
                'messages': [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': json.dumps(protocol['context'], ensure_ascii=False, separators=(',', ':'))}]}, timeout=180)
        row['measurement'] = {'wall_sec': round(time.monotonic() - inference_clock, 2),
            'peak_ollama_rss_bytes': max((s.get('ollama_rss_bytes', 0) for s in sampler.samples), default=0),
            'bot_counts': sorted(set(s.get('bot_count', 0) for s in sampler.samples)),
            'farm_pause_sec': 0, 'farm_slowdown_pct': None,
            'note': 'Новые пачки ожидали освобождения памяти/выгрузки Gemma. Текущие игры не прерывались. Процент замедления обучения не установлен.'}
        row['response_counts'] = {k: response.get(k) for k in ('prompt_eval_count', 'eval_count', 'done_reason')}
        if response.get('done_reason') == 'length' or response.get('prompt_eval_count', 0) + protocol['options']['num_predict'] > protocol['options']['num_ctx']:
            raise ValueError('Ответ обрезан или переполнен контекст')
        row['raw_answer'] = response['message']['content']
        row['analysis'] = validate(json.loads(row['raw_answer']), run)
        if sha(path.read_bytes()) != row['run_sha256']:
            raise ValueError('Журнал изменился во время анализа')
        row['status'] = 'ready'
        row['quality_protocol'] = 'text-v1'
    except resources.MemoryPending as error:
        row.pop('error',None)
        row.update(status='queued',wait_reason=str(error),last_resource_wait_at=time.time())
        defer(str(error))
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
        stack.close()
        window=resources.state()
        if window.get('owner',{}).get('pid')==os.getpid():
            row['memory_window']={key:window.get(key) for key in ('initial_free_mb','ready_free_mb','wait_sec','started_at','released_at','release_errors')}
            row['memory_window']['launch_block_sec']=round(window.get('released_at',time.time())-window.get('started_at',time.time()),2)
        row['finished'] = time.time()
        row['duration_sec'] = round(time.monotonic() - started, 2)
        atomic_json(target, row)


def work(limit: int = 1) -> None:
    try:
        with locked('worker.lock', blocking=False):
            resources.recover()
            # A lock held for the whole call means every previous running row is interrupted.
            with locked('queue.lock'):
                for row in reports():
                    if row['status']=='queued' and row.get('version')!=VERSION:
                        row.update(status='invalid',error='Версия запроса устарела; добавьте забег с текущей версией',finished=time.time())
                        atomic_json(STORE / (row['id'] + '.json'),row)
                    if row['status'] == 'running':
                        row.update(status='failed', error='Прерванный процесс; повтор только вручную', finished=time.time())
                        atomic_json(STORE / (row['id'] + '.json'), row)
            for _ in range(min(limit, HOURLY_QUOTA)):
                with locked('queue.lock'):
                    rows = reports()
                    if time.time() < next_start_at(rows):
                        break
                    pending=sorted((r for r in rows if r['status']=='queued'),key=lambda r:(r.get('trigger')=='automatic',r['created']))
                    row=pending[0] if pending else None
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
    parser.add_argument('--limit', type=int, default=1)
    args = parser.parse_args()
    if args.enqueue:
        print(json.dumps(enqueue(args.enqueue, retry=args.retry), ensure_ascii=False))
    if args.work:
        work(args.limit)


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    main()
