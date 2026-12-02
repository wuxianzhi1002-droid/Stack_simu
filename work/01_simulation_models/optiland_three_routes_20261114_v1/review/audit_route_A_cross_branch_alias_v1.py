from pathlib import Path
import hashlib,json
import numpy as np
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');R=B/'route_A/executor';out={'scope':'Finite same-pixel overlap between geometrically traced cross-grating branches. Branch weights are separate geometry trials, not simultaneous diffraction efficiency or absolute cross-talk power.','inputs':[],'witnesses':[]};seen={}
def load(q,m,k):
 p=R/'raw'/f'routeA_formal_v6_d25_q+{q}_m{m:03d}_wl{k:02d}.npz';z=np.load(p);d={x:z[x] for x in ('ccd_active','weight_by_surface','pixel_index','fiber_id','ccd_uv_mm','wavelength_nm')};out['inputs'].append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()});return p.name,d
def record(name,d,i,q,m):return {'file':name,'cross_order':q,'echelle_order':m,'wavelength_nm':float(d['wavelength_nm']),'fiber':int(d['fiber_id'][i]),'ray_index':int(i),'uv_mm':d['ccd_uv_mm'][i].tolist(),'geometry_weight':float(d['weight_by_surface'][i,-1])}
conds=[(m,k) for m in (44,45,65,87,131) for k in (0,4,8,12,16)]
for m,k in conds:
 name,d=load(1,m,k);live=d['ccd_active']&(d['weight_by_surface'][:,-1]>0)
 for i in np.flatnonzero(live):
  key=tuple(map(int,d['pixel_index'][i]));
  if key not in seen:seen[key]=record(name,d,i,1,m)
for q in (0,2):
 count=0
 for m,k in conds:
  name,d=load(q,m,k);live=d['ccd_active']&(d['weight_by_surface'][:,-1]>0)
  for i in np.flatnonzero(live):
   if count>=12:break
   key=tuple(map(int,d['pixel_index'][i]))
   if key in seen:
    a=seen[key];b=record(name,d,i,q,m);out['witnesses'].append({'pixel':key,'desired_q1':a,'other_branch':b,'point_distance_mm':float(np.linalg.norm(np.array(a['uv_mm'])-d['ccd_uv_mm'][i]))});count+=1
out['retained_witness_count_by_branch']={str(q):sum(r['other_branch']['cross_order']==q for r in out['witnesses']) for q in (0,2)};out['limitation']='At most12 witnesses per branch retained; not all collisions. Coating/groove efficiency must be supplied to estimate actual contamination. No witness would not prove spectral-order isolation. Other wavelengths/orders still require systematic full-grid comparison.'
(B/'review/route_A_cross_branch_alias_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'raw_count':len(out['inputs']),'witness_count':out['retained_witness_count_by_branch'],'first_by_branch':{str(q):next((x for x in out['witnesses'] if x['other_branch']['cross_order']==q),None) for q in (0,2)}},ensure_ascii=False,indent=2))
