"""Check returning spherical-mirror ray segments against FTS finite planes."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'layout_collision_audit_01';O.mkdir(parents=True,exist_ok=False)
g=json.loads((R/'unified_geometry_01/geometry.json').read_text(encoding='utf8'));s=np.sqrt(.5);n=np.array([-s,0,s]);back=3*n;cf=np.array([100.,0,0]);cb=cf-3*n
planes=[('BS_front',np.zeros(3),n,25.),('BS_rear',back,n,25.),('comp_front',cf,n,25.),('comp_rear',cb,n,25.),('fixed_mirror',np.array([200.,0,0]),np.array([1.,0,0]),50.),('scan_mirror',np.array([0.,0,200.]),np.array([0.,0,1.]),50.)]
def tofts(p):return np.column_stack((-100.-p[:,2],p[:,1],p[:,0]+.9575412395817))
rows=[]
for r in g['results']:
 start=tofts(np.array(r['mirror_xyz_mm']));end=tofts(np.array(r['image_xyz_mm']));delta=end-start
 for name,origin,normal,radius in planes:
  den=delta@normal;t=((origin-start)@normal)/den;pos=start+t[:,None]*delta;rel=pos-origin;dist=np.linalg.norm(rel-(rel@normal)[:,None]*normal,axis=1);hits=(t>0)&(t<1)&(dist<radius)
  rows.append({'wavelength_nm':r['wavelength_nm'],'arm':r['arm'],'surface':name,'ray_hits':int(np.count_nonzero(hits)),'min_plane_radial_mm':float(np.min(dist[(t>0)&(t<1)])) if np.any((t>0)&(t<1)) else None,'clear_radius_mm':radius})
report={'scope':'Only previously sampled 25 main rays/node; 50mm splitter/compensator, 100mm mirrors and returning relay segments. Collision counts not full beam, mount or ghost clearance. Plate and fiber mount not included.','rows':rows,'max_hits':max(x['ray_hits'] for x in rows),'records_with_hits':sum(x['ray_hits']>0 for x in rows)}
(O/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2));print(json.dumps([x for x in rows if x['wavelength_nm'] in (200.,400.,600.) and x['arm']=='reflected' and x['ray_hits']],indent=2))
