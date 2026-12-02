"""Reuse original foreground/submit/qualification gates; replace collection only.

Original source and failed runs remain immutable. This is one foreground run,
not a recurring task. No parallel science copy or implicit restart after exit.
"""
from pathlib import Path
import datetime
import hashlib
import importlib.util
import json
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/'work/02_analysis_code/system_realism_stage2_foreground_20261019_v1/continue_run.py'
BASE_SHA='f65209ddfd3ca3b6808beb74c7096cd0cab23fb13a4312289169eb74dc26fdb9'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def load_base():
    assert sha(BASE)==BASE_SHA,'Original foreground source changed; investigate before resuming'
    spec=importlib.util.spec_from_file_location('unchanged_foreground',BASE)
    base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base);return base


base=load_base()


class ReliableFlow(base.Flow):
    def __init__(self,directory,deadline):
        super().__init__(directory,deadline)
        with (directory/'collection_recovery_provenance.json').open('x',encoding='utf-8') as stream:
            json.dump(dict(original_foreground=str(BASE),original_sha256=sha(BASE),
                adapter_sha256=sha(Path(__file__)),collector_sha256=sha(HERE/'collect.py'),
                tests_sha256=sha(HERE/'test_recovery.py'),
                change_scope='terminal metadata guarded gzip transfer 900s; original qualification and submit gates unchanged'),stream,indent=2)
    def collect(self,receipt):
        job=base.read(receipt)['job_id'];self.record('COMPLETE_COLLECTION_LONG_TIMEOUT',job_id=job)
        while time.monotonic()<self.deadline:
            before=set(base.SCIENCE_OUT.glob(f'full_archive_{job}_*.tar.gz'))
            rc=self.run('long_collect_'+job,[sys.executable,HERE/'collect.py','--receipt',receipt],1080,allow_failure=True)
            if rc==0:
                created=set(base.SCIENCE_OUT.glob(f'full_archive_{job}_*.tar.gz'))-before
                assert len(created)==1,'Missing/ambiguous successful full archive'
                archive=created.pop();meta=base.read(archive.with_suffix('.json'))
                assert meta['job_id']==job and archive.stat().st_size==meta['bytes'] and sha(archive)==meta['sha256']
                stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
                snapshot=base.SCIENCE_OUT/('unpacked_'+stamp)
                self.run('unpack_'+job,[sys.executable,base.CODE/'system_realism_stage0_fullgrid_20261017_v1/unpack_longpaths.py','--archive',archive,'--target',snapshot],300)
                return snapshot
            if rc not in (75,-999):raise RuntimeError('Collection metadata/terminal/source assertion failed; evidence retained; no continuation')
            self.record('TRANSPORT_RETRY_ONLY',job_id=job,no_submission=True)
            time.sleep(30)
        raise RuntimeError('Foreground collection deadline reached; no scheduled retry or new scientific submission')


def main():
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    preflight=base.RESULTS/HERE.name/('preflight_'+stamp);preflight.mkdir(parents=True)
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(HERE),'-p','test_recovery.py','-v'],capture_output=True,timeout=30)
    (preflight/'tests.stdout').write_bytes(tests.stdout);(preflight/'tests.stderr').write_bytes(tests.stderr)
    assert tests.returncode==0,'Recovery safety tests failed; no remote action'
    with (preflight/'sources.json').open('x',encoding='utf-8') as stream:
        json.dump({p.name:sha(p) for p in HERE.glob('*.py')},stream,indent=2)
    # Original main still runs its ten metadata guards and all numerical gates.
    base.Flow=ReliableFlow
    base.main()


if __name__=='__main__':main()
