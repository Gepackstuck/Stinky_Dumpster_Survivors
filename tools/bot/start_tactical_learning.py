"""Install only the requested combat training/panel/tactical launchd services.

No old epoch resume, balance loop or global brain writes. Re-running keeps the
same combat epoch; the existing STOP/PAUSE controls still apply.
"""
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import time

from training_guard import ROOT, atomic_json, read


def main():
    import enemy_learning
    base = enemy_learning.BASE
    m = enemy_learning.check(base)
    if m['source_code'] != enemy_learning.code_hash():
        raise ValueError('Live source differs from the prepared combat laboratory')
    # Explicit user request to resume both bot and enemy research.
    for name in ('STOP', 'PAUSE'):
        (ROOT/'tools/bot'/name).unlink(missing_ok=True)
    config = base/'launch.json'
    if config.exists():
        epoch = Path(read(config)['epoch'])
    else:
        epoch = ROOT/'tools/_bot_runs'/('train2_'+time.strftime('%Y%m%d_%H%M%S')+'_combat_roles')
        atomic_json(config, {'epoch': str(epoch), 'source_code': m['source_code']})
    folder = Path.home()/'Library/LaunchAgents'
    folder.mkdir(exist_ok=True)
    services = {
        'botpanel': ['-u', str(ROOT/'tools/bot/dashboard.py')],
        'bottactics': ['-u', str(ROOT/'tools/bot/enemy_learning.py'), '--loop'],
        'botcombat': ['-u', str(ROOT/'tools/bot/train3.py'), '--resume_dir', str(epoch),
                      '--initial_pair', str(base),
                      '--gens', '0', '--pop', '12', '--jobs', '3', '--analyst_guided',
                      '--bench_every', '4', '--probe_every', '1000000'],
    }
    for service, args in services.items():
        label = 'com.pomoyka.'+service
        existing = subprocess.run(['launchctl', 'print', f'gui/{os.getuid()}/{label}'], capture_output=True, text=True)
        if existing.returncode == 0:
            print('Already installed (kept running)', label, flush=True)
            continue
        data = {'Label': label, 'ProgramArguments': [sys.executable, '-B', *args],
                'WorkingDirectory': str(ROOT), 'RunAtLoad': True,
                'KeepAlive': {'SuccessfulExit': False}, 'ThrottleInterval': 30,
                'EnvironmentVariables': {'PYTHONUNBUFFERED': '1'},
                'StandardOutPath': str(ROOT/f'tools/_bot_runs/{service}.log'),
                'StandardErrorPath': str(ROOT/f'tools/_bot_runs/{service}.log')}
        plist = folder/(label+'.plist')
        plist.write_bytes(plistlib.dumps(data))
        subprocess.run(['launchctl', 'bootstrap', f'gui/{os.getuid()}', str(plist)], check=True)
        print('Started', label, flush=True)


if __name__ == '__main__':
    main()
