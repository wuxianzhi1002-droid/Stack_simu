"""Metadata-only guard tests, no launch/network/numerical model."""
import ast
import unittest
import cloud_ops as ops
from resume_cloud_v3 import paths

class Contracts(unittest.TestCase):
    def test_saved_syntax(self):
        for name in ['resume_cloud_v3.py','collect_resume_v3.py']:ast.parse((ops.HERE/name).read_text())
    def test_explicit_sequence(self):
        self.assertEqual(paths('003')[2].name,'cloud_run_003.receipt.json')
        for value in ['../003','3','003;false']:
            with self.assertRaises(AssertionError):paths(value)
    def test_lock_and_limits(self):
        text=(ops.HERE/'resume_guard_v3.sh').read_text()
        self.assertIn('exec 9> /mnt/stack_simu_data/.stack_simu_gpu.lock',text)
        self.assertLess(text.index('flock -n 9'),text.index('bash run_cloud.sh'))
        self.assertIn('3550s',text);self.assertIn('--kill-after=10s',text)
        self.assertNotIn('rm ',text);self.assertNotIn('sbatch',text)
    def test_verified_predecessor(self):
        text=(ops.HERE/'resume_cloud_v3.py').read_text()
        for token in ['all_shapes_inputs_hash_verified','no_uninvestigated_execution_failure',
                      'not authority.exists()','not receipt.exists()','INTENT_BEFORE_SSH',
                      'automatic_next_chunk=False']:
            self.assertIn(token,text)

if __name__=='__main__':unittest.main(verbosity=2)
