"""Isolated, resumable balance experiments; never writes the live epoch or balance.

prepare -> full-run reference grid -> one-factor screening -> held-out confirmation
-> accepted laboratory balance -> immutable next-epoch handoff. Live CMA continues.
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
import shutil
import subprocess
import sys
import time

import analysis_resources
import lab_metrics
import lab_training
import local_analyst
from botlib import TARGET_WIN
from pool import GODOT, cpu_idle, mem_free_mb
import telemetry_diagnostic
from training_guard import ROOT, atomic_json, code_hash, digest, read, verify

BASE = ROOT / 'tools/_bot_runs/balance_lab'
RUN = telemetry_diagnostic.RUN
PROTOCOL = 'balance-lab-v1'
JOB_TIMEOUT = 1800


@contextmanager
def lock(base=BASE, blocking=False):
    base.mkdir(parents=True,exist_ok=True)
    with (base/'worker.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        yield


def catalog():
    meta=read(ROOT/'tools/bot/meta.json')
    text=(ROOT/'scripts/autoload/balance.gd').read_text()
    # Enemy IDs are the top-level literal entries; values may include Vector/Color.
    block=text.split('var ENEMIES: Dictionary = {',1)[1].split('\n}',1)[0]
    return {**{k:meta[k] for k in ('heroes','weapons','items')},
            'enemies':re.findall(r'^\t&"([a-z0-9_]+)":',block,re.M)}


def prepare(base=BASE):
    if base.exists() and (base/'manifest.json').exists(): raise ValueError('Laboratory already prepared')
    source=verify(RUN/'frozen/manifest.json')
    telemetry_diagnostic.prepare(base)
    project=base/'project'
    shutil.copyfile(ROOT/'tools/telemetry/lab_overrides.gd.in',project/'tools/bot/lab_overrides.gd')
    runner=project/'tools/bot/bot_runner.gd'
    text=runner.read_text()
    needle='\t\t\tBalance.apply_overrides(overrides)\n'
    if text.count(needle)!=1: raise ValueError('Unexpected override hook')
    text=text.replace(needle,needle+'\t\t\tload("res://tools/bot/lab_overrides.gd").apply(overrides)\n')
    runner.write_text(text)
    # Keep observational sampling cheap: no per-frame validation strings in production lab.
    recorder=project/'tools/bot/diagnostic_recorder.gd'
    text=recorder.read_text()
    text=text.replace('\ttrace.append(', '\tif OS.get_environment("DIAG_TRACE") == "1":\n\t\ttrace.append(')
    recorder.write_text(text)
    original=read(base/'manifest.json')
    manifest={'protocol':PROTOCOL,'source_frozen':source,'source_epoch':str(RUN),'champion':original['champion'],
              'code_sha256':code_hash(project),'catalog':catalog(),'targets':{str(k):v for k,v in TARGET_WIN.items()},
              'inputs':{k:digest(base/k) for k in ('brain.json','policy.json','balance.json')},
              'policy_file':str(base/'policy.json'),'brain_file':str(base/'brain.json'),
              'created':time.time(),'screen_reps':1,'confirm_reps':4,'reference_reps':1,'max_confirmations':3,
              'scope':'Pinned champion; full runs; all heroes and dangers. Only laboratory balance may be accepted.'}
    atomic_json(base/'manifest.json',manifest)
    atomic_json(base/'config.json',{'enabled':True,'min_free_mb':5000,'min_idle':25,'duty_fraction':.50})
    reference={'id':'reference','phase':'reference','reps':manifest['reference_reps'],'balance':'balance.json',
               'balance_sha256':manifest['inputs']['balance.json'],'created':time.time(),'status':'queued'}
    atomic_json(base/'experiments/reference/plan.json',reference)
    update_snapshot(base)
    return manifest


def check(base=BASE):
    manifest=read(base/'manifest.json')
    if manifest['protocol']!=PROTOCOL: raise ValueError('Protocol mismatch')
    if verify(RUN/'frozen/manifest.json')!=manifest['source_frozen']: raise ValueError('Source frozen epoch changed')
    if code_hash(base/'project')!=manifest['code_sha256']: raise ValueError('Laboratory game code changed')
    if any(digest(base/k)!=v for k,v in manifest['inputs'].items()): raise ValueError('Pinned laboratory inputs changed')
    return manifest


def conditions(manifest, phase, reps, spec=None):
    if phase=='screen':
        heroes=manifest['catalog']['heroes']
        selected=[(heroes[(d*3+j)%len(heroes)],d) for d in range(6) for j in range(min(2,len(heroes)))]
        if spec and spec['kind']=='heroes':selected.extend((spec['id'],d) for d in range(6))
        selected=list(dict.fromkeys(selected))
        return [{'hero':hero,'danger':d,'seed':50_000_000+rep*100_000+heroes.index(hero)*101+d}
                for rep in range(reps) for hero,d in selected]
    offset={'reference':40_000_000,'screen':50_000_000,'confirm':60_000_000,'cross':70_000_000}[phase]
    return [{'hero':hero,'danger':d,'seed':offset+rep*100_000+i*101+d}
            for rep in range(reps) for d in range(6) for i,hero in enumerate(manifest['catalog']['heroes'])]


def tasks(manifest,plan):
    cs=conditions(manifest,plan['phase'],plan['reps'],plan.get('spec'))
    heroes=manifest['catalog']['heroes']
    controls={heroes[0],heroes[len(heroes)//2],heroes[-1]}
    for i,c in enumerate(cs):
        if plan['phase']=='reference':
            arms=('A','R1','R2') if c['hero'] in controls and c['danger'] in (0,3,5) and c['seed']<40_100_000 else ('A',)
        else:arms=('A','B','C','D') if plan['phase']=='cross' else ('A','B')
        for arm in (arms if i%2==0 else arms[::-1]):yield arm,c


def expected_path(base,plan,arm,c):
    return base/'experiments'/plan['id']/arm/f'pro_s{c["seed"]}_r0.json'


def load_result(path,c,manifest,balance_sha,pair=None):
    r=read(path)
    if (r.get('hero'),r.get('danger'),r.get('seed'))!=(c['hero'],c['danger'],c['seed']): raise ValueError('Run condition mismatch')
    if r.get('experiment_code')!=manifest['code_sha256'] or r.get('experiment_balance')!=balance_sha:
        raise ValueError('Run provenance mismatch')
    if r.get('result') not in ('death','win','timeout','stuck') or not r.get('waves'): raise ValueError('Incomplete run')
    if pair:
        if any(digest(pair[k])!=pair['hashes'][k] for k in ('brain','policy')):raise ValueError('New champion changed during cross-control')
        expected_policy=hashlib.md5((Path(pair['policy']).read_bytes()+Path(pair['brain']).read_bytes())).hexdigest()[:10]
    else:
        expected_policy=hashlib.md5((Path(manifest['policy_file']).read_bytes()+Path(manifest['brain_file']).read_bytes())).hexdigest()[:10] if manifest.get('policy_file') else None
    if expected_policy and r.get('policy_tag')!=expected_policy:raise ValueError('Run policy mismatch')
    if r.get('explore',0)!=0: raise ValueError('Exploration is forbidden in control')
    return r


def plans(base=BASE):
    return sorted((read(p) for p in (base/'experiments').glob('*/plan.json')),key=lambda p:p['created'])


def cohort(base,plan,arm,manifest):
    sha=manifest['inputs']['balance.json'] if arm in ('A','C','R1','R2') else plan['balance_sha256']
    out=[]
    for c in conditions(manifest,plan['phase'],plan['reps'],plan.get('spec')):
        p=expected_path(base,plan,arm,c)
        if p.exists():out.append(load_result(p,c,manifest,sha,plan.get('new_pair') if arm in ('C','D') else None))
    return out


def hypotheses(base,manifest):
    rows=[]
    # Gemma is an untrusted proposer: text only affects priority, never executable edits.
    for report in local_analyst.reports():
        if report['status']!='ready':continue
        if report.get('provenance',{}).get('code_sha256')!=manifest['source_frozen']['code_sha256']:continue
        if report.get('provenance',{}).get('balance_sha256')!=manifest['source_frozen']['balance_sha256']:continue
        for i,h in enumerate(report.get('analysis',{}).get('hypotheses',[])):
            text=h['text']
            tokens=set(re.findall(r'[a-z][a-z0-9_]+',text))
            mentions={group:sorted(tokens.intersection(ids)) for group,ids in manifest['catalog'].items()}
            rows.append({'id':report['id']+':'+str(i),'report_id':report['id'],'run_path':report['run_path'],
                         'text':text,'paths':h['paths'],'mentions':mentions,'status':'unverified',
                         'note':'A balance experiment tests an intervention, not every causal claim in this text.'})
    return rows


def candidate_specs(manifest, observations, suggestions):
    preferred={x for h in suggestions for group in ('heroes','weapons','items','enemies') for x in h['mentions'][group]}
    specs=[]
    # Bounded global/boss interventions and individual content; both directions are tested.
    for key in ('BOSS_HP_MULT','BOSS_SOLO_HP_MULT','ENEMY_HP_MULT','ENEMY_DAMAGE_MULT','WAVE_HP_QUAD','WAVE_DAMAGE_QUAD'):
        for factor in (.95,1.05):specs.append({'kind':'global','id':key,'factor':factor})
    for group in ('heroes','weapons','items','enemies'):
        for key in manifest['catalog'][group]:
            for factor in (.95,1.05):
                for stat in (('hp','damage','speed') if group=='enemies' else (None,)):
                    specs.append({'kind':group,'id':key,'factor':factor,**({'stat':stat} if stat else {})})
    # Round-robin content remains in the queue; an exact Gemma mention raises priority only.
    return sorted(specs,key=lambda s:(s['id'] not in preferred, s['kind'] not in ('global','enemies')))


def materialize(balance,spec):
    result=json.loads(json.dumps(balance));factor=spec['factor'];key=spec['id']
    if factor not in (.95,1.05):raise ValueError('Unbounded factor')
    if spec['kind']=='global':
        if key not in ('BOSS_HP_MULT','BOSS_SOLO_HP_MULT','ENEMY_HP_MULT','ENEMY_DAMAGE_MULT','WAVE_HP_QUAD','WAVE_DAMAGE_QUAD'):raise ValueError('Unknown global knob')
        current=result.get(key,{'mul':1.0})
        if not isinstance(current,dict) or set(current)-{'mul'}:raise ValueError('Unsupported base override shape')
        result[key]={'mul':current.get('mul',1.0)*factor}
    elif spec['kind']=='heroes':
        table=result.setdefault('_hero_scale',{})
        table[key]=table.get(key,1.0)*factor
    elif spec['kind'] in ('weapons','items'):
        table=result.setdefault('_scale',{}).setdefault(spec['kind'].upper(),{})
        table[key]=table.get(key,1.0)*factor
    elif spec['kind']=='enemies' and spec.get('stat') in ('hp','damage','speed'):
        result.setdefault('_lab_enemy',{}).setdefault(key,{})[spec['stat']]=factor
    else: raise ValueError('Unsupported intervention')
    return result


def plan_next(base,manifest):
    all_plans=plans(base)
    reference=next(p for p in all_plans if p['id']=='reference')
    if reference['status']!='complete':return None
    if any(p['status'] in ('queued','running','failed') for p in all_plans):return None
    completed=sum(p['status']=='complete' and p['id']!='reference' for p in all_plans)
    wanted=min(20,1+completed//3)
    if reference['reps']<wanted:
        reference.update(reps=wanted,status='queued')
        atomic_json(base/'experiments/reference/plan.json',reference)
        return reference
    tried={json.dumps(p.get('spec'),sort_keys=True) for p in all_plans}
    specs=candidate_specs(manifest,{},hypotheses(base,manifest))
    spec=next((s for s in specs if json.dumps(s,sort_keys=True) not in tried),None)
    if spec is None:return None
    identity=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()[:16]
    folder=base/'experiments'/identity
    candidate=materialize(read(base/'balance.json'),spec)
    atomic_json(folder/'balance.json',candidate)
    plan={'id':identity,'phase':'screen','status':'queued','spec':spec,'balance':str((folder/'balance.json').relative_to(base)),
          'balance_sha256':digest(folder/'balance.json'),'created':time.time(),'reps':manifest['screen_reps'],
          'hypotheses':[h['id'] for h in hypotheses(base,manifest) if any(spec['id'] in ids for ids in h['mentions'].values())]}
    atomic_json(folder/'plan.json',plan)
    return plan


def finish(base,plan,manifest):
    cs=conditions(manifest,plan['phase'],plan['reps'],plan.get('spec'))
    arms=('A',) if plan['phase']=='reference' else ('A','B','C','D') if plan['phase']=='cross' else ('A','B')
    rows={arm:cohort(base,plan,arm,manifest) for arm in arms}
    if any(not expected_path(base,plan,arm,c).exists() for arm,c in tasks(manifest,plan)):return False
    if any(len(rows[a])!=len(cs) for a in arms):return False
    folder=base/'experiments'/plan['id']
    if plan['phase']=='reference':
        controls=[]
        for repeat in ('R1','R2'):
            rs=cohort(base,plan,repeat,manifest)
            keys={(r['hero'],r['danger'],r['seed']) for r in rs}
            aa=[r for r in rows['A'] if (r['hero'],r['danger'],r['seed']) in keys]
            if rs:
                controls.append({'repeat':repeat,'pairs':len(rs),'outcome_agreement':sum(x['result']==y['result'] for x,y in lab_metrics.pair_rows(aa,rs,[c for c in cs if (c['hero'],c['danger'],c['seed']) in keys]))/len(rs),
                                 'absolute_target_loss_delta':abs(lab_metrics.target_loss(aa,manifest['targets'])-lab_metrics.target_loss(rs,manifest['targets']))})
        result={'status':'complete','n':len(rows['A']),'coverage':lab_metrics.coverage(rows['A'],manifest['catalog']),
                'aa_controls':controls,'noise_floor':max((c['absolute_target_loss_delta'] for c in controls),default=1.0),
                'note':'A/A on three sampled heroes at d0/d3/d5, twice. Empirical noise floor; not proof of deterministic trajectories or universal noise bound.'}
    else:
        confirmations=[p for p in plans(base) if p.get('confirmation_trial')]
        trial=plan.get('confirmation_trial',max((max(p.get('confirmation_trial',0),p.get('bot_trial',0)) for p in confirmations),default=0)+1)
        old,new=('C','D') if plan['phase']=='cross' else ('A','B')
        samples=max(2400,200*trial*(trial+1))
        result=lab_metrics.compare(rows[old],rows[new],cs,targets=manifest['targets'],confirm=plan['phase'] in ('confirm','cross'),trial=trial,bootstrap=samples)
        reference=base/'experiments/reference/result.json'
        noise=read(reference).get('noise_floor',1.0) if reference.exists() else 1.0
        result['aa_noise_floor']=noise
        if result['accepted'] and result['gain_interval'][0]<=noise:
            result.update(accepted=False,status='inconclusive')
        if plan['phase']=='cross':
            result['cross_cells']={a:{'n':len(rs),'wins':sum(r['result']=='win' for r in rs)} for a,rs in rows.items()}
            paired=lab_metrics.pair_rows(rows['B'],rows['D'],cs)
            gain=sum(x['result']!='win' and y['result']=='win' for x,y in paired)
            loss=sum(x['result']=='win' and y['result']!='win' for x,y in paired)
            n=gain+loss
            p_bot=min(1.,2*sum(math.comb(n,k) for k in range(min(gain,loss)+1))/(2**n)) if n else 1.
            alpha_bot=.05/(plan['bot_trial']*(plan['bot_trial']+1))
            hero_ok=all(sum((int(y['result']=='win')-int(x['result']=='win')) for x,y in paired if x['hero']==h)/sum(x['hero']==h for x,y in paired)>=-.05 for h in manifest['catalog']['heroes'])
            result['bot_control']={'new_wins':gain,'new_losses':loss,'p':p_bot,'alpha':alpha_bot,'hero_guard':hero_ok}
            if not (gain>loss and p_bot<alpha_bot and hero_ok):result.update(accepted=False,status='inconclusive')
            handoff=read(base/'next_epoch.json')
            handoff.update(status='verified' if result['accepted'] else 'not_validated',cross_control=str(folder/'result.json'))
            atomic_json(folder/'result.json',result)
            atomic_json(base/'next_epoch.json',handoff)
            if result['accepted']:
                release={'experiment':plan['id'],'status':'laboratory_release','balance':plan['balance'],'balance_sha256':plan['balance_sha256'],'pair':plan['new_pair'],'control':str(folder/'result.json'),'created':time.time()}
                atomic_json(folder/'release.json',release);atomic_json(base/'release_candidate.json',release)
        if plan['phase']=='screen' and result['gain']>.002 and len(confirmations)<manifest['max_confirmations']:
            atomic_json(folder/'screen_result.json',result)
            plan.update(phase='confirm',reps=manifest['confirm_reps'],confirmation_trial=trial,status='queued')
            # Different arm directories preserve all screening evidence and never pool it with confirmation.
            for arm in ('A','B'):(folder/arm).rename(folder/('screen_'+arm))
            atomic_json(folder/'plan.json',plan)
            return True
        if result['accepted'] and plan['phase']=='confirm':
            atomic_json(folder/'result.json',result)
            # Publication is limited to this isolated laboratory. Production frozen inputs never change.
            atomic_json(base/'accepted.json',{'experiment':plan['id'],'balance':plan['balance'],'sha256':plan['balance_sha256'],
                                            'source_champion':manifest['champion'],'result':result,'created':time.time()})
            atomic_json(base/'next_epoch.json',{'status':'validated_balance_pending_training','balance':str(base/plan['balance']),
                        'source_brain':str(base/'brain.json'),'source_policy':str(base/'policy.json'),'control':str(folder/'result.json'),
                        'note':'Train a new isolated epoch, then test old/new champions on both balances. No live promotion.'})
    plan.update(status='complete',finished=time.time())
    atomic_json(folder/'result.json',result);atomic_json(folder/'plan.json',plan)
    return True


def ensure_cross(base,manifest):
    path=base/'next_epoch.json'
    if not path.exists():return
    handoff=read(path)
    if handoff['status']!='completed':return
    accepted=read(base/'accepted.json');job=read(base/'training.json')
    epoch=Path(job['epoch']);pointer=read(epoch/'champions/current.json')
    source=epoch/'champions'/pointer['version']
    pair={'brain':str(source/'brain.json'),'policy':str(source/'policy.json'),
          'hashes':{'brain':digest(source/'brain.json'),'policy':digest(source/'policy.json')}}
    identity=accepted['experiment']+'_cross'
    used=[max(p.get('confirmation_trial',0),p.get('bot_trial',0)) for p in plans(base)]
    plan={'id':identity,'phase':'cross','status':'queued','created':time.time(),'reps':manifest['confirm_reps'],
          'balance':accepted['balance'],'balance_sha256':accepted['sha256'],'new_pair':pair,
          'confirmation_trial':max(used,default=0)+1,'bot_trial':max(used,default=0)+2,'parent':accepted['experiment'],
          'spec':next(p['spec'] for p in plans(base) if p['id']==accepted['experiment'])}
    target=base/'experiments'/identity/'plan.json'
    if not target.exists():atomic_json(target,plan)
    handoff['status']='cross_validating';atomic_json(path,handoff)


def admissible(base=BASE):
    cfg=read(base/'config.json')
    if not cfg.get('enabled'):return False,'Лаборатория выключена'
    if analysis_resources.manually_stopped():return False,'Ручная пауза/STOP'
    if analysis_resources.state().get('active'):return False,'Память зарезервирована для Gemma'
    analysis=local_analyst.reports()
    if any(r['status']=='running' for r in analysis):return False,'Работает Gemma'
    next_analysis=local_analyst.next_start_at(analysis)
    if any(r['status']=='queued' for r in analysis) and next_analysis-time.time()<120:return False,'Близко окно Gemma'
    state=read(base/'state.json') if (base/'state.json').exists() else {}
    if time.time()<state.get('next_slot_at',0):return False,'Бюджет: пауза между диагностическими играми'
    if mem_free_mb()<cfg['min_free_mb']:return False,'Недостаточно RAM для дополнительной игры'
    if cpu_idle()<cfg['min_idle']:return False,'ЦП занят обучением'
    return True,'Можно запустить одну диагностическую игру'


def command(base,plan,arm,c,manifest):
    folder=expected_path(base,plan,arm,c).parent;folder.mkdir(parents=True,exist_ok=True)
    balance=base/'balance.json' if arm in ('A','C','R1','R2') else base/plan['balance']
    if digest(balance)!=(manifest['inputs']['balance.json'] if arm in ('A','C','R1','R2') else plan['balance_sha256']):raise ValueError('Balance changed')
    pair=plan.get('new_pair') if arm in ('C','D') else None
    if pair and any(digest(pair[k])!=pair['hashes'][k] for k in ('brain','policy')):raise ValueError('New champion changed')
    brain=pair['brain'] if pair else str(base/'brain.json')
    policy=pair['policy'] if pair else str(base/'policy.json')
    return ['nice','-n','15',GODOT,'--headless','--fixed-fps','60','--path',str(base/'project'),'res://tools/bot/bot_runner.tscn','--',
            '--skill=pro','--runs=1',f'--heroes={c["hero"]}',f'--dangers={c["danger"]}',f'--seed={c["seed"]}',f'--out={folder}',
            f'--brain={brain}',f'--policy={policy}',f'--balance={balance}',
            f'--experiment_code={manifest["code_sha256"]}',f'--experiment_balance={digest(balance)}','--art=new']


def tick(base=BASE):
    with lock(base):
        manifest=check(base)
        state=read(base/'state.json') if (base/'state.json').exists() else {}
        # A previous owner may have died while its own Godot child was still finishing.
        child=state.get('child')
        if child and analysis_resources.same_process(child,analysis_resources.processes()):
            return
        allowed,note=admissible(base)
        if not allowed:
            state.update(note=note,updated=time.time(),active=False)
            atomic_json(base/'state.json',state);update_snapshot(base);return
        if lab_training.tick(base):
            state.update(note='Обучение новой лабораторной эпохи; исходная frozen-эпоха работает отдельно',updated=time.time())
            atomic_json(base/'state.json',state);update_snapshot(base);return
        ensure_cross(base,manifest)
        for plan in plans(base):
            if plan['status'] in ('queued','running') and finish(base,plan,manifest):break
        plan=next((p for p in plans(base) if p['status'] in ('queued','running')),None)
        if plan is None:plan=plan_next(base,manifest)
        if plan is None:update_snapshot(base);return
        cs=conditions(manifest,plan['phase'],plan['reps'],plan.get('spec'))
        arms=('A',) if plan['phase']=='reference' else ('A','B','C','D') if plan['phase']=='cross' else ('A','B')
        # Alternate A/B order by condition, avoiding systematic time/order bias.
        task=next(((arm,c) for arm,c in tasks(manifest,plan) if not expected_path(base,plan,arm,c).exists()),None)
        if task is None:return
        arm,c=task
        output=expected_path(base,plan,arm,c)
        started=time.time()
        plan['status']='running';atomic_json(base/'experiments'/plan['id']/'plan.json',plan)
        env=dict(os.environ,DIAG_DETAIL='0',DIAG_TRACE='0',DIAG_OUTPUT=str(output.parent/f'movement_{c["seed"]}.json'),RUNLOG_EVENTS='')
        log=output.with_suffix('.log')
        try:
            cmd=command(base,plan,arm,c,manifest)
            with log.open('w') as stream:
                p=subprocess.Popen(cmd,env=env,stdout=stream,stderr=stream)
                process=analysis_resources.processes().get(p.pid)
                state.update(active=True,experiment=plan['id'],phase=plan['phase'],arm=arm,condition=c,started=started,
                             child={'pid':p.pid,'birth':process['birth']} if process else None,note='Диагностическая игра; обучение не прерывается')
                atomic_json(base/'state.json',state);update_snapshot(base)
                try:code=p.wait(timeout=JOB_TIMEOUT)
                except subprocess.TimeoutExpired:
                    p.kill();p.wait();raise RuntimeError('Diagnostic game exceeded wall timeout')
            if code or 'SCRIPT ERROR' in log.read_text() or not output.exists():raise RuntimeError('Diagnostic game failed: '+str(log))
            load_result(output,c,manifest,manifest['inputs']['balance.json'] if arm in ('A','C','R1','R2') else plan['balance_sha256'],plan.get('new_pair') if arm in ('C','D') else None)
            check(base)
            finish(base,plan,manifest)
        except Exception as error:
            plan.update(status='failed',error=str(error));atomic_json(base/'experiments'/plan['id']/'plan.json',plan)
            state['error']=str(error)
        finally:
            elapsed=time.time()-started
            cfg=read(base/'config.json')
            state.update(note='Диагностическая игра завершена; ожидание следующего слота',active=False,child=None,last_wall_sec=round(elapsed,2),next_slot_at=time.time()+elapsed*(1/cfg['duty_fraction']-1),updated=time.time())
            atomic_json(base/'state.json',state);update_snapshot(base)


def update_snapshot(base=BASE):
    m=read(base/'manifest.json');all_plans=plans(base)
    reference=next(p for p in all_plans if p['id']=='reference')
    ref=cohort(base,reference,'A',m)
    table=lab_metrics.coverage(ref,m['catalog'])
    experiments=[]
    for p in all_plans:
        cs=conditions(m,p['phase'],p['reps'],p.get('spec'));arms=('A',) if p['phase']=='reference' else ('A','B','C','D') if p['phase']=='cross' else ('A','B')
        planned=list(tasks(m,p))
        done=sum(expected_path(base,p,a,c).exists() for a,c in planned)
        result=read(base/'experiments'/p['id']/'result.json') if (base/'experiments'/p['id']/'result.json').exists() else None
        experiments.append({**p,'done':done,'expected':len(planned),'result':result})
    state=read(base/'state.json') if (base/'state.json').exists() else {}
    current=read(RUN/'champions/current.json')
    gates=[]
    for path in sorted(RUN.glob('gate_g*/acceptance.json')):
        r=read(path);gates.append({k:r.get(k) for k in ('status','accepted','p','alpha','generation','win_a','win_b')})
    hs=hypotheses(base,m)
    for h in hs:h['experiments']=[p['id'] for p in all_plans if h['id'] in p.get('hypotheses',[])]
    result={'protocol':PROTOCOL,'created':time.time(),'state':state,'source_epoch':RUN.name,'champion':m['champion'],
            'current_training_champion':current['version'],'training_gates':gates,'targets':m['targets'],
            'coverage':table,'experiments':experiments,'hypotheses':hs,
            'budget':{'confirmations_used':sum(p.get('phase') in ('confirm','cross') and 'parent' not in p for p in all_plans),'max_confirmations':m['max_confirmations']},
            'release':read(base/'release_candidate.json') if (base/'release_candidate.json').exists() else None,
            'accepted':read(base/'accepted.json') if (base/'accepted.json').exists() else None,
            'training':read(base/'training.json') if (base/'training.json').exists() else None,
            'next_epoch':read(base/'next_epoch.json') if (base/'next_epoch.json').exists() else None,
            'limits':['Only reference games contribute to coverage: no mixing CMA candidates or balance versions.',
                      'Zero equipment exposure is a data gap, not weak content. Purchases alone do not measure causal item value.',
                      'One extra game, 50% duty budget and RAM/CPU admission; existing training unchanged.',
                      'Automatic acceptance is laboratory-only. New-epoch training and human playtesting precede live balance release.']}
    atomic_json(base/'snapshot.json',result)
    return result


def snapshot():
    try:
        result = read(BASE/'snapshot.json')
        result['enabled'] = read(BASE/'config.json').get('enabled', False)
        return result
    except (OSError,ValueError):return {'protocol':PROTOCOL,'state':{'note':'Лаборатория ещё не подготовлена'},'experiments':[]}


def start_worker():
    if not (BASE/'manifest.json').exists():return
    try:
        if not read(BASE/'config.json').get('enabled'):return
    except (OSError,ValueError):return
    try:
        with lock(BASE):
            with (BASE/'worker.log').open('a') as log:
                subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),'--tick'],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
    except BlockingIOError:pass


def queue_loop():
    while True:
        try:start_worker()
        except Exception:pass
        time.sleep(30)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prepare',action='store_true');p.add_argument('--import-project',action='store_true')
    p.add_argument('--tick',action='store_true');p.add_argument('--snapshot',action='store_true')
    args=p.parse_args()
    if args.prepare:prepare()
    if args.import_project:
        subprocess.run([GODOT,'--headless','--editor','--path',str(BASE/'project'),'--import','--quit'],check=True)
    if args.tick:
        try:tick()
        except BlockingIOError:pass
        except Exception as error:
            state=read(BASE/'state.json') if (BASE/'state.json').exists() else {}
            state.update(active=False,error=str(error),note='Лабораторный цикл остановлен ошибкой протокола',updated=time.time())
            atomic_json(BASE/'state.json',state)
            try:update_snapshot(BASE)
            except Exception:pass
            raise
    if args.snapshot:print(json.dumps(update_snapshot(),ensure_ascii=False))


if __name__=='__main__':main()
