import unittest
import behavior_diagnostic as d


class BehaviorDiagnosticTests(unittest.TestCase):
    def test_normalization_uses_recorded_time_and_wave_hp(self):
        run = {'hero': 'hobo', 'danger': 0, 'result': 'win', 'game_sec': 180, 'max_hp_end': 40,
               'styles': {'melee': .8, 'ranged': .2}, 'waves': [
                   {'w': 2, 'sec': 30, 'dmg': 10, 'max_hp': 20, 'kills': 10, 'earned': 0, 'src': {'x': 7}, 'min_hp_ratio': 0},
                   {'w': 3, 'sec': 30, 'dmg': 20, 'max_hp': 40, 'kills': 20, 'earned': 10, 'src': {'x': 9}, 'min_hp_ratio': .5}]}
        r = d.run_metrics('train2_x/g00_c0/pro_s1_r0.json', run)
        self.assertEqual(r['damage_per_recorded_min'], 30)
        self.assertEqual(r['hp_capacity_units'], 1)
        self.assertEqual(r['damage_per_end_hp'], .75)
        self.assertEqual(r['source_event_damage'], 16)
        self.assertEqual(r['source_minus_hp_samples'], -14)
        self.assertEqual(r['net_earned_per_recorded_min'], 10)
        self.assertEqual(r['min_hp_ratio'], 0)
        self.assertTrue(r['first_wave_missing'])
        self.assertIsNone(r['healing'])
        self.assertIsNone(r['out_of_effective_range_sec'])

    def test_missing_is_not_zero_and_outcomes_are_separate(self):
        self.assertIsNone(d.total([], 'dmg'))
        self.assertIsNone(d.total([{'dmg': 0}, {}], 'dmg'))
        self.assertEqual(d.total([{'dmg': 0}], 'dmg'), 0)
        self.assertIsNone(d.ratio(5, 0))
        self.assertEqual(d.ratio(0, 5), 0)
        for outcome in ('death', 'timeout', 'stuck', 'win'):
            r = d.run_metrics('train2_x/gate_g00/A/pro_s1_r0.json', {'result': outcome})
            self.assertEqual(r['result'], outcome)
            self.assertEqual(r['kind'], 'gate')
            self.assertIsNone(r['boss_hp_remaining'])
            self.assertIsNone(r['hit_count'])


if __name__ == '__main__': unittest.main()
