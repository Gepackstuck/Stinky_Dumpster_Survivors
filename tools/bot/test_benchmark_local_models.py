import json
import unittest

from benchmark_local_models import expected_metrics, path_exists, score


class BenchmarkTests(unittest.TestCase):
    def test_last_hit_is_not_dominant_damage_and_missing_is_not_zero(self):
        run = {"killer": "charger", "dashes": 0, "waves": [{"dmg": 9, "src": {"chaser": 8, "charger": 1}}, {"dmg": 12, "src": {"chaser": 10, "?": 2}}]}
        metrics = expected_metrics(run)
        self.assertEqual(metrics["dominant_source"], "chaser")
        self.assertEqual(metrics["killer"], "charger")
        self.assertEqual(metrics["dashes"], 0)
        self.assertIsNone(metrics["ults"])
        self.assertEqual(metrics["total_received"], 21)
        self.assertIsNone(expected_metrics({"waves": [{"dmg": 5}, {}]})["total_received"])

    def test_scoring_finds_wrong_metrics_bad_references_and_false_causes(self):
        run = {"hero": "hobo", "dashes": 2, "waves": []}
        report = {"metrics": expected_metrics(run), "facts": [{"text": "a", "paths": ["hero"]}, {"text": "b", "paths": ["absent"]}],
                  "hypotheses": [], "confirmed_causes": ["unsupported"], "missing_data": ["x", "y"]}
        report["metrics"]["dashes"] = 4
        result = score({"input": run, "expected": expected_metrics(run)}, json.dumps(report))
        self.assertEqual(result["metric_correct"], 9)
        self.assertEqual(result["bad_paths"], ["absent"])
        self.assertFalse(result["no_confirmed_causes"])

    def test_invalid_json_and_nested_references(self):
        run = {"waves": [{"src": {"chaser": 3}}]}
        self.assertTrue(path_exists(run, "waves[0].src.chaser"))
        self.assertFalse(path_exists(run, "waves[1].src"))
        result = score({"input": run, "expected": expected_metrics(run)}, '{"metrics":')
        self.assertFalse(result["json"])


if __name__ == "__main__":
    unittest.main()
