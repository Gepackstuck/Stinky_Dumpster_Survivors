import json
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import benchmark_local_pair as pair


class LocalPairTests(unittest.TestCase):
    def test_saved_context_rejects_changed_journals(self):
        import analyst_evidence
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            (source / "cases.json").write_text("[]")
            rows = {"real_00": {"calculated_facts": {}}}
            protocol = {"source_sha256": hashlib.sha256(b"[]").hexdigest(),
                        "evidence_sha256": hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
                        "evidence_source_hashes": {}}
            (source / "evidence.json").write_text(json.dumps(rows))
            (source / "protocol.json").write_text(json.dumps(protocol))
            with patch.object(pair, "SOURCE", source), patch.object(pair, "SAVED_EVIDENCE", source), \
                 patch.object(analyst_evidence, "source_hashes", return_value={}):
                self.assertEqual(pair.saved_evidence([{"case": {"id": "real_00"}}])[0], rows)
                (source / "cases.json").write_text("changed")
                with self.assertRaisesRegex(RuntimeError, "Journals changed"):
                    pair.saved_evidence([{"case": {"id": "real_00"}}])

    def test_single_summary_does_not_add_saved_draft_latency(self):
        score = {"errors": [], "metric_correct": 10, "bad_paths": [], "paths_total": 2, "json": True, "shape": True}
        record = {"case_id": "real_00", "draft_wall_sec": 100, "wall_sec": 2, "pair_composed_wall_sec": None,
                  "score": score, "api": {"prompt_eval_count": 500}, "peak_ollama_rss_bytes": 1024, "bot_interference": False}
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            (output / "responses").mkdir()
            data = {"protocol.json": {"model": pair.DRAFT_MODEL, "mode": "single_gemma_with_evidence"},
                    "environment.json": {"started": 1, "pause_preexisting": False},
                    "restored.json": {"at": 4, "pause_exists": False, "models": {"models": []}},
                    "load.json": {"wall_sec": 1},
                    f"responses/{pair.DRAFT_MODEL.replace(':', '_')}_real_00.json": record}
            for name, value in data.items():
                (output / name).write_text(json.dumps(value))
            with patch.object(pair, "prepare_inputs", return_value=[{"case": {"id": "real_00"}, "draft": {}}]), \
                 patch.object(pair.bench, "score", return_value=score):
                summary = pair.summarize(output)
            self.assertEqual(summary["median_response_sec"], 2)
            self.assertEqual(summary["total_response_sec"], 2)
            self.assertNotIn("median_composed_pair_sec", summary)

    def test_single_model_gets_same_evidence_without_draft_or_expected(self):
        evidence = {"calculated_facts": {"metrics": {"wave": 6}}, "mechanics": {"scope": "limited"}}
        case = {"input": {"wave": 6}, "expected": {"secret_reference": True}}
        messages = pair.single_messages(case, evidence)
        payload = json.loads(messages[1]["content"])
        self.assertEqual(payload, {"journal": case["input"], "evidence": evidence})
        self.assertNotIn("draft", payload)
        self.assertNotIn("secret_reference", str(messages))
        self.assertNotIn(pair.CRITIC, messages[0]["content"])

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
