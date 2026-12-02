"""Metadata safety tests only: no SSH, Slurm, GPU or optical model execution."""
from pathlib import Path
import ast
import hashlib
import json
import tempfile
import unittest

import partition_policy as policy
import remote_preflight as remote
import submit_once as local


class MetadataSafety(unittest.TestCase):
    def native_row(self, part, node, state='mixed', busy=8):
        return f'{part:<20}{node:<30}{"gpu:8(S:0-1)":<60}{("gpu:(null):"+str(busy)+"(IDX:0-7)"):<100}{state:<30}'

    def test_native_source_rejects_missing_and_unknown_schemas(self):
        rows = '\n'.join(self.native_row(part, 'node1', busy=4) for part in policy.PARTITIONS)
        self.assertTrue(all(value == 4 for value in policy.availability(remote.native_resource_table(policy, rows)).values()))
        for invalid in [rows.splitlines()[0], rows.replace('gpu:8(S:0-1)', 'gpu:weirdxxx'), rows + '\n' + rows.splitlines()[0]]:
            with self.assertRaises(AssertionError):
                remote.native_resource_table(policy, invalid)

    def test_native_counts_exclude_down_draining_and_planned_nodes(self):
        rows = '\n'.join(self.native_row(part, 'node1', state=state, busy=0) for part, state in
                         zip(policy.PARTITIONS, ['down*', 'mixed-', 'draining', 'idle']))
        counts = policy.availability(remote.native_resource_table(policy, rows))
        self.assertEqual(counts, dict(zip(policy.PARTITIONS, [0, 0, 0, 8])))

    def table(self, counts):
        return '\n'.join(part + ' ' + str(counts.get(part, 0)) + ' 64' for part in policy.PARTITIONS)

    def test_available_first_rejects_inaccessible_hp(self):
        access = dict.fromkeys(policy.PARTITIONS, 0)
        access['hp_5090'] = 1
        selected, _ = remote.select_partition(policy, self.table({'hp_5090': 12, 'gpu_4090': 2}), access)
        self.assertEqual(selected, 'gpu_4090')

    def test_busy_keeps_one_eligible_public_request(self):
        access = {'gpu_5090': 0, 'hp_5090': 1, 'gpu_4090': 0, 'hp_4090': 1}
        selected, counts = remote.select_partition(policy, self.table({}), access)
        self.assertEqual(selected, 'gpu_5090')
        self.assertTrue(all(value == 0 for value in counts.values()))

    def test_incomplete_and_timeout_fail_closed(self):
        with self.assertRaises(RuntimeError):
            remote.select_partition(policy, 'PARTITION FREE TOTAL', dict.fromkeys(policy.PARTITIONS, 0))
        access = dict.fromkeys(policy.PARTITIONS, 0)
        access['gpu_4090'] = 124
        with self.assertRaises(AssertionError):
            remote.select_partition(policy, self.table({'gpu_5090': 1}), access)
        with self.assertRaises(AssertionError):
            remote.select_partition(policy, self.table({'gpu_5090': 1}), dict.fromkeys(policy.PARTITIONS, 1))

    def test_atomic_state_remains_parseable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'state.json'
            remote.atomic_json(path, {'status': 'SUBMITTING_UNKNOWN'})
            self.assertEqual(json.loads(path.read_text())['status'], 'SUBMITTING_UNKNOWN')
            remote.atomic_json(path, {'status': 'SUBMITTED', 'job_id': '123'})
            self.assertEqual(json.loads(path.read_text())['job_id'], '123')

    def test_exact_frozen_local_evidence(self):
        manifest, evidence = local.local_evidence()
        self.assertEqual(len(manifest['files']), 12)
        self.assertEqual(len(evidence), 6)
        source = Path('C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py')
        copied = Path(__file__).parent / 'partition_policy.py'
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), local.sha(copied))

    def test_no_hot_edit_and_durable_before_submit_structure(self):
        source = (Path(__file__).parent / 'remote_preflight.py').read_text(encoding='utf-8')
        ast.parse(source)
        self.assertLess(source.index("status='SUBMITTING_UNKNOWN'"), source.index("query('sbatch'"))
        self.assertLess(source.index("query('active_final'"), source.index("status='SUBMITTING_UNKNOWN'"))
        self.assertIn("prior['status'] == 'PRECHECK_FAILED'", source)
        self.assertIn("if state['status'] == 'PRECHECKING':", source)
        self.assertNotIn('pilot.py --', source)


if __name__ == '__main__':
    unittest.main(verbosity=2)
