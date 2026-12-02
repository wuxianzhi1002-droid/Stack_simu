"""Continuous 200-600 nm, five-ROI, known-film inverse verification.

Reuses the unchanged pilot equations, not its fitted parameters or observations.
Every final spatial candidate is evaluated across the entire continuous band.
Run this file again to resume completed node evaluations after interruption.
"""
from pathlib import Path
import importlib.util
import hashlib
import json
import sys
import time
import traceback
import numpy as np
from scipy.interpolate import CubicSpline

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT/'work/02_analysis_code/multi_roi_known_film_inverse_20261009/run.py'
spec = importlib.util.spec_from_file_location('pilot_equations', OLD)
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)
OUT = ROOT/'work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01'
OUT.mkdir(parents=True, exist_ok=True)
pilot.OUT = OUT
pilot.BASE = dict(pilot.BASE, output_step_nm=.02, start_nm=200., stop_nm=600.)
pilot.WINDOWS = [(200.,600.)]
TICK = time.perf_counter()

class Tee:
    def __init__(self, original, log): self.original,self.log=original,log
    def write(self, s): self.original.write(s); self.log.write(s); self.log.flush()
    def flush(self): self.original.flush(); self.log.flush()

def save(name, data):
    target=OUT/name
    temporary=target.with_suffix(target.suffix+'.tmp')
    temporary.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    temporary.replace(target)

def progress(stage, **details):
    save('progress.json',dict(stage=stage,elapsed_this_launch_seconds=time.perf_counter()-TICK,
         updated_local=time.strftime('%Y-%m-%d %H:%M:%S'),**details))

def spatial_config(u,start,stop):
    # Canonicalize the two numeric band fields, preserving existing float keys.
    return pilot.config(u,float(start),float(stop))

def spatial_cache_key(p):
    canonical={**p,'start_nm':float(p['start_nm']),'stop_nm':float(p['stop_nm'])}
    return hashlib.sha256(json.dumps(canonical,sort_keys=True).encode()).hexdigest()[:20]

def compatible_manifest(old,new):
    if old==new: return True
    audit_file=OUT/'cache_index_repair_20261010.json'
    if not audit_file.exists(): return False
    audit=json.loads(audit_file.read_text(encoding='utf-8'))
    # This narrowly documented repair changes only orchestration/cache access.
    # Physics config, protected equations, and all data hashes remain frozen.
    return (audit.get('validated') is True
            and old['runner_sha256']==audit.get('previous_runner_sha256')
            and new['runner_sha256']==audit.get('repaired_runner_sha256')
            and {k:v for k,v in old.items() if k!='runner_sha256'}
                =={k:v for k,v in new.items() if k!='runner_sha256'})

class FullBand(pilot.Window):
    def spatial(self,u,label):
        p=spatial_config(u,self.start,self.stop)
        key=spatial_cache_key(p)
        cache=OUT/('spatial_'+key+'.npz')
        if cache.exists():
            with np.load(cache,allow_pickle=False) as a:
                if not np.array_equal(a['parameters'],np.asarray(u)): raise ValueError('Cached candidate mismatch')
                if not np.array_equal(a['wavelength_nm'],self.axis): raise ValueError('Cached output axis mismatch')
                print('CACHE HIT',label,key,'no new spatial nodes',flush=True)
                return a['observed']
        node_dir=OUT/('nodes_'+key)
        node_dir.mkdir(exist_ok=True)
        save_path=node_dir/'configuration.json'
        if not save_path.exists(): save_path.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8')
        grams=[]
        began=time.perf_counter(); fresh=0
        for i,wave in enumerate(self.knots):
            node=node_dir/f'node_{i:04d}.npz'
            if node.exists():
                with np.load(node,allow_pickle=False) as a:
                    if float(a['wavelength_nm'])!=float(wave): raise ValueError('Checkpoint wavelength mismatch')
                    g=a['gram']
            else:
                g,_=pilot.direct_grams(wave,p)
                np.savez_compressed(node,wavelength_nm=wave,gram=g)
                fresh+=1
            grams.append(g)
            seconds=(time.perf_counter()-began)/max(fresh,1)
            progress('spatial_nodes',candidate_label=label,parameters=list(map(float,u)),
                     completed_nodes=i+1,total_nodes=len(self.knots),wavelength_nm=float(wave),
                     average_fresh_node_seconds=seconds if fresh else None,
                     remaining_candidate_estimate_seconds=seconds*(len(self.knots)-i-1) if fresh else None)
            print('SPATIAL',label,i+1,'/',len(self.knots),'wave',float(wave),flush=True)
        geometry=np.array(grams)/pilot.central_factors(self.knots,p)[:,None]
        spline=CubicSpline(self.knots,geometry,axis=0)
        raw=np.empty((len(self.w),5))
        # Never allocate a full internal-wavelength x ROI x 13 x 13 tensor.
        for first in range(0,len(self.w),2048):
            waves=self.w[first:first+2048]
            g=spline(waves)*pilot.central_factors(waves,p)[:,None]
            raw[first:first+len(waves)]=pilot.reconstruct_current(g,waves,p)
        observed=np.array([self.response(raw[:,j]) for j in range(5)])
        np.savez_compressed(cache,observed=observed,raw=raw,knots=self.knots,geometry=geometry,
                            parameters=np.array(u),wavelength_nm=self.axis)
        return observed

def numerical_gate(window,truth):
    progress('numerical_gate')
    p=spatial_config(truth,window.start,window.stop)
    key=spatial_cache_key(p)
    with np.load(OUT/('spatial_'+key+'.npz')) as a:
        spline=CubicSpline(a['knots'],a['geometry'],axis=0)
    spectral=[]; grid=[]; density=[]
    for wave in [200.26,237.137,351.793,463.113,599.13]:
        _,actual=pilot.direct_grams(wave,p)
        pred=pilot.reconstruct_current(spline([wave])*pilot.central_factors([wave],p)[:,None],np.array([wave]),p)[0]
        spectral.append(dict(wavelength_nm=wave,per_roi_difference_R=abs(actual-pred).tolist(),max_abs_R=float(np.max(abs(actual-pred)))))
        print('SPECTRAL GATE',spectral[-1],flush=True)
        if wave in [200.26,599.13]:
            _,fine=pilot.direct_grams(wave,p,1024)
            grid.append(dict(wavelength_nm=wave,per_roi_difference_R=abs(actual-fine).tolist(),max_abs_R=float(np.max(abs(actual-fine)))))
        if wave==200.26:
            for name,delta in [('pupil',dict(pupil_radial=256,pupil_azimuthal=1024)),('ROI',dict(roi_radial=48,roi_azimuthal=192))]:
                _,fine=pilot.direct_grams(wave,{**p,**delta})
                density.append(dict(check=name,wavelength_nm=wave,per_roi_difference_R=abs(actual-fine).tolist(),max_abs_R=float(np.max(abs(actual-fine)))))
    maximum=max(r['max_abs_R'] for r in spectral+grid+density)
    result=dict(spectral=spectral,grid=grid,integration_density=density,maximum_difference_R=maximum,
                threshold_R=2e-5,passed=maximum<2e-5,
                scope='Sampled numerical convergence of raw monochromatic R; not noise sigma or exhaustive fullband convergence')
    save('numerical_gate.json',result)
    return result

def fitted(windows,data,start,label,fixed_L=None,iterations=5):
    target=OUT/(label+'.json')
    if target.exists():
        result=json.loads(target.read_text(encoding='utf-8'))
        print('RESUME COMPLETED FIT',label,flush=True)
        return result
    return pilot.refine(windows,data,start,label,fixed_L,max_iterations=iterations)

def main():
    protected=[OLD,pilot.WEB/'simulator.py',pilot.WEB/'continuous_receiver.py']
    hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    manifest=dict(configuration=pilot.BASE,band_nm=[200.,600.],output_step_nm=.02,
                  known_films_nm=[30.,10.,40.,40.],bounds=[pilot.LO.tolist(),pilot.HI.tolist()],
                  protected_hashes=hashes,runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  noise='none',statistical_replicates=1)
    manifest_file=OUT/'manifest.json'
    if manifest_file.exists():
        if not compatible_manifest(json.loads(manifest_file.read_text(encoding='utf-8')),manifest):
            raise ValueError('Configuration or protected code changed: use a new versioned output directory')
    else: save('manifest.json',manifest)
    progress('initialize_fullband')
    window=FullBand(200.,600.); windows=[window]
    assert len(window.axis)==20001
    assert np.allclose(np.diff(window.axis),.02,atol=1e-10)
    assert np.allclose(np.diff(window.w),.002,atol=1e-10)
    truth=np.array([100.173,.0011,-.0007])
    generation=dict(truth_parameters=truth.tolist(),configuration=pilot.BASE,
         output_points_per_ROI=len(window.axis),internal_points=len(window.w),geometry_nodes=len(window.knots),
         band_nm=[200,600],noise='none',role='Generation and post-fit errors only; NOT search initialization')
    if (OUT/'generation.json').exists():
        if json.loads((OUT/'generation.json').read_text(encoding='utf-8'))!=generation:
            raise ValueError('Existing generation metadata mismatch')
    else: save('generation.json',generation)
    data=pilot.joined(windows,truth,True,'generate_truth_fullband')
    if (OUT/'observations.npz').exists():
        with np.load(OUT/'observations.npz',allow_pickle=False) as a:
            if not np.array_equal(a['spectra'],data) or not np.array_equal(a['wavelength_nm'],window.axis):
                raise ValueError('Existing observed spectrum mismatch')
        print('REUSE observations.npz; original file preserved',flush=True)
    else:
        np.savez_compressed(OUT/'observations.npz',spectra=data,wavelength_nm=window.axis,
                            roi_ids=np.array(['C','X-','X+','Y-','Y+']))
    if (OUT/'numerical_gate.json').exists(): gate=json.loads((OUT/'numerical_gate.json').read_text(encoding='utf-8'))
    else: gate=numerical_gate(window,truth)
    if not gate['passed']:
        progress('blocked_by_numerical_gate',gate=gate)
        print('NUMERICAL GATE FAILED: inverse not launched',flush=True)
        return
    progress('fullband_proxy_search')
    if (OUT/'search.json').exists():
        search=json.loads((OUT/'search.json').read_text(encoding='utf-8'))
        candidates=[np.array(r) for r in search['candidates']]
    else: candidates,_=pilot.search(windows,data)
    joint=fitted(windows,data,candidates[0],'joint_fullband')
    coarse_L=float(np.linspace(95.,105.,501)[np.argmin(np.load(OUT/'global_profile.npz')['proxy_MSE'])])
    start,_=pilot.proxy_fit(windows,data,np.array([coarse_L,0.,0.]),coarse_L)
    fixed=fitted(windows,data,start,'fixed_coarse_L_fullband',coarse_L,3)
    start,_=pilot.proxy_fit(windows,data,np.array([truth[0],0.,0.]),truth[0])
    oracle=fitted(windows,data,start,'oracle_L_fullband',truth[0],3)
    rivals=[]
    for i,u in enumerate(candidates[1:3]):
        predicted=pilot.joined(windows,u,True,'rival_fullband_'+str(i)); err=predicted-data
        rivals.append(dict(parameters=u.tolist(),RMSE=float(np.sqrt(np.mean(err**2))),max_abs_R=float(np.max(abs(err))),
                           scope='Fullband spatial evaluation of one approximate-search candidate, not exhaustive basin reoptimization'))
        np.savez_compressed(OUT/f'rival_{i}_spectra.npz',wavelength_nm=window.axis,parameters=u,
                            observed=data,predicted=predicted,residual=err)
    for result in [joint,fixed,oracle]:
        error=np.array(result['parameters'])-truth
        result['gap_error_nm']=float(error[0]*1000)
        result['angle_errors_deg']=error[1:].tolist()
        result['angle_errors_urad']=(np.deg2rad(error[1:])*1e6).tolist()
    assert hashes=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    summary=dict(truth_parameters=truth.tolist(),joint=joint,fixed_coarse_L=fixed,oracle_L_control=oracle,
         competing_basin_spatial_checks=rivals,numerical_gate=gate,band_nm=[200,600],points_per_ROI=len(window.axis),
         elapsed_this_launch_seconds=time.perf_counter()-TICK,protected_hashes=hashes,
         scope='Continuous fullband noiseless known-film single case; approximate finite search + candidate-specific spatial correction; NOT statistical precision, unknown-film recovery or exhaustive exact global uniqueness')
    save('summary.json',summary)
    from report import main as make_report
    make_report()
    progress('completed',summary_file=str(OUT/'summary.json'))
    print('FINISHED',json.dumps(summary,ensure_ascii=False),flush=True)

if __name__=='__main__':
    with (OUT/'run.log').open('a',encoding='utf-8',buffering=1) as log:
        sys.stdout=Tee(sys.stdout,log); sys.stderr=Tee(sys.stderr,log)
        try: main()
        except Exception as exc:
            progress('failed',error_type=type(exc).__name__,error=str(exc))
            traceback.print_exc()
            raise
