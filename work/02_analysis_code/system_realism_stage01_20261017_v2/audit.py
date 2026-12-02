"""Isolated GPU workers; unchanged frozen equations; sampled qualification only."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
SNAPSHOT=PROJECT/'frozen_snapshot'
sys.path.insert(0,str(SNAPSHOT/'work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012'))
sys.path.insert(0,str(SNAPSHOT/'work/02_analysis_code/multi_roi_gpu_20261010'))
CASES={
 'interior_A':[100.24,.0013,-.0009,23,17,47,33],
 'interior_B':[99.87,-.002,.003,37,4,32,48],
 'zero_tilt':[101.16,0,0,26,13,44,36],
 'large_tilt':[100.37,.0045,-.0043,34,6,46,32],
 'lower_edge':[95.06,-.0035,.0027,20.2,19.8,30.2,49.8],
 'upper_edge':[104.94,.0037,-.0031,39.8,1.2,49.8,30.2]}
WAVES=[200.,251.553117647,400.,600.]
# Separate numerical axes; fine/window cases intentionally exceed the web UI's
# input limits ONLY by audit overrides. Frozen equations are not modified.
LEVELS={
 'base':{},'grid':{'grid':1024},
 'pupil':{'pupil_radial':256,'pupil_azimuthal':1024},
 'roi':{'roi_radial':48,'roi_azimuthal':192},
 'joint':{'grid':1024,'pupil_radial':256,'pupil_azimuthal':1024,'roi_radial':48,'roi_azimuthal':192},
 'fine':{'grid':2048,'pupil_radial':512,'pupil_azimuthal':2048,'roi_radial':96,'roi_azimuthal':384},
 'window':{'grid':1536,'window_mm':2.4,'pupil_radial':256,'pupil_azimuthal':1024,'roi_radial':48,'roi_azimuthal':192}}
def save(path,obj):
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8');temporary.replace(path)
def backend(case,level='base',mode='cuda'):
    from stable_backend import StableSpatialBackend
    base=json.loads((SNAPSHOT/'work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json').read_text())['configuration']
    p={**base,**dict(zip(['gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'],CASES[case]))}
    b=StableSpatialBackend(p,backend=mode)
    b.p.update(LEVELS[level])
    return b
def node_value(b,w,u):
    wave=b.xp.asarray([w]);g=b.node(w,u)
    return b.host(b.eq.reconstruct_current(g[None]*b.normalization_factors(wave)[:,None],wave,b.p))[0]
def worker(task,out):
    from source_bridge import verify_sources,availability
    runtime=availability();assert runtime['available'],runtime
    verify_sources();started=time.perf_counter()
    if task=='closure':
        b=backend('interior_A');u=CASES['interior_A'][:3]
        closure=[]
        for w in WAVES:
            direct=b.node(w,u,normalized=False)
            restored=b.node(w,u)*b.normalization_factors(b.xp.asarray([w]))[0,None]
            closure.append(float(b.host(b.xp.max(abs(direct-restored)))))
        small={'grid':256,'pupil_radial':32,'pupil_azimuthal':128,'roi_radial':12,'roi_azimuthal':48}
        b.p.update(small);cpu=backend('interior_A',mode='numpy-diagnostic');cpu.p.update(small)
        parity=[float(abs(node_value(b,w,u)-node_value(cpu,w,u)).max()) for w in WAVES]
        result=dict(passed=max(closure+parity)<=1e-9,path_Gram_errors=closure,CPU_GPU_spectrum_errors=parity)
    elif task.startswith('full:'):
        case=task.split(':')[1];b=backend(case);u=CASES[case][:3]
        b.checkpoint_directory=out/('checkpoints_'+case)
        def progress(i,n,w):
            save(out/('progress_'+case+'.json'),dict(node=int(i),total=int(n),wavelength_nm=float(w)))
        spectrum=b.host(b.predict_device(u,progress));b.synchronize()
        assert spectrum.shape==(5,20001) and np.isfinite(spectrum).all()
        with np.load(SNAPSHOT/f'work/04_results_and_datasets/multi_roi_stage3_stable_1692389/{case}/observations.npz',allow_pickle=False) as old:
            assert np.array_equal(b.axis,old['wavelength_nm'])
            difference=spectrum-old['spectra']
        np.savez_compressed(out/('full_'+case+'.npz'),wavelength_nm=b.axis,spectra=spectrum,difference=difference)
        holdouts=[float(abs(b.host(b.raw_at([w],u))[0]-node_value(b,w,u)).max()) for w in np.linspace(200.137,599.731,17)]
        result=dict(passed=float(abs(difference).max())<=1e-9 and max(holdouts)<=2e-5,
                    replay_max_abs=float(abs(difference).max()),spectral_holdouts=holdouts,shape=list(spectrum.shape))
    else:
        _,case,level=task.split(':');b=backend(case,level);u=CASES[case][:3]
        values=np.asarray([node_value(b,w,u) for w in WAVES]);assert values.shape==(4,5) and np.isfinite(values).all()
        np.savez_compressed(out/f'nodes_{case}_{level}.npz',wavelength_nm=WAVES,spectra=values)
        result=dict(executed=True,finite=True,configuration=b.p,qualification='pending cross-level comparison')
    result.update(task=task,seconds=time.perf_counter()-started,runtime=runtime)
    save(out/(task.replace(':','_')+'.json'),result)
def summarize(out,tasks):
    rows=[]
    for case in CASES:
        paths={k:out/f'nodes_{case}_{k}.npz' for k in LEVELS}
        if all(p.exists() for p in paths.values()):
            values={k:np.load(p,allow_pickle=False)['spectra'] for k,p in paths.items()}
            errors={k:float(abs(values[k]-values['base']).max()) for k in ('grid','pupil','roi','joint')}
            errors.update(joint_to_fine=float(abs(values['joint']-values['fine']).max()),window_change=float(abs(values['joint']-values['window']).max()))
            rows.append(dict(case=case,errors=errors,sampled_pass=errors['joint_to_fine']<=2e-5 and errors['window_change']<=2e-5))
    done=[t for t in tasks if (out/(t.replace(':','_')+'.json')).exists()]
    save(out/'continuation.json',dict(done=done,pending=[t for t in tasks if t not in done],sampled_spatial=rows,
         all_tasks_executed=len(done)==len(tasks),stage0_pass=False,
         limits='No automatic release: requires all gates, return-count and strict-grid refinement review; sampled checks do not certify all wavelengths or bounds.'))
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    tasks=['closure','full:interior_A','full:zero_tilt']+[f'nodes:{c}:{l}' for c in CASES for l in LEVELS]
    deadline=time.monotonic()+3100
    for task in tasks:
        result=out/(task.replace(':','_')+'.json')
        if result.exists():continue
        if time.monotonic()>deadline:break
        print('TASK',task,flush=True)
        with (out/(task.replace(':','_')+'.stdout.log')).open('a') as log,(out/(task.replace(':','_')+'.stderr.log')).open('a') as err:
            try:r=subprocess.run([sys.executable,__file__,'--worker',task,'--output',str(out)],stdout=log,stderr=err,timeout=max(1,deadline-time.monotonic()))
            except subprocess.TimeoutExpired:
                save(out/'chunk_timeout.json',dict(task=task));break
        summarize(out,tasks)
        if r.returncode:
            save(out/(task.replace(':','_')+'.failure.json'),dict(task=task,returncode=r.returncode))
            if task=='closure':raise RuntimeError('CPU/GPU/path closure failed; no later tasks released')
        elif task=='closure' and not json.loads(result.read_text())['passed']:raise RuntimeError('Closure numerical gate failed')
    summarize(out,tasks)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--worker');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    if a.worker:worker(a.worker,a.output)
    else:main(a.output)
