import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import balance_lab as lab
import lab_metrics as metrics
from training_guard import atomic_json, digest


def run(hero='hobo',danger=0,seed=1,result='win',**extra):
    return {'hero':hero,'danger':danger,'seed':seed,'result':result,'wave':15,'waves':[{'w':1,'sec':0,'dmg':0,'kills':0}],**extra}


class MetricsTests(unittest.TestCase):
    def test_missing_and_zero_are_distinct_and_all_content_remains_visible(self):
        rows=[run(weapons=[{'id':'bottle'},{'id':'bottle'}],items={'pot':1},dealt={'bottle':0},kills_by={'rat':2}),
              run(seed=2,waves=[{'w':1,'weapons':['slingshot:1']}])]
        catalog={'heroes':['hobo','cat'],'weapons':['bottle','mosin'],'items':['pot','battery'],'enemies':['rat','charger']}
        c=metrics.coverage(rows,catalog)
        self.assertEqual(c['weapons']['bottle']['n'],1)
        self.assertEqual(c['weapons']['slingshot']['n'],1)
        self.assertEqual(c['weapons']['bottle']['outgoing'],0)
        self.assertIsNone(c['weapons']['mosin']['win_rate'])
        self.assertEqual(c['heroes']['cat']['status'],'unseen')
        self.assertEqual(c['waves']['1']['sec'],0)
        self.assertEqual(c['waves']['1']['sec_known'],1)
        self.assertIsNone(c['waves']['1']['hp_min'])

    def test_pairing_rejects_missing_duplicate_wrong_hero_and_extra_records(self):
        cs=[{'hero':'hobo','danger':0,'seed':1}]
        for a,b in (([run()],[]),([run(),run()],[run()]),([run()],[run(hero='cat')]),([run()],[run(),run(seed=2)])):
            with self.assertRaises(ValueError):metrics.pair_rows(a,b,cs)

    def test_larger_synthetic_confirmation_can_accept_without_production_mutation(self):
        cs=[];a=[];b=[]
        for d in range(6):
            for i in range(20):
                c={'hero':'hobo','danger':d,'seed':d*100+i};cs.append(c)
                a.append(run(**c))
                b.append(run(**c,result='win' if i<round(20*lab.TARGET_WIN[d]) else 'death'))
        result=metrics.compare(a,b,cs,confirm=True,bootstrap=2400)
        self.assertTrue(result['accepted'])
        self.assertEqual(result['pairs'],120)
        self.assertEqual(result['heroes']['hobo']['n'],120)
        self.assertGreater(result['gain_interval'][0],0)
        screen=metrics.compare(a,b,cs,confirm=False,bootstrap=50)
        self.assertFalse(screen['accepted'])

    def test_insufficient_per_hero_or_danger_is_never_accepted(self):
        cs=[{'hero':'hobo','danger':5,'seed':i} for i in range(20)]
        result=metrics.compare([run(**c) for c in cs],[run(**c,result='death') for c in cs],cs,confirm=True,bootstrap=50)
        self.assertFalse(result['accepted']);self.assertFalse(result['complete_grid'])

    def test_timeout_and_stuck_are_losses_with_distinct_guardrail(self):
        cs=[{'hero':'hobo','danger':5,'seed':i} for i in range(20)]
        result=metrics.compare([run(**c) for c in cs],[run(**c,result='timeout') for c in cs],cs,confirm=True,bootstrap=50)
        self.assertEqual(result['timeout_stuck_delta'],1)
        self.assertFalse(result['accepted'])


class LabTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)
        self.manifest={'protocol':lab.PROTOCOL,'catalog':{'heroes':['hobo','cat'],'weapons':['bottle'],'items':['pot'],'enemies':['charger']},
                       'screen_reps':1,'confirm_reps':20,'reference_reps':1,'max_confirmations':3,'code_sha256':'code',
                       'champion':'pinned','targets':{str(k):v for k,v in lab.TARGET_WIN.items()},'inputs':{}}
        for name,value in (('brain.json',{'x':1}),('policy.json',{'y':2}),('balance.json',{'ENEMY_HP_MULT':{'mul':1.2}})):
            atomic_json(self.base/name,value);self.manifest['inputs'][name]=digest(self.base/name)
        atomic_json(self.base/'manifest.json',self.manifest)

    def test_seeds_disjoint_across_phases_and_conditions(self):
        groups=[lab.conditions(self.manifest,p,3) for p in ('reference','screen','confirm')]
        seeds=[{r['seed'] for r in cs} for cs in groups]
        self.assertTrue(all(len(s)==len(cs) for s,cs in zip(seeds,groups)))
        self.assertFalse(seeds[0]&seeds[1] or seeds[1]&seeds[2] or seeds[0]&seeds[2])
        self.assertEqual(len(groups[0]),36)

    def test_bounded_interventions_do_not_edit_input_balance(self):
        base={'ENEMY_HP_MULT':{'mul':1.2},'_scale':{'WEAPONS':{'bottle':.9}}}
        original=json.dumps(base)
        for spec in ({'kind':'global','id':'ENEMY_HP_MULT','factor':1.05},
                     {'kind':'weapons','id':'bottle','factor':.95},
                     {'kind':'heroes','id':'hobo','factor':1.05},
                     {'kind':'enemies','id':'charger','stat':'hp','factor':1.05}):
            result=lab.materialize(base,spec);self.assertNotEqual(base,result)
        self.assertEqual(json.dumps(base),original)
        with self.assertRaises(ValueError):lab.materialize(base,{'kind':'global','id':'ENEMY_HP_MULT','factor':9})
        with self.assertRaises(ValueError):lab.materialize(base,{'kind':'global','id':'BAD','factor':1.05})

    def test_commands_use_pinned_inputs_hd_full_run_and_separate_project(self):
        c={'hero':'cat','danger':5,'seed':123}
        p={'id':'reference','phase':'reference','balance':'balance.json','balance_sha256':self.manifest['inputs']['balance.json']}
        cmd=lab.command(self.base,p,'A',c,self.manifest)
        self.assertIn(str(self.base/'project'),cmd);self.assertIn('--art=new',cmd)
        self.assertIn('--brain='+str(self.base/'brain.json'),cmd)
        self.assertIn('--experiment_code=code',cmd)
        self.assertFalse(any(x.startswith('--max_wave') for x in cmd))

    def test_mismatched_hash_or_condition_refuses_old_artifact(self):
        p=self.base/'r.json';c={'hero':'hobo','danger':0,'seed':1}
        atomic_json(p,run(experiment_code='wrong',experiment_balance='b'))
        with self.assertRaises(ValueError):lab.load_result(p,c,self.manifest,'b')

    def test_confirmation_retains_screening_and_uses_fresh_seed_set(self):
        p={'id':'test','phase':'screen','status':'running','reps':1,'created':1,'balance':'balance.json',
           'balance_sha256':self.manifest['inputs']['balance.json']}
        folder=self.base/'experiments/test';atomic_json(folder/'plan.json',p)
        for arm in ('A','B'):
            (folder/arm).mkdir();(folder/arm/'evidence.txt').write_text('kept')
        cs=lab.conditions(self.manifest,'screen',1)
        rows=[run(**c) for c in cs]
        for arm in ('A','B'):
            for c in cs:lab.expected_path(self.base,p,arm,c).write_text('{}')
        with patch.object(lab,'cohort',return_value=rows),patch.object(metrics,'compare',return_value={'gain':.1,'accepted':False}):
            self.assertTrue(lab.finish(self.base,p,self.manifest))
        saved=lab.read(folder/'plan.json')
        self.assertEqual(saved['phase'],'confirm');self.assertEqual(saved['reps'],20)
        self.assertTrue((folder/'screen_A/evidence.txt').exists());self.assertFalse((folder/'A').exists())
        self.assertFalse((self.base/'accepted.json').exists())

    def test_resource_window_and_manual_pause_prevent_any_job(self):
        atomic_json(self.base/'config.json',{'enabled':True})
        with patch.object(lab.analysis_resources,'manually_stopped',return_value=True):
            self.assertFalse(lab.admissible(self.base)[0])
        with patch.object(lab.analysis_resources,'manually_stopped',return_value=False),patch.object(lab.analysis_resources,'state',return_value={'active':True}):
            self.assertFalse(lab.admissible(self.base)[0])

    def test_arbitrary_model_text_is_not_executable_and_only_mentions_affect_priority(self):
        hs=[{'mentions':{'heroes':[],'weapons':['bottle'],'items':[],'enemies':[]}}]
        specs=lab.candidate_specs(self.manifest,{},hs)
        self.assertEqual(specs[0]['id'],'bottle')
        self.assertTrue(all(s['factor'] in (.95,1.05) for s in specs))
        self.assertTrue(any(s['kind']=='heroes' for s in specs))



class TrainingTests(unittest.TestCase):
    def test_isolated_training_snapshot_compiles_and_preserves_game_hash(self):
        import ast
        import lab_training
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);(base/'project/tools/bot').mkdir(parents=True)
            for name in ('brain.json','policy.json','balance.json'):atomic_json(base/name,{})
            atomic_json(base/'manifest.json',{'code_sha256':'pinned'})
            atomic_json(base/'accepted.json',{'experiment':'test','sha256':digest(base/'balance.json')})
            with patch.object(lab_training,'code_hash',return_value='pinned'):
                job=lab_training.prepare(base,{'balance':str(base/'balance.json')})
            self.assertEqual(job['status'],'queued');self.assertEqual(job['generation_budget'],3)
            trainer=base/'project/tools/bot/train3.py'
            ast.parse(trainer.read_text());compile(trainer.read_text(),str(trainer),'exec')
            pool=(base/'project/tools/bot/pool.py').read_text()
            self.assertIn('lab_budget.allowed(idle, mem)',pool)
            self.assertIn('lab_budget.completed(item[3])',pool)
            self.assertIn('for j in range(2) for d in range(6)',trainer.read_text())
            self.assertTrue(job['python_sha256'])
            self.assertEqual(json.loads((base/'brain.json').read_text()),{})

    def test_training_budget_respects_host_pause_memory_and_duty_cycle(self):
        import runpy
        with tempfile.TemporaryDirectory() as tmp:
            host=Path(tmp);base=host/'tools/_bot_runs/balance_lab';base.mkdir(parents=True)
            atomic_json(base/'config.json',{'enabled':True,'min_idle':20,'min_free_mb':5000,'duty_fraction':.20})
            with patch.dict('os.environ',{'BALANCE_LAB_HOST':str(host)}):
                budget=runpy.run_path(str(lab.ROOT/'tools/telemetry/lab_budget.py.in'))
            self.assertFalse(budget['allowed'](10,10000));self.assertFalse(budget['allowed'](50,3000))
            self.assertTrue(budget['allowed'](50,10000))
            (host/'tools/bot').mkdir();(host/'tools/bot/PAUSE').touch()
            self.assertFalse(budget['allowed'](50,10000));(host/'tools/bot/PAUSE').unlink()
            atomic_json(host/'tools/_bot_runs/local_analysis/memory_window.json',{'active':True})
            self.assertFalse(budget['allowed'](50,10000))
            atomic_json(host/'tools/_bot_runs/local_analysis/memory_window.json',{'active':False})
            with patch('time.time',return_value=100):budget['completed'](90)
            self.assertEqual(lab.read(base/'training_budget.json')['next_slot_at'],140)

    def test_reference_has_repeated_aa_and_cross_has_four_pinned_cells(self):
        m={'catalog':{'heroes':['hobo','cat','slime']}}
        p={'phase':'reference','reps':1}
        tasks=list(lab.tasks(m,p));self.assertEqual(len(tasks),36)
        self.assertEqual({a for a,c in tasks},{'A','R1','R2'})
        p={'phase':'cross','reps':1}
        tasks=list(lab.tasks(m,p));self.assertEqual(len(tasks),72)
        self.assertEqual({a for a,c in tasks},{'A','B','C','D'})

class WorkflowTests(unittest.TestCase):
    setUp=LabTests.setUp

    def test_tick_runs_one_game_pins_result_and_releases_worker_state(self):
        p={'id':'reference','phase':'reference','status':'queued','reps':1,'created':1,'balance':'balance.json',
           'balance_sha256':self.manifest['inputs']['balance.json']}
        atomic_json(self.base/'experiments/reference/plan.json',p)
        atomic_json(self.base/'config.json',{'duty_fraction':.50})
        manifest=self.manifest
        class FakeProcess:
            pid=12345
            def __init__(self,cmd,**kwargs):
                self.cmd=cmd
            def wait(self,timeout):
                args=dict(arg[2:].split('=',1) for arg in self.cmd if arg.startswith('--') and '=' in arg)
                result=run(hero=args['heroes'],danger=int(args['dangers']),seed=int(args['seed']),
                           experiment_code=manifest['code_sha256'],experiment_balance=args['experiment_balance'])
                atomic_json(Path(args['out'])/f'pro_s{args["seed"]}_r0.json',result)
                return 0
        with patch.object(lab,'check',return_value=self.manifest),patch.object(lab,'admissible',return_value=(True,'ready')),\
             patch.object(lab,'update_snapshot'),patch.object(lab.subprocess,'Popen',side_effect=FakeProcess) as popen,\
             patch.object(lab.analysis_resources,'processes',return_value={12345:{'pid':12345,'birth':'now'}}):
            lab.tick(self.base)
        self.assertEqual(popen.call_count,1)
        s=lab.read(self.base/'state.json');self.assertFalse(s['active']);self.assertIsNone(s['child'])
        self.assertTrue(list((self.base/'experiments/reference/A').glob('pro*.json')))
        self.assertEqual(lab.read(self.base/'experiments/reference/plan.json')['status'],'running')

    def test_cross_requires_both_balance_and_bot_improvement_before_local_publication(self):
        self.manifest['catalog']['heroes']=['hobo']
        p={'id':'cross','phase':'cross','status':'running','reps':4,'created':1,'balance':'balance.json',
           'balance_sha256':self.manifest['inputs']['balance.json'],'confirmation_trial':1,'bot_trial':2,'new_pair':{}}
        folder=self.base/'experiments/cross';atomic_json(folder/'plan.json',p)
        atomic_json(self.base/'experiments/reference/result.json',{'noise_floor':0})
        atomic_json(self.base/'next_epoch.json',{'status':'cross_validating'})
        cs=lab.conditions(self.manifest,'cross',4)
        for arm,c in lab.tasks(self.manifest,p):
            out=lab.expected_path(self.base,p,arm,c);out.parent.mkdir(exist_ok=True);out.write_text('{}')
        def cohort(base,plan,arm,manifest):
            return [run(**c,result='win' if arm=='D' else 'death') for c in cs]
        approved={'accepted':True,'status':'accepted','gain':.1,'gain_interval':[.05,.2]}
        with patch.object(lab,'cohort',side_effect=cohort),patch.object(metrics,'compare',return_value=approved):
            lab.finish(self.base,p,self.manifest)
        self.assertEqual(lab.read(self.base/'next_epoch.json')['status'],'verified')
        self.assertEqual(lab.read(self.base/'release_candidate.json')['status'],'laboratory_release')
        # Even a hypothetical approved balance cannot publish a bot with no wins gained.
        (self.base/'release_candidate.json').unlink();p['status']='running'
        with patch.object(lab,'cohort',return_value=[run(**c) for c in cs]),\
             patch.object(metrics,'compare',return_value={'accepted':True,'status':'accepted','gain':.1,'gain_interval':[.05,.2]}):
            lab.finish(self.base,p,self.manifest)
        self.assertFalse((self.base/'release_candidate.json').exists())
        self.assertEqual(lab.read(self.base/'next_epoch.json')['status'],'not_validated')


class DashboardIsolationTests(unittest.TestCase):
    def test_lab_and_its_training_cannot_contaminate_live_dashboard(self):
        import dashboard
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            atomic_json(base/'farm/pro_s1_r0.json',run())
            atomic_json(base/'balance_lab/experiments/reference/A/pro_s2_r0.json',run(seed=2))
            atomic_json(base/'balance_lab/project/tools/_bot_runs/train2_test/g00_c00/pro_s3_r0.json',run(seed=3))
            with patch.object(dashboard,'RUNS',tmp),patch.dict(dashboard.CACHE,{},clear=True):
                rows=dashboard.load_all()
            self.assertEqual(len(rows),1);self.assertEqual(rows[0]['seed'],1)

    def test_only_exact_own_lab_launcher_is_reserved_for_gemma(self):
        cmd='/usr/bin/python3 '+str(lab.ROOT/'tools/_bot_runs/balance_lab/project/tools/bot/train3.py')
        self.assertTrue(lab.analysis_resources.is_launcher({'command':cmd}))
        self.assertFalse(lab.analysis_resources.is_launcher({'command':cmd.replace('balance_lab','foreign_lab')}))


class FeedbackTests(unittest.TestCase):
    def test_only_completed_matching_experiments_feed_analyst(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            atomic_json(base/'manifest.json',{'source_frozen':{'code_sha256':'c','balance_sha256':'b'}})
            atomic_json(base/'snapshot.json',{'experiments':[{'id':'one','phase':'screen','status':'complete','result':{'accepted':False,'gain':.1}},
                                                           {'id':'pending','phase':'confirm','status':'running','result':None}]})
            good=metrics.analyst_feedback(base,{'experiment_code':'c','experiment_balance':'b'})
            self.assertEqual(len(good['experiments']),1);self.assertFalse(good['experiments'][0]['result']['accepted'])
            self.assertEqual(len(good['snapshot_sha256']),64)
            self.assertIsNone(metrics.analyst_feedback(base,{'experiment_code':'foreign','experiment_balance':'b'}))


if __name__=='__main__':unittest.main()
