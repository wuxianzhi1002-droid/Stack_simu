from pathlib import Path
import json,numpy as np
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';E=T/'mother/executor';O=T/'review';rep=json.loads((O/'full_native_population_audit_v1.json').read_text());rows=json.loads((O/'full_native_power_rows_audit_v1.json').read_text());detail=[]
for w in rep['witnesses']:
 sides=[]
 for side in [1,2]:
  order=w.get(f'order{side}',w.get('order'));fiber=w[f'fiber{side}'];wl=w[f'lambda{side}_nm'];rr=[r for r in rows if r['order']==order];li=min(range(17),key=lambda i:abs(rr[i]['lambda_nm']-wl));p=E/f'raw/baseline_m{order:03d}_wl{li:02d}_v1.npz'
  with np.load(p,allow_pickle=False) as z:
   sel=(z['fiber_id']==fiber)&(z['weight_by_surface'][:,-1]>0)&np.all(z['pixel_index']==w['pixel_xy'],axis=1);idx=np.where(sel)[0];assert len(idx)>0
   sides.append({'path':p.relative_to(R).as_posix(),'indices':idx,'uv':z['ccd_uv_mm'][idx],'cores':z['core_id'][idx],'pupils':z['mirror_id'][idx],'weights':z['weight_by_surface'][idx,-1]})
 a,b=sides;dd=np.linalg.norm(a['uv'][:,None,:]-b['uv'][None,:,:],axis=-1);i,j=np.unravel_index(np.argmin(dd),dd.shape);pair=[]
 for obj,ii in [(a,i),(b,j)]:pair.append({'file':obj['path'],'ray_index':int(obj['indices'][ii]),'core_id':int(obj['cores'][ii]),'pupil_id':int(obj['pupils'][ii]),'uv_mm':obj['uv'][ii].tolist(),'weight_full_source':float(obj['weights'][ii])})
 detail.append({'type':w['type'],'pixel_xy':w['pixel_xy'],'center_ray_points_distance_mm':float(dd[i,j]),'signed_uv_difference_mm':(a['uv'][i]-b['uv'][j]).tolist(),'source_ray_pair':pair,'interpretation':'Two positive-weight rays from different spectral labels fall in the same physical detector pixel; finite-sample witness, not a continuous geometric minimum or power crosstalk estimate.'})
(O/'pixel_overlap_witness_details_v1.json').write_text(json.dumps(detail,indent=2),encoding='utf8');print(json.dumps(detail))
