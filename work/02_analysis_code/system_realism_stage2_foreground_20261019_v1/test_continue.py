"""Local metadata guards only; never contacts SSH/Slurm or calculates optics."""
from pathlib import Path
import json
import tempfile
import unittest
from continue_run import terminal_from_log,validate_readback,extended


class Guards(unittest.TestCase):
    def terminal(self,row):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'watch.log';path.write_text(json.dumps(row),encoding='utf-8')
            return terminal_from_log(path,'123')
    def test_running_not_terminal(self):self.assertIsNone(self.terminal(dict(state='RUNNING',accounting=['123|RUNNING|0:0|10:00'])))
    def test_unknown_not_terminal(self):self.assertIsNone(self.terminal(dict(state='UNKNOWN',accounting=[])))
    def test_other_job_rejected(self):self.assertIsNone(self.terminal(dict(state='COMPLETED',accounting=['456|COMPLETED|0:0|10:00'])))
    def test_terminal_accounting_required(self):self.assertIsNone(self.terminal(dict(state='COMPLETED',accounting=[])))
    def test_completed_real_accounting(self):self.assertEqual(self.terminal(dict(state='COMPLETED',accounting=['123|COMPLETED|0:0|10:00']))['exit_code'],'0:0')
    def report(self):return dict(all_shapes_inputs_hash_verified=True,no_uninvestigated_execution_failure=True,continuation=dict(job_id='123',failed_sampled_convergence=[],completed_groups=40,total_groups=150,all_groups_completed=False))
    def test_normal_checkpoint_not_finished(self):self.assertFalse(validate_readback(self.report(),'123'))
    def test_scientific_failure_stops_continuation(self):
        report=self.report();report['continuation']['failed_sampled_convergence']=['failed']
        with self.assertRaises(AssertionError):validate_readback(report,'123')
    def test_wrong_predecessor_stops(self):
        with self.assertRaises(AssertionError):validate_readback(self.report(),'456')
    def test_incomplete_not_falsely_finished(self):
        report=self.report();report['continuation']['all_groups_completed']=True
        with self.assertRaises(AssertionError):validate_readback(report,'123')
    def test_path_repair_idempotent(self):self.assertEqual(extended(extended(Path(__file__))),extended(Path(__file__)))


if __name__=='__main__':unittest.main()
