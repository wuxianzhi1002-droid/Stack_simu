from pathlib import Path
import json,numpy as np
R=Path(__file__).resolve().parent;j=json.loads((R/'physical_prism_preflight_v1.json').read_text());out=[]
for kind in j['configurations']:
 cfg=j['configurations'][kind];D=cfg['camera']['detector'];u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);n=np.array(D['normal_design']);c=np.array(D['center_design_mm']);final=[];incoming=[]
 for row in j['rows']:
  if row['kind']!=kind:continue
  z=np.load(R/row['raw']);p=z['positions_design_mm'];d=z['directions_design'];a=z['alive'];last_prism=1+len(cfg['faces']);seg=last_prism;den=d[:,seg]@n;tt=np.divide((c-p[:,seg])@n,den,out=np.full(len(a),np.inf),where=abs(den)>1e-12);length=np.sum((p[:,seg+1]-p[:,seg])*d[:,seg],axis=1);xy=p[:,seg]+tt[:,None]*d[:,seg]-c;ok=a[:,seg]&(tt>0)&(tt<length);incoming.append(np.column_stack([xy[ok]@u,xy[ok]@v]));final.append(z['ccd_uv_mm'][a[:,-1]])
 pts=np.concatenate(final);inc=np.concatenate(incoming);lo=pts.min(0);hi=pts.max(0);center=(hi+lo)/2;extent=hi-lo;nx=2048;ny=int(np.ceil((extent[1]+.4)/.0135/64)*64);half=np.array([nx,ny])*.0135/2;blocked=np.all(abs(inc-center)<half,axis=1);covered=np.all(abs(pts-center)<half,axis=1)
 out.append({'kind':kind,'representative_final_bbox_mm':[lo.tolist(),hi.tolist()],'minimal_sample_span_mm':extent.tolist(),'candidate_pixels':[nx,ny],'candidate_center_shift_in_old_CCD_uv_mm':center.tolist(),'actual_center_design_mm':(c+center[0]*u+center[1]*v).tolist(),'all_surviving_samples_covered':bool(covered.all()),'sampled_earlier_CCD_intersections':int(blocked.sum()),'incoming_hits_minmax_uv_mm':[inc.min(0).tolist(),inc.max(0).tolist()],'warning':'Only surviving representative-order rays. Does not recover prism/OAP losses or inter-fiber overlap; suggested rectangular plane footprint not built/retraced natively yet.'})
x={'task_id':j['task_id'],'scope':'Detector-layout suggestion from independent physical preflight; rectangular crop/recenter within same plane, no new optical propagation','rows':out};(R/'detector_layout_screen.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps(x,indent=2))
