"""No-network semantic tests for the new account default; fixtures remain in memory."""
import copy,json,sys,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from connection_probe import OUT
SKILL=Path('C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation')
sys.path.insert(0,str(SKILL/'scripts'))
import gpu_sim
import partition_policy_scvk030 as policy
TEMPLATE=SKILL/'templates/gpu_remote_config.toml'

class Policy(unittest.TestCase):
    def test_zero_capacity_keeps_only_gpu_candidate(self):
        d={};self.assertEqual(policy.choose_partition('available_first',lambda _: 'gpu 0 48',diagnostics=d,allowed=['gpu']),'gpu')
        self.assertTrue(d['waiting'])
    def test_legacy_resource_table_is_not_a_fallback(self):
        with self.assertRaises(RuntimeError):policy.availability('gpu_5090 55 248')
    def test_inconsistent_resource_count_rejected(self):
        with self.assertRaises(RuntimeError):policy.availability('gpu 49 48')
    def test_legacy_model_restriction_not_silently_mapped(self):
        with self.assertRaises(ValueError):policy.choose_partition('only_5090',lambda _: '',allowed=['gpu'])
    def test_new_template_route_resources(self):
        op=gpu_sim.Operations(TEMPLATE)
        self.assertEqual(op.ssh['alias'],'Paratera-scvk030');self.assertEqual(op.partitions,('gpu',))
        self.assertEqual(op.slurm['gpus'],1);self.assertEqual(op.slurm['time_limit'],'01:00:00')
        self.assertFalse(op.slurm['auto_fallback']);self.assertEqual(policy.PARTITION_CPUS['gpu'],8)
    def test_old_alias_configuration_fails_closed(self):
        cfg=gpu_sim.load_config(TEMPLATE);cfg['ssh']['alias']='Paratera-scxl838'
        with patch.object(gpu_sim,'load_config',return_value=cfg):
            with self.assertRaises(gpu_sim.OpsError):gpu_sim.Operations(TEMPLATE)
    def test_exact_script_dryrun_precedes_submit(self):
        op=gpu_sim.Operations(TEMPLATE);commands=[]
        def remote(command,*args,**kwargs):
            commands.append(command);return SimpleNamespace(stdout='123456\n' if '--parsable' in command else '',returncode=0)
        with patch.object(op,'remote',side_effect=remote),patch.object(op,'record_job'):
            self.assertEqual(op.submit('gpu'),'123456')
        dry=next(i for i,c in enumerate(commands) if '--test-only' in c)
        real=next(i for i,c in enumerate(commands) if '--parsable' in c)
        self.assertLess(dry,real);self.assertIn('--account=n50r5',commands[dry])
    def test_other_partition_submit_rejected_before_remote(self):
        op=gpu_sim.Operations(TEMPLATE)
        with patch.object(op,'remote') as remote:
            with self.assertRaises(gpu_sim.OpsError):op.submit('gpu_5090')
            remote.assert_not_called()

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Policy))
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'current_policy_tests.json').open('x',encoding='utf-8') as f:
        json.dump({'tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'passed':result.wasSuccessful(),
                   'network_or_real_job_created':False},f,indent=2)
    raise SystemExit(0 if result.wasSuccessful() else 1)
