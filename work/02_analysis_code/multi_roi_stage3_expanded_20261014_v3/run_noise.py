"""V18 factor/level extension plus retained multi-ROI stress tests.

Formal V10 noise realization and detector functions are reused verbatim;
spatial optics replaces StackRT. No noise truth enters inverse initialization.
"""
import argparse
import copy
import json
from pathlib import Path
import sys
import time
import traceback
import numpy as np
import formal_noise_v10 as formal
from wide_backend import WideSpatial,material_perturb
from run_batch import HERE,FREE,save,inverse,score

def realize_accepted(case,axis,internal,rng):
    # Preserve the formal 0.05-nm admission check. Record rejected draws;
    # accepted distributions are explicitly conditional, not clipped curves.
    rejected=[]
    for attempt in range(32):
        try:
            metadata,components=formal.realize_noise(case,axis,internal,rng)
            metadata['admission_rejected_draws']=rejected
            metadata['admission_sampling']='Original amplitude intervals; conditional on formal total-axis admission. No clipping or gate relaxation.'
            return metadata,components
        except ValueError as exc:
            if 'In-spec total spectrometer wavelength error' not in str(exc):raise
            tb=exc.__traceback__;peak=None
            while tb:
                if tb.tb_frame.f_code.co_name=='realize_noise':peak=tb.tb_frame.f_locals.get('total_error_peak')
                tb=tb.tb_next
            rejected.append(dict(attempt=attempt+1,error=str(exc),total_axis_peak_nm=peak))
    raise RuntimeError('32 formal-admission draws rejected; retain failure instead of lowering gate')

def cubic(xp,grid,values,locations):
    if bool(xp.any(locations<grid[1])) or bool(xp.any(locations>grid[-2])):raise ValueError('Hidden centers outside physical calculation margin')
    j=xp.clip(xp.searchsorted(grid,locations)-1,1,len(grid)-3);t=(locations-grid[j])/(grid[j+1]-grid[j])
    weights=(-t*(t-1)*(t-2)/6,(t+1)*(t-1)*(t-2)/2,-(t+1)*t*(t-2)/2,(t+1)*t*(t-1)/6)
    return sum(values[...,j+offset]*w for offset,w in zip((-1,0,1,2),weights))

def receiver(b,noise,components,step):
    xp=b.xp;cfg=copy.deepcopy(b.model.generator_config);cfg['INTERNAL_WAVELENGTH_STEP_NM']=step
    model=b.web.Eq99xNumpyStrictSpectrometerBackend(b.axis/1000,cfg,b.model.internal_margin_nm).model
    grid=xp.asarray(model.internal_nm);weight=xp.asarray(model.electron_weight)
    source_axis=np.array(cfg['EQ99X_WAVELENGTH_NM']);source_shape=np.array(cfg['EQ99X_SOURCE_SHAPE'])
    nominal=np.interp(model.internal_nm,source_axis,source_shape)
    shifted=np.interp(model.internal_nm-noise['source_center_drift_nm'],source_axis,source_shape)
    power=np.interp(model.internal_nm,components['internal_absolute_wavelengths_nm'],components['source_power_relative_curve_internal'])
    ratio=xp.asarray(shifted/nominal*(1+power))
    signal=xp.empty((5,len(grid)))
    u=[b.p[k] for k in FREE[:3]]
    for start in range(0,len(grid),2048):signal[:,start:start+2048]=b.raw_at(grid[start:start+2048],u).T
    kwargs=dict(sigma=model.ils_sigma_nm/model.internal_step_nm,axis=-1,mode='nearest',truncate=model.ils_truncate_sigma)
    sample=b.filter(signal*weight*ratio,**kwargs);reference=b.filter(weight,**kwargs)
    loc=xp.asarray(components['true_pixel_center_wavelengths_nm'])
    s=cubic(xp,grid,sample,loc);r=cubic(xp,grid,reference,loc)
    normalized=model.exposure_ratio*s/r
    return b.host(normalized),b.host(s),b.host(r),cfg

def detector(sample,reference,config,multiplier,rng):
    formal.CONFIG=copy.deepcopy(config);settings=formal.CONFIG['SPECTROMETER']
    ref_exposure=float(settings['REFERENCE_EXPOSURE_S']);sample_exposure=float(settings['SAMPLE_EXPOSURE_S'])
    expected_reference=reference*config.get('OUTPUT_WAVELENGTH_STEP_NM',.02)*ref_exposure
    scale=float(settings['REFERENCE_PEAK_ELECTRONS'])/max(multiplier,1.)**2/max(float(expected_reference.max()),1e-30)
    expected_reference=expected_reference*scale
    expected_sample=sample*.02*sample_exposure*scale
    traces=[];result=[]
    # Five independent detector/PRNU channels, common optical calibration and
    # source realization. Reference/dark within each ROI share its PRNU map.
    for i in range(5):
        pixel=rng.normal(0,settings['PIXEL_RESPONSE_NONUNIFORMITY_SIGMA_REL'],len(reference)) if multiplier>0 else np.zeros(len(reference))
        s,ss=formal.adc_counts_from_electrons(expected_sample[i],sample_exposure,int(settings['SAMPLE_AVERAGES']),multiplier,pixel,rng)
        r,rs=formal.adc_counts_from_electrons(expected_reference,ref_exposure,int(settings['REFERENCE_AVERAGES']),multiplier,pixel,rng)
        d,ds=formal.adc_counts_from_electrons(np.zeros(len(reference)),settings['DARK_EXPOSURE_S'],int(settings['DARK_AVERAGES']),multiplier,pixel,rng)
        bias=settings['ADC_BIAS_COUNTS'];dark=d-bias
        sn=s-bias-dark*sample_exposure/settings['DARK_EXPOSURE_S']
        rn=r-bias-dark*ref_exposure/settings['DARK_EXPOSURE_S']
        invalid=rn<settings['MIN_REFERENCE_NET_COUNTS']
        result.append(sn/np.where(invalid,settings['MIN_REFERENCE_NET_COUNTS'],rn))
        traces.append(dict(sample=s,reference=r,dark=d,pixel_response=pixel,invalid_reference=invalid,
                           stats=[ss,rs,ds]))
    return np.array(result),traces

class ShiftedROI(WideSpatial):
    def node(self,w,u,normalized=True):
        p=self.configuration(u);eq=self.eq
        c=eq.Cavity(float(w),n=p['grid'],side_m=p['window_mm']*1e-3,beta_deg=(p['beta_x_deg'],p['beta_y_deg']),
            theta_deg=(p['theta_deg'],0.),parameters_nm=eq.parameters(p),beam_diameter_m=p['beam_mm']*1e-3,beam_profile=p['profile'])
        centers=np.array([[r['x_um'],r['y_um']] for r in self.web.roi_layout(p)])*1.002+[2.,-1.]
        return eq.gram_many(c,self.paths_for_node(c,normalized),p['na'],p['pupil_radial'],p['pupil_azimuthal'],
            p['roi_radial'],p['roi_azimuthal'],roi_diameter_m=p['roi_um']*1e-6,
            roi_centers_m=[tuple(x*1e-6) for x in centers],focus_depth_m=p['focus_um']*1e-6)

def main(clean,out):
    out.mkdir(parents=True,exist_ok=True);started=time.perf_counter();rows=[];failures=[]
    source=clean/'interior_A';generation=json.loads((source/'generation.json').read_text());truth=np.array(generation['parameters']);p=generation['configuration']
    with np.load(source/'observations.npz') as a:baseline=a['spectra'].copy();axis=a['wavelength_nm'].copy()
    known=json.loads((HERE/'known_instrument.json').read_text());seeds=json.loads((HERE/'design.json').read_text())['search_seeds']
    def notify(stage,**kw):
        data=dict(stage=stage,elapsed_seconds=time.perf_counter()-started,**kw);save(out/'progress.json',data);print(json.dumps(data),flush=True)
    suite=[(factor,level) for level in ['typical','in_spec','spec_limit','out_of_spec_stress'] for factor in formal.NOISE_FACTORS]
    save(out/'noise_contract.json',dict(levels=formal.NOISE_LEVELS,amplitude_ranges=formal.LEVEL_AMPLITUDE_FRACTION_RANGE,
        suite=suite,search_seeds=seeds,noise_seed_base=2026101410,independent_measured_incidence_sigma_deg=.01,
        angle_definition='True cavity incidence fixed 0.1 deg; inverse uses independently measured incidence. Wedge beta is NOT incident angle noise.',
        legacy_angle_draw='Formal angle_max_deg retained as audit only; not substituted for V18 independent measurement sigma',
        correlation='Common source and wavelength error for all five ROIs; independent detector samples per channel; same PRNU in sample/reference/dark per ROI',
        known='Nominal materials/instrument/ROI positions only',limits='One realization per factor/level, two search seeds; not statistical uncertainty coverage'))
    def fit_observation(label,observed,folder,instrument):
        if observed.shape!=(5,20001) or not np.isfinite(observed).all():raise ValueError('Nonfinite/malformed perturbed observation')
        obs=folder/'observations.npz';np.savez_compressed(obs,wavelength_nm=axis,spectra=observed)
        for seed in seeds:
            notify('noise_blind_inverse',variant=label,seed=seed)
            result,dest,attempts=inverse(obs,folder/f'inverse_{seed}',seed,instrument)
            row=score(result,truth,label,seed,dest,attempts);rows.append(row);save(out/'results.json',rows)
    for index,(factor,level) in enumerate(suite):
        label=f'{factor}_{level}';folder=out/label;folder.mkdir(exist_ok=True)
        try:
            notify('noise_generation',variant=label,index=index+1,total=len(suite))
            rng=np.random.default_rng(2026101410+index)
            b=WideSpatial(p)
            formal.CONFIG=copy.deepcopy(b.model.generator_config)
            formal.CONFIG['REFLECTOR_ANGLE_NOMINAL_DEG']=0. # discarded legacy draw, audited separately
            noise,components=realize_accepted(label,axis,b.internal,rng)
            material_perturb(b,noise['material_n_real_rel_delta'],noise['material_k_rel_delta'])
            b.checkpoint_directory=folder/'normalized_checkpoints'
            b.predict_device(truth[:3],lambda i,n,w:notify('noise_spatial_nodes',variant=label,node=i,total=n))
            history=[];previous=None
            for step in [.002,.001,.0005,.00025]:
                ideal,s,r,cfg=receiver(b,noise,components,step)
                if previous is not None:
                    difference=float(abs(ideal-previous).max());history.append(dict(step_nm=step,max_abs=difference))
                    if difference<=1e-6:break
                previous=ideal
            else:raise RuntimeError('Perturbation receiver sampling did not pass 1e-6 gate')
            save(folder/'sampling_checks.json',dict(passed=True,threshold=1e-6,history=history))
            measured,traces=detector(s,r,cfg,noise['detector_noise_multiplier'],rng)
            delta=float(rng.normal(0,.01)) if factor in ['angle','combined'] else 0.
            instrument={**known,'theta_deg':p['theta_deg']+delta}
            if not 0<=instrument['theta_deg']<=.2:raise ValueError('Independent measured incidence outside admitted instrument range; retain failed realization')
            save(folder/'known_instrument.json',instrument)
            save(folder/'noise_truth.json',dict(metadata=noise,measured_incidence_error_deg=delta,legacy_angle_draw_used_in_optics=False))
            np.savez_compressed(folder/'noise_audit.npz',**components,ideal_spectra=ideal,
                adc_sample=np.array([x['sample'] for x in traces]),adc_reference=np.array([x['reference'] for x in traces]),
                adc_dark=np.array([x['dark'] for x in traces]),pixel_response=np.array([x['pixel_response'] for x in traces]))
            save(folder/'detector_checks.json',dict(channel_stats=[x['stats'] for x in traces],invalid_reference_counts=[int(x['invalid_reference'].sum()) for x in traces]))
            del b
            fit_observation(label,measured,folder,folder/'known_instrument.json')
        except Exception as exc:
            record=dict(variant=label,stage=json.loads((out/'progress.json').read_text())['stage'],error=str(exc),traceback=traceback.format_exc())
            failures.append(record);save(folder/'failure.json',record);save(out/'failures.json',failures);notify('noise_case_failed_continuing',variant=label,error=str(exc))
    # Retain old stress types (not V18): Gaussian, ROI registration, original
    # offset/scale/sinusoidal high-order injection, and their ROI combination.
    import importlib.util
    old=HERE.parent/'multi_roi_stage3_stable_sampling_20261012/run_batch.py'
    spec=importlib.util.spec_from_file_location('legacy_perturbation_helpers',old);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    for registered in [False,True]:
        b=(ShiftedROI if registered else WideSpatial)(p)
        module.capture_wavelength(b)
        b.sampling_diagnostics_path=out/('legacy_ROI_sampling.json' if registered else 'legacy_sampling.json')
        measured=b.host(b.predict_device(truth[:3],lambda i,n,w:notify('legacy_spatial_nodes',registered=registered,node=i,total=n)))
        normal=np.random.default_rng(20261014).standard_normal(measured.shape)
        variants={'ROI_registration':measured,'combined_legacy':b.variants['wavelength_highorder']+normal*1e-4} if registered else {
            **b.variants,'noise_1e-4':measured+normal*1e-4,'noise_1e-3':measured+normal*1e-3}
        del b
        for label,observed in variants.items():
            folder=out/label;folder.mkdir(exist_ok=True)
            try:fit_observation(label,observed,folder,HERE/'known_instrument.json')
            except Exception as exc:failures.append(dict(variant=label,error=str(exc)));save(out/'failures.json',failures)
    save(out/'summary.json',dict(stage='completed' if not failures else 'completed_with_failures',inverse_runs=len(rows),results=rows,failures=failures,total_seconds=time.perf_counter()-started))
    notify('completed',inverse_runs=len(rows),failed_cases=len(failures))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--clean-output',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.clean_output,a.output)
