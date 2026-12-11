import os
from pathlib import Path
import signal
import tempfile
import unittest
from unittest.mock import patch

import analysis_resources as r
from training_guard import atomic_json


class MemoryWindowTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.rows={os.getpid():{'pid':os.getpid(),'birth':'owner','parent':1,'state':'R','command':'python -m unittest'},
                   444444:{'pid':444444,'birth':'trainer','parent':555555,'state':'S','command':f'/usr/bin/python3 -u {r.ROOT}/tools/bot/train3.py --gens 0'},
                   555555:{'pid':555555,'birth':'auto','parent':1,'state':'S','command':f'/usr/bin/python3 -u {r.ROOT}/tools/bot/autopilot.py'},
                   666666:{'pid':666666,'birth':'paused','parent':1,'state':'T','command':f'/usr/bin/python3 {r.ROOT}/tools/bot/train2.py'},
                   777777:{'pid':777777,'birth':'game','parent':444444,'state':'R','command':'Godot bot_runner.tscn'}}
        for name,value in [('STATE',Path(self.temp.name)/'window.json')]:
            p=patch.object(r,name,value);p.start();self.addCleanup(p.stop)
        for name,kwargs in [('processes',{'return_value':self.rows}),('manually_stopped',{'return_value':False}),('start_watchdog',{}),('mem_free_mb',{'return_value':20000})]:
            p=patch.object(r,name,**kwargs);p.start();self.addCleanup(p.stop)
        p=patch.object(r.os,'kill');self.kill=p.start();self.addCleanup(p.stop)
        p=patch.object(r.time,'sleep');p.start();self.addCleanup(p.stop)

    def test_wait_then_resume_only_owned_launchers(self):
        with patch.object(r,'mem_free_mb',side_effect=[10000,10000,16000]):
            with r.memory_window(14500) as state:
                self.assertEqual(state['ready_free_mb'],16000)
                self.assertEqual(r.state()['phase'],'analysis')
        calls=[c.args for c in self.kill.call_args_list]
        self.assertIn((555555,signal.SIGSTOP),calls)
        self.assertIn((444444,signal.SIGSTOP),calls)
        self.assertIn((444444,signal.SIGCONT),calls)
        self.assertFalse(any(pid in (666666,777777) for pid,_ in calls))
        self.assertFalse(r.state()['active'])

    def test_exception_restores_launchers(self):
        with self.assertRaises(RuntimeError):
            with r.memory_window(14500): raise RuntimeError('model failed')
        self.assertFalse(r.state()['active'])
        self.assertIn((444444,signal.SIGCONT),[c.args for c in self.kill.call_args_list])

    def test_low_memory_timeout_restores_without_inference(self):
        with patch.object(r,'MAX_WAIT_SEC',0),patch.object(r,'mem_free_mb',return_value=9000):
            with self.assertRaises(r.MemoryPending):
                with r.memory_window(14500): self.fail('model must not start')
        self.assertFalse(r.state()['active'])

    def test_recovery_and_pid_reuse(self):
        atomic_json(r.STATE,{'token':'old','active':True,'owner':{'pid':999999,'birth':'dead'},'expires_at':1e20,
                             'launchers':[{'pid':444444,'birth':'trainer'},{'pid':555555,'birth':'another process'}]})
        r.recover()
        self.assertEqual([c.args for c in self.kill.call_args_list],[(444444,signal.SIGCONT)])
        self.assertFalse(r.state()['active'])

    def test_user_pause_never_overridden(self):
        with patch.object(r,'manually_stopped',return_value=True):
            with self.assertRaises(r.MemoryPending):
                with r.memory_window(14500): self.fail('manual pause')
        self.kill.assert_not_called()

    def test_unrelated_shell_is_not_launcher(self):
        self.assertFalse(r.is_launcher({'command':f'/bin/zsh -lc python {r.ROOT}/tools/bot/train3.py'}))
        self.assertFalse(r.is_launcher({'command':'/usr/bin/python3 /another/project/tools/bot/train3.py'}))

    def test_wrong_lease_token_does_not_restore_new_owner(self):
        atomic_json(r.STATE,{'token':'new','active':True})
        r.release('old')
        self.kill.assert_not_called()
        self.assertTrue(r.state()['active'])


if __name__=='__main__':unittest.main()
