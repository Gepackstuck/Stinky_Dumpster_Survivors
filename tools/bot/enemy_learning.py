"""Isolated tactical search. Fixed opponent, paired seeds, no live game promotion.

The search recombines existing behaviours; it cannot invent executable game code.
Only a separate project accepts the bounded ENEMY_RESEARCH input.
"""
from __future__ import annotations

import argparse
import collections
from contextlib import contextmanager
import fcntl
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import statistics
import subprocess
import time

import analysis_resources
from pool import GODOT, cpu_idle, mem_free_mb
from training_guard import ROOT, atomic_json, code_hash, digest, policy_tag, read

BASE = ROOT / 'tools/_bot_runs/enemy_learning'
BOUNDS = {'lead': (0.05, 0.3), 'flank': (20., 80.), 'cooldown': (2.2, 3.8),
          'mix': (0., 1.), 'recovery': (0., 0.5)}
DEFAULT = dict(lead=.18, flank=46., cooldown=2.2, mix=0., recovery=0.)
LABELS = {'baseline': 'Текущая игра', 'lead': 'Перехват', 'flank': 'Окружение',
          'cooldown': 'Разнесённые атаки', 'mix': 'Смешанные роли', 'recovery': 'Окно после выпада'}


def valid_profile(value: dict) -> dict:
    if set(value) != set(BOUNDS):
        raise ValueError('Unknown tactical controls')
    for key, (low, high) in BOUNDS.items():
        v = value[key]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not low <= v <= high:
            raise ValueError('Unsafe tactical control: ' + key)
    return value


def replace_once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError('Game hook changed: ' + old[:80])
    return text.replace(old, new, 1)


def human_summary(now: float | None = None) -> dict:
    """Use run-start wall time, never game time or log mtime as a run count."""
    from datetime import datetime
    now = time.time() if now is None else now
    folder = Path.home() / 'Library/Application Support/Godot/app_userdata/StinkyDumpsterSurvivors/playlog'
    rows = []
    for path in sorted(folder.glob('events_*.jsonl')):
        try:
            stamp = path.stem.removeprefix('events_')
            started = datetime.fromisoformat(stamp[:10] + 'T' + stamp[11:].replace('-', ':')).timestamp()
            if not now - 3600 <= started <= now:
                continue
            events = [json.loads(line) for line in path.read_text().splitlines()]
            start = next(e for e in events if e['ev'] == 'run')
            end = next((e for e in reversed(events) if e['ev'] == 'end'), None)
            if not end:
                continue
            hits = [e for e in events if e['ev'] == 'hit']
            ticks = [e for e in events if e['ev'] == 'tick']
            rows.append({'source': path.name, 'sha256': digest(path), 'started': started,
                         'hero': start.get('hero'), 'danger': start.get('danger'), 'wave': end['w'],
                         'killer': end.get('killer'), 'kills': end.get('kills'), 'level': end.get('level'),
                         'max_hp': end.get('hp_max'), 'game_sec': end.get('time'),
                         'hits': len(hits), 'last_hits': [{k: e.get(k) for k in ('t', 'w', 'src', 'dmg', 'hp', 'armor')} for e in hits[-6:]],
                         'director': ticks[-1].get('director') if ticks else None})
        except (OSError, ValueError, KeyError, StopIteration):
            continue
    return {'created': now, 'window_sec': 3600, 'runs': rows,
            'limits': ['Only completed runs started within this hour.',
                       'No spawn/death pairs: enemy time-to-kill is unknown.',
                       'Director hits count completed lunges, not all contact damage.']}


def prepare(base: Path = BASE) -> dict:
    if (base / 'manifest.json').exists():
        return check(base)
    if not base.resolve().is_relative_to((ROOT / 'tools/_bot_runs').resolve()):
        raise ValueError('Research must stay under _bot_runs')
    project = base / 'project'
    if project.exists():
        raise ValueError('Incomplete project exists; do not overwrite research')
    project.mkdir(parents=True)
    source_code = code_hash()
    files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    for name in files:
        if not name or not (name == 'project.godot' or name.startswith(('assets/', 'scripts/', 'scenes/', 'shaders/', 'translations/')) or (name.startswith('tools/bot/') and Path(name).suffix in ('.gd', '.tscn'))):
            continue
        source = ROOT / name
        if source.is_file():
            target = project / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    # Include any local engine UID files in the code identity, but never .godot/import.
    if code_hash(project) != source_code:
        raise ValueError('Project copy does not match source')
    # Research knobs only exist in the private copy; normal games cannot load them.
    director = project / 'scripts/systems/enemy_director.gd'
    text = director.read_text()
    text = replace_once(text, 'static var _mode:', 'static var research: Dictionary = {}\nstatic var mode_samples: Dictionary = {}\n\nstatic var _mode:')
    text = replace_once(text, '\t_mode = MODE_BALANCED\n', '\tresearch = {}\n\tmode_samples = {}\n\tvar payload: Variant = JSON.parse_string(OS.get_environment("ENEMY_RESEARCH"))\n\tif payload is Dictionary:\n\t\tresearch = payload\n\t_mode = MODE_BALANCED\n')
    text = replace_once(text, '\tvar next_mode: StringName', '\tmode_samples[String(_mode)] = int(mode_samples.get(String(_mode), 0)) + 1\n\tvar next_mode: StringName')
    text = replace_once(text, '\treturn mult\n', '\treturn lerpf(mult, 1.0, float(research.get("mix", 0.0)))\n')
    text = replace_once(text, 'return {"mode":', 'return {"mode_samples": mode_samples.duplicate(), "profile": research.duplicate(), "mode":')
    director.write_text(text)
    balance = project / 'scripts/autoload/balance.gd'
    text = balance.read_text()
    for key, field in [('lead', 'ENEMY_LEAD_SEC'), ('flank', 'ENEMY_FLANK_DIST'), ('cooldown', 'ENEMY_LUNGE_COOLDOWN_SEC')]:
        text = replace_once(text, 'const ' + field + ':', 'var ' + field + ':')
    balance.write_text(text)
    runner = project / 'tools/bot/bot_runner.gd'
    text = runner.read_text()
    text = replace_once(text, '\tseed(_seed)\n', '\tvar tactics: Variant = JSON.parse_string(OS.get_environment("ENEMY_RESEARCH"))\n\tif tactics is Dictionary:\n\t\tBalance.ENEMY_LEAD_SEC = float(tactics.get("lead", 0.18))\n\t\tBalance.ENEMY_FLANK_DIST = float(tactics.get("flank", 46.0))\n\t\tBalance.ENEMY_LUNGE_COOLDOWN_SEC = float(tactics.get("cooldown", 2.2))\n\tseed(_seed)\n')
    if '\t_wave["director"] = EnemyDirector.snapshot()' not in text:
        text = replace_once(text, '\t_waves.append(_wave)', '\t_wave["director"] = EnemyDirector.snapshot()\n\t_waves.append(_wave)')
    runner.write_text(text)
    enemy = project / 'scripts/enemies/enemy_base.gd'
    text = replace_once(enemy.read_text(), 'func _finish_lunge() -> void:\n', 'func _finish_lunge() -> void:\n\t# Stationary recovery uses the existing finished attack pose.\n\tforced_sec = float(EnemyDirector.research.get("recovery", 0.0))\n\tforced_velocity = Vector2.ZERO\n')
    enemy.write_text(text)
    # Pin a coherent saved pair. Never combine evolving global brain/policy files.
    epoch = ROOT / 'tools/_bot_runs/train3_20261211_combat2'
    pointer = read(epoch / 'champions/current.json')
    champion = epoch / 'champions' / pointer['version']
    record = read(champion / 'manifest.json')
    for name in ('brain.json', 'policy.json'):
        if digest(champion / name) != record['hashes'][name]:
            raise ValueError('Invalid opponent pair')
        shutil.copyfile(champion / name, base / name)
    atomic_json(base / 'balance.json', {})
    manifest = {'version': 1, 'created': time.time(), 'source_code': source_code,
                'build_recognition': 'roles-v2' if 'classify_build' in director.read_text() else 'legacy-range',
                'code_sha256': code_hash(project), 'opponent': str(champion.relative_to(ROOT)),
                'opponent_note': record['label'], 'inputs': {n: digest(base/n) for n in ('brain.json', 'policy.json', 'balance.json')},
                'scope': 'Bounded recombination of existing tactics; live balance and enemies unchanged.'}
    atomic_json(base / 'manifest.json', manifest)
    atomic_json(base / 'human.json', human_summary())
    proposals = [dict(id='baseline', profile=DEFAULT, reason='Current game control')]
    for key, value in [('lead', .27), ('flank', 72.), ('cooldown', 3.2), ('mix', .75), ('recovery', .35)]:
        proposals.append(dict(id=key, profile={**DEFAULT, key: value}, reason='One-factor screen'))
    atomic_json(base / 'search.json', {'candidates': proposals, 'round': 0})
    atomic_json(base / 'config.json', {'enabled': True, 'max_rounds': 4, 'min_free_mb': 5000})
    return manifest


def check(base: Path = BASE) -> dict:
    m = read(base / 'manifest.json')
    if code_hash(base / 'project') != m['code_sha256'] or any(digest(base/n) != h for n, h in m['inputs'].items()):
        raise ValueError('Research code/opponent/balance changed')
    return m


def conditions(phase: str) -> list[dict]:
    # Separate held-out seeds; same heroes/dangers in every tactical arm.
    offset = 910000 if phase == 'screen' else 920000
    return [dict(hero=h, danger=d, seed=offset + i*101 + rep*10000)
            for rep in range(1 if phase == 'screen' else 2)
            for i, (h, d) in enumerate([('clerk', 0), ('clerk', 1), ('hobo', 0), ('hobo', 1), ('janitor', 1), ('dacha', 1)])]


def run_path(base: Path, candidate: dict, phase: str, c: dict) -> Path:
    return base / 'experiments' / candidate['id'] / phase / f'pro_s{c["seed"]}_r0.json'


def load_runs(base: Path, candidate: dict, phase: str, manifest: dict) -> list[dict]:
    rows = []
    for c in conditions(phase):
        path = run_path(base, candidate, phase, c)
        if not path.exists():
            continue
        r = read(path)
        if any(r.get(k) != c[k] for k in c) or r.get('experiment_code') != manifest['code_sha256'] or r.get('experiment_balance') != manifest['inputs']['balance.json'] or r.get('policy_tag') != policy_tag(base) or r.get('explore') != 0:
            raise ValueError('Mismatched paired observation')
        if not r.get('waves') or r.get('result') not in ('death', 'win'):
            raise ValueError('Incomplete or timed-out observation')
        profiles = [w.get('director', {}).get('profile') for w in r['waves']]
        if any(p != candidate['profile'] for p in profiles):
            raise ValueError('Tactics mismatch')
        rows.append(r)
    return rows


def metrics(rows: list[dict]) -> dict:
    if not rows:
        return {'n': 0}
    snapshots = [r['waves'][-1].get('director', {}) for r in rows]
    samples = sum(s.get('samples', 0) for s in snapshots)
    hits = sum(s.get('hits', 0) for s in snapshots)
    modes = sum((collections.Counter(s.get('mode_samples', {})) for s in snapshots), collections.Counter())
    sources = sum((collections.Counter(w.get('src', {})) for r in rows for w in r['waves']), collections.Counter())
    def entropy(counts):
        total = sum(counts.values())
        return -sum(v/total*math.log(v/total) for v in counts.values() if v > 0) if total else 0.
    early = statistics.mean(r['result'] == 'death' and r['wave'] <= 3 for r in rows)
    rate = hits / samples if samples else None
    # Medium pressure, several roles/modes, and survival beyond the opening.
    # A kill-only objective would select unreadable rushes; don't use it.
    pressure = max(0., 1.-abs((rate if rate is not None else 0)-.2)/.2)
    return {'n': len(rows), 'wave': statistics.mean(r['wave'] for r in rows), 'early_death': early,
            'wins': sum(r['result'] == 'win' for r in rows), 'samples': samples, 'hits': hits,
            'lunge_hit_rate': rate, 'modes': dict(modes), 'source_entropy': entropy(sources),
            'mode_entropy': entropy(modes), 'score': pressure + .3*entropy(sources) + .3*entropy(modes) - 2*early,
            'limit': 'Heuristic interest proxy. Completed lunges only; human fun/readability not established.'}


def moments(rows: list[dict]) -> list[dict]:
    result = []
    for r in rows:
        waves = [w for w in r['waves'] if w.get('max_hp', 0) > 0]
        if not waves:
            continue
        wave = max(waves, key=lambda w: sum(w.get('src', {}).values()) / w['max_hp'])
        result.append({'hero': r['hero'], 'danger': r['danger'], 'seed': r['seed'],
                       'wave': wave['w'], 'damage_hp_units': round(sum(wave.get('src', {}).values())/wave['max_hp'], 2),
                       'sources': wave.get('src', {}), 'min_hp_ratio': wave.get('min_hp_ratio'),
                       'note': 'Largest recorded incoming damage relative to wave max HP; healing can make this exceed one.'})
    return sorted(result, key=lambda x: -x['damage_hp_units'])[:3]


def decision(control: dict, candidate: dict, phase: str) -> str:
    expected = len(conditions(phase))
    if control['n'] != expected or candidate['n'] != expected:
        return 'collecting'
    if candidate['early_death'] > control['early_death'] + .1 or candidate.get('lunge_hit_rate', 0) is None or candidate.get('samples', 0) < 20:
        return 'rejected'
    if candidate['lunge_hit_rate'] > .45 or candidate['wave'] < control['wave'] - 1:
        return 'rejected'
    if candidate['score'] > control['score'] + .05:
        return 'screened' if phase == 'screen' else 'review'
    return 'inconclusive'


def suggestions(base: Path = BASE) -> list[dict]:
    import local_analyst
    m = read(base / 'manifest.json')
    result = []
    for report in local_analyst.reports():
        if report['status'] != 'ready' or report.get('quality_protocol') != 'text-v1' or report.get('provenance', {}).get('code_sha256') not in (m['code_sha256'], m['source_code']) or report.get('provenance', {}).get('balance_sha256') != m['inputs']['balance.json']:
            continue
        for experiment in report.get('analysis', {}).get('experiments', []):
            text = experiment['text']
            keys = sorted(set(BOUNDS).intersection(re.findall(r'[a-z][a-z0-9_]+', text.lower())))
            target = 'bot' if text.strip().lower().startswith('бот:') else 'enemy'
            result.append({'report_id': report['id'], 'text': text, 'keys': keys,
                           'status': 'bot_review' if target == 'bot' else 'priority' if keys else 'manual_design', 'run_path': report['run_path']})
    return result


def snapshot(base: Path = BASE) -> dict:
    if not (base / 'manifest.json').exists():
        return {'prepared': False}
    manifest = read(base / 'manifest.json')
    state = read(base / 'state.json') if (base / 'state.json').exists() else {}
    search = read(base / 'search.json')
    rows = []
    for c in search['candidates']:
        error = None
        try:
            observations = {p: load_runs(base, c, p, manifest) for p in ('screen', 'confirm')}
        except (ValueError, OSError) as exc:
            observations = {'screen': [], 'confirm': []}
            error = str(exc)
        phases = {p: metrics(rs) for p, rs in observations.items()}
        rows.append({**c, 'label': LABELS.get(c['id'], 'Новая комбинация'), **phases,
                     'error': error, 'moments': moments(observations['confirm'] or observations['screen'])})
    for row in rows:
        for phase in ('screen', 'confirm'):
            row[phase]['decision'] = 'invalid' if row['error'] else 'control' if row['id'] == 'baseline' else decision(rows[0][phase], row[phase], phase)
    guidance = {}
    if (base/'launch.json').exists():
        epoch = Path(read(base/'launch.json')['epoch'])
        paths = sorted(epoch.glob('analyst_focus_g*.json'))
        if paths:
            guidance = {**read(paths[-1]), 'generation': int(paths[-1].stem.split('_g')[1])+1, 'epoch': epoch.name}
    return {'prepared': True, 'manifest': manifest, 'state': state, 'round': search['round'], 'bot_guidance': guidance,
            'config': read(base / 'config.json'), 'candidates': rows, 'suggestions': suggestions(base),
            'human': read(base / 'human.json'), 'live_changed': False,
            'objective': 'Разные роли и режимы + умеренное давление; ранние смерти ограничены. Максимум убийств игрока не является целью.',
            'known_limit': None if manifest.get('build_recognition')=='roles-v2' else 'Архивная оценка сборки читает range вместо reach/radius; используйте новую контрольную версию.',
            'promotion': 'review означает лабораторный сигнал на 12 парах, а не доказанный интерес или допуск в игру. Нужен ручной HD-плейтест.'}


def diversity_archive(candidates: list[dict]) -> list[dict]:
    """Keep distinct observed pressure/source-diversity niches, not one winner."""
    cells = {}
    for candidate in candidates:
        m = candidate['screen']
        if m.get('n') != len(conditions('screen')) or m.get('decision') not in ('screened', 'inconclusive'):
            continue
        rate = m.get('lunge_hit_rate')
        if rate is None:
            continue
        cell = (int(rate*10), int(m.get('source_entropy', 0)*2))
        if cell not in cells or m['score'] > cells[cell]['screen']['score']:
            cells[cell] = candidate
    return list(cells.values())


@contextmanager
def lock(base: Path):
    with (base / 'worker.lock').open('a') as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def tick(base: Path = BASE) -> None:
    if not (base / 'manifest.json').exists():
        return
    with lock(base):
        config = read(base / 'config.json')
        if not config.get('enabled') or analysis_resources.manually_stopped() or analysis_resources.state().get('active') or mem_free_mb() < config['min_free_mb'] or cpu_idle() < 25:
            atomic_json(base / 'state.json', {'phase': 'waiting', 'note': 'Пауза, окно Gemma или бюджет CPU/RAM', 'at': time.time()})
            return
        m = check(base)
        s = snapshot(base)
        if s['candidates'][0].get('error'):
            raise ValueError('Control observations failed: ' + s['candidates'][0]['error'])
        priorities = {k for h in s['suggestions'] for k in h['keys']}
        candidates = sorted((c for c in s['candidates'][1:] if not c.get('error')), key=lambda c: (c['id'] not in priorities, c['id']))
        for phase in ('screen', 'confirm'):
            selected = [s['candidates'][0]] + [c for c in candidates if phase == 'screen' or c['screen']['decision'] == 'screened']
            for c in conditions(phase):
                for candidate in selected:
                    path = run_path(base, candidate, phase, c)
                    if path.exists():
                        continue
                    valid_profile(candidate['profile'])
                    path.parent.mkdir(parents=True, exist_ok=True)
                    atomic_json(base / 'state.json', {'phase': phase, 'candidate': candidate['id'], 'condition': c, 'at': time.time(), 'note': 'Одна игра; одинаковый сохранённый бот и парные условия'})
                    cmd = [GODOT, '--headless', '--fixed-fps', '60', '--path', str(base/'project'), 'res://tools/bot/bot_runner.tscn', '--', '--skill=pro', '--runs=1', '--art=new', '--explore=0', f'--heroes={c["hero"]}', f'--dangers={c["danger"]}', f'--seed={c["seed"]}', f'--out={path.parent}', f'--brain={base/"brain.json"}', f'--policy={base/"policy.json"}', f'--balance={base/"balance.json"}', f'--experiment_code={m["code_sha256"]}', f'--experiment_balance={m["inputs"]["balance.json"]}']
                    with (path.parent / f'log_{c["seed"]}.log').open('w') as log:
                        subprocess.run(cmd, env={**os.environ, 'ENEMY_RESEARCH': json.dumps(candidate['profile']), 'RUNLOG_EVENTS': ''}, stdout=log, stderr=log, timeout=1200, check=True)
                    load_runs(base, candidate, phase, m)
                    return
        search = read(base / 'search.json')
        if search['round'] < config['max_rounds']:
            # Novel combinations of promising profiles, plus bounded mutations.
            archive = diversity_archive(candidates)
            if not archive:
                atomic_json(base/'state.json', {'phase':'review','note':'Нет безопасных ниш для новых комбинаций; нужен разбор условий','at':time.time()})
                return
            atomic_json(base/'archive.json', [{'id':c['id'], 'profile':c['profile'], 'screen':c['screen'], 'confirm':c['confirm']} for c in archive])
            rng = random.Random(7731 + search['round'])
            seen = {tuple(c['profile'][k] for k in BOUNDS) for c in search['candidates']}
            for i in range(2):
                parents = rng.choices(archive, k=2)
                profile = {k: rng.choice(parents)['profile'][k] for k in BOUNDS}
                key = rng.choice(sorted(priorities) if priorities else list(BOUNDS))
                low, high = BOUNDS[key]
                profile[key] = round(rng.uniform(low, high), 3)
                if tuple(profile[k] for k in BOUNDS) not in seen:
                    search['candidates'].append({'id': f'combo{search["round"]}_{i}', 'profile': valid_profile(profile), 'reason': 'Archive recombination + bounded mutation', 'parent_ids': [p['id'] for p in parents], 'analyst_reports': sorted({h['report_id'] for h in s['suggestions'] if key in h['keys']})})
            search['round'] += 1
            atomic_json(base/'search.json', search)
        atomic_json(base / 'state.json', {'phase': 'search' if search['round'] < config['max_rounds'] else 'review', 'at': time.time(), 'note': 'Комбинации в лаборатории; игра не изменена'})


def queue_loop() -> None:
    while True:
        try:
            tick()
        except BlockingIOError:
            pass
        except Exception as error:
            atomic_json(BASE/'state.json', {'phase': 'error', 'note': str(error), 'at': time.time()})
        time.sleep(10)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--human', action='store_true')
    parser.add_argument('--loop', action='store_true')
    args = parser.parse_args()
    if args.prepare:
        print(json.dumps(prepare(), ensure_ascii=False))
    if args.human:
        atomic_json(BASE/'human.json', human_summary())
    if args.loop:
        queue_loop()


if __name__ == '__main__':
    main()
