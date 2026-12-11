import datetime
import json
from pathlib import Path
import tempfile
import unittest

from dashboard_progress import build_progress, cli_defaults, estimate_eta, option, parse_segments, parse_status
from test_dashboard import make_run


STATUS = """# A/B: 12 объектов x 6 пар
- пачек готово: 1/72 (1%)
- идёт процессов: 2, на паузе: 0
- свободно ЦП: 30% (порог 10%)
- прошло: 5 мин, осталось примерно: 355 мин
память: хватает на 10 пачек
"""


class ProgressTests(unittest.TestCase):
    def test_analysis_window_is_distinct_from_stale_or_manual_pause(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            memory=root/'local_analysis/memory_window.json'
            memory.parent.mkdir()
            memory.write_text(json.dumps({'active':True,'expires_at':1100}))
            value=build_progress(str(root),str(root),[],{},now=1000,processes=[],status_text=STATUS,status_mtime=1,segments=[])
            self.assertTrue(value['phase']['analysis_wait'])
            self.assertFalse(value['phase']['manual_pause'])
            self.assertIsNone(value['phase']['eta']['seconds'])
            value=build_progress(str(root),str(root),[],{},now=1200,processes=[],status_text=STATUS,status_mtime=1,segments=[])
            self.assertFalse(value['phase']['analysis_wait'])

    def test_status_keeps_batch_and_time_units(self):
        value = parse_status(STATUS, 100, 120)
        self.assertEqual((value["done"], value["total"], value["running"]), (1, 72, 2))
        self.assertEqual(value["elapsed_sec"], 300)
        self.assertEqual(value["reported_eta_sec"], 355 * 60)
        self.assertFalse(value["stale"])
        self.assertTrue(parse_status(STATUS, 100, 146)["stale"])
        self.assertIsNone(parse_status("", 0, 100)["total"])

    def test_ps_path_does_not_include_scene_or_next_option(self):
        command = "Godot --path /tmp/project res://tools/bot/bot_runner.tscn -- --runs=2 --out=/tmp/project/runs"
        self.assertEqual(option(command, "--path"), "/tmp/project")
        self.assertEqual(option(command, "--runs"), "2")
        self.assertEqual(option(command, "--out"), "/tmp/project/runs")

    def test_log_midnight_and_step_transition(self):
        anchor = datetime.datetime(2026, 12, 11, 0, 1, 5).timestamp()
        text = "[23:59:00] Обучение v3: поколение 1 этап 1: 5/6 пачек\n[00:00:00] Обучение v3: поколение 1 этап 1: 6/6 пачек\n[00:01:00] Обучение v3: поколение 1 этап 2: 0/3 пачек"
        segments = parse_segments(text, anchor)
        self.assertEqual(len(segments), 2)
        self.assertEqual(segments[0]["ended_at"] - segments[0]["started_at"], 120)
        self.assertEqual(datetime.datetime.fromtimestamp(segments[0]["started_at"]).day, 10)
        self.assertEqual(segments[1]["kind"], "train2")

    def test_counter_reset_starts_new_timing_window(self):
        anchor = datetime.datetime(2026, 12, 11, 12, 2).timestamp()
        text = "[12:00:00] A/B: 2 объектов x 2 пар: 3/4 пачек\n[12:01:00] A/B: 2 объектов x 2 пар: 0/4 пачек"
        self.assertEqual(len(parse_segments(text, anchor)), 2)

    def test_eta_waits_for_samples_and_accounts_for_waiting(self):
        self.assertIsNone(estimate_eta([{"at": 0, "done": 0}, {"at": 30, "done": 1}], 300, 1, 72)["seconds"])
        marks = [{"at": 0, "done": 0}, {"at": 30, "done": 1}, {"at": 60, "done": 2}, {"at": 90, "done": 3}]
        self.assertEqual(estimate_eta(marks, 120, 3, 10)["seconds"], 280)
        self.assertEqual(estimate_eta(marks, 240, 3, 10)["seconds"], 560)
        self.assertIsNone(estimate_eta(marks, 120, 3, 10, blocked=True)["seconds"])
        self.assertEqual(estimate_eta(marks, 120, 10, 10)["seconds"], 0)

    def test_defaults_are_read_without_executing_training(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "train.py"
            path.write_text('ap.add_argument("--bench_every", type=int, default=4)\nraise RuntimeError("never execute")')
            self.assertEqual(cli_defaults(str(path))["--bench_every"], 4)

    def test_ab_is_after_trained_generation_and_two_runs_per_batch(self):
        with tempfile.TemporaryDirectory() as folder:
            root, runs = Path(folder), Path(folder) / "tools" / "_bot_runs"
            epoch = runs / "train2_test"
            epoch.mkdir(parents=True)
            now = datetime.datetime(2026, 12, 11, 12, 20).timestamp()
            (epoch / "meta.json").write_text(json.dumps({"pop": 16, "started": "2026-12-11 12:00:00"}))
            (epoch / "cma_state.json").write_text(json.dumps({"gen": 1}))
            output = runs / "ab_20261211_121500" / "item_battery"
            processes = [
                {"pid": 10, "parent": 1, "name": "train3.py", "command": "train3.py --pop 16 --bench_every 1", "elapsed_sec": 1200, "paused": False},
                {"pid": 11, "parent": 10, "name": "ab_rotate.py", "command": "ab_rotate.py --batch 12 --pairs 6", "elapsed_sec": 300, "paused": False},
                {"pid": 12, "parent": 11, "name": "ab.py", "command": "ab.py --pairs 6", "elapsed_sec": 300, "paused": False},
                *[{"pid": 20 + i, "parent": 12, "name": "worker", "elapsed_sec": 200, "paused": False,
                   "command": f"Godot --seed={500+i} --runs=2 --out={output} --ab=item:battery --heroes=all"} for i in range(2)]
            ]
            records = [make_run(500, run=0), make_run(500, run=1), make_run(501, run=0)]
            for record in records:
                record["src"].update(dir="ab_20261211_121500", sub="item_battery", mtime=now - 10)
            value = build_progress(str(root), str(runs), records, {"dir": "train2_test"}, now=now, processes=processes,
                                   status_text=STATUS, status_mtime=now - 1, segments=[])
            self.assertEqual(value["phase"]["kind"], "ab")
            self.assertEqual(value["generation"]["number"], 1)
            self.assertEqual(value["generation"]["trained"], 1)
            self.assertTrue(value["generation"]["linked"])
            self.assertEqual(value["generation"]["training_total"], 144)
            self.assertEqual((value["phase"]["runs_done"], value["phase"]["runs_total"]), (3, 144))
            self.assertEqual(sorted(r["done"] for r in value["workers"]), [1, 2])
            self.assertIsNone(value["phase"]["eta"]["seconds"])
            paused_file = root / "tools" / "bot" / "PAUSE"
            paused_file.parent.mkdir()
            paused_file.touch()
            value = build_progress(str(root), str(runs), records, {"dir": "train2_test"}, now=now, processes=processes,
                                   status_text=STATUS, status_mtime=now - 1, segments=[])
            self.assertTrue(value["phase"]["manual_pause"])
            self.assertIsNone(value["phase"]["eta"]["seconds"])
            paused_file.unlink()
            value = build_progress(str(root), str(runs), records, {"dir": "train2_test"}, now=now, processes=processes,
                                   status_text=STATUS.replace("1/72", "72/72"), status_mtime=now - 1, segments=[])
            self.assertTrue(value["phase"]["incomplete_results"])
            self.assertIsNone(value["phase"]["eta"]["seconds"])
            self.assertIsNone(value["generation"]["next_eta_sec"])

    def test_new_farm_does_not_inherit_training_counters(self):
        with tempfile.TemporaryDirectory() as root:
            process = {"pid": 1, "parent": 0, "name": "farm.py", "command": "farm.py", "elapsed_sec": 2, "paused": False}
            old = STATUS.replace("A/B: 12 объектов x 6 пар", "Обучение v3: поколение 1 этап 2")
            value = build_progress(root, root, [], {}, now=1000, processes=[process], status_text=old, status_mtime=999, segments=[])
            self.assertEqual(value["phase"]["kind"], "farm")
            self.assertIsNone(value["phase"]["done"])
            self.assertIsNone(value["phase"]["total"])
            self.assertIsNone(value["phase"]["eta"]["seconds"])

    def test_idle_processes_do_not_show_old_pool_as_current(self):
        with tempfile.TemporaryDirectory() as root:
            value = build_progress(root, root, [], {}, now=1000, processes=[], status_text=STATUS, status_mtime=1, segments=[])
            self.assertEqual(value["phase"]["kind"], "transition")
            self.assertIsNone(value["phase"]["done"])
            self.assertIsNone(value["phase"]["eta"]["seconds"])
            self.assertFalse(value["generation"]["linked"])




class FrozenGateProgressTests(unittest.TestCase):
    def test_gate_counts_only_current_control_not_whole_epoch(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);runs=root/'tools/_bot_runs';epoch=runs/'train2_test'
            (epoch/'frozen').mkdir(parents=True);(epoch/'frozen/manifest.json').write_text('{}')
            (epoch/'gate_g0001').mkdir()
            (epoch/'gate_g0001/plan.json').write_text(json.dumps({'conditions':[[1,'hobo',0],[2,'cat',5]]}))
            (epoch/'meta.json').write_text(json.dumps({'pop':16,'started':'2026-12-11 12:00:00'}))
            (epoch/'cma_state.json').write_text(json.dumps({'gen':1}))
            now=datetime.datetime(2026,12,11,12,20).timestamp()
            records=[]
            for i,sub in enumerate(['g00_c00','gate_g0000','gate_g0001','gate_g0001']):
                r=make_run(i);r['src'].update(dir='train2_test',sub=sub,path=f'train2_test/{sub}/A/pro_s{i}_r0.json');records.append(r)
            worker_out=epoch/'gate_g0001/A'
            processes=[{'pid':10,'parent':1,'name':'train3.py','command':f'train3.py --resume_dir {epoch}','elapsed_sec':500,'paused':False},
                       {'pid':20,'parent':10,'name':'worker','command':f'Godot --path {root} --out={worker_out} --seed=2 --runs=1','elapsed_sec':100,'paused':False}]
            status=STATUS.replace('A/B: 12 объектов x 6 пар','Допуск чемпиона: поколение 2, 2 пары').replace('1/72','2/4')
            value=build_progress(str(root),str(runs),records,{'dir':'train2_test'},now=now,processes=processes,status_text=status,status_mtime=now-1,segments=[])
            phase=value['phase']
            self.assertEqual(phase['kind'],'gate');self.assertEqual((phase['runs_done'],phase['runs_total']),(2,4))
            self.assertTrue(value['generation']['linked'])
            self.assertEqual([x['kind'] for x in value['generation']['steps']],['train1','train2','gate','bench'])
            self.assertEqual(value['workers'][0]['done'],1)


if __name__ == "__main__":unittest.main()
