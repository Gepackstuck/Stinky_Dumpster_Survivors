import unittest

from dashboard import compact, defeat_stats, run_card, victory_stats


def make_run(index, result="win", hero="hobo", danger=0, **extra):
    raw = {"hero": hero, "danger": danger, "result": result, "wave": 15, "level": 20,
           "seed": index, "run": 0, "weapons": [{"id": "bottle", "tier": 1}],
           "items": {}, "waves": [], **extra}
    return compact(raw, {"dir": "train2_test", "sub": "g02_c4", "mtime": index, "kind": "train"})


class VictoryStatsTests(unittest.TestCase):
    def test_averages_use_only_wins_with_recorded_metric(self):
        runs = [make_run(1, hp_end_ratio=.8, kills=100, dealt={"bottle": 200}, game_sec=120),
                make_run(2, kills=0, dealt={"bottle": 0}, game_sec=0),
                make_run(3, result="death", hp_end_ratio=0, kills=9000, dealt={"bottle": 9000})]
        stats = victory_stats(runs)
        self.assertEqual(stats["n"], 2)
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["rate"], 66.7)
        self.assertEqual(stats["averages"]["hp_pct"], 80)
        self.assertEqual(stats["metric_n"]["hp_pct"], 1)
        self.assertEqual(stats["averages"]["kills"], 50)
        self.assertEqual(stats["averages"]["duration"], 60)
        self.assertEqual(stats["averages"]["damage"], 100)
        self.assertIsNone(stats["averages"]["max_hp"])

    def test_equipment_counts_presence_per_run_and_copies_separately(self):
        runs = [make_run(1, weapons=[{"id": "bottle", "tier": 1}, {"id": "bottle", "tier": 3}], items={"battery": 3, "pot": 0}),
                make_run(2, weapons=[{"id": "mosin", "tier": 2}], items={"battery": 1}),
                make_run(3, result="death", items={"pot": 20})]
        stats = victory_stats(runs)
        bottle = next(r for r in stats["weapons"] if r["id"] == "bottle")
        self.assertEqual(bottle["n"], 1)
        self.assertEqual(bottle["share"], 50)
        self.assertEqual(stats["items"], [{"id": "battery", "n": 2, "copies": 4, "share": 100}])

    def test_group_rates_keep_losses_in_denominator(self):
        stats = victory_stats([make_run(1), make_run(2, result="death"), make_run(3, hero="rat", danger=5)])
        hobo = next(r for r in stats["heroes"] if r["id"] == "hobo")
        self.assertEqual((hobo["wins"], hobo["n"], hobo["rate"]), (1, 2, 50))
        self.assertEqual(stats["danger"][0]["rate"], 50)
        self.assertEqual(stats["danger"][5]["rate"], 100)
        self.assertIsNone(stats["danger"][1]["rate"])

    def test_recent_limit_does_not_limit_summary(self):
        stats = victory_stats([make_run(i) for i in range(30)])
        self.assertEqual(stats["n"], 30)
        self.assertEqual(len(stats["recent"]), 25)
        self.assertEqual([r["t"] for r in stats["recent"]], list(range(29, 4, -1)))
        self.assertEqual(len({r["id"] for r in stats["recent"]}), 25)

    def test_empty_and_no_wins_do_not_invent_zero_averages(self):
        for runs in ([], [make_run(1, result="death")]):
            stats = victory_stats(runs)
            self.assertEqual(stats["n"], 0)
            self.assertEqual(stats["recent"], [])
            self.assertTrue(all(v is None for v in stats["averages"].values()))

    def test_details_preserve_cards_wave_metrics_and_identity(self):
        run = make_run(7, waves=[{"w": 3, "min_hp_ratio": .5, "earned": 40, "dmg": 9, "kills": 30, "sec": 26}],
                       cards=[[3, 5, "damage", 2, ["damage:2"]]], max_hp_end=80)
        card = run_card(run, details=True)
        self.assertEqual((card["generation"], card["candidate"]), (3, "c4"))
        self.assertEqual(card["cards"], [{"wave": 3, "level": 5, "id": "damage", "tier": 2}])
        self.assertEqual(card["waves"][0]["hp"], .5)
        self.assertEqual(card["metrics"]["taken"], 9)
        self.assertEqual(card["metrics"]["earned"], 40)
        partial = make_run(8, waves=[{"w": 1, "earned": 20}, {"w": 2}], level=None)
        self.assertIsNone(partial["metrics"]["taken"])
        self.assertIsNone(partial["metrics"]["earned"])
        self.assertIsNone(victory_stats([partial])["averages"]["level"])


class DefeatStatsTests(unittest.TestCase):
    def test_defeats_exclude_wins_and_intentional_probe_runs(self):
        runs = [make_run(1), make_run(2, "death", wave=5), make_run(3, "timeout", wave=8),
                make_run(4, "stuck", wave=2), make_run(5, "probe", wave=3)]
        stats = defeat_stats(runs)
        self.assertEqual((stats["n"], stats["total"], stats["rate"], stats["mean_wave"]), (3, 5, 60, 5))
        self.assertEqual(stats["results"], {"death": 1, "timeout": 1, "stuck": 1})
        self.assertEqual([r["t"] for r in stats["recent"]], [4, 3, 2])
        self.assertEqual(defeat_stats([])["recent"], [])
        self.assertIsNone(defeat_stats([])["mean_wave"])

    def test_details_keep_last_killer_separate_from_total_received_damage(self):
        run = make_run(6, "death", killer="charger", waves=[
            {"w": 3, "min_hp_ratio": .5, "src": {"chaser": 20, "charger": 2}},
            {"w": 4, "min_hp_ratio": 0, "src": {"chaser": 10, "charger": 3}}])
        card = defeat_stats([run])["recent"][0]
        self.assertEqual(card["killer"], "charger")
        self.assertEqual(card["received"], {"chaser": 30, "charger": 5})
        self.assertEqual(card["waves"][-1]["src"], {"chaser": 10, "charger": 3})
        missing = defeat_stats([make_run(7, "death")])["recent"][0]
        self.assertEqual(missing["killer"], "")
        self.assertEqual(missing["received"], {})

    def test_recent_limit_does_not_limit_total_defeats(self):
        stats = defeat_stats([make_run(i, "death", wave=2) for i in range(30)])
        self.assertEqual(stats["n"], 30)
        self.assertEqual(len(stats["recent"]), 25)
        self.assertEqual([r["t"] for r in stats["recent"]], list(range(29, 4, -1)))
        self.assertEqual(stats["results"]["death"], 30)


if __name__ == "__main__":
    unittest.main()
