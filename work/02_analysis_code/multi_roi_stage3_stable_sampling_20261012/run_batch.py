"""Independent spatial observations, truth-isolated blind inverse subprocesses.

No truth/config enters invert_blind. Finite cases/search are not uniqueness.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import copy
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent/'multi_roi_unknown_film_20261011'))
from unknown_backend import UnknownFilm, LO, HI
from stable_backend import StableSpatialBackend as SpatialBackend
from source_bridge import verify_sources, gpu_source_hashes, availability
from run_stage2 import save
from run_stage2 import qualify

CASES = [
    ('interior_A', [100.24,.0013,-.0009,23,17,47,33]),
    ('interior_B', [99.87,-.002,.003,37,4,32,48]),
    ('zero_tilt', [101.16,0,0,26,13,44,36]),
    ('large_tilt', [100.37,.0045,-.0043,34,6,46,32]),
    ('lower_edge', [95.06,-.0035,.0027,20.2,19.8,30.2,49.8]),
    ('upper_edge', [104.94,.0037,-.0031,39.8,1.2,49.8,30.2]),
]
SEEDS = [20261012,20261013]
PINNED = {
    'unknown_backend.py':'0af9e055d9fcf9c4ea3858b007083e58f97d1b92ab0000b1d40653bcd147935d',
    'run_stage2.py':'82a3123b60f207c122746dae62717a692b26a37aa70aed45f7cb016d3ad9bbcd',
}

class ShiftedROI(SpatialBackend):
    """Actual centers differ from nominal inverse centers, same physical ROI."""
    def node(self,wavelength_nm,u):
        p=self.configuration(u);eq=self.eq
        c=eq.Cavity(float(wavelength_nm),n=p['grid'],side_m=p['window_mm']*1e-3,
            beta_deg=(p['beta_x_deg'],p['beta_y_deg']),theta_deg=(p['theta_deg'],0.),
            parameters_nm=eq.parameters(p),beam_diameter_m=p['beam_mm']*1e-3,beam_profile=p['profile'])
        nominal=np.array([[r['x_um'],r['y_um']] for r in self.web.roi_layout(p)])
        # Common placement + coordinate scale error. These are test assumptions,
        # not measured registration statistics. Inverse retains nominal centers.
        actual=nominal*1.002+np.array([2.,-1.])
        return eq.gram_many(c,self.paths_for_node(c),p['na'],p['pupil_radial'],p['pupil_azimuthal'],
            p['roi_radial'],p['roi_azimuthal'],roi_diameter_m=p['roi_um']*1e-6,
            roi_centers_m=[tuple(v*1e-6) for v in actual],focus_depth_m=p['focus_um']*1e-6)

def cubic_sample(xp,grid,values,locations):
    left=xp.clip(xp.searchsorted(grid,locations)-1,1,len(grid)-3)
    t=(locations-grid[left])/(grid[left+1]-grid[left])
    weights=(-t*(t-1)*(t-2)/6,(t+1)*(t-1)*(t-2)/2,-(t+1)*t*(t-2)/2,(t+1)*t*(t-1)/6)
    return sum(values[...,left+offset]*weight for offset,weight in zip((-1,0,1,2),weights))

def capture_wavelength(b):
    """Shift detector pixel wavelengths, not the already sampled .02nm spectrum.

    Shared sample/reference calibration error; strict ILS convolution remains
    on .002nm internal grid. Interpolation .004 vs .002 recorded separately.
    """
    original=b.response
    b.variants={};b.wavelength_sampling_checks={}
    def response(raw):
        xp=b.xp
        axis=xp.asarray(b.axis)
        shifts={'wavelength_offset':xp.full_like(axis,.001),
                'wavelength_scale':axis*1e-6,
                'wavelength_highorder':.001*xp.sin(2*xp.pi*(axis-200)/120)}
        def deltas(model,grid,signal,weight):
            kwargs=dict(sigma=model.ils_sigma_nm/model.internal_step_nm,axis=-1,mode='nearest',truncate=model.ils_truncate_sigma)
            filtered=b.filter(signal*weight,**kwargs);reference=b.filter(weight,**kwargs)
            def ratio(g,s,r,locations):
                return model.exposure_ratio*cubic_sample(xp,g,s,locations)/cubic_sample(xp,g,r,locations)
            nominal=ratio(grid,filtered,reference,axis)
            return {name:ratio(grid,filtered,reference,axis+shift)-nominal for name,shift in shifts.items()}
        baseline=original(raw)
        previous=deltas(b.model,b.w,raw,b.weight)
        # Persist the originally failing decimation diagnostic before attempting
        # a real dense-grid/ILS convergence sequence.
        kwargs=dict(sigma=b.model.ils_sigma_nm/b.model.internal_step_nm,axis=-1,mode='nearest',truncate=b.model.ils_truncate_sigma)
        filtered=b.filter(raw*b.weight,**kwargs);reference=b.filter(b.weight,**kwargs)
        def coarse_ratio(loc):
            return b.model.exposure_ratio*cubic_sample(xp,b.w[::2],filtered[...,::2],loc)/cubic_sample(xp,b.w[::2],reference[::2],loc)
        history=[]
        def describe(difference):
            host=b.host(difference);index=np.unravel_index(np.argmax(abs(host)),host.shape)
            return dict(max_abs=float(abs(host).max()),RMSE=float(np.sqrt(np.mean(host**2))),
                worst_ROI=int(index[0]),worst_wavelength_nm=float(b.axis[index[1]]))
        old={name:describe(previous[name]-(coarse_ratio(axis+shift)-coarse_ratio(axis))) for name,shift in shifts.items()}
        b.wavelength_sampling_checks={'original_decimation':old,'refinements':history,'passed':False}
        def persist():
            if getattr(b,'sampling_diagnostics_path',None):save(b.sampling_diagnostics_path,b.wavelength_sampling_checks)
        persist()
        previous_step=.002
        for step in (.001,.0005,.00025):
            config=copy.deepcopy(b.model.generator_config)
            config['INTERNAL_WAVELENGTH_STEP_NM']=step
            model=b.web.Eq99xNumpyStrictSpectrometerBackend(b.axis/1000,config,b.model.internal_margin_nm).model
            grid=xp.asarray(model.internal_nm,dtype=xp.float64)
            weight=xp.asarray(model.electron_weight,dtype=xp.float64)
            signal=xp.empty((5,len(grid)),dtype=xp.float64)
            for first in range(0,len(grid),2048):
                signal[:,first:first+2048]=b.raw_at(grid[first:first+2048],
                    [b.p['gap_um'],b.p['beta_x_deg'],b.p['beta_y_deg']]).T
            current=deltas(model,grid,signal,weight)
            checks={name:describe(current[name]-previous[name]) for name in shifts}
            passed=all(r['max_abs']<=1e-6 for r in checks.values())
            history.append(dict(previous_step_nm=previous_step,step_nm=step,checks=checks,passed=passed))
            b.wavelength_sampling_checks['passed']=passed;persist()
            if passed:
                b.variants={name:b.host(baseline+current[name]) for name in shifts}
                break
            previous=current;previous_step=step
        else:raise RuntimeError('Wavelength injection sampling gate failed after genuine grid/ILS refinement; see persisted diagnostics')
        return original(raw)
    b.response=response

def score(result,truth,name,seed):
    error=np.array(result['best']['parameters'])-truth;error[0]*=1000
    return dict(case=name,seed=seed,truth=truth.tolist(),estimate=result['best']['parameters'],
        errors_L_nm_angles_deg_films_nm=error.tolist(),RMSE=result['best']['RMSE'],
        optimizer_success=result['best']['success'],compute_seconds=result['compute_seconds'])

def run_inverse(obs, out, seed):
    # Three inputs only: spectrum path, output path and independent search seed.
    command=[sys.executable,str(HERE/'invert_blind.py'),'--observations',str(obs),
             '--output',str(out),'--seed',str(seed)]
    with out.with_suffix('.stdout.log').open('w',encoding='utf-8') as log, \
         out.with_suffix('.stderr.log').open('w',encoding='utf-8') as err:
        subprocess.run(command,stdout=log,stderr=err,check=True)
    summary=json.loads((out/'summary.json').read_text())
    with np.load(out/'joint_spectra.npz',allow_pickle=False) as a:
        if a['predicted'].shape!=(5,20001) or not all(np.isfinite(a[k]).all() for k in a.files):
            raise RuntimeError('Incomplete or nonfinite inverse output')
        if np.max(abs(a['residual']-(a['predicted']-a['observed'])))>1e-15:
            raise RuntimeError('Residual closure failed')
    return summary

def main(out):
    if out.exists(): raise ValueError('Fresh output required')
    out.mkdir(parents=True)
    start=time.perf_counter()
    def notify(stage,**kw):
        obj=dict(stage=stage,elapsed_seconds=time.perf_counter()-start,**kw)
        save(out/'progress.json',obj); print(json.dumps(obj),flush=True)
    try:
        gate=json.loads((HERE/'smoke_gate.json').read_text())
        if not gate['passed'] or gate['stable_backend_sha256']!=hashlib.sha256((HERE/'stable_backend.py').read_bytes()).hexdigest():
            raise RuntimeError('Stable-path smoke qualification missing/changed')
        for name,digest in PINNED.items():
            if hashlib.sha256((HERE.parent/'multi_roi_unknown_film_20261011'/name).read_bytes()).hexdigest()!=digest:
                raise RuntimeError('Changed stage2 source: '+name)
        baseline=json.loads((HERE/'baseline_manifest.json').read_text())['configuration']
        runtime=availability()
        if not runtime['available']:raise RuntimeError(runtime)
        save(out/'manifest.json',dict(cases=CASES,seeds=SEEDS,baseline=baseline,
            sources=verify_sources(),gpu_sources=gpu_source_hashes(),runtime=runtime,
            stage2_hashes=PINNED,new_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')},
            parameter_bounds=[LO.tolist(),HI.tolist()],clean_cases_noise='none',
            perturbation_assumptions=dict(noise_absolute_sigma=[1e-4,1e-3],noise_seed=20261014,
                common_wavelength_offset_nm=.001,common_wavelength_scale_ppm=1.,
                common_highorder_amplitude_nm=.001,highorder_period_nm=120.,
                ROI_translation_um=[2.,-1.],ROI_coordinate_scale=1.002),
            inverse_inputs='observations only; seed independent of truth; no previous fit',
            gates=dict(sampled_spatial_max_abs=2e-5,spectral_refinement_max_abs=2e-5),
            limits='Six designed cases, two independent seeds; NOT statistical coverage/global uniqueness/experimental accuracy'))
        notify('qualifying_stage3_callbacks')
        probe=UnknownFilm();probe.b.set_observations(probe.b.host(probe.predict(np.array(CASES[0][1])[None])[0]))
        qualify(probe,out);del probe
        rows=[];perturbation_rows=[]
        for number,(name,truth_list) in enumerate(CASES):
            notify('case_start',case=name,index=number+1,total=len(CASES))
            truth=np.asarray(truth_list)
            if np.any(truth<LO) or np.any(truth>HI):raise ValueError('Truth outside requested bounds')
            folder=out/name;folder.mkdir()
            p={**baseline,**dict(zip(['gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'],truth.tolist()))}
            save(folder/'generation.json',dict(parameters=truth.tolist(),configuration=p))
            b=SpatialBackend(p)
            b.sampling_diagnostics_path=folder/'wavelength_sampling_checks.json'
            if number==0:capture_wavelength(b)
            # New normalized Gram convention: never read old raw-Gram caches.
            b.checkpoint_directory=folder/'normalized_checkpoints'
            spectrum=b.host(b.predict_device(truth[:3],lambda i,n,w:notify('spatial_nodes',case=name,node=i,total=n,wavelength_nm=float(w))))
            b.synchronize()
            np.savez_compressed(folder/'observations.npz',wavelength_nm=b.axis,spectra=spectrum)
            # Check direct spatial quadrature at representative wavelengths. A
            # failure is retained; it must not be relabeled as a physical bias.
            waves=[200.,251.553117647,400.,600.]
            refined=SpatialBackend({**p,'grid':1024,'pupil_radial':256,'pupil_azimuthal':1024,'roi_radial':48,'roi_azimuthal':192})
            checks=[]
            for w in waves:
                coarse=b.node(w,truth[:3]); fine=refined.node(w,truth[:3])
                wave=b.xp.asarray([w])
                factor=b.normalization_factors(wave)[:,None]
                cv=b.host(b.eq.reconstruct_current(coarse[None]*factor,wave,p))[0]
                fv=b.host(b.eq.reconstruct_current(fine[None]*factor,wave,p))[0]
                checks.append(dict(wavelength_nm=w,max_abs=float(np.max(abs(cv-fv)))))
            spatial_pass=max(x['max_abs'] for x in checks)<=2e-5
            del refined
            # Two challenge cases additionally halve wavelength node spacing.
            spectral_check=None
            if name in ('interior_A','large_tilt'):
                finer=SpatialBackend({**p,'node_step_nm':.3125})
                fine_spectrum=finer.host(finer.predict_device(truth[:3],lambda i,n,w:notify('fine_spectral_nodes',case=name,node=i,total=n)))
                difference=fine_spectrum-spectrum
                np.savez_compressed(folder/'node_refinement.npz',wavelength_nm=b.axis,fine_spectra=fine_spectrum,difference=difference)
                spectral_check=dict(max_abs=float(abs(difference).max()),RMSE=float(np.sqrt(np.mean(difference**2))),passed=bool(abs(difference).max()<=2e-5))
                del finer
            save(folder/'numerical_checks.json',dict(spatial_checks=checks,spatial_sampled_pass=spatial_pass,spectral_refinement=spectral_check,
                limits='Sampled convergence differences, not continuous-limit error bound'))
            wavelength_variants=getattr(b,'variants',{})
            wavelength_checks=getattr(b,'wavelength_sampling_checks',{})
            if number==0:save(folder/'wavelength_sampling_checks.json',wavelength_checks)
            del b
            for seed in SEEDS:
                notify('blind_inverse',case=name,seed=seed)
                result=run_inverse(folder/'observations.npz',folder/f'inverse_{seed}',seed)
                estimate=np.array(result['best']['parameters']); error=estimate-truth;error[0]*=1000
                row=dict(case=name,seed=seed,truth=truth.tolist(),estimate=estimate.tolist(),
                    errors_L_nm_angles_deg_films_nm=error.tolist(),RMSE=result['best']['RMSE'],
                    optimizer_success=result['best']['success'],compute_seconds=result['compute_seconds'],
                    numerical_sampled_pass=spatial_pass and (spectral_check is None or spectral_check['passed']),
                    alternate_candidates=json.loads((folder/f'inverse_{seed}'/'local_candidates.json').read_text()))
                rows.append(row);save(out/'results.json',rows)
            if number==0:
                # Matched-model observation is generated in THIS process;
                # inverse runs in separate process with no access to truth args.
                control=UnknownFilm(); matched=control.b.host(control.predict(truth[None])[0])
                np.savez_compressed(folder/'matched_observations.npz',wavelength_nm=control.b.axis,spectra=matched)
                del control
                result=run_inverse(folder/'matched_observations.npz',folder/'matched_inverse',SEEDS[0])
                error=np.array(result['best']['parameters'])-truth;error[0]*=1000
                save(folder/'matched_control.json',dict(summary=result,errors_L_nm_angles_deg_films_nm=error.tolist()))
                notify('ROI_registration_generation',case=name)
                roi_b=ShiftedROI(p);roi_b.sampling_diagnostics_path=folder/'ROI_wavelength_sampling_checks.json';capture_wavelength(roi_b)
                roi_spectrum=roi_b.host(roi_b.predict_device(truth[:3],lambda i,n,w:notify('ROI_error_nodes',node=i,total=n)))
                rng=np.random.default_rng(20261014)
                noise=rng.standard_normal(spectrum.shape)
                variants={**wavelength_variants,'noise_1e-4':spectrum+noise*1e-4,
                    'noise_1e-3':spectrum+noise*1e-3,'ROI_registration':roi_spectrum,
                    'combined':roi_b.variants['wavelength_highorder']+noise*1e-4}
                del roi_b
                for variant,observed in variants.items():
                    obs_path=folder/(variant+'_observations.npz')
                    np.savez_compressed(obs_path,wavelength_nm=np.linspace(200,600,20001),spectra=observed)
                    for seed in SEEDS:
                        notify('perturbed_inverse',variant=variant,seed=seed)
                        result=run_inverse(obs_path,folder/f'{variant}_inverse_{seed}',seed)
                        row=score(result,truth,variant,seed)
                        row['limits']='Assumed stress-test amplitude; one noise realization per level, not uncertainty coverage'
                        perturbation_rows.append(row);save(out/'perturbation_results.json',perturbation_rows)
        save(out/'summary.json',dict(stage='completed',cases=len(CASES),inverse_runs=len(rows),results=rows,
            perturbation_runs=len(perturbation_rows),perturbation_results=perturbation_rows,total_seconds=time.perf_counter()-start,
            limits='Designed noise-free cases; numerical failed cases exploratory; no global uniqueness or experimental precision'))
        notify('completed',cases=len(CASES),inverse_runs=len(rows))
    except Exception as exc:
        notify('failed',error=str(exc),exception_type=type(exc).__name__);raise

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True)
    main(ap.parse_args().output)
