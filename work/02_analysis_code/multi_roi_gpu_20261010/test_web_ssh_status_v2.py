"""Offline transport/parser/web-worker regressions. Never opens SSH or submits jobs."""
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import web_ssh_status_v2 as bridge


def frame(token,account='',queue='',progress='',stderr='',stdout='',account_rc=0):
    values=dict(ACCOUNT=account,QUEUE=queue,PROGRESS=progress,STDERR=stderr,STDOUT=stdout)
    return ''.join(f'__WEB_QUERY_{token}_{k}_BEGIN__\n{v}\n__WEB_QUERY_{token}_{k}_END__:{account_rc if k=="ACCOUNT" else 0}\n' for k,v in values.items()).strip()


class StopPoll(BaseException): pass
class PollOnce:
    def is_set(self): return False
    def wait(self,seconds): raise StopPoll()


class Tests(unittest.TestCase):
    def test_completed_absent_from_queue_and_actual_timings(self):
        row='123|COMPLETED|0:0|2026-10-16T22:01:59|2026-10-16T22:04:28|2026-10-16T22:04:38|00:00:10'
        result=bridge.parse_snapshot(frame('x',account=row),'x','123')
        self.assertEqual(result['state'],'COMPLETED')
        self.assertEqual(result['timing']['queue_seconds'],149)
        self.assertEqual(result['timing']['runtime_seconds'],10)

    def test_empty_not_pending_and_live_queue_preferred(self):
        self.assertEqual(bridge.parse_snapshot(frame('x'),'x','123')['state'],'UNKNOWN')
        data=frame('x',account='123|PENDING|0:0|Unknown|Unknown|Unknown|00:00:00',queue='123|RUNNING|now|node')
        self.assertEqual(bridge.parse_snapshot(data,'x','123')['state'],'RUNNING')

    def test_failed_accounting_not_trusted(self):
        data=frame('x',account='123|PENDING|0:0|Unknown|Unknown|Unknown|0',account_rc=124)
        self.assertEqual(bridge.parse_snapshot(data,'x','123')['state'],'UNKNOWN')

    def test_progress_partial_and_incomplete_frame(self):
        self.assertIsNone(bridge.parse_snapshot(frame('x',progress='{"stage":'),'x','123')['progress'])
        with self.assertRaises(bridge.SSHQueryError): bridge.parse_snapshot('partial','x','123')

    def test_one_connection_and_id_validation(self):
        def response(command):
            token=command.split('__WEB_QUERY_',1)[1].split('_ACCOUNT',1)[0]
            self.assertIn('timeout 6s sacct',command)
            self.assertIn('timeout 4s squeue',command)
            self.assertIn('stderr.log',command)
            return frame(token,queue='123|PENDING|N/A|Priority')
        with patch.object(bridge,'ssh',side_effect=response) as call:
            self.assertEqual(bridge.query_status('123','/fixed/job')['state'],'PENDING')
            call.assert_called_once()
        with patch.object(bridge,'ssh') as call:
            with self.assertRaises(ValueError):bridge.query_status('123; rm anything','/fixed/job')
            call.assert_not_called()

    def test_streaming_and_deadline(self):
        event=threading.Event()
        process=Mock(stdout=io.BytesIO(b'__WEB_QUERY_x_ACCOUNT_BEGIN__\nhello\n'),stderr=io.BytesIO(b''),returncode=0)
        def wait(timeout):
            self.assertEqual(timeout,30)
            self.assertTrue(event.wait(1),'No streaming callback before process exit')
        process.wait.side_effect=wait
        with tempfile.TemporaryDirectory() as folder:
            with bridge.query_context(folder,lambda e:event.set() if e['stage']=='receiving' else None):
                with patch.object(bridge.subprocess,'Popen',return_value=process) as popen:
                    self.assertIn('hello',bridge.ssh('read-only command'))
                    self.assertIn('-n',popen.call_args.args[0])
                    self.assertEqual(len(list(Path(folder).glob('ssh_queries/*/query.json'))),1)
        process=Mock(stdout=io.BytesIO(b''),stderr=io.BytesIO(b''),returncode=-1)
        process.wait.side_effect=[subprocess.TimeoutExpired('ssh',30),0]
        with patch.object(bridge.subprocess,'Popen',return_value=process):
            with self.assertRaises(bridge.SSHQueryError):bridge.ssh('read-only command')
        process.kill.assert_called_once()

    def test_both_workers_unknown_recovery_and_failure(self):
        for page in ['optical_spectrum_web_gpu_20261011','optical_spectrum_web_unknown_film_20261011']:
            spec=importlib.util.spec_from_file_location('test_'+page,HERE.parent/page/'remote_tasks.py')
            remote=importlib.util.module_from_spec(spec);spec.loader.exec_module(remote)
            for scenario in ['timeout','unknown','running','completed','failed']:
                with self.subTest(page=page,scenario=scenario), tempfile.TemporaryDirectory() as folder:
                    job=dict(id='test',slurm_id='123',kind='simulate_explore',gpu_policy='only_4090',state='queued')
                    snapshot=dict(state={'unknown':'UNKNOWN','running':'RUNNING','completed':'COMPLETED','failed':'FAILED'}.get(scenario),
                        progress=None,timing={},estimated_start=None,reason=None,stderr_tail='failure diagnostic')
                    with patch.object(remote,'query_status',side_effect=bridge.SSHQueryError('timeout') if scenario=='timeout' else None,return_value=snapshot), \
                         patch.object(remote,'ssh') as ssh, patch.object(remote,'get') as get, patch.object(remote,'transfer_pending') as transfer, \
                         patch.object(remote,'archive_and_prune',return_value=dict(status='archived_and_pruned')):
                        if scenario in ('completed','failed'):
                            remote.run(Path(folder),job,PollOnce(),lambda:None)
                            self.assertEqual(job['state'],'done' if scenario=='completed' else 'error')
                            if scenario=='completed':self.assertTrue(get.called)
                        else:
                            with self.assertRaises(StopPoll):remote.run(Path(folder),job,PollOnce(),lambda:None)
                            self.assertEqual(job['state'],'running' if scenario=='running' else 'unknown')
                            self.assertEqual(json.loads((Path(folder)/'job.json').read_text(encoding='utf-8'))['state'],job['state'])
                        ssh.assert_not_called()
                        transfer.assert_not_called()


if __name__=='__main__':unittest.main(verbosity=2)
