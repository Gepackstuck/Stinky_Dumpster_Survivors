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

    def test_prepare_cannot_touch_live_epoch(self):
        with self.assertRaises(ValueError): d.prepare(d.RUN)
        with self.assertRaises(ValueError): d.prepare(Path('/tmp/unapproved-diagnostic'))
        with self.assertRaises(ValueError): d.run_pair(max_wave=20)


if __name__ == '__main__': unittest.main()
