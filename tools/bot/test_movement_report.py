import gzip
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import movement_report as m
import telemetry_diagnostic as d


class MovementTests(unittest.TestCase):
    def test_missing_is_unknown_and_zero_is_not_missing(self):
        rows = [{'enemy_count': 1, 'nearest': 0, 'target_range': 0},
                {'enemy_count': 1, 'nearest': 3, 'target_range': None},
                {'enemy_count': 1, 'nearest': 5, 'target_range': 3},
                {'enemy_count': 0, 'nearest': None, 'target_range': 4}]
        result = m.summary({'samples': rows})
        self.assertEqual(result['range_eligible_samples'], 2)
        self.assertEqual(result['outside_target_range_share'], .5)
        self.assertIsNone(m.summary({})['outside_target_range_share'])
        self.assertFalse(result['obstacles_known'])

    def test_bounded_file_paths_and_read(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(m, 'BASE', Path(folder)):
            path = Path(folder)/'arm1_on/movement.json.gz'
            path.parent.mkdir()
            path.write_bytes(gzip.compress(json.dumps({'samples': [], 'obstacles_known': False}).encode()))
            self.assertEqual(m.read('arm1_on')['diagnostic_id'], 'arm1_on')
            self.assertEqual(len(m.index()['runs']), 1)
            with self.assertRaises(ValueError): m.read('../project')
            with self.assertRaises(ValueError): m.read('arm0_off')
            path.write_bytes(gzip.compress(b' ' * 16_000_001))
            with self.assertRaises(ValueError): m.read('arm1_on')

    def test_publish_requires_completed_run_and_binds_coordinates(self):
        import hashlib
        import os
        import time
        import local_analyst
        with tempfile.TemporaryDirectory() as folder:
            runs = Path(folder).resolve()
            run_path = runs/'train2_test/g00_c0/pro_s1_r0.json'
            run_path.parent.mkdir(parents=True)
            raw = json.dumps({'hero':'hobo','danger':0,'result':'win','wave':1,'waves':[]}).encode()
            run_path.write_bytes(raw)
            os.utime(run_path,(time.time()-10,time.time()-10))
            recording = runs/'coords.json'
            data = {'schema':'movement-v1','run_sha256':hashlib.sha256(raw).hexdigest(),
                    'arena_size':1400,'samples':[{'t':0,'pos':[1,2],'enemies':[]}], 'events':[]}
            recording.write_text(json.dumps(data))
            with patch.object(local_analyst,'RUNS',runs), patch.object(m,'REPLAYS',runs/'cache'), patch.object(m,'BASE',runs/'none'):
                row=m.publish(str(run_path.relative_to(runs)),recording)
                self.assertEqual(len(m.index()['runs']),1)
                self.assertEqual(m.read(row['id'])['samples'][0]['pos'],[1,2])
                self.assertEqual(m.publish(str(run_path.relative_to(runs)),recording)['id'],row['id'])
                data['run_sha256']='incorrect'
                recording.write_text(json.dumps(data))
                with self.assertRaises(ValueError): m.publish(str(run_path.relative_to(runs)),recording)
                run_path.write_text(json.dumps({'hero':'hobo','result':'running','wave':1,'waves':[]}))
                os.utime(run_path,(time.time()-10,time.time()-10))
                with self.assertRaises(ValueError): m.publish(str(run_path.relative_to(runs)),recording)

    def test_unpublished_partial_recording_is_invisible(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(m,'REPLAYS',Path(folder)), patch.object(m,'BASE',Path(folder)/'none'):
            identity='a'*64
            (Path(folder)/(identity+'.json.gz')).write_bytes(gzip.compress(b'{}'))
            self.assertEqual(m.index()['runs'],[])
            with self.assertRaises(ValueError):m.read(identity)

    def test_run_info_keeps_scope_zero_and_missing(self):
        run={'hero':'hobo','result':'win','weapons':[{'id':'future_gun','tier':3}],
             'dealt':{'old_gun':12,'future_gun':0},'waves':[{'w':1,'weapons':['old_gun:1'],'dealt':{'old_gun':12},'dmg':0}],
             'bought_log':[[1,'future_gun','weapon',0]]}
        info=m.run_info(run,'train2_x/g0/pro_s1_r0.json','hash')
        self.assertEqual(info['waves'][0]['weapons'],['old_gun:1'])
        self.assertEqual(info['waves'][0]['dmg'],0)
        self.assertIsNone(info['waves'][0]['sec'])
        self.assertEqual(info['final']['weapons'][0]['id'],'future_gun')
        self.assertEqual(info['final']['dealt']['future_gun'],0)
        self.assertEqual(info['purchases'][0]['price'],0)
        self.assertEqual(info['purchases'][0]['wave'],1)
        missing=m.run_info({'result':'death'},'path','hash')
        self.assertIsNone(missing['final']['dealt'])
        self.assertIsNone(missing['final']['weapons'])
        self.assertIsNone(missing['purchases'])

    def test_diagnostic_log_join_never_guesses_between_runs(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(m,'BASE',Path(folder)):
            arm=Path(folder)/'arm1_on';arm.mkdir()
            (arm/'movement.json.gz').write_bytes(gzip.compress(json.dumps({'samples':[]}).encode()))
            log=arm/'pro_s1_r0.json'
            log.write_text(json.dumps({'hero':'hobo','result':'probe','dealt':{'mop':0},'waves':[]}))
            info=m.read('arm1_on')['run_info']
            self.assertEqual(info['final']['dealt']['mop'],0)
            self.assertEqual(info['source']['association'],'single_log_in_diagnostic_arm')
            (arm/'pro_s2_r0.json').write_text(log.read_text())
            self.assertIsNone(m.read('arm1_on')['run_info'])

    def test_changed_or_broken_log_does_not_replace_recording_facts(self):
        with tempfile.TemporaryDirectory() as folder:
            log=Path(folder)/'pro_s1_r0.json'
            log.write_text(json.dumps({'result':'win','dealt':{'mop':1},'waves':[]}))
            self.assertIsNone(m.load_run_info(log,expected_sha='wrong'))
            log.write_text('{broken')
            self.assertIsNone(m.load_run_info(log))

    def test_published_run_info_survives_original_log_removal(self):
        import hashlib,os,time
        import local_analyst
        with tempfile.TemporaryDirectory() as folder:
            runs=Path(folder).resolve();log=runs/'train2_test/g00_c0/pro_s1_r0.json';log.parent.mkdir(parents=True)
            raw=json.dumps({'hero':'hobo','result':'win','wave':1,'waves':[], 'dealt':{'mop':42}}).encode()
            log.write_bytes(raw);os.utime(log,(time.time()-10,time.time()-10))
            recording=runs/'coords.json';recording.write_text(json.dumps({'schema':'movement-v1','run_sha256':hashlib.sha256(raw).hexdigest(),'arena_size':1400,'samples':[{'t':0,'pos':[1,2]}]}))
            with patch.object(local_analyst,'RUNS',runs),patch.object(m,'REPLAYS',runs/'cache'),patch.object(m,'BASE',runs/'none'):
                row=m.publish(str(log.relative_to(runs)),recording);log.unlink()
                self.assertEqual(m.read(row['id'])['run_info']['final']['dealt']['mop'],42)
                self.assertNotIn('run_info',m.index()['runs'][0])

    def test_prepare_cannot_touch_live_epoch(self):
        with self.assertRaises(ValueError): d.prepare(d.RUN)
        with self.assertRaises(ValueError): d.prepare(Path('/tmp/unapproved-diagnostic'))
        with self.assertRaises(ValueError): d.run_pair(max_wave=20)


if __name__ == '__main__': unittest.main()
