"""GPU-only supplemental spatial-grid/return-count audit, not stage release."""
import argparse, json, subprocess, sys, time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SNAPSHOT=Path('/data/run01/scxl838/system_realism_stage01_20261017_v2/frozen_snapshot')
for name in ['multi_roi_gpu_20261010','multi_roi_stage3_stable_sampling_20261012']:
    sys.path.insert(0,str(SNAPSHOT/'work/02_analysis_code'/name))
CASES={
 'interior_A':[100.24,.0013,-.0009,23,17,47,33],
 'interior_B':[99.87,-.002,.003,37,4,32,48],
 'zero_tilt':[101.16,0,0,26,13,44,36],
 'large_tilt':[100.37,.0045,-.0043,34,6,46,32],
 'lower_edge':[95.06,-.0035,.0027,20.2,19.8,30.2,49.8],
 'upper_edge':[104.94,.0037,-.0031,39.8,1.2,49.8,30.2]}
WAVES=[200.,251.553117647,400.,600.]

def save(path,obj):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2,allow_nan=False));tmp.replace(path)

def worker(task,out):
    from source_bridge import verify_sources, availability
    from stable_backend import StableSpatialBackend
    verify_sources();runtime=availability();assert runtime['available'],runtime
    kind,case=task.split(':');grid=int(kind) if kind.isdigit() else 2048
    base=json.loads((SNAPSHOT/'work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json').read_text())['configuration']
    base.update(dict(zip(['gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'],CASES[case])))
    b=StableSpatialBackend(base);p=b.p
    p.update(grid=grid,pupil_radial=512,pupil_azimuthal=2048,roi_radial=96,roi_azimuthal=384)
    xp=b.xp;values=[];references=[];start=time.perf_counter()
    for w in WAVES:
        # Whole square angular grid must remain propagating: do not clip kz.
        assert np.sqrt(2)*w*1e-9/(2*p['window_mm']*1e-3/grid)<1
        if kind!='returns':
            g=b.node(w,CASES[case][:3]);wave=xp.asarray([w])
            value=b.eq.reconstruct_current(g[None]*b.normalization_factors(wave)[:,None],wave,p)[0]
        else:
            c=b.eq.Cavity(w,n=grid,side_m=p['window_mm']*1e-3,
                beta_deg=(p['beta_x_deg'],p['beta_y_deg']),theta_deg=(p['theta_deg'],0.),
                parameters_nm=b.eq.parameters(p),beam_diameter_m=p['beam_mm']*1e-3,beam_profile=p['profile'])
            # Unnormalized original fields; same 17-path Gram also contains the
            # exact 13-path principal block. No synthetic normalization change.
            paths=c.paths(returns=16)
            centers=[(r['x_um']*1e-6,r['y_um']*1e-6) for r in b.web.roi_layout(p)]
            g=b.eq.gram_many(c,paths,p['na'],512,2048,96,384,
                roi_diameter_m=p['roi_um']*1e-6,roi_centers_m=centers,focus_depth_m=p['focus_um']*1e-6)
            wave=xp.asarray([w]);value=b.eq.reconstruct_current(g[None],wave,p)[0]
            references.append(b.host(b.eq.reconstruct_current(g[None,:,:13,:13],wave,p)[0]))
        values.append(b.host(value));b.synchronize()
        save(out/(task.replace(':','_')+'.progress.json'),dict(wavelength_nm=w,completed=len(values),total=4))
        del g
        if kind=='returns':del c,paths
        xp.get_default_memory_pool().free_all_blocks()
    a=np.asarray(values);assert a.shape==(4,5) and np.isfinite(a).all()
    arrays=dict(wavelength_nm=WAVES,spectra=a)
    if references:arrays['returns12']=np.asarray(references)
    np.savez_compressed(out/(task.replace(':','_')+'.npz'),**arrays)
    save(out/(task.replace(':','_')+'.json'),dict(task=task,grid=grid,configuration=p,
        seconds=time.perf_counter()-start,runtime=runtime,finite=True,stage0_pass=False))

def main(out):
    out.mkdir(parents=True,exist_ok=True)
    tasks=[f'{level}:{case}' for level in ['3072','3584','returns'] for case in CASES]
    deadline=time.monotonic()+3100
    for task in tasks:
        key=task.replace(':','_')
        if (out/(key+'.json')).exists():continue
        if time.monotonic()>=deadline:break
        with (out/(key+'.stdout.log')).open('a') as log,(out/(key+'.stderr.log')).open('a') as err:
            try:r=subprocess.run([sys.executable,__file__,'--worker',task,'--output',str(out)],stdout=log,stderr=err,timeout=max(1,deadline-time.monotonic()))
            except subprocess.TimeoutExpired:save(out/'chunk_timeout.json',dict(task=task));break
        if r.returncode:save(out/(key+'.failure.json'),dict(task=task,returncode=r.returncode))
    done=[t for t in tasks if (out/(t.replace(':','_')+'.json')).exists()]
    save(out/'continuation.json',dict(done=done,pending=[t for t in tasks if t not in done],stage0_pass=False,
        limits='Sampled refinement only; strict instrument/internal-grid and material guards remain unqualified.'))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--worker');ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    if args.worker:worker(args.worker,args.output)
    else:main(args.output)
