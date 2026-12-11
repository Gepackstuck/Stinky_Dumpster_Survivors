import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import balance_lab as lab
from training_guard import atomic_json, code_hash, digest, gate_decision, survival_evidence, verify


class CoevolutionTests(unittest.TestCase):
    def test_new_round_keeps_aa_controls_and_fresh_seeds(self):
        m={'catalog':{'heroes':['hobo','cat','clerk']},'seed_offset':100_000_000}
        plan={'phase':'reference','reps':1}
        jobs=list(lab.tasks(m,plan))
        self.assertTrue(any(arm=='R1' for arm,c in jobs))
        self.assertTrue(any(arm=='R2' for arm,c in jobs))
        self.assertTrue(all(c['seed']>=140_000_000 for arm,c in jobs))

    def test_priority_trials_apply_real_changes_without_early_acceptance(self):
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp);atomic_json(base/'balance.json',{})
            lab.seed_priority_trials(base,{'screen_reps':1})
            plans=lab.plans(base)
            self.assertEqual(len(plans),4)
            self.assertTrue(all(p['phase']=='screen' and p['status']=='queued' for p in plans))
            self.assertFalse((base/'accepted.json').exists())
            for p in plans:
                self.assertEqual(digest(base/p['balance']),p['balance_sha256'])
            lab.seed_priority_trials(base,{'screen_reps':1})
            self.assertEqual(len(lab.plans(base)),4)

    def test_numeric_knobs_are_independent_bounded_and_discrete(self):
        baseline={}
        cases=[({'kind':'integer','id':'WAVE_GROUP_SIZE_BASE','step':1,'factor':1.05},'_lab_integer'),
               ({'kind':'enemies','id':'chaser','stat':'speed','factor':.95},'_lab_enemy'),
               ({'kind':'enemies','id':'bruiser','stat':'hp','factor':1.05},'_lab_enemy'),
               ({'kind':'weapons','id':'slingshot','stat':'cooldown','factor':1.05},'_lab_weapon'),
               ({'kind':'weapons','id':'pipe_gun','stat':'pellets','step':-1,'factor':.95},'_lab_weapon_integer'),
               ({'kind':'global','id':'WAVE_SPEED_GROWTH','factor':1.05},'_lab_global')]
        for spec, key in cases:
            value=lab.materialize(baseline,spec)
            self.assertEqual(set(value),{key})
        self.assertEqual(baseline,{})
        for spec in ({'kind':'global','id':'UI_SCALE','factor':1.05},
                     {'kind':'weapons','id':'slingshot','stat':'script','factor':1.05},
                     {'kind':'integer','id':'WAVE_GROUP_SIZE_BASE','step':100,'factor':1.05}):
            with self.assertRaises(ValueError):lab.materialize({},spec)

    def test_search_covers_weapon_cooldown_and_both_enemy_directions(self):
        manifest={'catalog':{'heroes':['hobo'],'weapons':['slingshot'],'items':['pot'],'enemies':['chaser']},
                  'parameters':{'global':list(lab.GLOBAL_KEYS),'weapons':{'slingshot':['damage','cooldown']}}}
        specs=lab.candidate_specs(manifest,{},[])
        self.assertEqual({s['factor'] for s in specs if s['kind']=='enemies' and s['stat']=='speed'},{.95,1.05})
        self.assertTrue(any(s.get('stat')=='cooldown' for s in specs))
        self.assertEqual({s['step'] for s in specs if s['id']=='WAVE_GROUP_SIZE_BASE'},{-1,1})

    def test_zero_win_survival_can_improve_without_declaring_mastery(self):
        def row(wave, hero, danger):
            return {'hero':hero,'danger':danger,'result':'death','wave':wave,'waves':[{'w':wave,'sec':30,'min_hp_ratio':.2}]}
        pairs=[(row(4,'hobo',i%6),row(6,'hobo',i%6)) for i in range(60)]
        result={'status':'pending_threshold','n':60,'win_a':0,'win_b':0,'p':1.,'survival':survival_evidence(pairs)}
        approved=gate_decision(result,.025)
        self.assertTrue(approved['accepted'])
        self.assertEqual(approved['acceptance_endpoint'],'survival')
        self.assertEqual(approved['win_b'],0)
        self.assertFalse(gate_decision({**result,'n':12},.025)['accepted'])
        harmful={**result,'survival':{**result['survival'],'by_danger':{'0':-.6}}}
        self.assertFalse(gate_decision(harmful,.025)['accepted'])
        self.assertFalse(survival_evidence([({}, {})])['available'])

    def test_frozen_source_can_be_a_preserved_private_project(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);project=root/'project';project.mkdir()
            (project/'project.godot').write_text('test')
            folder=root/'epoch/frozen';folder.mkdir(parents=True)
            atomic_json(folder/'balance.json',{})
            atomic_json(folder/'manifest.json',{'project_root':str(project),'code_sha256':code_hash(project),'balance_sha256':digest(folder/'balance.json')})
            self.assertEqual(verify(folder/'manifest.json')['project_root'],str(project))
            (project/'project.godot').write_text('changed')
            with self.assertRaises(RuntimeError):verify(folder/'manifest.json')

    def test_rotation_keeps_old_versions_and_requires_finished_experiment(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);base=root/'versions/v0000';base.mkdir(parents=True)
            epoch=root/'epoch';atomic_json(epoch/'champions/current.json',{'version':'new'})
            atomic_json(root/'active.json',{'session':'v0000'})
            m={'source_epoch':str(epoch),'champion':'old','round':0}
            atomic_json(base/'manifest.json',m)
            def prepare(target,source,number):
                target.mkdir(parents=True)
                atomic_json(target/'manifest.json',{'code_sha256':'pinned'})
            done=[{'id':'reference','status':'complete'},{'id':'variant','status':'complete'}]
            with patch.object(lab,'BASE',root),patch.object(lab,'plans',return_value=[{'id':'variant','status':'running'}]),patch.object(lab,'prepare') as build:
                self.assertFalse(lab.roll_forward(base,m));build.assert_not_called()
            atomic_json(base/'next_epoch.json',{'status':'training'})
            with patch.object(lab,'BASE',root),patch.object(lab,'plans',return_value=done),patch.object(lab,'prepare') as build:
                self.assertFalse(lab.roll_forward(base,m));build.assert_not_called()
            (base/'next_epoch.json').unlink()
            with patch.object(lab,'BASE',root),patch.object(lab,'plans',return_value=done),patch.object(lab,'prepare',side_effect=prepare),patch.object(lab,'check'),patch.object(lab.subprocess,'run'):
                self.assertTrue(lab.roll_forward(base,m))
            self.assertEqual(json.loads((root/'active.json').read_text())['session'],'v0001')
            self.assertTrue((base/'manifest.json').exists())
            self.assertTrue((root/'versions/v0001/import_ready.json').exists())


if __name__=='__main__':unittest.main()
