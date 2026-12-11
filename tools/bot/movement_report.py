"""Read bounded diagnostic telemetry; never reconstruct missing enemy positions."""
import gzip
import json
import hashlib
import math
import os
import re
import tempfile
from pathlib import Path
from telemetry_diagnostic import BASE
from training_guard import ROOT, atomic_json

REPLAYS = ROOT / 'tools/_bot_runs/movement_replays'
MAX_REPLAYS = 64


def finite_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def damage_map(value: object) -> dict | None:
    return value if isinstance(value, dict) and all(finite_number(v) for v in value.values()) else None


def run_info(run: dict, relative: str, run_sha256: str, association: str = 'sha256') -> dict:
    """Keep end-of-wave/end-of-run facts separate from coordinate-time counters."""
    waves = []
    for wave in run.get('waves', []) or []:
        if not isinstance(wave, dict) or not isinstance(wave.get('w'), int):
            continue
        waves.append({**{key: wave.get(key) for key in ('w', 'sec', 'dmg', 'kills', 'earned', 'level', 'max_hp', 'min_hp_ratio')},
                      'weapons': wave.get('weapons') if isinstance(wave.get('weapons'), list) else None,
                      'dealt': damage_map(wave.get('dealt'))})
    purchases = None
    if isinstance(run.get('bought_log'), list):
        purchases = [{'wave': row[0], 'id': row[1], 'kind': row[2], 'price': row[3], 'index': index}
                     for index, row in enumerate(run['bought_log'])
                     if isinstance(row, list) and len(row) >= 4 and isinstance(row[0], int) and isinstance(row[1], str) and isinstance(row[2], str) and finite_number(row[3])]
    return {'version': 'movement-run-info-v1',
            'source': {'run_path': relative, 'sha256': run_sha256, 'association': association},
            'identity': {key: run.get(key) for key in ('hero', 'danger', 'seed', 'run', 'policy_tag', 'build', 'experiment_code', 'experiment_balance')},
            'final': {**{key: run.get(key) for key in ('result', 'wave', 'level', 'kills', 'game_sec', 'real_sec', 'dashes', 'ults', 'killer')},
                      'weapons': run.get('weapons') if isinstance(run.get('weapons'), list) else None,
                      'items': run.get('items') if isinstance(run.get('items'), dict) else None,
                      'dealt': damage_map(run.get('dealt'))},
            'waves': waves, 'purchases': purchases,
            'notes': ['Weapons and dealt in waves are end-of-wave snapshots/totals, not values at playback time.',
                      'bought_log wave N is the shop after wave N; purchases have no exact timestamp.',
                      'Damage is grouped by source/weapon type, not by individual copy or hit. Missing damage is unknown, not zero.']}


def load_run_info(path: Path, expected_sha: str | None = None, association: str = 'sha256') -> dict | None:
    try:
        if path.stat().st_size > 512_000:
            return None
        raw = path.read_bytes()
        checksum = hashlib.sha256(raw).hexdigest()
        if expected_sha is not None and checksum != expected_sha:
            return None
        run = json.loads(raw, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
        if not isinstance(run, dict) or run.get('result') not in ('death', 'win', 'timeout', 'stuck', 'probe') or path.read_bytes() != raw:
            return None
        root = (ROOT / 'tools/_bot_runs').resolve()
        relative = path.resolve().relative_to(root).as_posix() if path.resolve().is_relative_to(root) else path.name
        return run_info(run, relative, checksum, association)
    except (OSError, ValueError, TypeError, AttributeError):
        return None


def replay_metadata() -> list[dict]:
    rows = []
    for path in REPLAYS.glob('*.meta.json'):
        try:
            row = json.loads(path.read_text())
            if re.fullmatch(r'[0-9a-f]{64}', row['id']) and path.name == row['id']+'.meta.json' and (REPLAYS/(row['id']+'.json.gz')).is_file():
                if isinstance(row.get('completed_at'), (int, float)):
                    rows.append(row)
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return sorted(rows, key=lambda row: row['completed_at'], reverse=True)


def index() -> dict:
    rows = [{key:value for key,value in row.items() if key != 'run_info'} for row in replay_metadata()[:16]]
    if not rows:
        for path in sorted(BASE.glob('arm*_on/movement.json.gz'), key=lambda p:p.stat().st_mtime, reverse=True):
            if path.parent.name in ('arm1_on', 'arm2_on') and path.stat().st_size <= 4_000_000:
                rows.append({'id': path.parent.name, 'bytes': path.stat().st_size, 'modified_at': path.stat().st_mtime,
                             'hero': 'hobo', 'danger': 0, 'result': 'probe', 'source_label': 'Диагностическая запись, волны 1–4'})
    result = BASE / 'result.json'
    return {'runs': rows, 'measurement': json.loads(result.read_text()) if result.exists() else None}


def publish(run_relative: str, telemetry: Path) -> dict:
    """Publish an actual completed coordinate recording, never infer it from totals.

    CLI helper for a future telemetry producer; frozen1 does not produce these files.
    Publication of metadata is the commit point; partial recordings are invisible.
    """
    import local_analyst
    path, run_raw, run = local_analyst.read_run(run_relative)
    telemetry = telemetry.resolve()
    if not telemetry.is_relative_to(local_analyst.RUNS.resolve()) or telemetry.stat().st_size > 16_000_000:
        raise ValueError('Недопустимый путь/размер телеметрии')
    raw = telemetry.read_bytes()
    data = json.loads(raw, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
    if data.get('run_sha256') != hashlib.sha256(run_raw).hexdigest():
        raise ValueError('Координатная запись не привязана к этому журналу по SHA-256')
    if data.get('schema') != 'movement-v1' or not isinstance(data.get('samples'), list) or not data['samples'] or len(data['samples']) > 12000:
        raise ValueError('Нет корректных координатных срезов')
    if not isinstance(data.get('arena_size'), (int, float)) or not math.isfinite(data['arena_size']) or not 0 < data['arena_size'] <= 100000:
        raise ValueError('Неизвестны границы арены')
    previous_t = -1.0
    for sample in data['samples']:
        if not isinstance(sample.get('t'), (float, int)) or sample['t'] < previous_t or not isinstance(sample.get('pos'), list) or len(sample['pos']) != 2:
            raise ValueError('Повреждённая временная шкала/координаты')
        if not math.isfinite(sample['t']) or any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in sample['pos']):
            raise ValueError('Некорректные координаты')
        if not isinstance(sample.get('enemies', []), list) or len(sample.get('enemies', [])) > 512:
            raise ValueError('Слишком много сущностей в срезе')
        for enemy in sample.get('enemies', []):
            if not isinstance(enemy, dict) or not isinstance(enemy.get('kind'), str) or not isinstance(enemy.get('pos'), list) or len(enemy['pos']) != 2 or any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in enemy['pos']):
                raise ValueError('Повреждённые координаты врага')
        previous_t = sample['t']
    if telemetry.read_bytes() != raw or path.read_bytes() != run_raw:
        raise ValueError('Данные ещё меняются')
    relative = path.relative_to(local_analyst.RUNS.resolve()).as_posix()
    identity = hashlib.sha256(relative.encode()+b'\0'+run_raw+b'\0'+raw).hexdigest()
    payload = gzip.compress(raw, mtime=0)
    if len(payload) > 4_000_000:
        raise ValueError('Сжатая запись превышает лимит')
    REPLAYS.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=REPLAYS, prefix='.publish-')
    try:
        with os.fdopen(descriptor, 'wb') as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, REPLAYS/(identity+'.json.gz'))
    finally:
        if os.path.exists(temporary): os.unlink(temporary)
    row = {'id': identity, 'bytes': len(payload), 'modified_at': path.stat().st_mtime,
           'completed_at': path.stat().st_mtime, 'run_path': relative,
           'run_sha256': hashlib.sha256(run_raw).hexdigest(), 'hero': run['hero'], 'danger': run.get('danger'),
           'result': run['result'], 'source_label': 'Завершённый забег · '+local_analyst.kind_for(relative),
           'run_info': run_info(run, relative, hashlib.sha256(run_raw).hexdigest())}
    atomic_json(REPLAYS/(identity+'.meta.json'), row)
    # Only disposable copies in our own cache; original recordings/logs stay intact.
    for old in replay_metadata()[MAX_REPLAYS:]:
        (REPLAYS/(old['id']+'.meta.json')).unlink(missing_ok=True)
        (REPLAYS/(old['id']+'.json.gz')).unlink(missing_ok=True)
    return row


def read(arm: str) -> dict:
    if arm in ('arm1_on', 'arm2_on'):
        path = BASE / arm / 'movement.json.gz'
    elif re.fullmatch(r'[0-9a-f]{64}', arm) and (REPLAYS/(arm+'.meta.json')).is_file():
        path = REPLAYS/(arm+'.json.gz')
    else:
        raise ValueError('Unknown completed recording')
    if path.stat().st_size > 4_000_000:
        raise ValueError('Compressed telemetry too large')
    with gzip.open(path, 'rb') as handle:
        raw = handle.read(16_000_001)
    if len(raw) > 16_000_000:
        raise ValueError('Telemetry too large')
    data = json.loads(raw)
    data['diagnostic_id'] = arm
    if arm in ('arm1_on', 'arm2_on'):
        # Old diagnostic recordings have one terminal log in the same arm folder.
        logs = list((BASE / arm).glob('*_s*_r*.json'))
        data['run_info'] = load_run_info(logs[0], association='single_log_in_diagnostic_arm') if len(logs) == 1 else None
    else:
        meta = json.loads((REPLAYS/(arm+'.meta.json')).read_text())
        data['run_info'] = meta.get('run_info')
        if data['run_info'] is None and isinstance(meta.get('run_path'), str):
            run_path = (ROOT / 'tools/_bot_runs' / meta['run_path']).resolve()
            if run_path.is_relative_to((ROOT / 'tools/_bot_runs').resolve()):
                data['run_info'] = load_run_info(run_path, meta.get('run_sha256'))
    return data


def summary(data: dict) -> dict:
    samples = data.get('samples', [])
    eligible = [r for r in samples if r.get('enemy_count', 0) > 0 and r.get('target_range') is not None and r.get('nearest') is not None]
    outside = [r for r in eligible if r['nearest'] > r['target_range']]
    # Coarse sample occupancy, not exact duration or all-damage effective reach.
    return {'samples': len(samples), 'range_eligible_samples': len(eligible),
            'outside_target_range_share': len(outside)/len(eligible) if eligible else None,
            'range_note': 'Доля срезов с врагами вне максимальной дальности наведения WeaponBase. Ауры/турели/питомцы и радиус попадания не покрыты; не равно доле бесполезного бегства.',
            'obstacles_known': data.get('obstacles_known', False), 'projectiles_known': data.get('projectiles_known', False)}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Publish real coordinates for a completed run; no recording is reconstructed from aggregates.')
    parser.add_argument('--run', required=True, help='Run path relative to tools/_bot_runs')
    parser.add_argument('--telemetry', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(publish(args.run, args.telemetry), ensure_ascii=False))
