import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import benchmark_local_pair as pair


class LocalPairTests(unittest.TestCase):
    def test_inference_failure_unloads_model_and_restores_owned_pause(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "tools/bot").mkdir(parents=True)
            source = root / "source"
            source.mkdir()
            (source / "cases.json").write_text("[]")
            row = {"case": {"id": "real_00", "input": {}}, "draft": {}, "draft_wall_sec": 1, "draft_sha256": "test"}
            def request(route, *args, **kwargs):
                return {"/api/ps": {"models": []}, "/api/show": {"details": {}}}.get(route, {})
            with patch.object(pair, "ROOT", root), patch.object(pair, "SOURCE", source), \
                 patch.object(pair, "prepare_inputs", return_value=[row]), patch.object(pair, "verify", return_value={}), \
                 patch.object(pair.bench, "request", side_effect=request), \
                 patch.object(pair.bench, "process_sample", return_value={"bot_count": 0}), \
                 patch.object(pair.bench, "unload") as unload, \
                 patch.object(pair.bench, "analyse", side_effect=RuntimeError("inference failed")):
                output = root / "output"
                with self.assertRaisesRegex(RuntimeError, "inference failed"):
                    pair.run(output)
                unload.assert_called_once_with(pair.MODEL)
                self.assertFalse((root / "tools/bot/PAUSE").exists())
                self.assertFalse(json.loads((output / "restored.json").read_text())["pause_exists"])

    def test_critic_gets_raw_input_and_draft_without_expected_answers(self):
        case = {"input": {"result": "win", "killer": ""}, "expected": {"secret_reference": True}}
        messages = pair.critic_messages(case, {"facts": [{"text": "death"}]})
        payload = json.loads(messages[1]["content"])
        self.assertEqual(payload["journal"], case["input"])
        self.assertEqual(payload["draft"]["facts"][0]["text"], "death")
        self.assertNotIn("secret_reference", str(messages))

    def test_pause_cleanup_preserves_someone_elses_marker(self):
        with tempfile.TemporaryDirectory() as folder:
            pause = Path(folder) / "PAUSE"
            pause.write_text("other owner")
            pair.restore_pause(pause, "our marker")
            self.assertTrue(pause.exists())
            pause.write_text("our marker")
            pair.restore_pause(pause, "our marker")
            self.assertFalse(pause.exists())

    def test_scores_reference_original_journal_not_wrapper_or_draft(self):
        case = {"input": {"result": "win", "waves": [{"dmg": 3}]}, "expected": {}}
        report = {"metrics": {}, "facts": [{"text": "ok", "paths": ["waves[0].dmg"]},
                   {"text": "wrong", "paths": ["draft.metrics.wave"]}],
                  "hypotheses": [], "confirmed_causes": [], "missing_data": ["positions", "timings"]}
        scored = pair.bench.score(case, json.dumps(report))
        self.assertEqual(scored["bad_paths"], ["draft.metrics.wave"])


if __name__ == "__main__":
    unittest.main()
