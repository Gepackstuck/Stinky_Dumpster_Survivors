"""Versioned control measurements. Observational exposure never implies causality."""
from __future__ import annotations

from collections import Counter, defaultdict
import math
import random
import statistics

from botlib import TARGET_WIN, wilson

VERSION = 'balance-lab-v1'


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def mean(values):
    values = [v for v in values if number(v)]
    return statistics.mean(values) if values else None


def coverage(runs: list[dict], catalog: dict) -> dict:
    """Only one pinned policy/balance cohort may be passed here."""
    heroes, weapons, items, enemies, waves = {}, {}, {}, {}, {}
    def row(table, key):
        return table.setdefault(str(key), {'n': 0, 'wins': 0, 'deaths': 0, 'timeouts': 0, 'stuck': 0})
    for r in runs:
        h = row(heroes, r['hero']); h['n'] += 1
        h['wins'] += r['result'] == 'win'; h['deaths'] += r['result'] == 'death'
        h['timeouts'] += r['result'] == 'timeout'; h['stuck'] += r['result'] == 'stuck'
        condition = h.setdefault('dangers', {}).setdefault(str(r['danger']), {'n': 0, 'wins': 0})
        condition['n'] += 1; condition['wins'] += r['result'] == 'win'
        # Exposure comes from wave equipment, purchases or final inventory, not name guesses.
        equipped = {w['id'] for w in r.get('weapons', [])}
        equipped.update(key for key in r.get('dealt',{}) if key in catalog['weapons'])
        equipped.update((w.split(':',1)[0] if isinstance(w,str) else w['id']) for wave in r.get('waves', []) for w in wave.get('weapons', []))
        owned = {key for key, n in r.get('items', {}).items() if number(n) and n > 0}
        for purchase in r.get('bought_log', []):
            if len(purchase) >= 3 and purchase[2] == 'item': owned.add(purchase[1])
        for table, keys in ((weapons, equipped), (items, owned)):
            for key in keys:
                x = row(table, key); x['n'] += 1; x['wins'] += r['result'] == 'win'
        seen_enemies=set(r.get('kills_by',{}))
        seen_enemies.update(key for w in r.get('waves',[]) for key in w.get('src',{}) if key!='?')
        for key in seen_enemies:
            x=row(enemies,key);x['n']+=1;x['wins']+=r['result']=='win'
            x['kills']=x.get('kills',0)+r.get('kills_by',{}).get(key,0)
        for w in r.get('waves', []):
            x = waves.setdefault(str(w['w']), {'n': 0, 'sec': [], 'hp_min': [], 'taken': [], 'hits_source': {}, 'kills': [], 'earned': []})
            x['n'] += 1
            for dest, key in (('sec','sec'), ('hp_min','min_hp_ratio'), ('taken','dmg'), ('kills','kills'), ('earned','earned')):
                if number(w.get(key)): x[dest].append(w[key])
            for key, damage in w.get('src', {}).items():
                if not number(damage): continue
                x['hits_source'][key] = x['hits_source'].get(key, 0) + damage
                if key != '?':
                    e = row(enemies, key); e['incoming'] = e.get('incoming', 0) + damage
        for key, damage in r.get('dealt', {}).items():
            if key in weapons and number(damage):
                weapons[key]['outgoing'] = weapons[key].get('outgoing', 0) + damage
    for group, table in (('heroes', heroes), ('weapons', weapons), ('items', items), ('enemies', enemies)):
        for key in catalog[group]: row(table, key)
        for x in table.values():
            x['win_rate'] = x['wins'] / x['n'] if x['n'] else None
            x['ci95'] = list(wilson(x['wins'], x['n'])) if x['n'] else None
            x['status'] = 'unseen' if x['n'] == 0 else 'sparse' if x['n'] < 20 else 'observed'
    for x in waves.values():
        for key in ('sec', 'hp_min', 'taken', 'kills', 'earned'):
            vals = x[key]; x[key + '_known'] = len(vals); x[key] = mean(vals)
    return {'heroes': heroes, 'weapons': weapons, 'items': items, 'enemies': enemies, 'waves': waves,
            'n': len(runs), 'note': 'Equipment exposure is observational, not an item effect. Enemy n counts runs with recorded kills or incoming hits; incoming is player_hit damage. Missing values remain unknown.'}


def pair_rows(a: list[dict], b: list[dict], conditions: list[dict]) -> list[tuple[dict,dict]]:
    def index(rows):
        out = {}
        for r in rows:
            key = (r.get('hero'), r.get('danger'), r.get('seed'))
            if key in out: raise ValueError('Duplicate paired condition')
            if r.get('result') not in ('win','death','timeout','stuck'): raise ValueError('Incomplete outcome')
            out[key] = r
        return out
    aa, bb = index(a), index(b)
    expected = {(c['hero'], c['danger'], c['seed']) for c in conditions}
    if len(expected) != len(conditions) or set(aa) != expected or set(bb) != expected:
        raise ValueError('Incomplete or unexpected paired cohort')
    return [(aa[key], bb[key]) for key in sorted(expected)]


def target_loss(rows: list[dict], targets: dict) -> float:
    groups = defaultdict(list)
    for r in rows: groups[(r['hero'],r['danger'])].append(r['result']=='win')
    # Equal weight per danger and per hero within danger; content fairness is a
    # separate guard, so sparse per-hero Bernoulli means do not dominate the goal.
    by_danger=defaultdict(list)
    for (_,d),v in groups.items():by_danger[d].append(statistics.mean(v))
    return statistics.mean((statistics.mean(rates)-targets[str(d)])**2 for d,rates in by_danger.items())


def compare(a: list[dict], b: list[dict], conditions: list[dict], *, targets=None, confirm=False, trial=1, bootstrap=2000) -> dict:
    targets = targets or {str(k):v for k,v in TARGET_WIN.items()}
    pairs = pair_rows(a,b,conditions)
    if not pairs: raise ValueError('Empty experiment')
    base, candidate = [x for x,_ in pairs], [y for _,y in pairs]
    loss_a, loss_b = target_loss(base,targets), target_loss(candidate,targets)
    # Fixed endpoint, stratified paired bootstrap; no stopping as soon as p looks good.
    strata = defaultdict(list)
    for x,y in pairs: strata[(x['hero'],x['danger'])].append((x,y))
    expected_groups = {(h,d) for h in {c['hero'] for c in conditions} for d in range(6)}
    complete_grid = set(strata) == expected_groups
    alpha = .05/(trial*(trial+1))
    rng = random.Random(90173)
    gains, harm = [], []
    def worst_hero(aa,bb):
        return max(target_loss([r for r in bb if r['hero']==h],targets)-target_loss([r for r in aa if r['hero']==h],targets) for h in {r['hero'] for r in aa})
    def early(r): return r['result']=='death' and r['wave']<=2
    for _ in range(bootstrap):
        sampled = [rng.choice(v) for v in strata.values() for _ in range(len(v))]
        aa,bb = [x for x,_ in sampled],[y for _,y in sampled]
        gains.append(target_loss(aa,targets)-target_loss(bb,targets)); harm.append(worst_hero(aa,bb))
    gains.sort(); harm.sort()
    lo = gains[int((alpha/2)*bootstrap)]; hi = gains[min(bootstrap-1,int((1-alpha/2)*bootstrap))]
    worst_bound = harm[min(bootstrap-1,int((1-alpha)*bootstrap))]
    early_delta = mean([int(early(y))-int(early(x)) for x,y in pairs])
    bad_delta = mean([int(y['result'] in ('timeout','stuck'))-int(x['result'] in ('timeout','stuck')) for x,y in pairs])
    minimum = min(map(len,strata.values()))
    eligible = confirm and complete_grid and minimum >= 4 and min(sum(len(v) for (hh,_),v in strata.items() if hh==h) for h in {hh for hh,d in strata})>=20 and alpha*bootstrap >= 10
    accepted = eligible and lo > .002 and worst_bound <= .10 and early_delta <= 0 and bad_delta <= 0
    hero_rows={}
    danger_rows={}
    for key,table,field in ((h,hero_rows,'hero') for h in sorted({r['hero'] for r in base})):
        aa=[r for r in base if r[field]==key]; bb=[r for r in candidate if r[field]==key]
        table[key]={'n':len(aa),'wins_a':sum(r['result']=='win' for r in aa),'wins_b':sum(r['result']=='win' for r in bb),
                    'loss_a':target_loss(aa,targets),'loss_b':target_loss(bb,targets)}
    for d in range(6):
        aa=[r for r in base if r['danger']==d]; bb=[r for r in candidate if r['danger']==d]
        if aa:danger_rows[str(d)]={'n':len(aa),'wins_a':sum(r['result']=='win' for r in aa),'wins_b':sum(r['result']=='win' for r in bb),'target':targets[str(d)]}
    return {'heroes':hero_rows,'dangers':danger_rows,'version':VERSION,'status':'accepted' if accepted else 'screened' if not confirm else 'inconclusive',
            'accepted':accepted,'pairs':len(pairs),'loss_a':loss_a,'loss_b':loss_b,'gain':loss_a-loss_b,
            'gain_interval': [lo,hi], 'worst_hero_harm_upper':worst_bound,'early_death_delta':early_delta,'timeout_stuck_delta':bad_delta,
            'alpha':alpha,'trial':trial,'complete_grid':complete_grid,'minimum_per_stratum':minimum,'eligible':eligible,
            'note':'Fixed endpoint, equal hero/danger weights, paired stratified bootstrap. Confirmation seeds differ from screening/training. Approval applies only to laboratory balance; human play feel is unmeasured.'}


def analyst_feedback(base, run):
    """Optional bounded feedback, matched to the source epoch; no model/network calls."""
    import hashlib
    import json
    try:
        if (base/'active.json').exists():
            name=json.loads((base/'active.json').read_text())['session']
            if not __import__('re').fullmatch(r'v\d+',name):return None
            base=base/'versions'/name
        manifest=json.loads((base/'manifest.json').read_text())
        frozen=manifest['source_frozen']
        if (run.get('experiment_code'),run.get('experiment_balance'))!=(frozen['code_sha256'],frozen['balance_sha256']):return None
        raw=(base/'snapshot.json').read_bytes();snapshot=json.loads(raw)
        done=[p for p in snapshot['experiments'] if p.get('result') and p['status']=='complete'][-2:]
        if not done:return None
        fields=('accepted','status','pairs','gain','gain_interval','aa_noise_floor','noise_floor')
        return {'schema':VERSION,'snapshot_sha256':hashlib.sha256(raw).hexdigest(),
                'scope':'Separate controlled cohorts, not causes of this journal. Unaccepted/inconclusive is not a successful intervention. Do not propose already completed identical tests as new.',
                'experiments':[{'id':p['id'],'phase':p['phase'],'spec':p.get('spec'),
                                'result':{k:p['result'][k] for k in fields if k in p['result']}} for p in done]}
    except (OSError,ValueError,KeyError,TypeError):return None
