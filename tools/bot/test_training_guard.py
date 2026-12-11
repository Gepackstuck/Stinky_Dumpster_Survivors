import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from training_guard import ChampionStore, atomic_json, compare, digest, freeze, policy_tag, trend, verify
import ceiling


class TrainingGuardTests(unittest.TestCase):
    def test_trend_regression_improvement_plateau_and_small_sample(self):
        def samples(values):
            return [{str(k): x for k in range(6)} for x in values]
        self.assertEqual(trend(samples([.7] * 4 + [.2] * 4))["status"], "regression")
        self.assertEqual(trend(samples([.2] * 4 + [.7] * 4))["status"], "improvement")
        self.assertEqual(trend(samples([.2] * 8))["status"], "plateau")
        self.assertEqual(trend(samples([.2] * 7))["status"], "insufficient_data")
        noisy = [{str(k): .5 for k in range(6)} for _ in range(4)] + [{str(k): k / 5 for k in range(6)} for _ in range(4)]
        self.assertEqual(trend(noisy)["status"], "insufficient_data")

    def test_atomic_pair_recovers_after_interrupted_publication(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            source.mkdir()
            for name in ("brain.json", "policy.json"):
                atomic_json(source / name, {"v": 1})
            store = ChampionStore(tmp)
            first, _ = store.save(source, {}, {}, initial=True)
            with self.assertRaises(ValueError):
                store.save(source, {}, {"accepted": False})
            with patch("training_guard.os.replace", side_effect=OSError("power loss")):
                with self.assertRaises(OSError):
                    store.save(source, {}, {"accepted": True})
            self.assertEqual(ChampionStore(tmp).current()[0], first)
            (first / "policy.json").write_text('{}')
            with self.assertRaises(RuntimeError):
                store.current()

    def test_freeze_ignores_changed_global_source_but_detects_snapshot_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "accepted.json"
            source.write_text('{"ENEMY_HP_MULT": 1.3}')
            frozen = freeze(tmp, source)
            source.write_text('{}')
            self.assertEqual(freeze(tmp, source), frozen)
            manifest = Path(tmp) / "frozen/manifest.json"
            (manifest.parent / "balance.json").write_text('{}')
            with self.assertRaises(RuntimeError):
                verify(manifest)

    def test_actual_pairs_and_tags_are_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("brain.json", "policy.json"):
                atomic_json(folder / name, {})
            frozen = {"balance_sha256": "balance", "code_sha256": "code"}
            conditions = [(i, "hobo", i % 6) for i in range(48)]
            def rows(result):
                return [{"seed": i, "hero": h, "danger": d, "run": 0, "skill": "pro", "explore": 0,
                         "policy_tag": policy_tag(folder), "balance_tag": "tag", "experiment_balance": "balance",
                         "experiment_code": "code", "result": result} for i, h, d in conditions]
            a, b = rows("death"), rows("win")
            result = compare(a, b, conditions, folder, folder, frozen, "tag")
            self.assertEqual(result["n"], 48)
            self.assertLess(result["p"], .001)
            self.assertFalse(result["accepted"])  # Only the gate may publish.
            self.assertEqual(compare(a, b[:-1], conditions, folder, folder, frozen, "tag")["status"], "insufficient_data")
            b[0]["hero"] = "cat"
            self.assertEqual(compare(a, b, conditions, folder, folder, frozen, "tag")["status"], "invalid_pairs")

    def test_legacy_or_mixed_generations_cannot_converge(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertFalse(ceiling.converged(tmp)[0])
            for i in range(8):
                atomic_json(Path(tmp) / f"generation_{i:04d}.json", {"gen": i, "balance_sha256": str(i // 4), "code_sha256": "x", "protocol": "p", "condition_rates": {str(k): .5 for k in range(6)}})
            self.assertEqual(ceiling.assessment(tmp)["status"], "insufficient_data")

    def test_gate_worse_candidate_and_resume_keep_champion(self):
        from champion_gate import review
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            frozen = freeze(folder, None)
            initial, candidate = folder / "initial", folder / "candidate"
            for source, value in ((initial, 0), (candidate, 1)):
                source.mkdir()
                for name in ("brain.json", "policy.json"):
                    atomic_json(source / name, {"value": value})
            store = ChampionStore(folder)
            original, _ = store.save(initial, frozen, {}, initial=True)
            def fake_pool(title, jobs, n_jobs, status):
                for cmd, _, label in jobs():
                    args = dict(arg[2:].split("=", 1) for arg in cmd if arg.startswith("--") and "=" in arg)
                    arm = "A" if label.endswith("A") else "B"
                    r = {"seed": int(args["seed"]), "hero": args["heroes"], "danger": int(args["dangers"]),
                         "run": 0, "skill": "pro", "explore": 0, "policy_tag": policy_tag(Path(args["brain"]).parent),
                         "balance_tag": hashlib.md5((folder / "frozen/balance.json").read_bytes()).hexdigest()[:10],
                         "experiment_balance": frozen["balance_sha256"], "experiment_code": frozen["code_sha256"],
                         "result": "win" if arm == "A" else "death", "waves": [], "wave": 15, "hp_end_ratio": 0}
                    atomic_json(Path(args["out"]) / f"pro_s{r['seed']}_r0.json", r)
            result = review(folder, candidate, 0, ["hobo"] * 8, 1, fake_pool, lambda: "")
            self.assertEqual(result["status"], "regression")
            self.assertEqual(store.current()[0], original)
            self.assertEqual(review(folder, candidate, 0, ["hobo"] * 8, 1, fake_pool, lambda: ""), result)


if __name__ == "__main__":
    unittest.main()
