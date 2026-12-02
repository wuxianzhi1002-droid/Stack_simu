from __future__ import annotations
import importlib.util,json,sys,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('native_kernel_v2',OUT/'run_native_kernel_v2.py');k=importlib.util.module_from_spec(sp);sys.modules[sp.name]=k;sp.loader.exec_module(k)
def weighted_metrics(uv,w):
    sw=w.sum();mu=(uv*w[:,None]).sum(0)/sw;d=uv-mu;cov=(d*w[:,None]).T@d/sw
    q=[]
    for ax in range(2):
        o=np.argsort(uv[:,ax]);x=uv[o,ax];cw=np.cumsum(w[o])/sw
        q.append([float(np.interp(t,cw,x)) for t in (.025,.16,.5,.84,.975)])
    return {'weight_sum':float(sw),'centroid_uv_mm':mu.tolist(),'rms_sigma_uv_mm':np.sqrt(np.diag(cov)).tolist(),'covariance_mm2':cov.tolist(),'marginal_quantiles_uv_mm':q}
def main():
    base,inputs,ac=k.load_frozen();ctx=k.model_inputs(base,ac);P,Dp,mat,F,intervals,faces,cam,D=ctx
    cases=[(131,200.29408870795913),(65,400.0),(44,589.4175603932495)];core_lo=k.disk(4,8,.01);pup_lo=k.disk(2,24,12.5);core_hi=k.disk(4,24,.01);pup_hi=k.disk(4,24,12.5);out=[];raws=[];start=time.time();wlo=1/(len(core_lo)*len(pup_lo));whi=1/(len(core_hi)*len(pup_hi))
    for m,wl in cases:
        low=k.trace_one(P,Dp,mat,F,intervals,faces,cam,D,m,wl,core_lo,pup_lo,wlo)
        high=k.trace_one(P,Dp,mat,F,intervals,faces,cam,D,m,wl,core_hi,pup_hi,whi)
        groups=np.repeat(np.arange(1,6),len(core_lo)*len(pup_lo));groups_hi=np.repeat(np.arange(1,6),len(core_hi)*len(pup_hi));cell=[]
        for fi in range(1,6):
            a=(groups==fi)&(low['weight_by_surface'][:,-1]>0)&low['ccd_inside'];b=(groups_hi==fi)&(high['weight_by_surface'][:,-1]>0)&high['ccd_inside'];m0=weighted_metrics(low['ccd_uv_mm'][a],low['weight_by_surface'][a,-1]);m1=weighted_metrics(high['ccd_uv_mm'][b],high['weight_by_surface'][b,-1]);
            m0['fiber_id']=fi;m1['fiber_id']=fi
            cell.append({'fiber_id':fi,'coarse_32x48':m0,'refined_96x96':m1,'centroid_delta_pixels':((np.asarray(m1['centroid_uv_mm'])-np.asarray(m0['centroid_uv_mm']))/(float(D['pixel_um'])/1000)).tolist(),'rms_sigma_relative_change':(np.asarray(m1['rms_sigma_uv_mm'])/np.asarray(m0['rms_sigma_uv_mm'])-1).tolist(),'q95_span_relative_change':((np.asarray(m1['marginal_quantiles_uv_mm'])[:,4]-np.asarray(m1['marginal_quantiles_uv_mm'])[:,0])/(np.asarray(m0['marginal_quantiles_uv_mm'])[:,4]-np.asarray(m0['marginal_quantiles_uv_mm'])[:,0])-1).tolist()})
        summary={'order':m,'wavelength_nm':wl,'coarse_rays':len(low['weight_by_surface']),'refined_rays':len(high['weight_by_surface']),'coarse_early_ccd':int(low['preccd_obstruction'].sum()),'refined_early_ccd':int(high['preccd_obstruction'].sum()),'coarse_prism_return':int(low['return_prism'].sum()),'refined_prism_return':int(high['return_prism'].sum()),'per_fiber':cell}
        out.append(summary);raws.append({'order':m,'wavelength_nm':wl,'low_uv':low['ccd_uv_mm'].astype('f4'),'low_weight':low['weight_by_surface'].astype('f4'),'high_uv':high['ccd_uv_mm'].astype('f4'),'high_weight':high['weight_by_surface'].astype('f4')})
        print(json.dumps({'order':m,'wavelength_nm':wl,'done':True}),flush=True)
    rawpath=OUT/'raw'/'sampling_refinement_96x96_v2.npz';np.savez_compressed(rawpath,**{f'{j}_{k0}':v for j,r in enumerate(raws) for k0,v in r.items()})
    q={'task_id':base['task_id'],'status':'REPRESENTATIVE_SAMPLING_COMPARISON_ONLY','coarse_sampling':'4x8 core area x 2x24 pupil area = 32x48 per fiber/order/wavelength','refined_sampling':'4x24 core area x 4x24 pupil area = 96x96 per fiber/order/wavelength','cases':out,'raw_path':str(rawpath.relative_to(ROOT)).replace('\\','/'),'elapsed_seconds':time.time()-start,'scope':'Three local wavelength/order conditions; no full-band convergence claim.'}
    (OUT/'checkpoints'/'sampling_refinement_96x96_v2.json').write_text(json.dumps(q,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps({'cases':[(x['order'],x['wavelength_nm']) for x in out],'rays':sum(x['coarse_rays']+x['refined_rays'] for x in out),'elapsed':q['elapsed_seconds']},indent=2))
if __name__=='__main__':main()
