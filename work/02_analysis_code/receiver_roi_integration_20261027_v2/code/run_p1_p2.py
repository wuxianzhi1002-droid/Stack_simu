"""Bounded P1/P2 receiver integration checks; all optical computation runs on one cloud GPU."""
import argparse,datetime,hashlib,json,math,time,traceback
from pathlib import Path
import numpy as np
from cloud_runtime import initialize,Detector,sha,state
from receiver_fourf import DEFAULTS,al_two_mirror_jones,receiver_power,splitter_jones
from receiver_eval import ROI_CENTERS,case_definitions,node_fields,evaluate_a_mode,evaluate_b_mode,legacy_operator

TASK='TASK_RECEIVER_ROI_INTEGRATION_20261027_01'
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
    paths=list(c.paths(returns=12));coeff=xp.exp(1j*xp.arange(13)*c.phi).astype(xp.complex128)
    sample=coeff[12]*c.incident
    for i,path in enumerate(paths): sample+=coeff[i]*path
    return c,sample,c.incident.copy(),point

def run_p1(root,out,manifest,cfg):
    xp,eq,transform,_,FixedReceiver,_,_,device=initialize();det=Detector(xp,root/'data')
    remote_native_audit=check_native_all(manifest)
    row,meta,host,dx=load_native(root,manifest,400.)
    c,sample,reference,point=one_central_mode(xp,eq,transform,host,meta,cfg)
    case=next(ca for ca in case_definitions() if ca['id']=='A00')
    mats=al_two_mirror_jones(xp,400.,cfg['receiver'])
    gpu_s=receiver_power(xp,sample,400.,dx,ROI_CENTERS,channel_jones=mats,settings=cfg['receiver'])
    gpu_r=receiver_power(xp,reference,400.,dx,ROI_CENTERS,channel_jones=mats,settings=cfg['receiver'])
    cpu_s=receiver_power(np,np.asarray(xp.asnumpy(sample),dtype=np.complex128),400.,dx,ROI_CENTERS,channel_jones=np.asarray(xp.asnumpy(mats)),settings=cfg['receiver'])
    cpu_r=receiver_power(np,np.asarray(xp.asnumpy(reference),dtype=np.complex128),400.,dx,ROI_CENTERS,channel_jones=np.asarray(xp.asnumpy(mats)),settings=cfg['receiver'])
    cpu_gpu=max(float(np.max(np.abs(np.asarray(xp.asnumpy(gpu_s['roi_power']))-cpu_s['roi_power']))),float(np.max(np.abs(np.asarray(xp.asnumpy(gpu_r['roi_power']))-cpu_r['roi_power']))))
    ratio_gpu=np.asarray(xp.asnumpy(gpu_s['roi_power']/gpu_r['roi_power']))
    ratio_cpu=cpu_s['roi_power']/cpu_r['roi_power']
    ratio_error=float(np.max(np.abs(ratio_gpu-ratio_cpu)))
    # Matched ideal 1:1 relay: compare the new receiver ratio against the
    # independent frozen raw_receiver integral with the same NA, chief axis and ROI.
    receiver=FixedReceiver((float(math.sin(math.radians(.1))),0.),0.0125)
    legacy=legacy_operator(eq,xp,transform,c,receiver,config=cfg)
    from power_contract import raw_sample_power
    coeff=xp.exp(1j*xp.arange(13,dtype=xp.float64)*c.phi).astype(xp.complex128)
    legacy_s=raw_sample_power(xp,legacy,coeff)
    legacy_r=legacy.reference_flux
    ideal_settings={**cfg['receiver'],'f2_m':0.2032,'f3_m':0.2032,'pupil_diameter_m':0.00508,'image_side_na':0.05}
    identity=xp.eye(2,dtype=xp.complex128)
    ideal_s=receiver_power(xp,sample,400.,dx,ROI_CENTERS,channel_jones=identity,settings=ideal_settings,
        fiber_diameter_m=200e-6,pupil_diameter_m=0.00508)
    ideal_r=receiver_power(xp,reference,400.,dx,ROI_CENTERS,channel_jones=identity,settings=ideal_settings,
        fiber_diameter_m=200e-6,pupil_diameter_m=0.00508)
    legacy_ratio=xp.asarray(legacy_s/legacy_r)
    ideal_ratio=ideal_s['roi_power']/ideal_r['roi_power']
    legacy_error=float(xp.max(xp.abs(legacy_ratio-ideal_ratio)))
    # Smooth finite field checks aperture-energy inequality and lossless relay scaling.
    n=512;x=(xp.arange(n,dtype=xp.float64)-n//2)*dx;xx,yy=xp.meshgrid(x,x)
    gauss=xp.exp(-(xx*xx+yy*yy)/(2*(100e-6)**2)).astype(xp.complex128);test=xp.stack((gauss,xp.zeros_like(gauss)))
    unit=xp.eye(2,dtype=xp.complex128)
    en=receiver_power(xp,test,400.,dx,ROI_CENTERS,channel_jones=unit,settings=cfg['receiver'])
    b0=[splitter_jones(xp,wl,'B0',j,cfg['receiver'])[1] for j in range(5)]
    b0_sum=float(xp.sum(xp.stack(b0)[:,0]))
    b1=[]
    for wl in (200.,400.,600.): b1.append([splitter_jones(xp,wl,'B1',j,cfg['receiver'])[1] for j in range(5)])
    b1_pol_sums=[[float(xp.sum(xp.stack(row)[:,pol])) for pol in range(2)] for row in b1]
    # A wavelength-independent scalar attenuation is checked on the actual frozen linear detector.
    raw=xp.ones((5,len(det.internal)),dtype=xp.float64);atten=.37
    signal=0.63*raw
    reference_raw=raw
    ratio0=det.apply(signal)/det.apply(reference_raw)
    ratio1=det.apply(atten*signal)/det.apply(atten*reference_raw)
    atten_err=float(xp.max(xp.abs(ratio1-ratio0)))
    raw_scale=float(xp.sum(atten*signal)/xp.sum(signal))
    coords={'object_centers_m':ROI_CENTERS.tolist(),'mapped_image_centers_m':(ROI_CENTERS*(-.25)).tolist(),
            'image_sampling_m':float(en['image_dx_m']),'fiber_image_diameter_m':50e-6,'object_equivalent_diameter_m':50e-6/.25,
            'image_area_jacobian':.25**2,'field_amplitude_jacobian':1/.25}
    report={'task_id':TASK,'stage':'P1','device':device,'native_field_sha256':row['sha256'],'mode':'central GH5 source position, Ex; 400 nm',
        'CPU_GPU_receiver_flux_max_abs':cpu_gpu,'CPU_GPU_ratio_max_abs':ratio_error,
        'strict_detector_closure_max_abs':det.closure,'legacy_ideal_relay_ratio_max_abs':legacy_error,
        'smooth_field_pupil_fraction':float(en['pupil_fraction']),'pupil_energy_not_increased':bool(float(en['pupil_fraction'])<=1+1e-6),
        'B0_power_sum_each_polarization':b0_sum,'B1_cascade_power_sums_spolarization':b1_pol_sums,
        'B1_no_gain':bool(max(max(v) for v in b1_pol_sums)<=1+1e-12),'remote_native_hash_audit':remote_native_audit,
        'attenuation_ratio_invariance_max_abs':atten_err,'attenuation_raw_power_scale':raw_scale,'attenuation_raw_power_decreased':bool(raw_scale<1.0),'coordinate_jacobians':coords,
        'scope':'Implementation/coordinate controls only; no Zemax model, actual coating, wedge ghosts, or apparatus certification.'}
    state(out/'p1_control_report.json',report)
    if cpu_gpu>1e-8 or ratio_error>1e-8 or det.closure>1e-9 or legacy_error>1e-8 or not report['pupil_energy_not_increased'] or abs(b0_sum-1)>1e-12 or not report['B1_no_gain'] or atten_err>1e-14:
        raise RuntimeError('P1 acceptance control failed: '+json.dumps(report))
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
    xp,eq,transform,_,_,_,_,device=initialize();cases=case_definitions()
    done=set();progress=out/'p2_progress.json'
    if progress.exists():
        prev=json.loads(progress.read_text(encoding='utf-8'));done=set(prev.get('completed_case_nodes',[]))
    all_nodes={float(x['wavelength_nm']):x for x in manifest['records']}
    for wave in (200.,400.,600.):
        pending=[case for case in cases if f'{wave:.3f}:{case["id"]}' not in done]
        if not pending:continue
        _,meta,host,dx=load_native(root,manifest,wave)
        if not np.allclose(np.asarray(cfg['roi_centers_object_m']),ROI_CENTERS,rtol=0,atol=1e-15):raise ValueError('ROI geometry/config mismatch')
        # Construct the frozen 25-source x 2-polarization cavity fields once per anchor.
        modes=node_fields(xp,eq,transform,host,meta,cfg,5)
        for case in pending:
            if time.monotonic()-started>=soft_budget:
                state(out/'continuation.json',{'task_id':TASK,'status':'paused_soft_budget','stage':'P2','completed_case_nodes':sorted(done),
                    'pending_case_nodes':[f'{w:.3f}:{c["id"]}' for w in (200.,400.,600.) for c in cases if f'{w:.3f}:{c["id"]}' not in done],
                    'elapsed_seconds':time.monotonic()-started})
                return 75
            sample=xp.zeros(5,dtype=xp.float64);reference=xp.zeros_like(sample);weighted_pupil=xp.zeros(5,dtype=xp.float64)
            if case['kind']=='A':
                for row in modes:
                    ss,rr=evaluate_a_mode(xp,wave,row,case,dx,cfg['receiver'])
                    sample+=row['source_weight']*ss['roi_power'];reference+=row['source_weight']*rr['roi_power']
                    weighted_pupil+=row['source_weight']*(1.-ss['pupil_fraction'])
            else:
                for row in modes:
                    z=evaluate_b_mode(xp,wave,row,case['kind'],dx,cfg['receiver'])
                    sample+=row['source_weight']*z['sample'];reference+=row['source_weight']*z['reference']
                    weighted_pupil+=row['source_weight']*(1.-z['pupil_power']/z['input_power'])
            if not bool(xp.all(xp.isfinite(sample))) or not bool(xp.all(xp.isfinite(reference))) or bool(xp.any(sample<0)) or bool(xp.any(reference<=0)):
                raise ValueError(f'P2 raw power gate failed: {wave}:{case["id"]}')
            folder=out/'p2_nodes'/f'w{wave:06.3f}';folder.mkdir(parents=True,exist_ok=True)
            fn=folder/f'{case["id"]}.npz';meta_fn=fn.with_suffix('.json')
            if fn.exists() or meta_fn.exists():raise FileExistsError(f'Unidentified partial P2 artifact; preserve and stop: {fn}')
            payload={'task_id':TASK,'wave_nm':wave,'case':case,'source_order':5,'native_field_sha256':all_nodes[wave]['sha256'],
                     'native_metadata_sha256':all_nodes[wave]['metadata_sha256'],'receiver_config_sha256':sha(root/'receiver_config.json')}
            tmp=folder/f'{case["id"]}.partial.npz'
            np.savez_compressed(tmp,sample_raw=xp.asnumpy(sample),reference_raw=xp.asnumpy(reference),ratio_raw=xp.asnumpy(sample/reference),pupil_loss=xp.asnumpy(weighted_pupil))
            tmp.replace(fn)
            state(meta_fn,{**payload,'array_sha256':sha(fn),'finite':True})
            done.add(f'{wave:.3f}:{case["id"]}');state(progress,{'task_id':TASK,'device':device,'completed_case_nodes':sorted(done),'case_count':len(done),
                'last':f'{wave:.3f}:{case["id"]}','elapsed_seconds':time.monotonic()-started})
            print(json.dumps({'stage':'P2_case_complete','wave_nm':wave,'case_id':case['id'],'elapsed_seconds':time.monotonic()-started},flush=True))
    state(out/'continuation.json',{'task_id':TASK,'status':'P2_anchors_complete','completed_case_nodes':sorted(done),'elapsed_seconds':time.monotonic()-started})
    return 0

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--run-dir',type=Path,required=True);ap.add_argument('--block-dir',type=Path,required=True);ap.add_argument('--stage',choices=['p1','p2'],required=True);ap.add_argument('--soft-budget',type=int,default=3300);a=ap.parse_args()
    started=time.monotonic();root=a.root.resolve();out=a.run_dir.resolve()/'output';out.mkdir(parents=True,exist_ok=True)
    try:
        receiver_cfg=json.loads((root/'receiver_config.json').read_text(encoding='utf-8'))
        cfg=json.loads((root/'code/config.json').read_text(encoding='utf-8'))
        cfg['receiver']=receiver_cfg['receiver']
        cfg['roi_centers_object_m']=receiver_cfg['roi_centers_object_m']
        cfg['roi_diameter_object_m']=receiver_cfg['roi_diameter_object_m']
        native=json.loads((root/'data/native_input_manifest.json').read_text(encoding='utf-8'))
        native.update({'remote_readonly_path':'/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data'})
        if a.stage=='p1':
            result=run_p1(root,out,native,cfg);state(out/'p1_continuation.json',{'task_id':TASK,'status':'complete','result':'p1_control_report.json','elapsed_seconds':time.monotonic()-started})
            print(json.dumps({'stage':'P1_complete','elapsed_seconds':time.monotonic()-started,'report':result},default=float),flush=True)
        else:
            if not (out/'p1_control_report.json').is_file():raise RuntimeError('P1 controls must pass before P2')
            rc=run_p2(root,out,native,cfg,a.soft_budget,started);return rc
        return 0
    except Exception as e:
        state(out/'failure.json',{'task_id':TASK,'stage':a.stage,'exception':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()})
        raise
if __name__=='__main__':raise SystemExit(main())
