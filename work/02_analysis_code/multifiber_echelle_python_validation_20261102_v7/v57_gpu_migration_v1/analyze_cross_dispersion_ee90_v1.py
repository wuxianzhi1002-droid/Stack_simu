from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha256(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest().upper()

def cdf(x,a,b):
    t=np.asarray(x,dtype=np.float64)+(a+b)/2
    if min(a,b)<1e-12: return np.clip(t/max(a,b),0.,1.)
    pos=lambda z:np.maximum(z,0.)**2
    return np.clip((pos(t)-pos(t-a)-pos(t-b)+pos(t-a-b))/(2*a*b),0.,1.)

def nodes_done(d):
    n=d.get('n_completed')
    if n is not None:return int(n)
    v=d.get('completed_nodes',-1)
    return len(v) if isinstance(v,list) else int(v)

def load_map(path,mode,offset):
    path=Path(path); d=json.loads(path.read_text(encoding='utf-8')); m=d['metadata']
    img=np.asarray(d['weighted_fullcore_pixel_map'],dtype=np.float64)
    if img.ndim!=2 or not np.all(np.isfinite(img)) or np.any(img<0):raise ValueError(f'invalid pixel map: {path}')
    nd=nodes_done(d)
    if nd!=37:raise ValueError(f'incomplete full-core map ({nd}/37): {path}')
    pitch=float(m['pixel_pitch_um'])
    if abs(pitch-9)>1e-12:raise ValueError(f'expected 9 um pixel pitch, got {pitch}')
    dh=np.asarray(m['dispersion_vector_local'],float);dh/=np.linalg.norm(dh);nh=np.array([-dh[1],dh[0]])
    h,w=img.shape; cx=(w-1)/2;cy=(h-1)/2
    if mode=='calibrated_offset':cx-=offset[0]/pitch;cy-=offset[1]/pitch
    yy,xx=np.mgrid[:h,:w]; cross=(xx-cx)*pitch*nh[0]+(yy-cy)*pitch*nh[1]
    a=pitch*abs(nh[0]);b=pitch*abs(nh[1]); total=float(img.sum())
    if total<=0:raise ValueError(f'zero power: {path}')
    def capture(r):
        f=cdf(r-cross,a,b)-cdf(-r-cross,a,b)
        return float(np.sum(img*np.clip(f,0.,1.)))
    lo=0.;hi=float(np.max(np.abs(cross))+pitch)
    for _ in range(60):
        mid=(lo+hi)/2
        if capture(mid)>=.9*total:hi=mid
        else:lo=mid
    r=(lo+hi)/2;fraction=float(capture(r)/total)
    dist=np.abs(cross).ravel();order=np.argsort(dist);cum=np.cumsum(img.ravel()[order]);k=int(np.searchsorted(cum,.9*total));rb=float(dist[order[min(k,len(order)-1)]]+pitch/2)
    edge=np.zeros_like(img,dtype=bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True
    return {'input':str(path),'sha256':sha256(path),'fiber':m.get('fiber'),'wavelength_nm':m.get('wavelength_nm'),'order':m.get('order'),'map_shape':list(img.shape),'completed_nodes':nd,'pixel_pitch_um':pitch,'dispersion_vector_local':dh.tolist(),'cross_normal_local':nh.tolist(),'centerline_mode':mode,'centerline_source':'approximate ROI center (not calibrated PCHIP)' if mode=='pilot_roi_center' else 'explicit calibrated center offset relative to ROI center','roi_pixel_power_sum':total,'roi_edge_perimeter_power_fraction':float(img[edge].sum()/total),'W90_uniform_pixel_area_overlap_um':2*r,'EE_at_reported_W90':fraction,'W90_pixel_center_inclusion_um':2*rb,'area_model':'uniform power within each 9um square pixel; exact geometric area fraction within symmetric strip'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--inputs',nargs='+',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--centerline-mode',choices=['pilot_roi_center','calibrated_offset'],required=True);ap.add_argument('--center-xy-um',nargs=2,type=float);ap.add_argument('--reference',type=Path)
    z=ap.parse_args()
    if z.centerline_mode=='calibrated_offset' and z.center_xy_um is None:ap.error('calibrated_offset requires --center-xy-um X Y')
    if z.centerline_mode=='pilot_roi_center' and z.center_xy_um is not None:ap.error('do not pass calibrated offset in pilot mode')
    off=tuple(z.center_xy_um) if z.center_xy_um else None
    rows=[load_map(p,z.centerline_mode,off) for p in z.inputs]
    keys={(r['fiber'],r['wavelength_nm'],r['order']) for r in rows}
    if len(keys)!=1:raise ValueError(f'input branch mismatch: {keys}')
    ref=load_map(z.reference,z.centerline_mode,off) if z.reference else None
    if ref:
        for r in rows:r['fraction_of_reference_roi_power']=r['roi_pixel_power_sum']/ref['roi_pixel_power_sum']
    result={'schema':'cross-dispersion-ee90-pilot-v1','branch_key':{'fiber':rows[0]['fiber'],'order':rows[0]['order']},'method':'smallest symmetric cross-dispersion strip capturing 90% of each ROI pixel-map power; square-pixel fractional area integration; no renormalization across ROIs','results':rows,'reference_roi':ref,'freeze_status':'NOT FROZEN: single anchor only; approximate ROI centerline in this run; ROI may truncate power; full calibration schedule and holdout validation remain required','future_branch_rule':'W_branch=max_i(W90_i) across calibration responses for this fiber/order only; holdout responses must not tune W','limitations':['p601 GPU output unavailable locally, so no p601-vs-p401 ROI convergence comparison','reported captured fractions compare against a finite reference ROI and are not total detector coverage','pixel-uniform subpixel assumption and missing calibrated PCHIP centerline remain method uncertainties']}
    z.output.parent.mkdir(parents=True,exist_ok=True);z.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(z.output),'sha256':sha256(z.output),'branch':result['branch_key'],'rows':[{'shape':r['map_shape'],'W90_um':r['W90_uniform_pixel_area_overlap_um'],'EE90':r['EE_at_reported_W90'],'edge_fraction':r['roi_edge_perimeter_power_fraction'],'fraction_of_reference_roi_power':r.get('fraction_of_reference_roi_power')} for r in rows]},ensure_ascii=False))
if __name__=='__main__':main()