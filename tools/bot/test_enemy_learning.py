import copy
import json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

import analyst_guidance as g
import enemy_learning as e
from training_guard import atomic_json


class TacticalTests(unittest.TestCase):
    def test_disabled_old_lab_does_not_spawn_workers(self):
        import balance_lab
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp)
            atomic_json(base/'manifest.json',{})
            atomic_json(base/'config.json',{'enabled':False})
            with patch.object(balance_lab,'BASE',base),patch.object(balance_lab.subprocess,'Popen') as process:
                balance_lab.start_worker()
                process.assert_not_called()

    def test_archive_keeps_distinct_observed_niches(self):
        def candidate(key, rate, entropy, score, decision='screened'):
            return {'id':key,'screen':{'n':6,'decision':decision,'lunge_hit_rate':rate,'source_entropy':entropy,'score':score}}
        rows=[candidate('a',.1,1.2,.5),candidate('b',.12,1.3,.8),candidate('c',.3,1.2,.6),candidate('dead',.6,2.,10,'rejected')]
        self.assertEqual({r['id'] for r in e.diversity_archive(rows)}, {'b','c'})

    def test_scheduler_alternates_and_never_uses_old_balance(self):
        import local_analyst as a
        import os
        import time
        with tempfile.TemporaryDirectory() as temp:
            runs=Path(temp)
            research=runs/'enemy_learning'
            atomic_json(research/'manifest.json',{})
            atomic_json(runs/'train2_newcombat/frozen/manifest.json',{})
            m={'code_sha256':'labcode','source_code':'gamecode','inputs':{'balance.json':'balance'}}
            lab=research/'experiments/baseline/screen/pro_s1_r0.json'
            bot=runs/'train2_newcombat/g00_c0/pro_s1_r0.json'
            for p, code in ((lab,'labcode'),(bot,'gamecode')):
                atomic_json(p,{'hero':'hobo','wave':1,'result':'death','waves':[{'w':1}],
                               'experiment_code':code,'experiment_balance':'balance'})
                os.utime(p,(time.time()-10,time.time()-10))
            with patch.object(a,'RUNS',runs),patch.object(e,'check',return_value=m):
                self.assertEqual(a.select_automatic([]),lab.relative_to(runs).as_posix())
                self.assertEqual(a.select_automatic([{'kind':'enemy_research','run_path':'x','run_sha256':'x'}]),bot.relative_to(runs).as_posix())
                for p in (lab,bot):
                    r=json.loads(p.read_text());r['experiment_balance']='old';atomic_json(p,r);os.utime(p,(time.time()-10,time.time()-10))
                self.assertIsNone(a.select_automatic([]))

    def test_model_paths_constrained_to_journal_enum(self):
        import local_analyst
        schema=local_analyst.journal_schema({'wave':6,'waves':[{'w':1,'src':{}}]})
        paths=schema['properties']['hypotheses']['items']['properties']['paths']['items']['enum']
        self.assertIn('waves[0].src',paths)
        self.assertNotIn('6',paths)

    def test_only_bounded_tactics(self):
        self.assertEqual(e.valid_profile(dict(e.DEFAULT)), e.DEFAULT)
        for extra in ({'hp': 2}, {'lead': float('nan')}, {'cooldown': .1}, {'mix': True}):
            with self.assertRaises(ValueError):
                e.valid_profile({**e.DEFAULT, **extra})

    def test_independent_paired_conditions(self):
        a, b = e.conditions('screen'), e.conditions('confirm')
        self.assertEqual(len(a), 6)
        self.assertEqual(len(b), 12)
        self.assertFalse({x['seed'] for x in a} & {x['seed'] for x in b})
        self.assertEqual({(x['hero'],x['danger']) for x in a}, {(x['hero'],x['danger']) for x in b})

    def test_no_reward_for_early_kills_or_unavoidable_attacks(self):
        control = dict(n=6, early_death=0, lunge_hit_rate=.1, samples=100, wave=6, score=.5)
        candidate = {**control, 'score': 10, 'early_death': .5}
        self.assertEqual(e.decision(control, candidate, 'screen'), 'rejected')
        self.assertEqual(e.decision(control, {**candidate, 'early_death':0,'lunge_hit_rate':.8}, 'screen'), 'rejected')
        self.assertEqual(e.decision(control, {**control, 'n':5}, 'screen'), 'collecting')
        self.assertEqual(e.decision(control, {**control, 'score':.7}, 'screen'), 'screened')
        self.assertEqual(e.decision({**control,'n':12}, {**control,'n':12,'score':.7}, 'confirm'), 'review')

    def test_cumulative_director_not_summed_across_waves(self):
        director = dict(samples=50, hits=10, mode_samples={'balanced':20,'intercept':30})
        run = dict(wave=8,result='death',waves=[{'director':director,'src':{'chaser':5}}, {'director':director,'src':{'spitter':5}}])
        m = e.metrics([run])
        self.assertEqual(m['samples'], 50)
        self.assertEqual(m['hits'], 10)
        self.assertAlmostEqual(m['lunge_hit_rate'], .2)
        self.assertGreater(m['source_entropy'], 0)
        self.assertEqual(e.metrics([]), {'n':0})

    def test_load_rejects_mismatched_policy_and_tactic(self):
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp)
            for name in ('brain.json','policy.json'):
                atomic_json(base/name,{})
            c=e.conditions('screen')[0]
            candidate=dict(id='baseline',profile=e.DEFAULT)
            m=dict(code_sha256='code', inputs={'balance.json':'balance'})
            r={**c,'experiment_code':'code','experiment_balance':'balance','explore':0,
               'policy_tag': e.policy_tag(base), 'result':'death','waves':[{'director':{'profile':e.DEFAULT}}]}
            p=e.run_path(base,candidate,'screen',c)
            atomic_json(p,r)
            self.assertEqual(len(e.load_runs(base,candidate,'screen',m)),1)
            r['waves'][0]['director']['profile']={**e.DEFAULT,'lead':.3}
            atomic_json(p,r)
            with self.assertRaises(ValueError): e.load_runs(base,candidate,'screen',m)
            r['waves'][0]['director']['profile']=e.DEFAULT
            r['policy_tag']='wrong'
            atomic_json(p,r)
            with self.assertRaises(ValueError): e.load_runs(base,candidate,'screen',m)

    def test_guidance_cannot_change_champion_or_ordinary_population(self):
        samples=[[.5]*3 for _ in range(8)]
        original=copy.deepcopy(samples)
        keys=[('brain','dash_save@melee',0,1),('brain','danger_pad@ranged',0,1),('net',0,-3,3)]
        reports=[dict(id='r',status='ready',quality_protocol='text-v1',provenance={'code_sha256':'c','balance_sha256':'b'},analysis={'experiments':[{'text':'Check dash_save and eval(bad)'}]})]
        out, meta=g.guide(samples,[.5]*3,keys,random.Random(1),reports,'c','b')
        self.assertEqual(samples,original)
        self.assertEqual(out[:6],original[:6])
        self.assertEqual(meta['candidates'],[7,8])
        self.assertEqual(meta['keys'],['dash_save'])
        for row in out:
            self.assertEqual(row[1:],[.5,.5])
            self.assertTrue(.38 <= row[0] <= .62)
        out, meta=g.guide(samples,[.5]*3,keys,random.Random(1),reports,'other','b')
        self.assertEqual(out, samples)
        self.assertEqual(meta['status'],'waiting')
        reports[0].pop('quality_protocol')
        out, meta=g.guide(samples,[.5]*3,keys,random.Random(1),reports,'c','b')
        self.assertEqual(meta['status'],'waiting')


if __name__ == '__main__': unittest.main()
