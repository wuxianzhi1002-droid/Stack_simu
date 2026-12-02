"""Independent file readback, strict-response closure and actual phase controls.

Checks payload and physics, not just process success. No web/GPU/remote writes.
"""
from pathlib import Path
import argparse,ast,importlib.metadata,json,sys,time
import numpy as np
from local_runtime_v2 import HERE,ANALYSIS,runtime,sha
from rf_field_file import read_field,write_field,attach_file


def main(run,replay,output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter();report={'checks':{},'fullband_qualified':False,'real_EQ99X_qualified':False,'production_release':False}
    saved=json.loads((run/'integration_report.json').read_text(encoding='utf-8'))
    repeated=json.loads((replay/'integration_report.json').read_text(encoding='utf-8'))
    report['checks']['both_integrations_pass']=bool(saved['local_file_pipeline_pass'] and repeated['local_file_pipeline_pass'])
    bundle=json.loads((run/'field_bundle_manifest.json').read_text(encoding='utf-8'));rows=bundle['records']
    report['checks']['all_15_fields_hash_and_contract']=len(rows)==15 and all(sha(r['file'])==r['sha256'] and read_field(r['file'])[3].dtype==np.complex128 for r in rows)
    with np.load(run/'multi_roi_external.npz',allow_pickle=False) as a,np.load(replay/'multi_roi_external.npz',allow_pickle=False) as b:
        report['replay_max_abs']=float(np.max(abs(a['roi_spectra']-b['roi_spectra'])))
        report['checks']['independent_file_replay']=report['replay_max_abs']<1e-12
        report['checks']['shape_finite_5x101']=a['roi_spectra'].shape==(5,101) and np.isfinite(a['roi_spectra']).all()
        expected=.02*np.arange(101)+400.
        report['checks']['axis_exact']=np.array_equal(a['wavelength_nm'],expected)
        arrays={name:a[name].copy() for name in a.files if a[name].dtype.kind in 'fci'}
    web,receiver,FixedReceiver,power,RFIncidentPort,attach,transform,frozen=runtime()
    p=web.validate(saved['configuration']['parameters']);axis,model,_=web.instrument(p)
    sample=np.stack([model._convolve_and_sample(model.electron_weight*r) for r in arrays['raw_internal_sample']])
    reference=np.stack([model._convolve_and_sample(model.electron_weight*r) for r in arrays['raw_internal_reference']])
    report['strict_detector_readback_max_abs']=float(np.max(abs(model.exposure_ratio*sample/reference-arrays['roi_spectra'])))
    report['checks']['strict_detector_actual_arrays']=report['strict_detector_readback_max_abs']<1e-12
    row=next(r for r in rows if r['wavelength_nm']==400.)
    m,x,y,field=read_field(row['file']);k=2*np.pi/400e-9;xx,yy=np.meshgrid(x,y)
    phase=np.exp(1j*k*(xx*xx+yy*yy)/(2*1.))
    changes={'original':field,'half_amplitude':field*.5,'added_quadratic_phase_f1m':field*phase[None]}
    options=dict(pupil_radial=p['pupil_radial'],pupil_azimuthal=p['pupil_azimuthal'],roi_radial=p['roi_radial'],roi_azimuthal=p['roi_azimuthal'],
          roi_diameter_m=p['roi_um']*1e-6,roi_centers_m=[(r['x_um']*1e-6,r['y_um']*1e-6) for r in web.roi_layout(p)],focus_depth_m=p['focus_um']*1e-6)
    fixed=FixedReceiver((float(np.sin(np.deg2rad(p['theta_deg']))),0.),p['na']);measure={}
    for name,e in changes.items():
        print('ACTUAL_SENSITIVITY '+name,flush=True)
        target=output/(name+'.npz');write_field(target,{**m,'diagnostic_change':name},x,y,np.ascontiguousarray(e))
        c=web.WebCavity(400.,n=p['grid'],side_m=p['window_mm']*1e-3,beta_deg=(p['beta_x_deg'],p['beta_y_deg']),
             theta_deg=(p['theta_deg'],0.),parameters_nm=web.parameters(p),beam_diameter_m=p['beam_mm']*1e-3,beam_profile=p['profile'])
        attach_file(target,c,RFIncidentPort,attach)
        r=receiver(np,transform,web.continuous_gram_many.__globals__['disk'],c,c.paths(returns=12),fixed,**options)
        s=power(np,r,np.exp(1j*np.arange(13)*c.phi).astype(np.complex128));measure[name]=(s,r.reference_flux,s/r.reference_flux)
    original=measure['original'];half=measure['half_amplitude'];changed=measure['added_quadratic_phase_f1m']
    amp=max(float(np.max(abs(half[j]/original[j]-.25))) for j in (0,1))
    ratio=float(np.max(abs(half[2]-original[2])));sensitivity=float(np.max(abs(changed[2]-original[2])))
    with np.load(run/'nodes/wave_400.00000000.npz',allow_pickle=False) as node:
        node_error=float(np.max(abs(node['ratio']-original[2])))
    report['amplitude_raw_quarter_relative_error']=amp;report['amplitude_ratio_max_abs']=ratio
    report['phase_only_ratio_max_abs_change']=sensitivity;report['phase_only_changes_intensity']=float(np.max(abs(abs(changes['added_quadratic_phase_f1m'])**2-abs(field)**2)))
    report['recomputed_original_node_max_abs']=node_error
    report['checks']['recomputed_original_file']=node_error<1e-12
    report['checks']['no_post_import_power_renormalization']=amp<1e-12 and ratio<1e-12
    report['checks']['phase_is_used_not_irradiance_only']=sensitivity>1e-9
    report['sensitivity_values']={name:{'sample':v[0].tolist(),'reference':v[1].tolist(),'ratio':v[2].tolist()} for name,v in measure.items()}
    report['ast_checks']=[]
    for q in sorted(HERE.glob('*.py')):
        ast.parse(q.read_text(encoding='utf-8-sig'));report['ast_checks'].append({'path':str(q),'sha256':sha(q)})
    report['field_unit_definition']='peak phasor SI V/m, solver common omitted factor 1/(2Z0) cancels in ratios; not measured EQ99X flux'
    report['qualifications_not_performed']=['full200-600nm','real source modes/coherence','actual relay coordinate/medium calibration','native OAP/ZBF/port spatial/window convergence','GPU/new inverse/web live route']
    report['checks']={k:bool(v) for k,v in report['checks'].items()};report['pass']=all(report['checks'].values())
    report['source_hashes']={q.name:sha(q) for q in HERE.iterdir() if q.is_file()};report['frozen_sources']=frozen
    report['elapsed_seconds']=time.perf_counter()-start
    (output/'delivery_audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k in ('checks','pass','replay_max_abs','amplitude_raw_quarter_relative_error','phase_only_ratio_max_abs_change')},indent=2),flush=True)
    return 0 if report['pass'] else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--replay',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();sys.exit(main(a.run,a.replay,a.output))


