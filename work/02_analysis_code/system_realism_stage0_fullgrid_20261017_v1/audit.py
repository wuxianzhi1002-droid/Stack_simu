"""Full-band spatial-grid qualification; independent version, no new physics."""
from pathlib import Path
import argparse,json,subprocess,sys,time
import numpy as np
OLD=Path('/data/run01/scxl838/system_realism_stage01_20261017_v2')
SNAPSHOT=OLD/'frozen_snapshot'
for name in ['multi_roi_gpu_20261010','multi_roi_stage3_stable_sampling_20261012']:
    sys.path.insert(0,str(SNAPSHOT/'work/02_analysis_code'/name))
CASES={'large_tilt':[100.37,.0045,-.0043,34,6,46,32],
 'upper_edge':[104.94,.0037,-.0031,39.8,1.2,49.8,30.2],
 'interior_A':[100.24,.0013,-.0009,23,17,47,33],
 'interior_B':[99.87,-.002,.003,37,4,32,48],
 'zero_tilt':[101.16,0,0,26,13,44,36],
 'lower_edge':[95.06,-.0035,.0027,20.2,19.8,30.2,49.8]}
def save(path,obj):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2,allow_nan=False));tmp.replace(path)
def worker(task,out):
    from source_bridge import verify_sources,availability
    from stable_backend import StableSpatialBackend
    verify_sources();runtime=availability();assert runtime['available'],runtime
    case,g=task.split(':');grid=int(g)
    config=json.loads((SNAPSHOT/'work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json').read_text())['configuration']
    config.update(dict(zip(['gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'],CASES[case])))
    b=StableSpatialBackend(config)
    b.p.update(grid=grid,pupil_radial=512,pupil_azimuthal=2048,roi_radial=96,roi_azimuthal=384)
    assert np.sqrt(2)*max(b.knots_host)*1e-9/(2*b.p['window_mm']*1e-3/grid)<1
    # Same frozen-version exact-input checkpoints permit time-bounded chunks;
    # no old inverse state or other-case initializations are consumed.
    b.checkpoint_directory=out/('checkpoints_'+case+'_'+g)
    start=time.perf_counter()
    def progress(i,n,w):save(out/(task.replace(':','_')+'.progress.json'),dict(node=int(i),total=int(n),wavelength_nm=float(w)))
    spectra=b.host(b.predict_device(CASES[case][:3],progress));b.synchronize()
    assert spectra.shape==(5,20001) and np.isfinite(spectra).all()
    holdouts=[]
    for w in np.linspace(200.137,599.731,17):
        wave=b.xp.asarray([w]);direct=b.eq.reconstruct_current(b.node(w,CASES[case][:3])[None]*b.normalization_factors(wave)[:,None],wave,b.p)[0]
        holdouts.append(float(abs(b.host(direct-b.raw_at([w],CASES[case][:3])[0])).max()))
    key=task.replace(':','_')
    tmp=out/(key+'.npz.tmp')
    with tmp.open('wb') as f:np.savez_compressed(f,wavelength_nm=b.axis,spectra=spectra)
    tmp.replace(out/(key+'.npz'))
    save(out/(key+'.json'),dict(task=task,configuration=b.p,runtime=runtime,seconds=time.perf_counter()-start,
        spectral_holdouts=holdouts,spectral_holdouts_passed=max(holdouts)<=2e-5,stage0_release=False))
def summary(out,tasks):
    done=[t for t in tasks if (out/(t.replace(':','_')+'.json')).exists()];rows=[]
    for case in CASES:
        paths=[out/f'{case}_{g}.npz' for g in [2048,3072]]
        if all(p.exists() for p in paths):
            with np.load(paths[0],allow_pickle=False) as x,np.load(paths[1],allow_pickle=False) as y:
                assert np.array_equal(x['wavelength_nm'],y['wavelength_nm'])
                delta=x['spectra']-y['spectra'];idx=np.unravel_index(abs(delta).argmax(),delta.shape)
                rows.append(dict(case=case,max_abs=float(abs(delta).max()),worst_roi=int(idx[0]),
                    worst_wavelength_nm=float(x['wavelength_nm'][idx[1]]),passed=float(abs(delta).max())<=2e-5))
    save(out/'continuation.json',dict(done=done,pending=[t for t in tasks if t not in done],fullband_grid_checks=rows,stage0_pass=False,
        limits='Full-band pairs plus holdouts required; instrument and material input qualifications remain separate.'))
def main(out):
    out.mkdir(parents=True,exist_ok=True);tasks=[f'{c}:{g}' for c in CASES for g in [2048,3072]];deadline=time.monotonic()+3100
    for task in tasks:
        key=task.replace(':','_')
        if (out/(key+'.json')).exists():continue
        if time.monotonic()>=deadline:break
        with (out/(key+'.stdout.log')).open('a') as log,(out/(key+'.stderr.log')).open('a') as err:
            try:r=subprocess.run([sys.executable,__file__,'--worker',task,'--output',str(out)],stdout=log,stderr=err,timeout=max(1,deadline-time.monotonic()))
            except subprocess.TimeoutExpired:save(out/'chunk_timeout.json',dict(task=task));break
        if r.returncode:save(out/(key+'.failure.json'),dict(task=task,returncode=r.returncode))
        summary(out,tasks)
    summary(out,tasks)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--worker');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    if a.worker:worker(a.worker,a.output)
    else:main(a.output)
