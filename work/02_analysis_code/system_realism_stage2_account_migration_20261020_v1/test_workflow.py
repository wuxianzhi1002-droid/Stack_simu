"""Mocked safety tests; no SSH, remote state changes, submissions or deletion."""
import unittest
from unittest.mock import patch
from pathlib import Path
import workflow


class WorkflowTests(unittest.TestCase):
    def test_setup_requires_both_markers(self):
        with patch.object(workflow.ops,'query',return_value=(0,'PRESENT PACKAGE_READY\n','')):
            self.assertFalse(workflow.setup())

    def test_setup_ready(self):
        with patch.object(workflow.ops,'query',return_value=(0,'PRESENT PACKAGE_READY\nPRESENT ENVIRONMENT_READY\n','')):
            self.assertTrue(workflow.setup())

    def test_successful_terminal_is_parsed(self):
        row='123|COMPLETED|0:0|00:52:00|g0603\n'
        with patch.object(workflow,'read',return_value={'job_id':'123'}), patch.object(workflow.ops,'query',return_value=(0,row,'')):
            self.assertEqual(workflow.wait(Path('not-read.json'))['state'],'COMPLETED')

    def test_failed_terminal_never_becomes_success(self):
        row='123|FAILED|1:0|00:00:13|g0603\n'
        with patch.object(workflow,'read',return_value={'job_id':'123'}), patch.object(workflow.ops,'query',return_value=(0,row,'')):
            state=workflow.wait(Path('not-read.json'))
            self.assertEqual(state['state'],'FAILED');self.assertEqual(state['exit_code'],'1:0')

    def test_three_unknown_queries_stop_without_submit(self):
        with patch.object(workflow,'read',return_value={'job_id':'123'}), patch.object(workflow.ops,'query',side_effect=RuntimeError('UNKNOWN')), patch.object(workflow.time,'sleep'), patch.object(workflow,'submit') as submit:
            with self.assertRaisesRegex(RuntimeError,'Three status transport failures'):
                workflow.wait(Path('not-read.json'))
            submit.assert_not_called()


if __name__=='__main__':unittest.main(verbosity=2)
