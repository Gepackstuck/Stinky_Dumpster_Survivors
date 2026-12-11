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

    def test_prepare_cannot_touch_live_epoch(self):
        with self.assertRaises(ValueError): d.prepare(d.RUN)
        with self.assertRaises(ValueError): d.prepare(Path('/tmp/unapproved-diagnostic'))
        with self.assertRaises(ValueError): d.run_pair(max_wave=20)


if __name__ == '__main__': unittest.main()
