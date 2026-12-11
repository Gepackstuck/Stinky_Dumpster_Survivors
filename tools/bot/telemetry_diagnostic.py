"""Prepare a separate project for observational telemetry, preserving frozen training.

All .gd changes and imports happen in the diagnostic copy under _bot_runs, never
in the live project's hash surface. No new epoch/champion, no balance/fitness edit.
"""
from __future__ import annotations
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from pool import GODOT
from training_guard import ROOT, atomic_json, code_hash, digest, verify

RUN = ROOT / 'tools/_bot_runs/train2_20261211_frozen1'
BASE = ROOT / 'tools/_bot_runs/movement_diagnostic'


def prepare(base: Path = BASE, source_epoch: Path | None = None) -> dict:
    source_epoch = source_epoch or RUN
    if not base.resolve().is_relative_to((ROOT / 'tools/_bot_runs').resolve()) or base.resolve() == RUN.resolve():
        raise ValueError('Диагностическая копия разрешена только отдельно от эпохи в _bot_runs')
    frozen = verify(source_epoch / 'frozen/manifest.json')
    source_root = Path(frozen.get('project_root', ROOT))
    project = base / 'project'
    if project.exists():
        raise ValueError('Диагностическая копия уже существует; используйте её или другой --out')
    project.mkdir(parents=True)
    files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0') if source_root == ROOT else [str(p.relative_to(source_root)) for p in source_root.rglob('*') if p.is_file() and '.godot' not in p.parts]
    # Copy project inputs, not evolving training artifacts, pycache or .git.
    for name in files:
        if not name or not (name == 'project.godot' or name.startswith(('assets/', 'scripts/', 'scenes/', 'shaders/', 'translations/')) or (name.startswith('tools/bot/') and Path(name).suffix in ('.gd', '.tscn'))):
            continue
        source = source_root / name
        if source.is_file():
            target = project / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    before = code_hash(project)
    if before != frozen['code_sha256']:
        raise ValueError('Копия не совпадает с frozen-кодом')
    recorder = ROOT / 'tools/telemetry/recorder.gd.in'
    shutil.copyfile(recorder, project / 'tools/bot/diagnostic_recorder.gd')
    runner = project / 'tools/bot/bot_runner.gd'
    text = runner.read_text()
    if 'var observer: Node' not in text:
        text = text.replace('func _ready() -> void:\n', 'func _ready() -> void:\n\tvar observer: Node = load("res://tools/bot/diagnostic_recorder.gd").new()\n\tadd_child.call_deferred(observer)\n', 1)
    runner.write_text(text)
    pointer = json.loads((source_epoch / 'champions/current.json').read_text())
    champion = source_epoch / 'champions' / pointer['version']
    for name in ('brain.json', 'policy.json'):
        shutil.copyfile(champion / name, base / name)
    shutil.copyfile(source_epoch / 'frozen/balance.json', base / 'balance.json')
    manifest = {'source_frozen': frozen, 'diagnostic_code_sha256': code_hash(project),
                'recorder_sha256': digest(recorder), 'champion': pointer['version'],
                'inputs': {name: digest(base / name) for name in ('brain.json', 'policy.json', 'balance.json')},
                'created': time.time(), 'note': 'Frozen training unchanged; separate read-only observer project, no optimizer.'}
    atomic_json(base / 'manifest.json', manifest)
    return manifest


def run_pair(base: Path = BASE, *, seed: int = 731001, max_wave: int = 4) -> dict:
    if not 1 <= max_wave <= 4:
        raise ValueError('Первый диагностический просмотр ограничен четырьмя волнами')
    verify(RUN / 'frozen/manifest.json')
    manifest = json.loads((base / 'manifest.json').read_text())
    project = base / 'project'
    if code_hash(project) != manifest['diagnostic_code_sha256'] or any(digest(base / name) != expected for name, expected in manifest['inputs'].items()):
        raise ValueError('Диагностические входы изменены')
    measurements = []
    # ABBA order limits drift; baseline includes only in-memory trace in both arms.
    for n, detail in enumerate((False, True, True, False)):
        folder = base / f'arm{n}_{"on" if detail else "off"}'
        if folder.exists():
            raise ValueError('Артефакты уже существуют: автоматический повтор запрещён')
        folder.mkdir()
        telemetry = folder / 'movement.json'
        env = dict(os.environ, DIAG_DETAIL='1' if detail else '0', DIAG_OUTPUT=str(telemetry), RUNLOG_EVENTS='')
        cmd = [GODOT, '--headless', '--fixed-fps', '60', '--path', str(project), 'res://tools/bot/bot_runner.tscn', '--',
               '--skill=pro', '--runs=1', '--heroes=hobo', '--dangers=0', f'--seed={seed}', f'--out={folder}',
               f'--brain={base / "brain.json"}', f'--policy={base / "policy.json"}', f'--balance={base / "balance.json"}', f'--max_wave={max_wave}']
        started = time.monotonic()
        peak_rss = 0
        cpu_seconds = 0.0
        with (folder / 'godot.log').open('w') as log:
            process = subprocess.Popen(cmd, env=env, stdout=log, stderr=log)
            try:
                while process.poll() is None:
                    if time.monotonic() - started > 600:
                        process.kill()
                        process.wait()
                        raise RuntimeError('Diagnostic timeout')
                    sample = subprocess.run(['ps', '-o', 'rss=,time=', '-p', str(process.pid)], capture_output=True, text=True).stdout.split()
                    if len(sample) == 2:
                        peak_rss = max(peak_rss, int(sample[0]) * 1024)
                        parts = sample[1].split(':')
                        cpu_seconds = max(cpu_seconds, float(parts[-1]) + 60*float(parts[-2]))
                    time.sleep(0.5)
            except BaseException:
                process.kill()
                process.wait()
                raise
        if process.returncode or not telemetry.exists() or 'SCRIPT ERROR' in (folder / 'godot.log').read_text():
            raise RuntimeError('Ошибка диагностической копии: ' + str(folder / 'godot.log'))
        raw = telemetry.read_bytes()
        data = json.loads(raw)
        compressed = gzip.compress(raw, mtime=0)
        telemetry.with_suffix('.json.gz').write_bytes(compressed)
        measurements.append({'arm': n, 'detailed': detail, 'wall_sec': round(time.monotonic()-started, 3), 'cpu_sec': cpu_seconds,
                             'peak_rss_bytes': peak_rss, 'bytes': len(raw), 'gzip_bytes': len(compressed),
                             'trace_sha256': data['trace_sha256'], 'trace_frames': data['trace_frames'], 'samples': len(data['samples'])})
        atomic_json(base / 'measurements.json', measurements)
    off = [r for r in measurements if not r['detailed']]
    on = [r for r in measurements if r['detailed']]
    slowdown = (sum(r['wall_sec'] for r in on) / sum(r['wall_sec'] for r in off)-1)*100
    same = len(set(r['trace_sha256'] for r in measurements)) == 1
    result = {'measurements': measurements, 'wall_overhead_pct': round(slowdown, 2), 'identical_trace': same,
              'budget_passed': same and slowdown <= 5, 'baseline_trace_equal': off[0]['trace_sha256'] == off[1]['trace_sha256'],
              'detail_trace_equal': on[0]['trace_sha256'] == on[1]['trace_sha256'], 'scope': 'hobo d0, waves 1–4, same champion/seed, ABBA; live farm competes for CPU; baseline includes in-memory validation trace.',
              'limitations': ['Short single-condition probe; not a full boss fight or universal overhead bound.', 'No telemetry enabled in live training.', 'No automatic balance/fitness/policy edits.']}
    atomic_json(base / 'result.json', result)
    verify(RUN / 'frozen/manifest.json')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=BASE)
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--measure', action='store_true')
    parser.add_argument('--import-project', action='store_true')
    args = parser.parse_args()
    if args.prepare: print(json.dumps(prepare(args.out), ensure_ascii=False))
    if args.import_project:
        subprocess.run([GODOT, '--headless', '--editor', '--path', str(args.out.resolve() / 'project'), '--import', '--quit'], check=True)
    if args.measure: print(json.dumps(run_pair(args.out), ensure_ascii=False))


if __name__ == '__main__': main()
