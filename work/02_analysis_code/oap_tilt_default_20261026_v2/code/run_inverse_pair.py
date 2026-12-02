import argparse, hashlib, json, os, subprocess, sys, time, traceback
from pathlib import Path

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def state(p,obj):
    p=Path(p); tmp=p.with_suffix(p.suffix+'.tmp'); tmp.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8'); tmp.replace(p)

def main():
    a=argparse.ArgumentParser(); a.add_argument('--root',type=Path,required=True); a.add_argument('--run-dir',type=Path,required=True); a.add_argument('--block-dir',type=Path,required=True); a.add_argument('--soft-budget',type=float,default=3300); a.add_argument('--started-monotonic',type=float,required=True); a.add_argument('--observations-path',type=Path,required=True); a.add_argument('--known-config-path',type=Path,required=True); a.add_argument('--task-input-manifest',type=Path,required=True); z=a.parse_args()
    root=z.root.resolve(); data=root/'data'; run=z.run_dir; out=run/'output'; obs=z.observations_path.resolve(); known=z.known_config_path.resolve(); task_manifest=z.task_input_manifest.resolve(); start=z.started_monotonic
    if not obs.is_file() or not known.is_file(): raise RuntimeError('New GH5 observation or known-only config missing')
    import numpy as np
    with np.load(obs,allow_pickle=False) as q:
        y=q['spectra']; wave=q['wavelength_nm']
        if y.shape!=(5,20001) or not np.isfinite(y).all() or wave.shape!=(20001,): raise ValueError('New observation shape/finite gate failed')
    task_obj=json.loads(task_manifest.read_text(encoding='utf-8'))
    if task_obj.get('task')!='TASK_OAP_TILT_DEFAULT_20261026_01' or task_obj.get('observation_sha256')!=sha(obs) or task_obj.get('known_sha256')!=sha(known): raise RuntimeError('Task input identity check failed')
    known_obj=json.loads(known.read_text(encoding='utf-8'))
    forbidden={'gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm','case','truth','film_nm'}
    if forbidden.intersection(known_obj): raise ValueError('Generation unknown parameters contaminated known config')
    pairdir=out/'inverse'; pairdir.mkdir(parents=True,exist_ok=True)
    progress=run/'inverse_progress.json'; recs=[]; obs_sha=sha(obs); known_sha=sha(known)
    for seed in (2026102601,2026102602):
        case=f'GH5_beta001_002_seed{seed}'; dest=pairdir/f'seed_{seed}'; summary=dest/'summary.json'; manifest=dest/'manifest.json'
        if summary.is_file() and manifest.is_file():
            sm=json.loads(summary.read_text()); mf=json.loads(manifest.read_text())
            if sm.get('seed')==seed and mf.get('seed')==seed and mf.get('case_id')==f'GH5_beta001_002_seed{seed}' and mf.get('stage')=='TASK_OAP_TILT_DEFAULT_20261026_01' and mf.get('observation_sha256')==obs_sha and mf.get('known_sha256')==known_sha and mf.get('task_input_manifest_sha256')==sha(task_manifest) and sm.get('variant')=='S_both':
                recs.append({'seed':seed,'status':'already_complete_same_frozen_input','summary_sha256':sha(summary)}); continue
            raise RuntimeError(f'Existing inverse output identity mismatch for seed {seed}; preserve and stop')
        if dest.exists():
            raise RuntimeError(f'Incomplete prior seed directory exists for {seed}; preserve and do not rerun automatically')
        remaining=z.soft_budget-(time.monotonic()-start)
        if remaining<300:
            state(progress,{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'paused_soft_budget','completed':recs,'next_seed':seed,'observation_sha256':obs_sha,'known_sha256':known_sha,'task_input_manifest_sha256':sha(task_manifest)})
            return 75
        cmd=[sys.executable,'-u',str(root/'code/run_inverse_strategy.py'),'--root',str(root),'--output',str(dest),'--case-id',case,'--stage','TASK_OAP_TILT_DEFAULT_20261026_01','--variant','S_both','--observations-path',str(obs),'--known-config',str(known),'--task-input-manifest',str(task_manifest),'--seed',str(seed)]
        state(progress,{'status':'running','completed':recs,'current_seed':seed,'observation_sha256':obs_sha,'known_sha256':known_sha,'argv':cmd})
        so=z.block_dir/f'inverse_seed_{seed}.stdout'; se=z.block_dir/f'inverse_seed_{seed}.stderr'; began=time.monotonic()
        try:
            with so.open('xb') as fo,se.open('xb') as fe:
                cp=subprocess.run(cmd,stdout=fo,stderr=fe,timeout=max(1,int(remaining-120)))
        except subprocess.TimeoutExpired:
            state(progress,{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'seed_interrupted_no_checkpoint','completed':recs,'interrupted_seed':seed,'elapsed_s':time.monotonic()-began,'continuation':'manual review; no automatic duplicate seed'})
            return 124
        if cp.returncode!=0 or not summary.is_file() or not manifest.is_file():
            state(progress,{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'seed_failed_or_incomplete','completed':recs,'failed_seed':seed,'returncode':cp.returncode,'stdout':str(so),'stderr':str(se),'continuation':'manual review; preserve partial attempt'})
            return 1
        sm=json.loads(summary.read_text()); mf=json.loads(manifest.read_text())
        if sm.get('seed')!=seed or sm.get('variant')!='S_both' or mf.get('observation_sha256')!=obs_sha or mf.get('known_sha256')!=known_sha:
            state(progress,{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'seed_identity_failure','completed':recs,'failed_seed':seed,'continuation':'manual review'})
            return 1
        recs.append({'seed':seed,'status':'completed','runtime_s':sm.get('total_seconds'),'DE_success':sm.get('DE_success'),'best_RMSE':sm.get('best',{}).get('RMSE'),'summary_sha256':sha(summary),'manifest_sha256':sha(manifest)})
        state(progress,{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'running','completed':recs,'next_seed':None,'observation_sha256':obs_sha,'known_sha256':known_sha})
    state(progress,{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'completed_both_seeds','completed':recs,'observation_sha256':obs_sha,'known_sha256':known_sha})
    return 0
if __name__=='__main__': raise SystemExit(main())
