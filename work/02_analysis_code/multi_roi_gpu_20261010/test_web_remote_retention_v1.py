"""Offline safe local archive closure tests; no SSH, file deletion or GPU job."""
import hashlib
import io
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import web_remote_retention_v1 as retention
import web_ssh_status_v2 as transport

class Tests(unittest.TestCase):
    def archive(self,folder,name='result/spectrum.npz',data=b'reproducible data'):
        path=folder/'test.tar'
        with tarfile.open(path,'w:') as out:
            info=tarfile.TarInfo(name);info.size=len(data);out.addfile(info,io.BytesIO(data))
        manifest=dict(files=[dict(relative=name,size=len(data),sha256=hashlib.sha256(data).hexdigest())])
        return path,manifest
    def test_full_archive_closure(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary);archive,manifest=self.archive(folder)
            self.assertEqual(retention.validate_archive(archive,manifest,folder/'copy'),{'result/spectrum.npz'})
            self.assertEqual((folder/'copy/result/spectrum.npz').read_bytes(),b'reproducible data')
    def test_bad_hash_or_incomplete_archive_does_not_pass(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary);archive,manifest=self.archive(folder)
            manifest['files'][0]['sha256']='0'*64
            with self.assertRaises(RuntimeError):retention.validate_archive(archive,manifest,folder/'bad')
            archive,manifest=self.archive(folder)
            manifest['files'].append(dict(relative='missing',size=1,sha256='0'*64))
            with self.assertRaises(RuntimeError):retention.validate_archive(archive,manifest,folder/'missing')
    def test_archive_path_traversal_refused(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary);archive,manifest=self.archive(folder,name='../escape')
            with self.assertRaises(RuntimeError):retention.validate_archive(archive,manifest,folder/'copy')
            self.assertFalse((folder.parent/'escape').exists())
    def test_unknown_web_root_rejected_before_ssh(self):
        with patch.object(retention,'ssh') as ssh:
            with self.assertRaises(ValueError):retention.archive_and_prune('/vast/scxl838',Path('gpu_test'),{},lambda:None)
            ssh.assert_not_called()
    def test_remote_quota_failure_not_transport_failure(self):
        process=Mock(stdout=io.BytesIO(b''),stderr=io.BytesIO(b'Disk quota exceeded'),returncode=1)
        with patch.object(transport.subprocess,'Popen',return_value=process):
            with self.assertRaises(transport.RemoteCommandError):transport.ssh('mkdir one-job')

if __name__=='__main__':unittest.main(verbosity=2)
