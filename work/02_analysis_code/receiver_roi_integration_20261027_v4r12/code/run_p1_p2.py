"""Bounded P1/P2 receiver integration checks; all optical computation runs on one cloud GPU."""
import argparse,datetime,hashlib,json,math,time,traceback
from pathlib import Path
import numpy as np
from cloud_runtime import initialize,Detector,sha,state
from receiver_fourf import DEFAULTS,rotation,al_two_mirror_jones,receiver_power,receiver_power_polar,splitter_jones
from receiver_eval import ROI_CENTERS,case_definitions,node_fields,evaluate_a_mode,evaluate_b_mode,legacy_operator,coherent_return_field

TASK='TASK_RECEIVER_ROI_INTEGRATION_20261027_01'
PACKAGE_VERSION=None
BASE='work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
HOLDOUTS={201.113,238.713,287.319,347.137,409.271,473.113,531.731,598.317}

def load_native(root,manifest,wn):
    row=next(r for r in manifest['records'] if float(r['wavelength_nm'])==float(wn))
    folder=Path(manifest['remote_readonly_path'])
    meta_path=folder/row['metadata'];field_path=folder/row['file']
    if sha(meta_path)!=row['metadata_sha256'] or sha(field_path)!=row['sha256']:
        raise RuntimeError(f'Native field hash mismatch at {wn} nm')
    meta=json.loads(meta_path.read_text(encoding='utf-8'))
    with np.load(field_path,allow_pickle=False) as z:
        env=z['envelope'].copy();x=z['x_m'].copy();y=z['y_m'].copy()
    if env.shape!=(2,2,512,512) or env.dtype!=np.complex128 or not np.isfinite(env).all():
        raise ValueError(f'Native field contract failed at {wn} nm')
    dx=float(np.median(np.diff(x)));dy=float(np.median(np.diff(y)))
    if abs(dx-dy)>1e-15: raise ValueError('Non-square native sampling unsupported')
    return row,meta,env,dx

def check_native_all(manifest):
    folder=Path(manifest['remote_readonly_path']);bad=[]
    for row in manifest['records']:
        if sha(folder/row['file'])!=row['sha256'] or sha(folder/row['metadata'])!=row['metadata_sha256']:
            bad.append(row['wavelength_nm'])
    if bad: raise RuntimeError(f'Native input SHA mismatch at {bad[:8]}')
    return {'record_count':len(manifest['records']),'files_hashed':2*len(manifest['records']),'mismatches':[]}

def one_central_mode(xp,eq,transform,env,meta,cfg):
    from model import base_cavity,mode_cavity,source_field
    base=base_cavity(eq,xp,float(meta['wavelength_nm']),meta['carrier'],cfg)
    point=next(v for v in meta['source_tables']['5'] if v['id']=='1_1')
    field=source_field(xp,base,xp.fft.fft2(xp.asarray(env,dtype=xp.complex128)),point,0)
    c=mode_cavity(base,xp,point['carrier'],field)
    paths=c.paths(returns=12)
    sample=coherent_return_field(xp,paths,c.phi)
    return c,sample,c.incident.copy(),point

def binding_hashes(root):
    return {'package_identity_sha256':sha(root/'receiver_package_identity.json'),
            'package_manifest_sha256':sha(root/'receiver_package_manifest.json'),
            'checksum_list_sha256':sha(root/'receiver_package.sha256'),
            'native_manifest_sha256':sha(root/'data/native_input_manifest.json'),
            'model_config_sha256':sha(root/'code/config.json'),
            'receiver_config_sha256':sha(root/'receiver_config.json')}

def validate_package(root):
    global PACKAGE_VERSION
    mp=root/'receiver_package_manifest.json';m=json.loads(mp.read_text(encoding='utf-8'))
    identity=json.loads((root/'receiver_package_identity.json').read_text(encoding='utf-8'))
    version=identity.get('package_version')
    if identity.get('task_id')!=TASK or not isinstance(version,str) or not version:
        raise RuntimeError('package identity file invalid')
    if m.get('task_id')!=TASK or m.get('version')!=version:
        raise RuntimeError('package identity mismatch: identity/manifest task or version differs')
    PACKAGE_VERSION=version
    bad=[]
    for rel,record in m['files'].items():
        fp=root/rel
        if not fp.is_file() or fp.stat().st_size!=record['size_bytes'] or sha(fp)!=record['sha256']:bad.append(rel)
    if bad:raise RuntimeError('package file identity mismatch: '+','.join(bad))
    return m

def validate_p1_release(root,out,run_dir=None,required_previous_block=None):
    rp=out/'p1_control_report.json';mp=out/'p1_continuation.json'
    if not rp.is_file() or not mp.is_file():raise RuntimeError('P1 report and completion marker are both required')
    report=json.loads(rp.read_text(encoding='utf-8'));marker=json.loads(mp.read_text(encoding='utf-8'))
    expected=binding_hashes(root)
    if report.get('task_id')!=TASK or report.get('version')!=PACKAGE_VERSION or report.get('status')!='passed' or report.get('all_gates_passed') is not True:
        raise RuntimeError('P1 report is not successful for this task')
    if any(report.get(k)!=v for k,v in expected.items()):raise RuntimeError('P1 report source/config identity mismatch')
    if marker.get('task_id')!=TASK or marker.get('version')!=PACKAGE_VERSION or marker.get('status')!='complete' or marker.get('return_code')!=0 or marker.get('report_sha256')!=sha(rp):
        raise RuntimeError('P1 completion marker not bound to successful report')
    failure=out/'failure.json'
    if failure.is_file():
        f=json.loads(failure.read_text(encoding='utf-8'))
        if f.get('task_id')!=TASK:raise RuntimeError('foreign failure record exists; preserve and stop')
        raise RuntimeError('failure record exists; preserve and stop before resuming')
    if required_previous_block:
        bd=run_dir/required_previous_block
        rc=bd/'launcher.exit_code';finished=bd/'launcher.finished'
        if not rc.is_file() or not finished.is_file() or rc.read_text().strip() not in {'0','75'}:
            raise RuntimeError(f'{required_previous_block} did not reach a valid terminal state; preserve and stop')
    return report

def run_p1(root,out,manifest,cfg):
    xp,eq,transform,_,FixedReceiver,_,_,device=initialize();det=Detector(xp,root/'data')
    remote_native_audit=check_native_all(manifest)
    row,meta,host,dx=load_native(root,manifest,400.)
    c,sample,reference,point=one_central_mode(xp,eq,transform,host,meta,cfg)
    rot=rotation(xp,math.pi/4);mirror=al_two_mirror_jones(xp,400.,cfg['receiver'])
    b0mat,b0vec=splitter_jones(xp,400.,'B0',0,cfg['receiver'])
    b1_items=[splitter_jones(xp,w,'B1',j,cfg['receiver']) for w in (200.,400.,600.) for j in range(5)]
    smoke_arrays=(rot,mirror,b0mat,b0vec)
    smoke_shapes=[list(x.shape) for x in smoke_arrays]+[list(item[0].shape) for item in b1_items]
    smoke_dtypes=[str(x.dtype) for x in smoke_arrays]+[str(item[0].dtype) for item in b1_items]
    smoke_finite=all(bool(xp.all(xp.isfinite(x))) for x in smoke_arrays) and all(
        bool(xp.all(xp.isfinite(item[0]))) and bool(xp.all(xp.isfinite(item[1]))) for item in b1_items)
    mats=mirror
    gpu_s=receiver_power(xp,sample,400.,dx,ROI_CENTERS,channel_jones=mats,settings=cfg['receiver'],n_phase=float(c.nr))
    gpu_r=receiver_power(xp,reference,400.,dx,ROI_CENTERS,channel_jones=mats,settings=cfg['receiver'],n_phase=float(c.nr))
    cpu_s=receiver_power(np,np.asarray(xp.asnumpy(sample),dtype=np.complex128),400.,dx,ROI_CENTERS,
                         channel_jones=np.asarray(xp.asnumpy(mats)),settings=cfg['receiver'],n_phase=float(c.nr))
    cpu_r=receiver_power(np,np.asarray(xp.asnumpy(reference),dtype=np.complex128),400.,dx,ROI_CENTERS,
                         channel_jones=np.asarray(xp.asnumpy(mats)),settings=cfg['receiver'],n_phase=float(c.nr))
    cpu_gpu=max(float(np.max(np.abs(np.asarray(xp.asnumpy(gpu_s['roi_power']))-cpu_s['roi_power']))),
                float(np.max(np.abs(np.asarray(xp.asnumpy(gpu_r['roi_power']))-cpu_r['roi_power']))))
    ratio_gpu=np.asarray(xp.asnumpy(gpu_s['roi_power']/gpu_r['roi_power']))
    ratio_cpu=cpu_s['roi_power']/cpu_r['roi_power'];ratio_error=float(np.max(np.abs(ratio_gpu-ratio_cpu)))
    receiver=FixedReceiver((float(math.sin(math.radians(.1))),0.),0.0125)
    legacy=legacy_operator(eq,xp,transform,c,receiver,config=cfg)
    from power_contract import raw_sample_power
    coeff=xp.exp(1j*xp.arange(13,dtype=xp.float64)*c.phi).astype(xp.complex128)
    legacy_s=raw_sample_power(xp,legacy,coeff);legacy_r=legacy.reference_flux
    ideal_settings={**cfg['receiver'],'pupil_diameter_m':0.00508,'image_side_na':0.05}
    identity=xp.eye(2,dtype=xp.complex128)
    ideal_fiber_diameter=float(ideal_settings.get('fiber_diameter_m',ideal_settings['fiber_core_diameter_m']))
    ideal_magnification=abs(float(ideal_settings['f3_m'])/float(ideal_settings['f2_m']))
    ideal_object_fiber_diameter=ideal_fiber_diameter/ideal_magnification
    ideal_effective_pupil_na=min(float(ideal_settings['pupil_diameter_m'])/(2*float(ideal_settings['f2_m'])),
                                 ideal_magnification*float(ideal_settings['image_side_na']))
    ideal_s=receiver_power(xp,sample,400.,dx,ROI_CENTERS,channel_jones=identity,settings=ideal_settings,n_phase=float(c.nr),
                           fiber_diameter_m=ideal_fiber_diameter,pupil_diameter_m=0.00508)
    ideal_r=receiver_power(xp,reference,400.,dx,ROI_CENTERS,channel_jones=identity,settings=ideal_settings,n_phase=float(c.nr),
                           fiber_diameter_m=ideal_fiber_diameter,pupil_diameter_m=0.00508)
    legacy_cfg=json.loads((root/'code/config.json').read_text(encoding='utf-8'))['spatial']
    polar_args=dict(settings=ideal_settings,spatial=legacy_cfg,channel_jones=identity,
                    fiber_diameter_m=ideal_fiber_diameter,pupil_diameter_m=0.00508,n_phase=float(c.nr))
    polar_sample=receiver_power_polar(xp,transform,eq.disk,c,sample,400.,ROI_CENTERS,**polar_args)
    polar_reference=receiver_power_polar(xp,transform,eq.disk,c,reference,400.,ROI_CENTERS,**polar_args)
    legacy_ratio=legacy_s/legacy_r;ideal_fft_ratio=ideal_s['roi_power']/ideal_r['roi_power']
    ideal_ratio=polar_sample/polar_reference
    legacy_error=float(xp.max(xp.abs(legacy_ratio-ideal_ratio)))
    fft_ideal_error=float(xp.max(xp.abs(legacy_ratio-ideal_fft_ratio)))
    # Diagnostic only: isolate flux-convention mismatch from FFT/NUFFT and quadrature differences.
    compat_s=receiver_power(xp,sample,400.,dx,ROI_CENTERS,channel_jones=identity,settings=ideal_settings,
                            fiber_diameter_m=ideal_fiber_diameter,pupil_diameter_m=0.00508,
                            flux_convention='legacy_dual',n_phase=float(c.nr))
    compat_r=receiver_power(xp,reference,400.,dx,ROI_CENTERS,channel_jones=identity,settings=ideal_settings,
                            fiber_diameter_m=ideal_fiber_diameter,pupil_diameter_m=0.00508,
                            flux_convention='legacy_dual',n_phase=float(c.nr))
    compat_ratio=compat_s['roi_power']/compat_r['roi_power']
    compat_error=float(xp.max(xp.abs(legacy_ratio-compat_ratio)))
    source_grid=(xp.arange(512,dtype=xp.float64)-256)*dx
    x_grid_error=float(xp.max(xp.abs(c.x-source_grid[None,:])))
    y_grid_error=float(xp.max(xp.abs(c.y-source_grid[:,None])))
    n=512;x=(xp.arange(n,dtype=xp.float64)-n//2)*dx;xx,yy=xp.meshgrid(x,x)
    gauss=xp.exp(-(xx*xx+yy*yy)/(2*(100e-6)**2)).astype(xp.complex128)
    test=xp.stack((gauss,xp.zeros_like(gauss)));unit=xp.eye(2,dtype=xp.complex128)
    en=receiver_power(xp,test,400.,dx,ROI_CENTERS,channel_jones=unit,settings=cfg['receiver'])
    b0_vecs=xp.stack([splitter_jones(xp,400.,'B0',j,cfg['receiver'])[1] for j in range(5)])
    b0_sums=xp.asnumpy(xp.sum(b0_vecs,axis=0)).tolist();b1_pol_sums=[]
    for wl in (200.,400.,600.):
        vals=xp.stack([splitter_jones(xp,wl,'B1',j,cfg['receiver'])[1] for j in range(5)])
        b1_pol_sums.append(xp.asnumpy(xp.sum(vals,axis=0)).tolist())
    raw=xp.ones((5,len(det.internal)),dtype=xp.float64);atten=.37
    signal=.63*raw;reference_raw=raw
    ratio0=det.apply(signal)/det.apply(reference_raw);ratio1=det.apply(atten*signal)/det.apply(atten*reference_raw)
    atten_err=float(xp.max(xp.abs(ratio1-ratio0)));raw_scale=float(xp.sum(atten*signal)/xp.sum(signal))
    coords={'object_centers_m':ROI_CENTERS.tolist(),'mapped_image_centers_m':(ROI_CENTERS*(-.25)).tolist(),
            'image_sampling_m':float(en['image_dx_m']),'fiber_image_diameter_m':50e-6,
            'object_equivalent_diameter_m':50e-6/.25,'image_area_jacobian':.25**2,'field_amplitude_jacobian':1/.25}
    checks={'gpu_scalar_api_smoke':bool(smoke_finite and smoke_shapes[:4]==[[2,2],[2,2],[2,2],[2]] and all(x==[2,2] for x in smoke_shapes[4:]) and all(x=='complex128' for x in smoke_dtypes if x!='float64')), 
            'cpu_gpu_receiver_flux':cpu_gpu<=1e-8,'cpu_gpu_ratio':ratio_error<=1e-8,
            'strict_detector':det.closure<=1e-9,'legacy_relay_geometry':bool(abs(ideal_object_fiber_diameter-200e-6)<=1e-12 and abs(ideal_effective_pupil_na-0.0125)<=1e-12),
            'legacy_ideal_relay':legacy_error<=1e-8,
            'pupil_energy':bool(np.isfinite(float(en['pupil_fraction'])) and 0<=float(en['pupil_fraction'])<=1+1e-6),
            'B0_each_polarization':bool(max(abs(v-1.) for v in b0_sums)<=1e-12),
            'B1_no_gain_each_wavelength_polarization':bool(max(v for rsums in b1_pol_sums for v in rsums)<=1+1e-12),
            'scalar_attenuation_ratio':atten_err<=1e-14,'raw_power_attenuation':abs(raw_scale-atten)<=1e-14}
    report={'task_id':TASK,'version':PACKAGE_VERSION,'stage':'P1','status':'pending',**binding_hashes(root),
            'device':device,'native_field_sha256':row['sha256'],'mode':'central GH5 source position, Ex; 400 nm',
            'gpu_scalar_smoke_shapes':smoke_shapes,'gpu_scalar_smoke_dtypes':smoke_dtypes,
            'CPU_GPU_receiver_flux_max_abs':cpu_gpu,'CPU_GPU_ratio_max_abs':ratio_error,
            'strict_detector_closure_max_abs':det.closure,'legacy_ideal_relay_ratio_max_abs':legacy_error,'raster_fft_ideal_relay_ratio_max_abs':fft_ideal_error,
            'legacy_dual_convention_ratio_max_abs':compat_error,
            'legacy_dual_convention_ratio_by_roi':xp.asnumpy(compat_ratio).tolist(),
            'legacy_relay_geometry':{'f2_m':float(ideal_settings['f2_m']),'f3_m':float(ideal_settings['f3_m']),
                'magnification_abs':ideal_magnification,'image_fiber_diameter_m':ideal_fiber_diameter,
                'object_equivalent_fiber_diameter_m':ideal_object_fiber_diameter,'roi_diameter_m':200e-6,
                'effective_pupil_na':ideal_effective_pupil_na,'configured_receiver':cfg['receiver']},
            'diagnostic_field_grid':{'cavity_dx_m':float(c.dx),'input_dx_m':float(dx),'cavity_side_m':float(c.side),
                'cavity_nr':float(c.nr),'path_count':len(c.paths(returns=12)),'coefficient_count':13,
                'max_abs_cavity_x_vs_fft_grid_m':x_grid_error,'max_abs_cavity_y_vs_fft_grid_m':y_grid_error,
                'legacy_spatial_settings':legacy_cfg},
            'legacy_ratio_by_roi':xp.asnumpy(legacy_ratio).tolist(),'ideal_ratio_by_roi':xp.asnumpy(ideal_ratio).tolist(),'ideal_fft_ratio_by_roi':xp.asnumpy(ideal_fft_ratio).tolist(),
            'legacy_sample_power_by_roi':xp.asnumpy(legacy_s).tolist(),'legacy_reference_power_by_roi':xp.asnumpy(legacy_r).tolist(),
            'ideal_sample_power_by_roi':xp.asnumpy(ideal_s['roi_power']).tolist(),'ideal_reference_power_by_roi':xp.asnumpy(ideal_r['roi_power']).tolist(),
            'smooth_field_pupil_fraction':float(en['pupil_fraction']),'B0_power_sum_each_polarization':b0_sums,
            'B1_cascade_power_sums_spolarization':b1_pol_sums,'remote_native_hash_audit':remote_native_audit,
            'attenuation_ratio_invariance_max_abs':atten_err,'attenuation_raw_power_scale':raw_scale,
            'coordinate_jacobians':coords,'checks':checks,
            'scope':'Implementation/coordinate controls only; no Zemax model, actual coating, wedge ghosts, or apparatus certification.'}
    report['all_gates_passed']=all(checks.values());report['status']='passed' if report['all_gates_passed'] else 'failed'
    state(out/'p1_control_report.json',report)
    if not report['all_gates_passed']:raise RuntimeError('P1 acceptance control failed: '+json.dumps(report))
    return report

def make_point_source(xp,dx,center,pol):
    n=512;field=xp.zeros((2,n,n),dtype=xp.complex128)
    ix=int(round(float(center[0])/dx+n//2));iy=int(round(float(center[1])/dx+n//2))
    if ix<0 or ix>=n or iy<0 or iy>=n:raise ValueError('Point calibration outside field grid')
    field[pol,iy,ix]=1.0/dx
    return field

def calibration_case(xp,wave,dx,case):
    mat=channel_matrices_for_calibration(xp,wave,case)
    rows=[];settings=DEFAULTS
    for i,center in enumerate(ROI_CENTERS):
        accum=xp.zeros(5,dtype=xp.float64);map_acc=None
        for pol in (0,1):
            field=make_point_source(xp,dx,center,pol)
            result=receiver_power(xp,field,wave,dx,ROI_CENTERS,channel_jones=mat,settings=settings,return_maps=True,
                pupil_diameter_m=case.get('pupil_diameter_m',settings['pupil_diameter_m']),
                fiber_diameter_m=case.get('fiber_diameter_m',settings['fiber_diameter_m']),
                image_offset_xy_m=case.get('offset_xy_m',[0.,0.]),defocus_image_m=case.get('defocus_m',0.))
            accum+=0.5*result['roi_power']
            if map_acc is None:map_acc=0.5*result['flux_maps']
            else:map_acc+=0.5*result['flux_maps']
        rows.append({'source_roi_index':i,'center_object_m':center.tolist(),'point_channel_power':xp.asnumpy(accum),
            'flux_maps':map_acc})
    return rows

def channel_matrices_for_calibration(xp,wave,case):
    from receiver_eval import channel_matrices
    settings=DEFAULTS
    return channel_matrices(xp,wave,case,settings)

def run_p2(root,out,manifest,cfg,soft_budget,started):
    validate_p1_release(root,out)
    xp,eq,transform,_,_,_,_,device=initialize();cases=case_definitions()
    done=set();progress=out/'p2_progress.json';bindings=binding_hashes(root);bindings['p1_report_sha256']=sha(out/'p1_control_report.json')
    if progress.exists():
        prev=json.loads(progress.read_text(encoding='utf-8'))
        if prev.get('version')!=PACKAGE_VERSION or prev.get('task_id')!=TASK or any(prev.get(k)!=v for k,v in bindings.items()):raise RuntimeError('P2 continuation identity mismatch')
        done=set(prev.get('completed_case_nodes',[]))
        for key in done:
            wtxt,case_id=key.split(':',1);fn=out/'p2_nodes'/f'w{float(wtxt):06.3f}'/f'{case_id}.npz';mf=fn.with_suffix('.json')
            if not fn.is_file() or not mf.is_file():raise RuntimeError('P2 continuation artifact missing: '+key)
            record=json.loads(mf.read_text(encoding='utf-8'))
            if record.get('task_id')!=TASK or record.get('array_sha256')!=sha(fn) or any(record.get(k)!=v for k,v in bindings.items()):
                raise RuntimeError('P2 continuation identity mismatch: '+key)
    all_nodes={float(x['wavelength_nm']):x for x in manifest['records']}
    for wave in (200.,400.,600.):
        pending=[case for case in cases if f'{wave:.3f}:{case["id"]}' not in done]
        if not pending:continue
        _,meta,host,dx=load_native(root,manifest,wave)
        if not np.allclose(np.asarray(cfg['roi_centers_object_m']),ROI_CENTERS,rtol=0,atol=1e-15):raise ValueError('ROI geometry/config mismatch')
        # Construct the frozen 25-source x 2-polarization cavity fields once per anchor.
        modes=node_fields(xp,eq,transform,host,meta,cfg,5)
        if time.monotonic()-started>=soft_budget:
            state(out/'continuation.json',{'task_id':TASK,'version':PACKAGE_VERSION,'status':'paused_soft_budget','stage':'P2',
                'completed_case_nodes':sorted(done),'pending_case_nodes':[f'{w:.3f}:{c["id"]}' for w in (200.,400.,600.) for c in cases if f'{w:.3f}:{c["id"]}' not in done],
                'elapsed_seconds':time.monotonic()-started,**bindings})
            return 75
        for case in pending:
            if time.monotonic()-started>=soft_budget:
                state(out/'continuation.json',{'task_id':TASK,'version':PACKAGE_VERSION,'status':'paused_soft_budget','stage':'P2','completed_case_nodes':sorted(done),**bindings,
                    'pending_case_nodes':[f'{w:.3f}:{c["id"]}' for w in (200.,400.,600.) for c in cases if f'{w:.3f}:{c["id"]}' not in done],
                    'elapsed_seconds':time.monotonic()-started})
                return 75
            sample=xp.zeros(5,dtype=xp.float64);reference=xp.zeros_like(sample);weighted_pupil=xp.zeros(5,dtype=xp.float64)
            if case['kind']=='A':
                for row in modes:
                    ss,rr=evaluate_a_mode(xp,wave,row,case,dx,cfg['receiver'],transform,eq.disk,cfg['spatial'])
                    sample+=row['source_weight']*ss['roi_power'];reference+=row['source_weight']*rr['roi_power']
                    weighted_pupil+=row['source_weight']*(1.-ss['pupil_fraction'])
            else:
                for row in modes:
                    z=evaluate_b_mode(xp,wave,row,case['kind'],dx,cfg['receiver'],transform,eq.disk,cfg['spatial'])
                    sample+=row['source_weight']*z['sample'];reference+=row['source_weight']*z['reference']
                    weighted_pupil+=row['source_weight']*(1.-z['pupil_power']/z['input_power'])
            if not bool(xp.all(xp.isfinite(sample))) or not bool(xp.all(xp.isfinite(reference))) or bool(xp.any(sample<0)) or bool(xp.any(reference<=0)):
                raise ValueError(f'P2 raw power gate failed: {wave}:{case["id"]}')
            folder=out/'p2_nodes'/f'w{wave:06.3f}';folder.mkdir(parents=True,exist_ok=True)
            fn=folder/f'{case["id"]}.npz';meta_fn=fn.with_suffix('.json')
            if fn.exists() or meta_fn.exists():raise FileExistsError(f'Unidentified partial P2 artifact; preserve and stop: {fn}')
            payload={'task_id':TASK,'wave_nm':wave,'case':case,'source_order':5,'native_field_sha256':all_nodes[wave]['sha256'],
                     'native_metadata_sha256':all_nodes[wave]['metadata_sha256'],**bindings}
            import uuid
            tmp=folder/f'{case["id"]}.{uuid.uuid4().hex}.partial.npz'
            np.savez_compressed(tmp,sample_raw=xp.asnumpy(sample),reference_raw=xp.asnumpy(reference),ratio_raw=xp.asnumpy(sample/reference),pupil_loss=xp.asnumpy(weighted_pupil))
            tmp.replace(fn)
            state(meta_fn,{**payload,'array_sha256':sha(fn),'finite':True})
            done.add(f'{wave:.3f}:{case["id"]}');state(progress,{'task_id':TASK,'version':PACKAGE_VERSION,'device':device,'completed_case_nodes':sorted(done),'case_count':len(done),**bindings,
                'last':f'{wave:.3f}:{case["id"]}','elapsed_seconds':time.monotonic()-started})
            print(json.dumps({'stage':'P2_case_complete','wave_nm':wave,'case_id':case['id'],'elapsed_seconds':time.monotonic()-started}),flush=True)
    state(out/'continuation.json',{'task_id':TASK,'version':PACKAGE_VERSION,'status':'P2_anchors_complete','completed_case_nodes':sorted(done),'elapsed_seconds':time.monotonic()-started,**bindings})
    return 0

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--run-dir',type=Path,required=True);ap.add_argument('--block-dir',type=Path,required=True);ap.add_argument('--stage',choices=['p1p2','p2'],required=True);ap.add_argument('--soft-budget',type=int,default=3300);a=ap.parse_args()
    started=time.monotonic();root=a.root.resolve();out=a.run_dir.resolve()/'output';out.mkdir(parents=True,exist_ok=True)
    try:
        validate_package(root)
        receiver_cfg=json.loads((root/'receiver_config.json').read_text(encoding='utf-8'))
        cfg=json.loads((root/'code/config.json').read_text(encoding='utf-8'))
        cfg['receiver']=receiver_cfg['receiver']
        cfg['roi_centers_object_m']=receiver_cfg['roi_centers_object_m']
        cfg['roi_diameter_object_m']=receiver_cfg['roi_diameter_object_m']
        native=json.loads((root/'data/native_input_manifest.json').read_text(encoding='utf-8'))
        native.update({'remote_readonly_path':'/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data'})
        if a.stage=='p1p2':
            result=run_p1(root,out,native,cfg)
            state(out/'p1_continuation.json',{'task_id':TASK,'version':PACKAGE_VERSION,'status':'complete','return_code':0,
                'result':'p1_control_report.json','report_sha256':sha(out/'p1_control_report.json'),**binding_hashes(root),
                'elapsed_seconds':time.monotonic()-started})
            validate_p1_release(root,out)
            print(json.dumps({'stage':'P1_complete','elapsed_seconds':time.monotonic()-started,'report':result},default=float),flush=True)
            return run_p2(root,out,native,cfg,a.soft_budget,started)
        previous_number=int(a.block_dir.name.rsplit('_',1)[1])-1
        if previous_number<1: raise RuntimeError('P2 resume block number must follow a recorded block')
        validate_p1_release(root,out,a.run_dir.resolve(),required_previous_block='block_{:02d}'.format(previous_number))
        return run_p2(root,out,native,cfg,a.soft_budget,started)
    except Exception as e:
        state(out/'failure.json',{'task_id':TASK,'stage':a.stage,'exception':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()})
        raise
if __name__=='__main__':raise SystemExit(main())
