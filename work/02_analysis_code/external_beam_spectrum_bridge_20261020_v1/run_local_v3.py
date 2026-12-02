"""Actual local file -> unchanged cavity/TMM -> five ROI -> strict ILS control.

No Flask app import, no SSH/GPU discovery and no production fallback. The
400-402nm/one-mode/N256 run is a bounded integration test, not full-band or
spatial/mode qualification. The original 2e-5 spectral holdout gate is retained.
"""
from pathlib import Path
import argparse,hashlib,importlib.metadata,json,platform,shutil,sys,time,traceback
import numpy as np
from scipy.interpolate import CubicSpline
from local_runtime_v2 import HERE,ANALYSIS,runtime,sha,wavelengths
from rf_field_file import read_field,write_field,attach_file
from convert_zbf import convert,Z0


def save(path,obj):
    with path.open('x',encoding='utf-8') as s:json.dump(obj,s,ensure_ascii=False,indent=2,allow_nan=False)


def main(native,output,bundle=None):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False);started=time.perf_counter()
    config=json.loads((HERE/'config.json').read_text());input_manifest=Path(bundle) if bundle is not None else native/'series_manifest.json'
    report={'configuration':config,'input_manifest':str(input_manifest.resolve()),
        'input_manifest_sha256':sha(input_manifest),'input_kind':'RF_field_bundle' if bundle is not None else 'native_ZBF_series','scope':'local bounded file-interface integration control',
        'fullband_qualified':False,'spatial_qualified':False,'real_EQ99X_qualified':False,'production_release':False}
    try:
        web,receiver,FixedReceiver,power,RFIncidentPort,attach,transform,frozen=runtime()
        p=web.validate(config['parameters']);axis,model,old_response=web.instrument(p);internal=model.internal_nm
        report['frozen_sources']=frozen
        report['local_source_hashes']={q.name:sha(q) for q in HERE.iterdir() if q.is_file()}
        report['dependency_hashes']={str(q.relative_to(ANALYSIS)):sha(q) for q in (
            ANALYSIS/'system_realism_stage2_ports_20261019_v1/receiver_port.py',ANALYSIS/'system_realism_stage2_ports_20261019_v1/power_contract.py',
            ANALYSIS/'system_realism_stage2_incident_20261019_v1/incident_port.py',ANALYSIS/'zemax_pop_validation_20261019_v1/zbf_reader.py',
            ANALYSIS/'tmm_joint_inversion_v10.py',ANALYSIS/'gpu_acc/v16_optimizer/eq99x_spectrometer.py')}
        report['environment']={'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
              **{name:importlib.metadata.version(name) for name in ('numpy','scipy','finufft','threadpoolctl')}}
        nodes,hold=wavelengths(config)
        if nodes[0]>internal[0] or nodes[-1]<internal[-1]:raise ValueError('No spectral extrapolation or missing ILS margins')
        native_report=json.loads(input_manifest.read_text(encoding='utf-8'))
        if bundle is None:
            if not native_report['exports_pass']:raise ValueError('Native export incomplete')
            native_by_wave={row['wavelength_nm']:row for row in native_report['cases']}
        else:
            if native_report.get('schema')!='rf-field-bundle-20261020-v1':raise ValueError('Unknown bundle schema')
            records=native_report['records']
            if len({r['mode_id'] for r in records})!=1 or any(r['probability']!=1. for r in records):
                raise ValueError('This local integration runner supports exactly one unit-weight coherent mode; do not average complex modes')
            if len({r['wavelength_nm'] for r in records})!=len(records):raise ValueError('Duplicate wavelength/modes unsupported')
            native_by_wave={r['wavelength_nm']:{**r,'path':r['file']} for r in records}
        if set(nodes.tolist()+hold.tolist())!=set(native_by_wave):raise ValueError('Exact native wavelength set mismatch')
        options=dict(na=p['na'],pupil_radial=p['pupil_radial'],pupil_azimuthal=p['pupil_azimuthal'],
                     roi_radial=p['roi_radial'],roi_azimuthal=p['roi_azimuthal'],roi_diameter_m=p['roi_um']*1e-6,
                     roi_centers_m=[(r['x_um']*1e-6,r['y_um']*1e-6) for r in web.roi_layout(p)],focus_depth_m=p['focus_um']*1e-6)
        fixed=FixedReceiver((float(np.sin(np.deg2rad(p['theta_deg']))),0.),p['na'])
        def cavity(w):
            return web.WebCavity(float(w),n=p['grid'],side_m=p['window_mm']*1e-3,beta_deg=(p['beta_x_deg'],p['beta_y_deg']),
                   theta_deg=(p['theta_deg'],0.),parameters_nm=web.parameters(p),beam_diameter_m=p['beam_mm']*1e-3,beam_profile=p['profile'])
        def evaluate(c):
            response=receiver(np,transform,web.continuous_gram_many.__globals__['disk'],c,c.paths(returns=12),fixed,**{k:v for k,v in options.items() if k!='na'})
            carrier=np.exp(1j*np.arange(13)*c.phi).astype(np.complex128);sample=power(np,response,carrier)
            if np.any(sample<0) or np.any(response.reference_flux<=0):raise ValueError('Nonpositive physical ROI power')
            return response,sample
        print('LEGACY_FILE_ROUNDTRIP_AND_ORIGINAL_RECEIVER',flush=True)
        c=cavity(400.);original=c.incident.copy()
        meta={'wavelength_nm':float(c.w),'medium_index':float(c.nr),'frame':'RF_z0_global_xy_tangential','time_convention':'exp(-i_omega_t)',
              'z_m':0.,'units':'V/m_peak_phasor','carrier_k_over_k0_xy':[float(v/c.k) for v in c.kcentral],
              'mode_probability_included':False,'spectral_source_weight_included':False,'identity':'legacy_amplitude_assigned_1V_per_m_control'}
        path=output/'legacy_exact_field.npz';write_field(path,meta,c.x[0].copy(),c.y[:,0].copy(),original)
        c.incident[:]=0;attach_file(path,c,RFIncidentPort,attach)
        exact=bool(np.array_equal(c.incident,original))
        legacy,sample=evaluate(c)
        original_g=web.continuous_gram_many(c,c.paths(returns=12),**options)
        closure=float(np.max(abs(legacy.path_gram/legacy.reference_flux[:,None,None]-original_g)))
        report['legacy_control']={'incident_arrays_exact':exact,'gram_max_abs':closure,'pass':exact and closure<config['gates']['legacy_closure_max_abs']}
        if not report['legacy_control']['pass']:raise ValueError('Legacy numerical closure failed')
        print(json.dumps(report['legacy_control']),flush=True)
        packets=output/'rf_fields';packets.mkdir();cache=output/'nodes';cache.mkdir()
        records=[];values={};report['actual_wavelengths']=[]
        for i,wave in enumerate(sorted(native_by_wave)):
            t=time.perf_counter();row=native_by_wave[wave];source=Path(row['path'])
            if sha(source)!=row['sha256']:raise ValueError('Native ZBF hash mismatch')
            print(f'ACTUAL_CAVITY {i+1}/{len(native_by_wave)} {wave:.8f}nm',flush=True)
            c=cavity(wave);target=packets/f'wave_{wave:.8f}.npz'
            if bundle is None:
                metadata=convert(source,target,c,config,web.Cavity.__init__.__globals__['circle_weights'])
            else:
                # RF files are already registered: no second medium conversion,
                # clipping, interpolation, phase ramp or normalization.
                shutil.copy2(source,target)
                metadata,_,_,_=read_field(target)
            attach_file(target,c,RFIncidentPort,attach)
            response,sample=evaluate(c);ref=response.reference_flux
            with (cache/f'wave_{wave:.8f}.npz').open('xb') as stream:
                np.savez_compressed(stream,wavelength_nm=wave,path_gram=response.path_gram,reference_flux=ref,
                                    raw_sample=sample,ratio=sample/ref,phi=c.phi)
            values[wave]=(response.path_gram,ref,sample/ref)
            record={'wavelength_nm':wave,'file':str(target),'sha256':sha(target),'mode_id':'coherent_point_x','probability':1.,
                    'interface':metadata.get('interface',{}),'ratio':(sample/ref).tolist(),'seconds':time.perf_counter()-t}
            records.append(record);report['actual_wavelengths'].append(record)
            print(json.dumps({'wave':wave,'ratio_C':float(sample[0]/ref[0]),'seconds':record['seconds']}),flush=True)
        save(output/'field_bundle_manifest.json',{'schema':'rf-field-bundle-20261020-v1','modes_incoherent':True,
             'source_identity':config['source_identity'],'records':records,'probability_in_field':False,
             'spectral_source_weight_included':False,'full_optical_path_qualified':False})
        grams=np.asarray([values[float(w)][0] for w in nodes]);refs=np.asarray([values[float(w)][1] for w in nodes])
        factors=web.central_factors(nodes,p)
        geometry=CubicSpline(nodes,grams/factors[:,None],axis=0,extrapolate=False)
        reference_spline=CubicSpline(nodes,refs,axis=0,extrapolate=False)
        g=geometry(internal)*web.central_factors(internal,p)[:,None]
        sample_dense=web.reconstruct_current(g,internal,p).T;ref_dense=reference_spline(internal).T
        if not np.isfinite(sample_dense).all() or not np.isfinite(ref_dense).all() or np.any(sample_dense<0) or np.any(ref_dense<=0):raise ValueError('Invalid dense raw powers')
        hold_errors=[]
        for w in hold:
            gg=geometry([w])*web.central_factors(np.asarray([w]),p)[:,None]
            prediction=web.reconstruct_current(gg,np.asarray([w]),p)[0]/reference_spline([w])[0]
            hold_errors.append(abs(prediction-values[float(w)][2]))
        max_hold=float(np.max(hold_errors))
        def linear_detector(raw):
            return np.stack([model._convolve_and_sample(model.electron_weight*r) for r in raw])
        sampled=linear_detector(sample_dense);reference_sampled=linear_detector(ref_dense)
        spectra=model.exposure_ratio*sampled/reference_sampled
        t=np.linspace(0.,1.,len(internal));synthetic=np.stack([.2+.05*np.sin((j+1)*t*20) for j in range(5)])
        detector_error=float(np.max(abs(model.exposure_ratio*linear_detector(synthetic)/linear_detector(np.ones_like(synthetic))-np.stack([old_response(a) for a in synthetic]))))
        if detector_error>1e-9:raise ValueError('Strict detector unit-reference closure failed')
        if spectra.shape!=(5,len(axis)) or not np.isfinite(spectra).all() or np.any(spectra<0):raise ValueError('Output spectrum contract failed')
        report['spectral_holdout']={'max_abs_R':max_hold,'criterion':config['gates']['spectral_holdout_max_abs'],
                'per_roi_max_abs_R':np.max(hold_errors,axis=0).tolist(),'pass':max_hold<config['gates']['spectral_holdout_max_abs']}
        report['detector_unit_reference_closure_max_abs']=detector_error
        report['output_shape']=list(spectra.shape);report['full_ils_internal_axis_nm_range']=[float(internal[0]),float(internal[-1])]
        report['local_file_pipeline_pass']=bool(report['legacy_control']['pass'] and report['spectral_holdout']['pass'])
        channels=[{**r,'spectrum':spectra[j].tolist()} for j,r in enumerate(web.roi_layout(p))]
        result={'parameters':p,'wavelength_nm':axis.tolist(),'roi_channels':channels,'spectrum':spectra[0].tolist(),
                'checks':{'status':'partial_check' if report['local_file_pipeline_pass'] else 'sampled_fail','description':'actual external file -> unchanged local web cavity -> raw ROI powers -> strict ILS, short-band control only',
                          'interpolation_max_abs_R':max_hold,'criterion':2e-5},
                'warnings':['Single synthetic point mode, not real EQ99X ensemble','Explicit ideal relay registration / uncoated air-silica coupling hypothesis','No full-band or spatial/mode qualification; web server unchanged']}
        save(output/'result.json',result)
        with (output/'multi_roi_external.npz').open('xb') as stream:
            np.savez_compressed(stream,wavelength_nm=axis,roi_spectra=spectra,roi_ids=np.asarray([r['id'] for r in channels]),
                roi_centers_um=np.asarray([[r['x_um'],r['y_um']] for r in channels]),parameters_json=json.dumps(p),
                raw_internal_sample=sample_dense,raw_internal_reference=ref_dense,internal_wavelength_nm=internal,
                detected_sample=sampled,detected_reference=reference_sampled)
        np.savetxt(output/'spectrum.csv',np.column_stack((axis,spectra.T)),delimiter=',',header='wavelength_nm,C,X-,X+,Y-,Y+',comments='')
        import matplotlib;matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig,ax=plt.subplots(figsize=(8,4.5),layout='constrained')
        for r in channels:ax.plot(axis,r['spectrum'],label=r['id'])
        ax.set(xlabel='Wavelength (nm)',ylabel='Sample/reference detector ratio',title='Actual OAP ZBF file -> retained spectrum core\n400-402 nm / one coherent mode / integration control')
        ax.grid(alpha=.25);ax.legend();fig.savefig(output/'external_beam_spectrum.png',dpi=180);plt.close(fig)
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    report['elapsed_seconds']=time.perf_counter()-started;save(output/'integration_report.json',report)
    print(json.dumps({k:v for k,v in report.items() if k in ('local_file_pipeline_pass','spectral_holdout','output_shape','elapsed_seconds','error')},indent=2),flush=True)
    return 0 if report.get('local_file_pipeline_pass') else 1


if __name__=='__main__':
    ap=argparse.ArgumentParser();inputs=ap.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--native',type=Path);inputs.add_argument('--bundle',type=Path)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();sys.exit(main(args.native,args.output,args.bundle))




