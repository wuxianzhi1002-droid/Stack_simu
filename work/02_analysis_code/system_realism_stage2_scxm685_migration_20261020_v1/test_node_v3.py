"""Local safety gates for the separate packed-environment entry."""
from pathlib import Path
import ast
import datetime
import io
import sys
import unittest
from unittest.mock import patch
import ops
import run_node_v3


class NodeTests(unittest.TestCase):
    def test_exact_resources(self):
        script=(ops.HERE/'remote_batch_node_v3.sbatch').read_text()
        for line in ['#SBATCH --partition=gpu_5090','#SBATCH --gres=gpu:1',
                     '#SBATCH --cpus-per-task=8','#SBATCH --time=01:00:00']:
            self.assertIn(line,script)
    def test_actual_entry_saved_with_outputs(self):
        self.assertIn('output/actual_batch_', (ops.HERE/'remote_batch_node_v3.sbatch').read_text())
    def test_env_and_science_hash_gates(self):
        script=(ops.HERE/'remote_batch_node_v3.sbatch').read_text()
        self.assertIn('sha256sum -c package_hashes.sha256',script)
        self.assertIn('sha256sum -c node_runtime.sha256',script)
        self.assertIn('code/driver.py',script)
    def test_no_frozen_driver_edit(self):
        manifest=ops.read(ops.OUT/'bundle_manifest.json')
        self.assertEqual(manifest['files']['code/driver.py'],ops.sha(ops.PRIOR/'driver.py'))
    def test_duplicate_receipt_stops_before_guard(self):
        with patch.object(Path,'exists',return_value=True),patch.object(run_node_v3.continue_run,'previous_guard') as guard:
            with self.assertRaisesRegex(AssertionError,'Existing receipt'):run_node_v3.submit()
            guard.assert_not_called()
    def test_one_hour_persisted_deadline(self):
        source=(ops.HERE/'run_node_v3.py').read_text()
        self.assertIn('dt.timedelta(seconds=3600)',source)
        self.assertIn("maximum_wait_seconds=3600",source)
    def test_no_gpu_kill_or_old_submit(self):
        source=(ops.HERE/'run_node_v3.py').read_text()
        self.assertNotIn('scancel',source)
        self.assertNotIn('Paratera-scvk030:',source)
    def test_local_ast(self):
        for path in ops.HERE.glob('*.py'):ast.parse(path.read_text(encoding='utf-8'))


if __name__=='__main__':
    directory=ops.OUT/('node_preflight_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    directory.mkdir(exist_ok=False)
    stream=io.StringIO()
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(NodeTests))
    (directory/'tests.stdout').write_text(stream.getvalue(),encoding='utf-8')
    ops.save(directory/'preflight.json',dict(passed=result.wasSuccessful(),tests=result.testsRun,
        errors=len(result.errors),failures=len(result.failures),python=sys.version,
        source_sha256=ops.sha(Path(__file__)),
        entry_sha256=ops.sha(ops.HERE/'remote_batch_node_v3.sbatch'),no_network=True,no_submission=True))
    print(stream.getvalue(),flush=True)
    raise SystemExit(0 if result.wasSuccessful() else 1)
