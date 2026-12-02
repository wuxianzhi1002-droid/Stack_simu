"""GPU orchestration around exact frozen corrected-OAP physical callbacks."""
import copy,json,time
from pathlib import Path
import numpy as np
from settings import VERSION,BASE_REMOTE,sha
from cloud_runtime import initialize,Detector
from model import evaluate,center_carrier

BASE=Path(BASE_REMOTE);DATA=BASE/'data';RELEASE=Path(__file__).resolve().parent.parent
def inputs():return json.loads((RELEASE/'code/inputs.json').read_text(encoding='utf-8'))
def config(p):
    md=inputs();assert sha(BASE/'code/config.json')==md['base_config_sha256']
    cfg=json.loads((BASE/'code/config.json').read_text(encoding='utf-8'))
    cfg['case']={'gap_um':p['gap_um'],'beta_x_deg':p['beta_x_deg'],'beta_y_deg':p['beta_y_deg'],
                 'film_nm':[p[k] for k in ('hsq_nm','pss_nm','soc_nm','tio2_nm')]}
    return cfg
def field(w):
    row=next(r for r in inputs()['records'] if r['wavelength_nm']==w)
    assert sha(DATA/row['metadata'])==row['metadata_sha256'] and sha(DATA/row['file'])==row['sha256']
    md=json.loads((DATA/row['metadata']).read_text(encoding='utf-8'))
    assert md['actual_API_position_error_mm']<1e-9 and md['actual_API_carrier_error']<1e-11
    with np.load(DATA/row['file'],allow_pickle=False) as z:a=z['envelope'].copy()
    assert a.shape==(2,2,512,512) and a.dtype==np.complex128 and np.isfinite(a).all()
    return row,md,a

def detector(xp,p):
    assert sha(DATA/'instrument.npz')==inputs()['instrument_sha256']
    d=Detector(xp,DATA);axis=xp.asnumpy(d.axis);mask=np.flatnonzero((axis>=p['start_nm']-1e-9)&(axis<=p['stop_nm']+1e-9))
    left=xp.asnumpy(d.left)[mask];radius=int(d.meta['truncate_sigma']*d.meta['sigma_nm']/d.meta['internal_step_nm']+.5)
    lo=max(0,int(left.min())-radius-2);hi=min(len(d.internal),int(left.max())+radius+4)
    if len(mask)==len(axis):lo=0;hi=len(d.internal)
    d.axis=d.axis[mask];d.internal=d.internal[lo:hi];d.weight=d.weight[lo:hi];d.left=d.left[mask]-lo;d.alpha=d.alpha[mask]
    with np.load(DATA/'instrument.npz',allow_pickle=False) as z:
        test=xp.asarray(z['synthetic'][...,lo:hi]);expected=xp.asarray(z['synthetic_expected'][...,mask])
    error=float(xp.max(abs(d.meta['exposure_ratio']*d.apply(test)/d.apply(xp.ones_like(test))-expected)))
    assert error<1e-9;d.cropped_closure=error
    return d

def plan(det,cfg):
    base=np.unique(np.r_[np.arange(199.,601.,5.),601.,200.,400.,600.])
    lo,hi=map(float,(det.internal[0],det.internal[-1]))
    if float(det.axis[0])==200. and float(det.axis[-1])==600.:knots=base
    else:
        a=max(0,int(np.searchsorted(base,lo))-2);b=min(len(base),int(np.searchsorted(base,hi,side='right'))+2)
        knots=base[a:b]
        if len(knots)<4:raise ValueError('At least four actual native response knots required')
    holds=[w for w in cfg['native_holdout_nm'] if float(det.axis[0])<=w<=float(det.axis[-1])]
    return knots,holds,sorted(set(knots.tolist()+holds))

def reconstruct(xp,eq,Spline,det,cfg,planes,knots,nodes,order):
    G=np.stack([nodes[(float(w),order)]['gram'] for w in knots]);R=np.stack([nodes[(float(w),order)]['reference'] for w in knots])
    parameters={'gap_um':cfg['case']['gap_um'],'theta_deg':.1,**dict(zip(('hsq_nm','pss_nm','soc_nm','tio2_nm'),cfg['case']['film_nm']))}
    K=xp.asarray(knots);factor=eq.central_factors(K,parameters)
    geometry=Spline(xp,K,xp.asarray(G)/factor[:,None]);reference=Spline(xp,K,xp.asarray(R))
    internal=det.internal;sample=xp.empty((5,len(internal)),dtype=xp.float64);ref=xp.empty_like(sample)
    for begin in range(0,len(internal),1024):
        w=internal[begin:begin+1024];gg=geometry(w)*eq.central_factors(w,parameters)[:,None]
        carrier=center_carrier(w,planes,xp);phi=4*xp.pi*cfg['case']['gap_um']*1000*xp.sqrt(1-xp.sum(carrier*carrier,axis=1))/w
        v=xp.exp(1j*xp.arange(13)[None]*phi[:,None]);sample[:,begin:begin+len(w)]=xp.einsum('ni,nrij,nj->nr',v,gg,v.conj()).real.T
        ref[:,begin:begin+len(w)]=reference(w).real.T
    if not bool(xp.all(xp.isfinite(sample))) or bool(xp.any(sample<0)) or bool(xp.any(ref<=0)):raise ValueError('Invalid dense raw powers')
    ds=det.apply(sample);dr=det.apply(ref);spectra=det.meta['exposure_ratio']*ds/dr
    result={k:xp.asnumpy(v) for k,v in dict(wavelength_nm=det.axis,roi_spectra=spectra,internal_wavelength_nm=internal,
            raw_sample=sample,raw_reference=ref,detected_sample=ds,detected_reference=dr).items()}
    result.update(knots_nm=knots,raw_node_Gram=G,raw_node_reference=R)
    def holdout(w):
        ww=xp.asarray([w]);gg=geometry(ww)*eq.central_factors(ww,parameters)[:,None]
        cc=center_carrier(ww,planes,xp);phi=4*xp.pi*cfg['case']['gap_um']*1000*xp.sqrt(1-xp.sum(cc*cc,axis=1))/ww
        v=xp.exp(1j*xp.arange(13)[None]*phi[:,None]);pred=xp.einsum('ni,nrij,nj->nr',v,gg,v.conj()).real/reference(ww).real
        return float(xp.max(abs(pred[0]-xp.asarray(nodes[(float(w),order)]['ratio']))))
    return result,holdout

def qualify(p,out,notify):
    xp,eq,transform,receiver,Fixed,power,Spline,device=initialize();cfg=config(p);det=detector(xp,p)
    row,md,host=field(400.);control=copy.deepcopy(md);control['source_tables']['3']=[control['source_tables']['3'][-1]]
    import finufft
    from source_bridge import build_equations
    cpu_eq=build_equations(np,finufft,False)
    a=evaluate(cpu_eq,np,finufft,host,control,cfg,3,receiver,Fixed,power)
    b=evaluate(eq,xp,transform,xp.asarray(host),control,cfg,3,receiver,Fixed,power)
    ratio=float(np.max(abs(a['ratio']-xp.asnumpy(b['ratio']))));gram=float(np.max(abs(a['gram']/a['reference'][:,None,None]-xp.asnumpy(b['gram']/b['reference'][:,None,None]))))
    assert max(ratio,gram)<1e-8
    notify('qualification_reference_replay',.2)
    nodes={}
    for f in (BASE/'output/node_cache').glob('*/complete.json'):
        m=json.loads(f.read_text());z=f.parent/m['array_file'];assert sha(z)==m['array_sha256']
        with np.load(z,allow_pickle=False) as d:nodes[(m['inputs']['wave'],m['inputs']['order'])]={k:d[k].copy() for k in d.files}
    knots,holds,waves=plan(det,cfg);old=BASE/'output/fullband_job_stream01/fullband_GH5.npz'
    assert sha(old)==inputs()['baseline_fullband_sha256']
    full,_=reconstruct(xp,eq,Spline,det,cfg,md['planes'],knots,nodes,5)
    with np.load(old) as z:replay=float(np.max(abs(full['roi_spectra']-z['roi_spectra'])))
    assert replay<1e-12
    changed=copy.deepcopy(cfg);changed['case']={'gap_um':99.73,'beta_x_deg':.0023,'beta_y_deg':-.0018,'film_nm':[26.,14.,45.,35.]}
    c=evaluate(eq,xp,transform,xp.asarray(host),md,changed,5,receiver,Fixed,power)
    r0=nodes[(400.,5)]['reference'];referror=float(np.max(abs(xp.asnumpy(c['reference'])-r0)/r0));assert referror<1e-10
    return {'pass':True,'kernel_version':VERSION,'CPU_GPU_ratio_max_abs':ratio,'CPU_GPU_normalized_Gram_max_abs':gram,
            'baseline_fullband_GPU_replay_max_abs':replay,'specimen_independent_reference_relative_error':referror,
            'detector_closure':det.closure,'cropped_detector_closure':det.cropped_closure,'device':device,
            'limits':'Implementation/case-independent reference checks only; not source/field convergence or apparatus accuracy'}

def generate(p,out,notify,cancelled):
    xp,eq,transform,receiver,Fixed,power,Spline,device=initialize();cfg=config(p);det=detector(xp,p)
    knots,holds,waves=plan(det,cfg);total=sum(3 if w in (200.,400.,600.) else 2 for w in waves);done=0;nodes={}
    cache=out/'node_cache';cache.mkdir();rows=[];begin=time.monotonic()
    def tick(_):
        if cancelled():raise InterruptedError('User cancellation; completed arrays retained')
    for w in waves:
        tick(None);row,md,host=field(w);rows.append(row);env=xp.asarray(host)
        for order in ([3,5,7] if w in (200.,400.,600.) else [3,5]):
            start=time.monotonic();r=evaluate(eq,xp,transform,env,md,cfg,order,receiver,Fixed,power,progress=tick)
            values={k:xp.asnumpy(v) if hasattr(v,'get') else v for k,v in r.items()};nodes[(w,order)]=values
            f=cache/f'{w:.6f}_GH{order}.npz';np.savez_compressed(f,**values)
            with f.with_suffix('.json').open('x') as stream:json.dump({'wave':w,'order':order,'array_sha256':sha(f),'input':row,'seconds':time.monotonic()-start},stream,indent=2)
            done+=1;notify('native_node_complete',.05+.85*done/total,wavelength_nm=w,order=order,completed_nodes=done,total_nodes=total)
            del r;xp.get_default_memory_pool().free_all_blocks()
        del env,host
    results={};checks={}
    for order in (3,5):
        full,hold=reconstruct(xp,eq,Spline,det,cfg,md['planes'],knots,nodes,order)
        np.savez_compressed(out/f'fullband_GH{order}.npz',**full);results[order]=full
        values=[{'wavelength_nm':w,'max_abs_R':hold(w)} for w in holds]
        checks[str(order)]={'holdouts':values,'spectral_pass':bool(values) and max(v['max_abs_R'] for v in values)<2e-5}
    difference=float(np.max(abs(results[3]['roi_spectra']-results[5]['roi_spectra'])))
    gh7=[{'wavelength_nm':w,'max_abs_R':float(np.max(abs(nodes[(w,5)]['ratio']-nodes[(w,7)]['ratio'])))} for w in waves if (w,7) in nodes]
    report={'generated':True,'kernel_version':VERSION,'device':device,'parameters':p,'actual_native_waves':len(waves),
            'completed_nodes':done,'source_orders':[3,5],'GH7_anchors':gh7,'GH3_to_GH5_max_abs_R':difference,
            'spectral_checks':checks,'finite_source_convergence_pass':False,'original_field_sampling_pass':False,
            'actual_apparatus_qualified':False,'detector_closure':det.closure,'cropped_detector_closure':det.cropped_closure,
            'full_ILS':True,'internal_step_nm':.002,'input_fields':rows,'native_fields_are_reused_inputs_not_reused_spectra':True,
            'elapsed_seconds':time.monotonic()-begin,'random_noise':False}
    with (out/'report.json').open('x',encoding='utf-8') as stream:json.dump(report,stream,indent=2)
    return report
