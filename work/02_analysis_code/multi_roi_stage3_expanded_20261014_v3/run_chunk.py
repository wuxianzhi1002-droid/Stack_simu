"""One-hour single-GPU chunks with fresh per-case CUDA processes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import numpy as np
from run_batch import HERE,save

PRIOR=HERE.parents[1]/'04_results_and_datasets/multi_roi_stage3_expanded_1700973'

def audit(folder):
    seeds=json.loads((HERE/'design.json').read_text())['search_seeds']
    paths=[folder/'observations.npz',folder/'numerical_checks.json',folder/'seed_comparison.json']
    for seed in seeds:paths += [folder/f'inverse_{seed}/summary.json',folder/f'inverse_{seed}/joint_spectra.npz']
    if not all(p.exists() for p in paths):return False
    with np.load(folder/'observations.npz',allow_pickle=False) as a:
        if a['spectra'].shape!=(5,20001) or not np.isfinite(a['spectra']).all() or not np.allclose(a['wavelength_nm'],200+np.arange(20001)*.02,atol=1e-10,rtol=0):raise ValueError('Prior observation contract failed')
    for seed in seeds:
        with np.load(folder/f'inverse_{seed}/joint_spectra.npz',allow_pickle=False) as a:
            if a['predicted'].shape!=(5,20001) or not all(np.isfinite(a[k]).all() for k in a.files):raise ValueError('Prior inverse contract failed')
            if not np.allclose(a['residual'],a['predicted']-a['observed'],atol=1e-15,rtol=0):raise ValueError('Prior residual closure failed')
    return True

def main(out):
    out.mkdir(parents=True,exist_ok=True);began=time.monotonic();design=json.loads((HERE/'design.json').read_text())
    def notify(stage,**kw):
        row=dict(stage=stage,job_id=os.environ.get('SLURM_JOB_ID'),elapsed_seconds=time.monotonic()-began,**kw)
        save(out/'chunk_progress.json',row);print(json.dumps(row),flush=True)
    # Copy only this precisely named failed run, after kernel-hash closure.
    if not (out/'recovery_manifest.json').exists():
        expected=json.loads((PRIOR/'manifest.json').read_text())['code_hashes']
        for name in ['stable_backend.py','seven_backend.py','invert_blind.py','formal_noise_v10.py']:
            if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=expected[name]:raise RuntimeError('Recovery kernel changed: '+name)
        for case in design['cases']:
            source=PRIOR/case['id'];target=out/case['id']
            if source.exists() and not target.exists():shutil.copytree(source,target)
        save(out/'recovery_manifest.json',dict(prior_run=str(PRIOR),copied_originals_preserved=True,
             unchanged_kernel_hashes={k:expected[k] for k in ['stable_backend.py','seven_backend.py','invert_blind.py','formal_noise_v10.py']},
             repair='Fresh CUDA process per configuration; pre-node VRAM diagnostics; no declared root cause',time_limit_minutes=60))
    completed=[];attempted=0
    for case in design['cases']:
        folder=out/case['id']
        if audit(folder):completed.append(case['id']);continue
        if attempted>=4 or time.monotonic()-began>45*60:break
        attempted+=1
        for retry in range(3):
            notify('isolated_case',case=case['id'],attempt=retry+1,completed_cases=len(completed),total=28)
            stem=out/f"worker_{case['id']}_{os.environ.get('SLURM_JOB_ID','local')}_{retry}"
            with stem.with_suffix('.stdout.log').open('w') as stdout,stem.with_suffix('.stderr.log').open('w') as stderr:
                run=subprocess.run([sys.executable,'-u','-X','faulthandler',str(HERE/'run_batch.py'),'--case',case['id'],'--output',str(out)],stdout=stdout,stderr=stderr)
            save(stem.with_suffix('.status.json'),dict(returncode=run.returncode,case=case['id'],retry=retry,elapsed_seconds=time.monotonic()-began))
            if run.returncode==0 and audit(folder):completed.append(case['id']);break
            if time.monotonic()-began>45*60:break
        else:save(out/(case['id']+'_isolated_failure.json'),dict(case=case['id'],reason='Three isolated worker attempts failed; inspect logs; numerical failure not suppressed'))
    remaining=[c['id'] for c in design['cases'] if c['id'] not in completed]
    save(out/'continuation.json',dict(completed_cases=completed,remaining_cases=remaining,all_clean_completed=not remaining,
         next_action='Run another unchanged one-hour chunk' if remaining else 'Run isolated V18 noise extension after clean audit',output=str(out)))
    notify('chunk_completed',completed_cases=len(completed),remaining_cases=len(remaining))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output)
