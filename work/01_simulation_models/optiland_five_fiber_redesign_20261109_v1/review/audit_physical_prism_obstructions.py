from pathlib import Path
import json,sys
import numpy as np
R=Path(__file__).resolve().parent;ROOT=R.parents[3]
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1'));import run_stage1 as s
j=json.loads((R/'physical_prism_preflight_v1.json').read_text());P,Dp,mat,mapping,iv=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);out=[]
for row in j['rows']:
 z=np.load(R/row['raw']);p=z['positions_design_mm'];d=z['directions_design'];alive=z['alive'];cfg=j['configurations'][row['kind']];D=cfg['camera']['detector'];ns=p.shape[1];planes=[]
 for idx,q in enumerate(cfg['faces'],2):
  h=np.array(q['normal']);u,v,_,_=s.cm.upstream.face_frame(h,F['main'],F['H']);planes.append((idx,np.array(q['center_mm']),h,u,v,25.,20.,'prism_face'))
 planes.append((ns-1,np.array(D['center_design_mm']),np.array(D['normal_design']),np.array(D['main_axis_design']),np.array(D['cross_axis_design']),D['active_side_mm']/2,D['active_side_mm']/2,'CCD_4096'))
 pairs=[];allhits=np.zeros(len(p),bool)
 for seg in range(ns-1):
  length=np.sum((p[:,seg+1]-p[:,seg])*d[:,seg],axis=1)
  for idx,c,h,u,v,hx,hy,label in planes:
   if idx in [seg,seg+1]:continue
   den=d[:,seg]@h;t=np.divide((c-p[:,seg])@h,den,out=np.full(len(p),np.inf),where=abs(den)>1e-12);hit=p[:,seg]+t[:,None]*d[:,seg];xy=hit-c;flag=alive[:,seg]&(t>1e-6)&(t<length-1e-6)&(abs(xy@u)<=hx)&(abs(xy@v)<=hy)
   if np.any(flag):pairs.append({'segment_from':seg,'to':seg+1,'unexpected_face':idx,'label':label,'count':int(flag.sum()),'fraction_of_input':float(flag.mean())});allhits|=flag
 out.append({'kind':row['kind'],'order':row['order'],'any_unexpected_plane_ray_count':int(allhits.sum()),'events':pairs})
x={'task_id':j['task_id'],'scope':'Geometric line-segment intersections with finite prism apertures and physical CCD plane outside intended sequence; indicates native sequential model omits an earlier encounter, not an already re-solved nonsequential path. Curved mirror/sidewalls/mounts not tested.','rows':out};(R/'physical_prism_preflight_obstructions.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps({'rows_with_events':[q for q in out if q['events']]},indent=2))
