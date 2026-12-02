"""Restore full raw spectra then apply unchanged source/QE/ILS to both powers.

All dense optical reconstruction, ILS and sampling execute on the allocated GPU.
CPU only reads cached arrays/metadata and serializes scientific results.
"""
from pathlib import Path
import argparse,hashlib,json,os
import numpy as np
from cloud_runtime import initialize,Detector,sha,save
from model import center_carrier

def node(folder,row,order,fingerprint,configsha):
    exact={'wave':row['wavelength_nm'],'order':order,'field_sha256':row['sha256'],'metadata_sha256':row['metadata_sha256'],
           'config_sha256':configsha,'code_fingerprint':fingerprint}
    key=hashlib.sha256(json.dumps(exact,sort_keys=True).encode()).hexdigest();root=folder/'node_cache'/key
    if not (root/'complete.json').exists():return None
    meta=json.loads((root/'complete.json').read_text());file=root/meta['array_file']
    if meta['inputs']!=exact or sha(file)!=meta['array_sha256']:raise ValueError('Cache hash mismatch')
    with np.load(file,allow_pickle=False) as d:return {k:d[k].copy() for k in d.files}

def main(data,inputs,out):
    xp,eq,transform,receiver,FixedReceiver,power,Spline,status=initialize();detector=Detector(xp,data)
    code=Path(__file__).parent;config=json.loads((code/'config.json').read_text());plan=json.loads((code/'initial_plan.json').read_text())
    rows=json.loads(inputs.read_text())['records'];fingerprint=sha(code.parent/'frozen_forward_manifest/code.sha256');configsha=sha(code/'config.json')
    support=plan['support_nm'];knots=np.unique(np.r_[np.arange(*support,plan['response_step_nm']),support[1],plan['anchors_nm']])
    recordmap={r['wavelength_nm']:r for r in rows}
    if not set(knots).issubset(recordmap):raise ValueError('Full support missing from input manifest')
    planes=json.loads((data/rows[0]['metadata']).read_text())['planes']
    parameters={'gap_um':config['case']['gap_um'],'theta_deg':.1,
                **dict(zip(['hsq_nm','pss_nm','soc_nm','tio2_nm'],config['case']['film_nm']))}
    stage=out/f'fullband_job_{os.environ["CLOUD_RUN_ID"]}';stage.mkdir(exist_ok=False)
    results={};checks={};raws={}
    for order in (3,5,7,9):
        loaded={w:node(out,r,order,fingerprint,configsha) for w,r in recordmap.items()}
        if any(loaded[w] is None for w in knots):
            checks[str(order)]={'full_nodes_complete':False};continue
        G=np.stack([loaded[w]['gram'] for w in knots]);R=np.stack([loaded[w]['reference'] for w in knots])
        K=xp.asarray(knots);factor=eq.central_factors(K,parameters)
        geometry=Spline(xp,K,xp.asarray(G)/factor[:,None]);reference=Spline(xp,K,xp.asarray(R,dtype=xp.float64))
        internal=detector.internal;sample=xp.empty((5,len(internal)),dtype=xp.float64);ref=xp.empty_like(sample)
        for begin in range(0,len(internal),1024):
            w=internal[begin:begin+1024];gg=geometry(w)*eq.central_factors(w,parameters)[:,None]
            carrier=center_carrier(w,planes,xp);phi=4*xp.pi*(config['case']['gap_um']*1000)*xp.sqrt(1-xp.sum(carrier*carrier,axis=1))/w
            v=xp.exp(1j*xp.arange(13)[None]*phi[:,None]);sample[:,begin:begin+len(w)]=xp.einsum('ni,nrij,nj->nr',v,gg,v.conj()).real.T
            ref[:,begin:begin+len(w)]=reference(w).real.T
        if not bool(xp.all(xp.isfinite(sample))) or bool(xp.any(sample<0)) or bool(xp.any(ref<=0)):raise ValueError('Dense raw powers not finite/passive')
        detected_sample=detector.apply(sample);detected_reference=detector.apply(ref)
        spectra=detector.meta['exposure_ratio']*detected_sample/detected_reference
        holds=[]
        for w in config['native_holdout_nm']:
            actual=loaded.get(w)
            if actual is None:raise ValueError('Independent holdout missing')
            ww=xp.asarray([w]);gg=geometry(ww)*eq.central_factors(ww,parameters)[:,None]
            cc=center_carrier(ww,planes,xp);phi=4*xp.pi*config['case']['gap_um']*1000*xp.sqrt(1-xp.sum(cc*cc,axis=1))/ww
            v=xp.exp(1j*xp.arange(13)[None]*phi[:,None]);prediction=xp.einsum('ni,nrij,nj->nr',v,gg,v.conj()).real/reference(ww).real
            error=float(xp.max(xp.abs(prediction[0]-xp.asarray(actual['ratio']))));holds.append({'wavelength_nm':w,'max_abs_R':error})
        host=xp.asnumpy(spectra);results[order]=host
        np.savez_compressed(stage/f'fullband_GH{order}.npz',wavelength_nm=xp.asnumpy(detector.axis),roi_spectra=host,
                internal_wavelength_nm=xp.asnumpy(internal),raw_sample=xp.asnumpy(sample),raw_reference=xp.asnumpy(ref),
                detected_sample=xp.asnumpy(detected_sample),detected_reference=xp.asnumpy(detected_reference),
                knots_nm=knots,raw_node_Gram=G,raw_node_reference=R)
        checks[str(order)]={'full_nodes_complete':True,'holdouts':holds,'holdout_max_abs_R':max(h['max_abs_R'] for h in holds),
                           'spectral_pass':max(h['max_abs_R'] for h in holds)<config['gates']['ratio_max_abs'],'shape':list(host.shape)}
        del G,R,geometry,reference,sample,ref,detected_sample,detected_reference,spectra;xp.get_default_memory_pool().free_all_blocks()
    if 5 not in results:raise ValueError('Nominal GH5 full spectrum not complete')
    quadrature={}
    for a,b in ((3,5),(5,7),(7,9)):
        if a in results and b in results:quadrature[f'{a}_to_{b}']={'max_abs_R':float(np.max(abs(results[a]-results[b]))),
              'pass':bool(np.max(abs(results[a]-results[b]))<config['gates']['ratio_max_abs']),'full_band':True}
        else:
            samples=[]
            for w in (200.,400.,600.):
                u=node(out,recordmap[w],a,fingerprint,configsha);v=node(out,recordmap[w],b,fingerprint,configsha)
                if u is not None and v is not None:samples.append({'w':w,'max_abs_R':float(np.max(abs(u['ratio']-v['ratio'])))})
            quadrature[f'{a}_to_{b}']={'samples':samples,'full_band':False,'pass':False}
    selected=max(results);axis=xp.asnumpy(detector.axis);np.savetxt(stage/'spectrum.csv',np.column_stack((axis,results[selected].T)),delimiter=',',header='wavelength_nm,C,X-,X+,Y-,Y+',comments='')
    report={'device':status,'generated':True,'selected_order':selected,'spectral_checks':checks,'quadrature':quadrature,
            'detector_closure':detector.closure,'source_assumptions':config['source'],'approximations':config['approximations'],
            'output_shape':[5,len(axis)],'random_noise':False,'actual_apparatus_qualified':False,'full_ILS':True,
            'fullband_reference_generated':True,'finite_source_convergence_pass':quadrature.get('7_to_9',{}).get('full_band',False) and quadrature['7_to_9'].get('pass',False)}
    save(stage/'fullband_report.json',report);print(json.dumps(report),flush=True)
    return 0
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();raise SystemExit(main(a.data,a.inputs,a.output))
