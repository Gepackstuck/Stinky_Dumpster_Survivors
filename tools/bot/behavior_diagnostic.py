"""Read-only behavior evidence, stratified by source/policy/hero/danger/outcome.

Does not alter fitness, balance, policy or frozen files. Missing fields stay None.
"""
from __future__ import annotations
import argparse
import collections
import json
from pathlib import Path
import statistics
import time

import local_analyst as analyst
import movement_report
from training_guard import atomic_json, digest, verify


def total(waves: list[dict], key: str) -> float | None:
    values = [wave.get(key) for wave in waves]
    return sum(values) if values and all(isinstance(v, (int, float)) for v in values) else None


def ratio(numerator: float | None, denominator: float | None) -> float | None:
    return numerator / denominator if numerator is not None and denominator is not None and denominator > 0 else None


def run_metrics(relative: str, run: dict) -> dict:
    waves = run.get('waves', [])
    sec = total(waves, 'sec')
    dmg = total(waves, 'dmg')
    earned = total(waves, 'earned')
    kills = total(waves, 'kills')
    src = sum(sum(w.get('src', {}).values()) for w in waves) if waves and all(isinstance(w.get('src'), dict) for w in waves) else None
    max_hp = run.get('max_hp_end')
    hp_units = sum(w['dmg']/w['max_hp'] for w in waves) if waves and all(isinstance(w.get('dmg'), (int, float)) and isinstance(w.get('max_hp'), (int, float)) and w['max_hp'] > 0 for w in waves) else None
    styles = run.get('styles', {})
    boss_waves = [w for w in waves if w.get('kind') == 'boss']
    return {'run_path': relative, 'kind': analyst.kind_for(relative), 'hero': run.get('hero'), 'danger': run.get('danger'),
            'policy_tag': run.get('policy_tag'), 'result': run.get('result'),
            'style_at_end': max(styles, key=styles.get) if styles else None,
            'recorded_wave_numbers': [w.get('w') for w in waves], 'first_wave_missing': not any(w.get('w') == 1 for w in waves),
            'game_sec': run.get('game_sec'), 'recorded_sec': sec, 'damage_hp_samples': dmg, 'source_event_damage': src,
            'source_minus_hp_samples': src-dmg if src is not None and dmg is not None else None,
            'damage_per_recorded_min': ratio(dmg, ratio(sec, 60)), 'hp_capacity_units': hp_units,
            'damage_per_end_hp': ratio(dmg, max_hp), 'kills_per_recorded_min': ratio(kills, ratio(sec, 60)),
            'net_earned_per_recorded_min': ratio(earned, ratio(sec, 60)),
            'min_hp_ratio': min((w['min_hp_ratio'] for w in waves if isinstance(w.get('min_hp_ratio'), (int, float))), default=None),
            'boss_recorded_sec': total(boss_waves, 'sec'), 'boss_hp_remaining': None,
            'hit_count': None, 'healing': None, 'prevented_damage': None, 'out_of_effective_range_sec': None,
            'equipment_style_note': 'Final build share only; does not describe the whole run.'}


def build(epoch: Path) -> dict:
    frozen = verify(epoch / 'frozen/manifest.json')
    rows = []
    for path in sorted(epoch.rglob('*_s*_r*.json')):
        relative = path.relative_to(analyst.RUNS).as_posix()
        try:
            _, _, run = analyst.read_run(relative)
            if run.get('experiment_code') != frozen['code_sha256'] or run.get('experiment_balance') != frozen['balance_sha256']:
                continue
            row = run_metrics(relative, run)
            row['sha256'] = digest(path)
            rows.append(row)
        except (ValueError, KeyError, TypeError, OSError):
            continue
    keys = ('damage_hp_samples', 'source_event_damage', 'source_minus_hp_samples', 'damage_per_recorded_min',
            'hp_capacity_units', 'damage_per_end_hp', 'kills_per_recorded_min', 'net_earned_per_recorded_min', 'min_hp_ratio', 'boss_recorded_sec')
    def aggregate(group):
        return {'n': len(group), 'first_wave_missing': sum(r['first_wave_missing'] for r in group),
                'medians': {key: statistics.median([r[key] for r in group if r[key] is not None]) if any(r[key] is not None for r in group) else None for key in keys},
                'coverage': {key: sum(r[key] is not None for r in group) for key in keys}}
    groups = collections.defaultdict(list)
    roles = collections.defaultdict(list)
    policies = collections.defaultdict(list)
    for row in rows:
        key = tuple(row[k] for k in ('kind', 'policy_tag', 'hero', 'danger', 'style_at_end', 'result'))
        groups[key].append(row)
        roles[(row['kind'], row['result'])].append(row)
        policies[(row['kind'], row['policy_tag'], row['result'])].append(row)
    movement = []
    for arm in ('arm1_on', 'arm2_on'):
        try: movement.append(dict(id=arm, **movement_report.summary(movement_report.read(arm))))
        except (ValueError, OSError): pass
    return {'created': time.time(), 'epoch': epoch.name, 'frozen': frozen, 'runs': rows,
            'train_policy_count': len({r['policy_tag'] for r in rows if r['kind']=='train'}),
            'training_timeouts': [r for r in rows if r['kind']=='train' and r['result']=='timeout'],
            'by_role_outcome': [dict(kind=k[0], result=k[1], **aggregate(v)) for k, v in sorted(roles.items())],
            'by_policy_outcome': [dict(kind=k[0], policy_tag=k[1], result=k[2], **aggregate(v)) for k, v in sorted(policies.items(), key=lambda p: str(p[0]))],
            'strata': [dict(zip(('kind', 'policy_tag', 'hero', 'danger', 'style_at_end', 'result'), k), **aggregate(v)) for k, v in sorted(groups.items(), key=lambda p: str(p[0]))],
            'movement': movement,
            'limits': ['dmg and src measure different things; totals cover recorded waves only.',
                       'Missing positions, effective reach, defense histories, healing and hit counts cannot be reconstructed.',
                       'Final style is not full build history; small strata are descriptive, not policy comparisons.',
                       'No evidence yet that low received damage means excessive flight or an easy game.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--epoch', type=Path, default=analyst.RUNS/'train2_20261211_frozen1')
    parser.add_argument('--out', type=Path, default=analyst.RUNS/'behavior_diagnostic/snapshot.json')
    args = parser.parse_args()
    snapshot = build(args.epoch.resolve())
    atomic_json(args.out, snapshot)
    print(json.dumps({'runs': len(snapshot['runs']), 'groups': snapshot['by_role_outcome'], 'movement': snapshot['movement']}, ensure_ascii=False))


if __name__ == '__main__': main()
