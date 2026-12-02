"""Resumable clean batch. Truth is restricted to generation and post-fit scoring."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback
import numpy as np
from wide_backend import WideSpatial
from source_bridge import verify_sources,gpu_source_hashes,availability
HERE=Path(__file__).resolve().parent
FREE=['gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']

def save(path,obj):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8');tmp.replace(path)

def inverse(obs,folder,seed,instrument):
    attempts=[]
    for retry in range(3):
        dest=folder if retry==0 else folder.with_name(folder.name+f'_retry{retry}')
        if (dest/'summary.json').exists():
            result=json.loads((dest/'summary.json').read_text());return result,dest,attempts
        if dest.exists():
            attempts.append(dict(output=str(dest),state='prior_incomplete_preserved'));continue
        cmd=[sys.executable,str(HERE/'invert_blind.py'),'--observations',str(obs),'--output',str(dest),
             '--instrument',str(instrument),'--seed',str(seed)]
        # Retry numerical execution failures without reading previous estimates.
        with dest.with_suffix('.stdout.log').open('w') as stdout,dest.with_suffix('.stderr.log').open('w') as stderr:
            started=time.perf_counter();r=subprocess.run(cmd,stdout=stdout,stderr=stderr)
        attempts.append(dict(output=str(dest),returncode=r.returncode,seconds=time.perf_counter()-started))
        if r.returncode==0:
            with np.load(dest/'joint_spectra.npz',allow_pickle=False) as data:
                if data['predicted'].shape!=(5,20001) or not all(np.isfinite(data[k]).all() for k in data.files):raise ValueError('Invalid full inverse spectrum')
                if not np.allclose(data['residual'],data['predicted']-data['observed'],atol=1e-15,rtol=0):raise ValueError('Residual closure failed')
            return json.loads((dest/'summary.json').read_text()),dest,attempts
    raise RuntimeError('Inverse failed after isolated retries: '+str(attempts))

def numerical(b,p,u,notify):
    waves=[200.,251.553117647,400.,600.];rows=[]
    fine=WideSpatial({**p,'grid':1024,'pupil_radial':256,'pupil_azimuthal':1024,'roi_radial':48,'roi_azimuthal':192})
    for w in waves:
        notify('spatial_check',wavelength_nm=w)
        wave=b.xp.asarray([w]);factor=b.normalization_factors(wave)[:,None]
        a=b.host(b.eq.reconstruct_current(b.node(w,u)[None]*factor,wave,p))[0]
        c=fine.host(fine.eq.reconstruct_current(fine.node(w,u)[None]*factor,wave,p))[0]
        rows.append(dict(wavelength_nm=w,max_abs=float(np.max(abs(a-c)))))
    del fine
    return dict(spatial_checks=rows,threshold=2e-5,passed=max(x['max_abs'] for x in rows)<=2e-5,
                scope='Four sampled joint spatial/pupil/ROI refinements; failed points remain exploratory')

def score(result,truth,case,seed,dest,attempts):
    estimate=np.array(result['best']['parameters']);err=estimate-truth;err[0]*=1000
    lo=np.array([95,-.05,-.05,20,1,30,30]);hi=np.array([105,.05,.05,40,20,50,50])
    return dict(case=case,seed=seed,truth=truth.tolist(),estimate=estimate.tolist(),errors_L_nm_angles_deg_films_nm=err.tolist(),
                RMSE=result['best']['RMSE'],max_abs=result['best']['max_abs'],optimizer_success=result['best']['success'],
                bound_hits=((abs(estimate-lo)<1e-6)|(abs(estimate-hi)<1e-6)).tolist(),
                compute_seconds=result['compute_seconds'],total_seconds=result['total_seconds'],attempts=attempts,
                candidates=json.loads((dest/'local_candidates.json').read_text()),output=str(dest))

def main(out,case_id=None):
    out.mkdir(parents=True,exist_ok=True);design=json.loads((HERE/'design.json').read_text())
    frozen={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')}
    manifest=dict(design=design,sources=verify_sources(),gpu_sources=gpu_source_hashes(),runtime=availability(),code_hashes=frozen,
                  inverse_inputs='observation NPZ + known instrument excluding all seven unknowns + independent search seed',
                  precision='float64/complex128',scope='Finite search; not global uniqueness or experimental precision')
    if (out/'manifest.json').exists() and json.loads((out/'manifest.json').read_text())['code_hashes']!=frozen:raise RuntimeError('Cannot resume with changed code; choose fresh output')
    save(out/'manifest.json',manifest);started=time.perf_counter();rows=[];failures=[]
    def notify(stage,**kw):
        record=dict(stage=stage,elapsed_seconds=time.perf_counter()-started,**kw);save(out/'progress.json',record);print(json.dumps(record),flush=True)
    # Real numerical qualification occurs only in allocated GPU compute job.
    if not (out/'callback_gate/qualification.json').exists():
        notify('qualifying_callbacks');gate=out/'callback_gate';gate.mkdir(exist_ok=True)
        from invert_blind import UnknownFilm,qualify
        g=UnknownFilm();test=np.array([[100.13,.043,-.039,23,17,47,33]])
        g.b.set_observations(g.b.host(g.predict(test)[0]));qualify(g,gate);del g
    if not json.loads((out/'callback_gate/qualification.json').read_text())['passed']:raise RuntimeError('Callback gate not passed')
    baseline=json.loads((HERE/'baseline_manifest.json').read_text())['configuration']
    selected=[c for c in design['cases'] if case_id is None or c['id']==case_id]
    if not selected:raise ValueError('Unknown case id')
    for index,case in enumerate(selected):
        name=case['id'];folder=out/name;folder.mkdir(exist_ok=True);truth=np.array(case['parameters'])
        notify('case_start',case=name,index=index+1,total=28)
        try:
            p={**baseline,**dict(zip(FREE,truth.tolist()))};save(folder/'generation.json',dict(parameters=truth.tolist(),configuration=p,noise='none'))
            if not (folder/'observations.npz').exists():
                begin=time.perf_counter();b=WideSpatial(p);b.checkpoint_directory=folder/'normalized_checkpoints'
                spectra=b.host(b.predict_device(truth[:3],lambda i,n,w:notify('spatial_nodes',case=name,node=i,total=n,wavelength_nm=w)))
                if spectra.shape!=(5,20001) or not np.isfinite(spectra).all():raise ValueError('Invalid spatial observation')
                np.savez_compressed(folder/'observations.npz',wavelength_nm=b.axis,spectra=spectra)
                save(folder/'generation_timing.json',dict(seconds=time.perf_counter()-begin))
                checks=numerical(b,p,truth[:3],notify);save(folder/'numerical_checks.json',checks);del b
            elif not (folder/'numerical_checks.json').exists():
                b=WideSpatial(p);save(folder/'numerical_checks.json',numerical(b,p,truth[:3],notify));del b
            checks=json.loads((folder/'numerical_checks.json').read_text())
            paired=[]
            for seed in design['search_seeds']:
                notify('blind_inverse',case=name,seed=seed,index=index+1,total=28)
                result,dest,attempts=inverse(folder/'observations.npz',folder/f'inverse_{seed}',seed,HERE/'known_instrument.json')
                row=score(result,truth,name,seed,dest,attempts);row['numerical_sampled_pass']=checks['passed'];rows.append(row);paired.append(row)
                save(out/'results.json',rows)
            difference=np.array(paired[0]['estimate'])-paired[1]['estimate'];difference[0]*=1000
            save(folder/'seed_comparison.json',dict(difference_L_nm_angles_deg_films_nm=difference.tolist()))
        except Exception as exc:
            failure=dict(case=name,stage=json.loads((out/'progress.json').read_text())['stage'],error=str(exc),traceback=traceback.format_exc())
            failures.append(failure);save(folder/'failure.json',failure);save(out/'failures.json',failures)
            notify('case_failed_continuing',case=name,error=str(exc))
    summary=dict(stage='clean_completed' if not failures else 'clean_completed_with_failures',cases=28,inverse_runs=len(rows),failures=failures,results=rows,total_seconds=time.perf_counter()-started)
    save(out/'summary.json',summary);notify(summary['stage'],inverse_runs=len(rows),failed_cases=len(failures))
    # The noise extension has its own outputs, seeds, audits and sampling gates.
    if case_id is None:subprocess.run([sys.executable,str(HERE/'run_noise.py'),'--clean-output',str(out),'--output',str(out/'noise_extension')],check=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--case');args=parser.parse_args();main(args.output,args.case)
