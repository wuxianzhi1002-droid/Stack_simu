from pathlib import Path
import json,hashlib
import numpy as np
from scipy.spatial import cKDTree
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');R=B/'route_A/executor';out={'scope':'Finite positive-ray A2 proximity witnesses for selected q+1 conditions, not a continuous envelope clearance certificate. No new native trace.','threshold_mm':.027,'conditions':[]}
for m in (44,65,87,131):
 p=R/'raw'/f'routeA_formal_v6_d25_q+1_m{m:03d}_wl08.npz';z=np.load(p);uv=z['ccd_uv_mm'];wg=z['weight_by_surface'][:,-1];active=z['ccd_active']&(wg>0);fid=z['fiber_id'];rows=[]
 for a in range(1,6):
  for b in range(a+1,6):
   ia=np.flatnonzero(active&(fid==a));ib=np.flatnonzero(active&(fid==b))
   if not len(ia) or not len(ib):continue
   ds,js=cKDTree(uv[ib]).query(uv[ia]);k=int(np.argmin(ds));i=int(ia[k]);j=int(ib[js[k]])
   rows.append({'fibers':[a,b],'sampled_min_positive_ray_distance_mm':float(ds[k]),'ray_index_pair':[i,j],'ccd_uv_pair_mm':[uv[i].tolist(),uv[j].tolist()],'positive_weight_pair':[float(wg[i]),float(wg[j])],'below_27um_witness':bool(ds[k]<.027)})
 out['conditions'].append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'order':m,'wavelength_nm':float(z['wavelength_nm']),'pairs':rows})
out['witness_count']=sum(x['below_27um_witness'] for r in out['conditions'] for x in r['pairs']);out['limitation']='A distance below threshold is a finite point witness against complete geometric clearance; larger sampled distance does not prove complete-envelope clearance, full-band pass, PSF or no crosstalk.'
(B/'review/route_A_selected_fiber_clearance_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'witness_count':out['witness_count'],'minimum_selected_mm':min(x['sampled_min_positive_ray_distance_mm'] for r in out['conditions'] for x in r['pairs'])}))
