"""GPU strict instrument-grid refinement; fixed cached baseline geometry only."""
from pathlib import Path
import argparse,copy,json,subprocess,sys,time
import numpy as np
OLD=Path('/data/run01/scxl838/system_realism_stage01_20261017_v2')
SNAPSHOT=OLD/'frozen_snapshot'
for name in ['multi_roi_gpu_20261010','multi_roi_stage3_stable_sampling_20261012']:
    sys.path.insert(0,str(SNAPSHOT/'work/02_analysis_code'/name))
CASES={'interior_A':[100.24,.0013,-.0009,23,17,47,33], 'zero_tilt':[101.16,0,0,26,13,44,36]}
def save(path,value):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(value,indent=2,allow_nan=False));tmp.replace(path)
def worker(case,out):
    from source_bridge import verify_sources,availability
    from stable_backend import StableSpatialBackend
    verify_sources();runtime=availability();assert runtime['available'],runtime
    base=json.loads((SNAPSHOT/'work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json').read_text())['configuration']
    base.update(dict(zip(['gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'],CASES[case])))
    start=time.perf_counter();b=StableSpatialBackend(base);xp=b.xp;u=CASES[case][:3]
    # Read-only durable cache: refuse missing nodes rather than recomputing or
    # writing to the old version. Bound method checks exact parameters/wavelength.
    import hashlib
    digest=hashlib.sha256(json.dumps(b.configuration(u),sort_keys=True).encode()).hexdigest()
    cache=OLD/'output'/('checkpoints_'+case)/digest
    assert all((cache/f'node_{i:04d}.npz').is_file() for i in range(len(b.knots_host)))
    b.checkpoint_directory=OLD/'output'/('checkpoints_'+case)
    baseline=b.predict_device(u);previous=baseline;arrays={'wavelength_nm':b.axis,'step_0_002':b.host(baseline)};rows=[]
    with np.load(OLD/'output'/f'full_{case}.npz',allow_pickle=False) as z:
        replay=float(abs(arrays['step_0_002']-z['spectra']).max());assert replay<=1e-9
    previous_step=.002
    for step in [.001,.0005,.00025]:
        config=copy.deepcopy(b.model.generator_config);config['INTERNAL_WAVELENGTH_STEP_NM']=step
        # Original constructor is immutable CPU input-array initialization;
        # all physical spectrum reconstruction/convolution remains on GPU.
        model=b.web.Eq99xNumpyStrictSpectrometerBackend(b.axis/1000,config,b.model.internal_margin_nm).model
        grid=xp.asarray(model.internal_nm,dtype=xp.float64)
        signal=xp.empty((5,len(grid)),dtype=xp.float64)
        for first in range(0,len(grid),2048):
            signal[:,first:first+2048]=b.raw_at(grid[first:first+2048],u).T
        filtered=b.filter(signal*xp.asarray(model.electron_weight),sigma=model.ils_sigma_nm/model.internal_step_nm,
                          axis=-1,mode='nearest',truncate=model.ils_truncate_sigma)
        left=np.clip(np.searchsorted(model.internal_nm,b.axis,side='left'),1,len(model.internal_nm)-1)-1
        alpha=xp.asarray((b.axis-model.internal_nm[left])/(model.internal_nm[left+1]-model.internal_nm[left]))
        left=xp.asarray(left)
        prediction=model.exposure_ratio*(filtered[:,left]+alpha*(filtered[:,left+1]-filtered[:,left]))/xp.asarray(model.reference_sampled)
        host=b.host(prediction);assert host.shape==(5,20001) and np.isfinite(host).all()
        err=b.host(prediction-previous);idx=np.unravel_index(abs(err).argmax(),err.shape)
        rows.append(dict(previous_step_nm=previous_step,step_nm=step,max_abs=float(abs(err).max()),
                         worst_roi=int(idx[0]),worst_wavelength_nm=float(b.axis[idx[1]]),passed=float(abs(err).max())<=2e-5))
        arrays['step_'+str(step).replace('.','_')]=host;previous=prediction;previous_step=step
        save(out/f'{case}.progress.json',dict(completed_step_nm=step,checks=rows))
        del signal,filtered
    np.savez_compressed(out/f'{case}.npz',**arrays)
    save(out/f'{case}.json',dict(case=case,replay_max_abs=replay,rows=rows,
        final_pair_passed=rows[-1]['passed'],default_step_qualified=all(r['passed'] for r in rows),
        runtime=runtime,seconds=time.perf_counter()-start,stage0_release=False,
        limits='Same baseline geometry isolates instrument-grid error, not refined spatial/full-material qualification.'))
def main(out):
    out.mkdir(parents=True,exist_ok=True);deadline=time.monotonic()+3100
    for case in CASES:
        if (out/f'{case}.json').exists():continue
        with (out/f'{case}.stdout.log').open('a') as log,(out/f'{case}.stderr.log').open('a') as err:
            try:r=subprocess.run([sys.executable,__file__,'--worker',case,'--output',str(out)],stdout=log,stderr=err,timeout=max(1,deadline-time.monotonic()))
            except subprocess.TimeoutExpired:save(out/'chunk_timeout.json',dict(case=case));break
        if r.returncode:save(out/f'{case}.failure.json',dict(case=case,returncode=r.returncode))
    save(out/'continuation.json',dict(done=[c for c in CASES if (out/f'{c}.json').exists()],pending=[c for c in CASES if not (out/f'{c}.json').exists()],stage0_pass=False))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--worker');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    if a.worker:worker(a.worker,a.output)
    else:main(a.output)
