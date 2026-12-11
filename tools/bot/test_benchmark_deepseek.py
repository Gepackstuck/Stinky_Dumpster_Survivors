import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from benchmark_deepseek import credential, request_body, reserve_cost, run, usage_cost


class DeepSeekBenchmarkTests(unittest.TestCase):
    def test_existing_opencode_key_stays_in_memory(self):
        account = [{"integrationID": "deepseek", "active": True, "value": {"type": "key", "key": "private-test-value"}}]
        with patch.dict("os.environ", {}, clear=True), patch("benchmark_deepseek.subprocess.check_output", return_value=json.dumps(account)):
            self.assertEqual(credential(), "private-test-value")

    def test_price_accounts_for_cache_and_output(self):
        # 2026-12-11 12:00 UTC is outside the peak windows.
        usage = {"prompt_tokens": 1000, "completion_tokens": 100, "prompt_cache_hit_tokens": 500}
        cost = usage_cost(usage, 1796990400)
        self.assertAlmostEqual(cost["usd"], (500*.15 + 500*.003 + 100*.6)/1e6)
        self.assertAlmostEqual(cost["peak_upper_usd"], cost["usd"]*2)

    def test_request_has_no_tools_and_reserves_peak_ceiling(self):
        body = request_body({"input": {"hero": "hobo"}})
        self.assertEqual(body["thinking"], {"type": "disabled"})
        self.assertNotIn("tools", body)
        self.assertGreater(reserve_cost(body), body["max_tokens"]*1.2/1e6)

    def test_uncertain_paid_attempt_is_not_reissued(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp)/"source", Path(tmp)/"out"
            source.mkdir()
            cases = [{"id": str(i), "kind": "real", "input": {}, "expected": {}} for i in range(24)]
            (source/"cases.json").write_text(json.dumps(cases))
            with patch("benchmark_deepseek.credential", return_value="private"), patch("benchmark_deepseek.call", side_effect=TimeoutError) as call:
                with self.assertRaises(RuntimeError):
                    run(source, out, .15)
                self.assertEqual(call.call_count, 1)
                with self.assertRaises(RuntimeError):
                    run(source, out, .15)
                self.assertEqual(call.call_count, 2)
            ledger = json.loads((out/"budget.json").read_text())
            self.assertEqual(set(ledger["attempts"]), {"0", "1"})
            self.assertTrue(all(v["status"] == "uncertain_no_retry" for v in ledger["attempts"].values()))

    def test_budget_is_checked_before_network_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp)/"source", Path(tmp)/"out"
            source.mkdir()
            cases = [{"id": str(i), "kind": "real", "input": {}, "expected": {}} for i in range(24)]
            (source/"cases.json").write_text(json.dumps(cases))
            with patch("benchmark_deepseek.credential", return_value="private"), patch("benchmark_deepseek.call") as call:
                with self.assertRaises(RuntimeError):
                    run(source, out, .000001)
                call.assert_not_called()


if __name__ == "__main__":
    unittest.main()
