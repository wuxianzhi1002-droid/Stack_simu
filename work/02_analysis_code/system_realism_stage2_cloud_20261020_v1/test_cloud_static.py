"""Pure metadata/AST tests; no local numerical model, network, launch, or secrets."""
from pathlib import Path
import ast
import json
import unittest
import cloud_ops as ops

class CloudContracts(unittest.TestCase):
    def test_ast(self):
        for path in ops.HERE.glob('*.py'):ast.parse(path.read_text(encoding='utf-8'))
    def test_seed(self):
        m=json.loads((ops.OUT/'cloud_manifest.json').read_text())
        self.assertEqual((m['seed_groups'],m['seed_cache']),(106,3530))
        self.assertEqual(ops.sha(ops.OUT/'cloud_bundle.tar.gz'),m['bundle_sha256'])
        self.assertEqual(len(m['derivations']),4)
        self.assertTrue(all(row['normalized_AST_equal'] for row in m['derivations']))
    def test_original_config(self):
        m=json.loads((ops.OUT/'cloud_manifest.json').read_text())
        original=ops.ROOT/'work/02_analysis_code/system_realism_stage2_modes_run_20261019_v1/config.json'
        self.assertEqual(ops.sha(original),m['unchanged_scientific_config_sha256'])
    def test_runtime_pins(self):
        m=json.loads((ops.OUT/'environment_artifacts/artifacts.json').read_text())
        for row in m['files']:self.assertEqual(ops.sha(ops.OUT/'environment_artifacts'/row['filename']),row['sha256'])
    def test_launch_limits(self):
        source=(ops.HERE/'launch_cloud.py').read_text()
        self.assertIn('3550s',source);self.assertIn('INTENT_BEFORE_SSH',source)
        self.assertIn('SCIENCE_LAUNCH_INTENT',source)
        self.assertNotIn('sbatch ',source)
        self.assertIn('CUDA_VISIBLE_DEVICES=0',(ops.HERE/'run_cloud.sh').read_text())
    def test_new_cloud_guard(self):
        self.assertEqual(ops.HOST,'36.103.199.179')
        self.assertTrue(ops.REMOTE.startswith('/mnt/stack_simu_data/'))
        source=(ops.HERE/'cloud_ops.py').read_text()
        self.assertIn('StrictHostKeyChecking=yes',source)
        self.assertIn('HostKeyAlias=',source)
    def test_disk_scope(self):
        source=(ops.HERE/'initialize_data_disk.py').read_text()
        self.assertIn('mkfs.ext4 -L STACK_SIMU_DATA /dev/vdb',source)
        self.assertIn('21474836480',source)
        self.assertIn('wipefs -n',source)
        self.assertNotIn('mkfs.ext4 /dev/vda',source)

if __name__=='__main__':unittest.main(verbosity=2)
