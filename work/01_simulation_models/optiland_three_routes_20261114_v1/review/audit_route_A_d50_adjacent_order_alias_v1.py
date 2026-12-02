from pathlib import Path
import json,hashlib
import numpy as np
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');R=B/'route_A/executor';seen={};out={'scope':'Density50 q+1 selected orders44/45 exact same CCD pixel positive-ray A1 witnesses; no continuous extrema or crosstalk amplitude claim.','inputs':[],'witnesses':[]}
for m in (44,45):
 for k in range(17):
  p=R/'raw'/f'routeA_formal_v6_d50_q+1_m{m:03d}_wl{k:02d}.npz';z=np.load(p);out['inputs'].append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()});wg=z['weight_by_surface'][:,-1];uv=z['ccd_uv_mm'];wl=float(z['wavelength_nm']);active=z['ccd_active']&(wg>0);ids=np.flatnonzero(active);pix=z['pixel_index'];fid=z['fiber_id']
  for i in ids:
   if m==45 and len(out['witnesses'])>=12:break
   key=tuple(map(int,pix[i]));rec={'file':p.name,'order':m,'wavelength_nm':wl,'fiber':int(fid[i]),'ray_index':int(i),'uv_mm':uv[i].tolist(),'weight':float(wg[i])}
   if m==44:
    if key not in seen:seen[key]=rec
   elif key in seen and len(out['witnesses'])<12:
    a=seen[key];out['witnesses'].append({'pixel':key,'a':a,'b':rec,'point_distance_mm':float(np.linalg.norm(np.array(a['uv_mm'])-uv[i]))})
out['witness_count']=len(out['witnesses']);out['limitation']='A1 requires separation of all cross-order/fiber envelopes. One common positive-ray pixel refutes that geometric gate for this candidate. Sampling cannot certify global clearance when no witness is found; this does not measure physical cross-order efficiency or recovered-spectrum contamination.'
(B/'review/route_A_d50_adjacent_order_alias_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'selected_raw_count':len(out['inputs']),'witness_count':out['witness_count'],'first':out['witnesses'][:1]},ensure_ascii=False,indent=2))
