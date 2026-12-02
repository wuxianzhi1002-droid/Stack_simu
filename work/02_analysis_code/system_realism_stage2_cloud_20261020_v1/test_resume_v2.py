"""Static safety contracts only; no SSH, GPU work, or launch side effects."""
import ast
import unittest
import cloud_ops as ops


class ResumeContracts(unittest.TestCase):
    def test_saved_code_syntax(self):
        ast.parse((ops.HERE/'resume_cloud_v2.py').read_text(encoding='utf-8'))

    def test_same_lock_and_bounded_run(self):
        source=(ops.HERE/'resume_guard_v2.sh').read_text(encoding='utf-8')
        self.assertIn('exec 9> /mnt/stack_simu_data/.stack_simu_gpu.lock',source)
        self.assertLess(source.index('flock -n 9'),source.index('bash run_cloud.sh'))
        self.assertIn('3550s',source);self.assertIn('--kill-after=10s',source)
        self.assertNotIn('rm ',source);self.assertNotIn('sbatch',source)

    def test_readback_and_duplicate_guards(self):
        source=(ops.HERE/'resume_cloud_v2.py').read_text(encoding='utf-8')
        for token in ['migration_readback.json','INTENT_BEFORE_SSH','SCIENCE_LAUNCH_INTENT_002',
                      'not authority.exists()','not RECEIPT.exists()',"'2026-10-20T14:37:57+00:00'"]:
            self.assertIn(token,source)


if __name__=='__main__':unittest.main(verbosity=2)
