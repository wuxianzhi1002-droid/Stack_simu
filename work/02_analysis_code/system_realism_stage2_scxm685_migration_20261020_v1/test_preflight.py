"""Local immutable-input/submission tests; no cluster or numerical execution."""
from pathlib import Path
import ast
import datetime
import io
import sys
import unittest
from unittest.mock import patch
import ops
import build
import continue_run


class Gates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=ops.read(ops.OUT/'bundle_manifest.json')
        cls.payload=build.extended(ops.OUT/'payload')
    def test_user_approved_partition(self):
        self.assertEqual(ops.CONFIG['partition'],'gpu_5090')
        self.assertIn('Explicit user approval',ops.CONFIG['partition_authority'])
    def test_one_gpu_eight_cpu_one_hour(self):
        self.assertEqual((ops.CONFIG['gpus'],ops.CONFIG['cpus'],ops.CONFIG['maximum_wait_seconds']),(1,8,3600))
        self.assertEqual(ops.CONFIG['time_limit'],'01:00:00')
    def test_only_new_alias_and_account(self):
        self.assertEqual(ops.SSH[-1],'Paratera-scxm685')
        self.assertTrue(ops.REMOTE.startswith('/data/run01/scxm685/'))
    def test_original_configuration_bytes(self):
        old=ops.ROOT/'work/02_analysis_code/system_realism_stage2_modes_run_20261019_v1/config.json'
        self.assertEqual(ops.sha(self.payload/'modes/code/config.json'),ops.sha(old))
    def test_three_location_only_changes(self):
        changes=self.manifest['plan']['source_location_changes']
        self.assertEqual(len(changes),3)
        self.assertTrue(all(row['normalized_ast_equal'] for row in changes))
    def test_relocation_preserves_threshold(self):
        data=b"x='/old/'; threshold=1e-9\n"
        self.assertEqual(build.relocated(data,'/old/','/new/'),b"x='/new/'; threshold=1e-9\n")
    def test_seed_snapshot_passed(self):
        report=ops.read(ops.ROOT/ops.CONFIG['previous_snapshot']/'migration_readback.json')
        self.assertTrue(report['passed'])
        self.assertEqual((report['completed_groups'],report['mode_cache_entries']),(106,3530))
        self.assertFalse(report['continuation']['failed_sampled_convergence'])
    def test_seed_npz_and_inputs_retained(self):
        files=self.manifest['files']
        self.assertEqual(sum(name.endswith('/response.npz') for name in files),3530)
        self.assertEqual(sum(name.startswith('output/groups/') for name in files),106)
        self.assertEqual(sum(name.startswith('output/mode_cache/') and name.endswith('/inputs.json') for name in files),3530)
    def test_original_driver_exact(self):
        self.assertEqual(ops.sha(self.payload/'code/driver.py'),ops.sha(ops.PRIOR/'driver.py'))
    def test_bundle_hash(self):
        self.assertEqual(ops.sha(ops.OUT/'bundle.tar.gz'),self.manifest['bundle_sha256'])
    def test_no_false_terminal_from_seed_progress(self):
        self.assertIsNone(continue_run.terminal('277286|COMPLETED|0:0|time|a|b|node\n','123'))
    def test_failure_is_not_success(self):
        self.assertEqual(continue_run.terminal('123|FAILED|1:0|time|a|b|node\n','123')['state'],'FAILED')
    def test_existing_receipt_blocks_submit(self):
        with patch.object(Path,'exists',return_value=True),patch.object(continue_run,'previous_guard') as guard:
            with self.assertRaisesRegex(AssertionError,'Receipt exists'):continue_run.submit()
            guard.assert_not_called()
    def test_ast_all_local_python(self):
        for path in ops.HERE.glob('*.py'):ast.parse(path.read_text(encoding='utf-8'))
    def test_thresholds_and_claims(self):
        self.assertEqual(self.manifest['plan']['closure_max_relative'],1e-9)
        self.assertEqual(ops.read(self.payload/'modes/code/config.json')['mode_quadrature_max_abs'],2e-5)
        self.assertFalse(ops.CONFIG['fullband_qualified'])


if __name__=='__main__':
    directory=ops.OUT/('preflight_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    directory.mkdir(exist_ok=False)
    stream=io.StringIO()
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Gates))
    (directory/'tests.stdout').write_text(stream.getvalue(),encoding='utf-8')
    ops.save(directory/'preflight.json',dict(passed=result.wasSuccessful(),tests=result.testsRun,
        failures=len(result.failures),errors=len(result.errors),python=sys.version,command=sys.argv,
        source_sha256=ops.sha(Path(__file__)),manifest_sha256=ops.sha(ops.OUT/'bundle_manifest.json'),
        no_network=True,no_submission=True,not_GPU_scientific_validation=True))
    print(stream.getvalue(),flush=True)
    raise SystemExit(0 if result.wasSuccessful() else 1)
