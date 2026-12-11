import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import local_analyst as a
from training_guard import atomic_json


class LocalAnalystTests(unittest.TestCase):
    def test_memory_deferral_does_not_spend_inference_interval(self):
        now=time.time()
        rows=[{'status':'queued','started':now-20,'last_resource_wait_at':now-10}]
        self.assertEqual(a.next_start_at(rows),0)
        rows[0]['inference_started']=now-100
        self.assertEqual(a.next_start_at(rows),now+a.ANALYSIS_INTERVAL_SEC-100)

    def test_memory_preparation_not_counted_as_active_inference(self):
        row=self.enqueue();row.update(status='running',started=time.time())
        atomic_json(self.store/(row['id']+'.json'),row)
        data=a.snapshot()
        self.assertEqual(data['counts']['preparing'],1)
        self.assertEqual(data['counts']['running'],0)

    def test_quality_rejects_repeated_or_unreadable_text(self):
        good={'hypotheses':[{'text':'Возможно, опасна толпа','paths':['waves[0].dmg']}],
              'limitations':['Нет позиций'], 'experiments':['Бот: dash_save, сравнить выживаемость']}
        self.assertTrue(a.validate(good,self.run))
        for limitations in (['Нет позиций','Нет позиций'], ['experiments_'*15]):
            with self.assertRaises(ValueError):
                a.validate({**good,'limitations':limitations},self.run)

    def test_snapshot_separates_current_and_archived_protocols(self):
        row=self.enqueue()
        row.update(version='old',status='invalid')
        atomic_json(self.store/(row['id']+'.json'),row)
        data=a.snapshot()
        self.assertEqual(data['counts']['invalid'],0)
        self.assertEqual(data['archive_counts']['invalid'],1)
        self.assertEqual(data['version'],a.VERSION)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.runs = self.root / 'runs'
        self.store = self.runs / 'local_analysis'
        self.path = self.runs / 'train2_test/g00_c1/pro_s1_r0.json'
        self.path.parent.mkdir(parents=True)
        self.run = {'hero': 'hobo', 'wave': 1, 'result': 'timeout', 'dashes': 0, 'ults': 0,
                    'waves': [{'w': 1, 'dmg': 0, 'src': {}, 'min_hp_ratio': 0, 'sec': 12}]}
        self.write_run(self.run)
        for name, value in [('RUNS', self.runs), ('STORE', self.store)]:
            patcher = patch.object(a, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

        # Unit tests never signal the live training processes.
        from contextlib import nullcontext
        patcher = patch.object(a.resources, 'memory_window', return_value=nullcontext({}))
        patcher.start();self.addCleanup(patcher.stop)
        patcher = patch.object(a.resources, 'state', return_value={})
        patcher.start();self.addCleanup(patcher.stop)
        patcher = patch.object(a.resources, 'manually_stopped', return_value=False)
        patcher.start();self.addCleanup(patcher.stop)

    def write_run(self, value):
        import os
        self.path.write_text(json.dumps(value))
        os.utime(self.path, (time.time()-10, time.time()-10))

    def enqueue(self):
        return a.enqueue(str(self.path.relative_to(self.runs)))

    def test_dedup_input_hash_and_staleness(self):
        first = self.enqueue()
        self.assertEqual(self.enqueue()['id'], first['id'])
        self.assertFalse(a.snapshot()['reports'][0]['stale'])
        self.run['result'] = 'stuck'
        self.write_run(self.run)
        self.assertTrue(a.snapshot()['reports'][0]['stale'])
        self.assertNotEqual(first['id'], self.enqueue()['id'])

    def test_boundary_incomplete_and_nan(self):
        for path in ('../outside_s1_r0.json', 'local_analysis/queue.json'):
            with self.assertRaises((ValueError, FileNotFoundError)):
                a.enqueue(path)
        for result in ('running', None):
            self.run['result'] = result
            self.write_run(self.run)
            with self.assertRaises(ValueError):
                self.enqueue()
        self.run.update(result='death', game_sec=float('nan'))
        self.write_run(self.run)
        with self.assertRaises(ValueError):
            self.enqueue()

    def test_zero_missing_and_outcomes(self):
        for result in ('win', 'death', 'timeout', 'stuck'):
            self.run['result'] = result
            self.write_run(self.run)
            facts = self.enqueue()['facts']['metrics']
            self.assertEqual(facts['result'], result)
            self.assertEqual(facts['total_received'], 0)
            self.assertEqual(facts['dashes'], 0)
        self.run['waves'][0].pop('dmg')
        self.assertIsNone(a.calculated(self.run)['metrics']['total_received'])

    def test_paths_reject_negative_and_trailing_syntax(self):
        self.assertEqual(a.resolve(self.run, 'waves[0].dmg'), 0)
        for path in ('waves[-1].dmg', 'waves[99].dmg', 'waves[0].dmg..', 'waves[0].missing', 'waves[0].dmg[0]', 'evidence.metrics'):
            with self.assertRaises((ValueError, KeyError, IndexError)):
                a.resolve(self.run, path)

    def test_arbitrary_model_facts_rejected(self):
        good = {'hypotheses': [{'text': 'Возможно, опасна толпа', 'paths': ['waves[0].dmg']}], 'limitations': ['Нет позиций'], 'experiments': ['Измерить дистанцию']}
        result = a.validate(good, self.run)
        self.assertEqual(result['experiments'][0]['status'], 'предложено')
        self.assertIsNone(result['experiments'][0]['result'])
        with self.assertRaises(ValueError):
            a.validate(dict(good, facts=['выдумка']), self.run)
        good['hypotheses'][0]['paths'] = ['waves[9]']
        with self.assertRaises(IndexError):
            a.validate(good, self.run)

    def test_recover_crash_without_retry(self):
        row = self.enqueue()
        row.update(status='running', started=time.time())
        atomic_json(self.store / (row['id']+'.json'), row)
        with patch.object(a, 'run_one') as call:
            a.work()
        call.assert_not_called()
        self.assertEqual(a.reports()[0]['status'], 'failed')

    def test_failure_does_not_touch_training_and_unloads(self):
        row = self.enqueue()
        protocol = {'context': {}, 'source_sha256': {}, 'schema': a.SCHEMA, 'options': {'num_ctx': 16384, 'num_predict': 1400}}
        def request(route, data=None, **kw):
            if route == '/api/ps': return {'models': []}
            if route == '/api/tags': return {'models': [{'name': a.MODEL, 'digest': 'build'}]}
            if route == '/api/version': return {'version': 'test'}
            if route == '/api/chat': raise TimeoutError('timeout')
            return {}
        with patch.object(a, 'make_context', return_value=protocol), patch.object(a, 'mem_free_mb', return_value=20000), patch.object(a.ollama, 'request', side_effect=request) as call:
            a.run_one(row)
        result = a.reports()[0]
        self.assertEqual(result['status'], 'failed')
        self.assertIn('timeout', result['error'])
        self.assertTrue(any(c.args[0]=='/api/generate' and c.args[1]['keep_alive']==0 for c in call.call_args_list))
        self.assertEqual(json.loads(self.path.read_text()), self.run)

    def test_manual_retry_keeps_quota_history(self):
        row = self.enqueue()
        row.update(status='failed', started=time.time(), finished=time.time(), error='offline')
        atomic_json(self.store / (row['id']+'.json'), row)
        self.assertEqual(self.enqueue()['status'], 'failed')
        retried = a.enqueue(str(self.path.relative_to(self.runs)), retry=True)
        self.assertEqual(retried['status'], 'queued')
        self.assertEqual(retried['attempt_history'][0]['error'], 'offline')
        self.assertEqual(len(a.recent_starts(a.reports())), 1)

    def test_spacing_survives_restart_and_manual_retry(self):
        now = time.time()
        rows = [{'started': now-100, 'attempt_history': [{'started': now-200}]}]
        self.assertAlmostEqual(a.next_start_at(rows), now+a.ANALYSIS_INTERVAL_SEC-100)
        row = self.enqueue()
        row.update(status='failed', started=now-100)
        atomic_json(self.store / (row['id']+'.json'), row)
        a.enqueue(str(self.path.relative_to(self.runs)), retry=True)
        with patch.object(a, 'run_one') as call:
            a.work()
        call.assert_not_called()
        self.assertEqual(a.reports()[0]['status'], 'queued')

    def test_automatic_selects_latest_and_skips_any_previous_attempt(self):
        manifest = self.runs/'train2_test/frozen/manifest.json'
        atomic_json(manifest, {'code_sha256': 'code', 'balance_sha256': 'balance'})
        self.run.update(experiment_code='code', experiment_balance='balance')
        self.write_run(self.run)
        relative = str(self.path.relative_to(self.runs))
        self.assertEqual(a.select_automatic([]), relative)
        previous = self.enqueue()
        previous['status'] = 'invalid'
        self.assertIsNone(a.select_automatic([previous]))
        self.run['ab'] = 'test'
        self.write_run(self.run)
        self.assertIsNone(a.select_automatic([]))

    def test_scheduler_defers_for_resources_without_queue_or_model(self):
        with patch.object(a, 'resource_available', return_value=(False, 'memory')), patch.object(a, 'start_worker') as start, patch.object(a, 'select_automatic') as select:
            a.schedule_tick()
        start.assert_not_called()
        select.assert_not_called()
        self.assertEqual(a.reports(), [])
        self.assertEqual(a.scheduler_state()['note'], 'memory')

    def test_scheduler_queues_one_and_deduplicates_before_start(self):
        relative = str(self.path.relative_to(self.runs))
        with patch.object(a, 'resource_available', return_value=(True, '')), patch.object(a, 'start_worker') as start, patch.object(a, 'select_automatic', return_value=relative) as select:
            a.schedule_tick()
            a.schedule_tick()
        self.assertEqual(len(a.reports()), 1)
        self.assertEqual(a.reports()[0]['trigger'], 'automatic')
        self.assertEqual(select.call_count, 1)
        self.assertEqual(start.call_count, 2)

    def test_old_four_minute_history_does_not_lock_out_new_cadence(self):
        now=time.time()
        rows=[{'started':now-100-240*i} for i in range(10)]
        self.assertAlmostEqual(a.next_start_at(rows),now+a.ANALYSIS_INTERVAL_SEC-100)
        self.assertAlmostEqual(a.next_start_at([{'started':now-1000,'inference_started':now-50}]),now+a.ANALYSIS_INTERVAL_SEC-50)

    def test_memory_wait_stays_queued_and_does_not_call_model(self):
        row=self.enqueue()
        protocol={'context':{},'source_sha256':{},'schema':a.SCHEMA,'options':{}}
        def request(route,data=None,**kwargs):
            if route=='/api/ps':return {'models':[]}
            if route=='/api/tags':return {'models':[{'name':a.MODEL,'digest':'build'}]}
            return {}
        with patch.object(a,'make_context',return_value=protocol),patch.object(a.ollama,'request',side_effect=request) as call,patch.object(a.resources,'memory_window',side_effect=a.resources.MemoryPending('wait for RAM')):
            a.run_one(row)
        result=a.reports()[0]
        self.assertEqual(result['status'],'queued')
        self.assertEqual(result['wait_reason'],'wait for RAM')
        self.assertNotIn('error',result)
        self.assertFalse(any(c.args[0]=='/api/chat' for c in call.call_args_list))

    def test_explicit_retry_precedes_older_automatic_queue(self):
        automatic=self.enqueue();automatic.update(trigger='automatic',created=time.time()-100)
        atomic_json(self.store/(automatic['id']+'.json'),automatic)
        self.path=self.path.with_name('pro_s2_r0.json');self.write_run(self.run)
        manual=self.enqueue()
        with patch.object(a,'resource_available',return_value=(True,'')),patch.object(a,'run_one') as call:
            a.work()
        self.assertEqual(call.call_args.args[0]['id'],manual['id'])

    def test_queue_cap_and_kind_split(self):
        for n in range(a.MAX_QUEUE):
            self.run['seed'] = n
            self.write_run(self.run)
            self.enqueue()
        self.run['seed'] = 999
        self.write_run(self.run)
        with self.assertRaises(ValueError): self.enqueue()
        self.assertEqual(a.kind_for('train2_x/gate_g00/a/pro_s1_r0.json'), 'gate')
        self.assertEqual(a.kind_for('train2_x/bench_g00/pro_s1_r0.json'), 'bench')
        self.assertEqual(a.kind_for('ab_x/pro_s1_r0.json'), 'ab')


if __name__ == '__main__': unittest.main()
