"""Warm-start accepted lab balance in a separate epoch; never publishes to live play."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import time

import analysis_resources
from training_guard import ROOT, atomic_json, code_hash, digest, read


def prepare(base: Path, handoff: dict) -> dict:
    project=base/'project'
    manifest=read(base/'manifest.json')
    if digest(handoff['balance'])!=read(base/'accepted.json')['sha256']:raise ValueError('Accepted balance changed')
    # Python tooling is outside the frozen Godot hash. Snapshot exact implementations.
    for path in (ROOT/'tools/bot').glob('*.py'):
        shutil.copyfile(path,project/'tools/bot'/path.name)
    for name in ('meta.json','names.json'):
        shutil.copyfile(ROOT/'tools/bot'/name,project/'tools/bot'/name)
    for name in ('brain.json','policy.json'):
        shutil.copyfile(base/name,project/'tools/bot'/name)
    shutil.copyfile(ROOT/'tools/telemetry/lab_budget.py.in',project/'tools/bot/lab_budget.py')
    pool=project/'tools/bot/pool.py';text=pool.read_text()
    text=text.replace('import os, re, signal, subprocess, time, threading','import os, re, signal, subprocess, time, threading\nimport lab_budget')
    before='                    running.remove(item); done += 1'
    if text.count(before)!=1:raise ValueError('Unexpected copied pool completion hook')
    text=text.replace(before,'                    lab_budget.completed(item[3])\n'+before)
    before='elif idle > START_IDLE and not low_mem and queue and len(active) < limit and not paused:'
    if text.count(before)!=1:raise ValueError('Unexpected copied pool admission hook')
    text=text.replace(before,'elif idle > START_IDLE and not low_mem and queue and len(active) < limit and not paused and lab_budget.allowed(idle, mem):')
    pool.write_text(text)
    # Independent rotating search coverage: all heroes in training, all 6 dangers;
    # control remains champion_gate's untouched all-hero grid on separate seeds.
    trainer=project/'tools/bot/train3.py';text=trainer.read_text()
    start=text.index('TRAIN_CONDS = ');end=text.index('\nBENCH_CONDS = ',start)
    text=text[:start]+'TRAIN_CONDS = [(h, d, "") for d in range(6) for h in HEROES]'+text[end:]
    # Existing successive-halving uses the first 12 conditions. Rotate a reproducible
    # all-hero/all-danger schedule by generation; never change the control grid.
    marker='        generation_started = time.time()'
    replacement=marker+'\n        global TRAIN_CONDS\n        TRAIN_CONDS = [(HEROES[(gen * 2 + d * 3 + j) % len(HEROES)],d,"") for j in range(2) for d in range(6)]'
    if text.count(marker)!=1:raise ValueError('Unexpected copied trainer schedule hook')
    text=text.replace(marker,replacement)
    # This local variant records its own control provenance and keeps original fitness.
    trainer.write_text(text)
    if code_hash(project)!=manifest['code_sha256']:raise ValueError('Training preparation changed Godot code')
    job={'status':'queued','epoch':str(base/'training_epochs'/read(base/'accepted.json')['experiment']),'generation_budget':3,'generation':0,
         'balance':handoff['balance'],'started':time.time(),
         'python_sha256':{str(p.relative_to(project)):digest(p) for p in (project/'tools/bot').glob('*.py')}}
    atomic_json(base/'training.json',job)
    return job


def tick(base: Path) -> bool:
    """Returns True while this accepted balance owns the experimental cycle."""
    path=base/'next_epoch.json'
    if not path.exists():return False
    handoff=read(path)
    if handoff['status'] in ('completed','inconclusive','failed','cross_validating','verified','not_validated'):return False
    job=read(base/'training.json') if (base/'training.json').exists() else prepare(base,handoff)
    if job['balance']!=handoff['balance']:job=prepare(base,handoff)
    if job.get('child') and analysis_resources.same_process(job['child'],analysis_resources.processes()):return True
    if job['status']=='running':
        epoch=Path(job['epoch'])
        state=read(epoch/'cma_state.json') if (epoch/'cma_state.json').exists() else {}
        generation=state.get('gen',0)
        if generation<=job['generation']:
            job.update(status='failed',error='Training exited before a complete generation; see training.log')
            handoff.update(status='failed',error=job['error'])
        else:
            gate=read(epoch/f'gate_g{generation-1:04d}/acceptance.json')
            job.update(status='queued',generation=generation,last_gate=gate,child=None)
            if gate.get('accepted') or generation>=job['generation_budget']:
                # No causal balance claims from training success: cross-check is still required.
                job['status']='complete'
                handoff.update(status='completed' if gate.get('accepted') else 'inconclusive',
                               training_epoch=str(epoch),training_gate=gate,
                               next_step='Independent 2×2 old/new bot × old/new balance control, then human playtest before live release.')
        atomic_json(base/'training.json',job);atomic_json(path,handoff)
    if job['status']=='queued':
        project=base/'project'
        if any(digest(project/p)!=sha for p,sha in job['python_sha256'].items()):raise ValueError('Training tool snapshot changed')
        cmd=[sys.executable,'-B',str(project/'tools/bot/train3.py'),'--resume_dir',job['epoch'],'--gens','1','--pop','8','--jobs','1',
             '--balance_file',job['balance'],'--bench_every','1000000']
        env=dict(os.environ,BALANCE_LAB_HOST=str(ROOT),DIAG_DETAIL='0',DIAG_TRACE='0',RUNLOG_EVENTS='',BOT_MIN_IDLE='25',BOT_MIN_FREE_MB='5000',BOT_ART='new')
        with (base/'training.log').open('a') as log:
            p=subprocess.Popen(cmd,cwd=project,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
        row=analysis_resources.processes().get(p.pid)
        if not row:raise RuntimeError('Training launcher exited immediately')
        job.update(status='running',child={'pid':p.pid,'birth':row['birth']})
        handoff['status']='training'
        atomic_json(base/'training.json',job);atomic_json(path,handoff)
    return job['status'] not in ('complete','failed')
