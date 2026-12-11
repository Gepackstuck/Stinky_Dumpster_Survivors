"""Read bounded diagnostic telemetry; never reconstruct missing enemy positions."""
import gzip
import json
from pathlib import Path
from telemetry_diagnostic import BASE


def index() -> dict:
    rows = []
    for path in sorted(BASE.glob('arm*_on/movement.json.gz')):
        if path.stat().st_size <= 4_000_000:
            rows.append({'id': path.parent.name, 'bytes': path.stat().st_size})
    result = BASE / 'result.json'
    return {'runs': rows[:4], 'measurement': json.loads(result.read_text()) if result.exists() else None}


def read(arm: str) -> dict:
    if arm not in ('arm1_on', 'arm2_on'):
        raise ValueError('Unknown diagnostic run')
    path = BASE / arm / 'movement.json.gz'
    if path.stat().st_size > 4_000_000:
        raise ValueError('Compressed telemetry too large')
    with gzip.open(path, 'rb') as handle:
        raw = handle.read(16_000_001)
    if len(raw) > 16_000_000:
        raise ValueError('Telemetry too large')
    data = json.loads(raw)
    data['diagnostic_id'] = arm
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
