"""Offline four-candidate choice and single-copy handoff behavior."""
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import web_gpu_policy as p

def table(**free):
    rows=[f'{name} {free.get(name,0)} 408' for name in p.PARTITIONS]
    rows += ['hp_5090 6 3 2 1 1 1 0 0'] # Later multi-GPU table is not a free/total row.
    return '\n'.join(rows)

class Tests(unittest.TestCase):
    def selector(self,free,denied=()):
        def ssh(command):
            if command.startswith('sinfo'):return table(**free)
            if '--test-only' in command:
                if any('--partition='+name+' ' in command for name in denied):raise RuntimeError('Invalid account')
                return 'No real job created'
            raise AssertionError(command)
        return ssh
    def test_each_single_free_partition(self):
        for name in p.PARTITIONS:
            with self.subTest(name=name):self.assertEqual(p.choose_partition('available_first',self.selector({name:1})),name)
    def test_model_only_includes_hp(self):
        self.assertEqual(p.choose_partition('only_4090',self.selector({'hp_4090':2,'gpu_5090':8})),'hp_4090')
        self.assertEqual(p.choose_partition('only_5090',self.selector({'hp_5090':2,'gpu_4090':8})),'hp_5090')
    def test_busy_keeps_current_queue(self):
        for name in p.PARTITIONS:self.assertEqual(p.choose_partition('available_first',self.selector({}),current=name),name)
    def test_current_free_does_not_oscillate(self):
        self.assertEqual(p.choose_partition('available_first',self.selector({'gpu_5090':3,'hp_4090':1}),current='hp_4090'),'hp_4090')
    def test_denial_recorded_and_next_available_used(self):
        details={}
        self.assertEqual(p.choose_partition('available_first',self.selector({'hp_5090':6,'gpu_4090':1},['hp_5090']),diagnostics=details),'gpu_4090')
        self.assertIn('hp_5090',details['rejected'])
    def test_incomplete_or_conflicting_counts_unknown(self):
        for raw in ('gpu_5090 1 2',table()+'\ngpu_5090 1 408'):
            with self.assertRaises(RuntimeError):p.availability(raw)
    def handoff(self,states,fail_receipt=False):
        commands=[];scripts=[];job=dict(gpu_policy='available_first',selected_partition='gpu_4090',slurm_id='123')
        iterator=iter(states)
        def ssh(command):
            commands.append(command)
            if command.startswith('sinfo'):return table(hp_5090=2)
            if '--test-only' in command:return ''
            if command.startswith('sacct'):return next(iterator)+'|'
            if command.startswith('scancel'):return ''
            if 'sbatch --parsable' in command:
                if fail_receipt:raise RuntimeError('lost response')
                return '456'
            raise AssertionError(command)
        return job,commands,scripts,ssh
    def test_cancel_then_one_hp_replacement(self):
        job,commands,scripts,ssh=self.handoff(['PENDING','CANCELLED'])
        self.assertTrue(p.transfer_pending('/remote',None,job,ssh,None,lambda **v:job.update(v),scripts.append))
        self.assertEqual(job['selected_partition'],'hp_5090')
        self.assertEqual(scripts,['hp_5090'])
        self.assertIn('scancel --state=PENDING 123',commands)
        submit=next(c for c in commands if 'sbatch --parsable' in c)
        self.assertIn('slurm_id_from_123_to_hp_5090.txt',submit)
    def test_running_unknown_or_unconfirmed_cancel_never_submit(self):
        for states in (['RUNNING'],['UNKNOWN'],['PENDING','PENDING'],['PENDING','RUNNING']):
            job,commands,scripts,ssh=self.handoff(states)
            self.assertFalse(p.transfer_pending('/remote',None,job,ssh,None,lambda **v:job.update(v),scripts.append))
            self.assertFalse(any('sbatch --parsable' in c for c in commands))
    def test_lost_submit_retains_same_receipt_target(self):
        job,commands,scripts,ssh=self.handoff(['CANCELLED'],True)
        with self.assertRaises(RuntimeError):p.transfer_pending('/remote',None,job,ssh,None,lambda **v:job.update(v),scripts.append)
        self.assertEqual(job['pending_transfer_old'],'123');self.assertEqual(job['pending_transfer_target'],'hp_5090')

if __name__=='__main__':unittest.main(verbosity=2)
