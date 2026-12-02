"""Fixed outgoing fold before interferometer; chief-ray geometry only."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'folded_layout_02';O.mkdir(parents=True,exist_ok=False)
g=json.loads((R/'unified_geometry_02/geometry.json').read_text(encoding='utf8'));records=g['results'];ref=next(r for r in records if r['wavelength_nm']==400 and r['arm']=='reflected');m=np.array(ref['mirror_xyz_mm'])[0];im=np.array(ref['image_xyz_mm'])[0];d0=im-m;d0/=np.linalg.norm(d0);fold_z=g['mirror_z_from_p1_mm']-2000.;F=m+(fold_z-m[2])/d0[2]*d0;target=np.array([0.,1.,0.]);normal=d0-target;normal/=np.linalg.norm(normal);image_origin=F+2000*target;ex=np.array([1.,0,0]);ey=np.array([0.,0,-1.]);
def hit(p,d):
 den=d@normal;t=((F-p)@normal)/den
 return p+t[:,None]*d,t
rows=[]
for r in records:
 m=np.array(r['mirror_xyz_mm']);im=np.array(r['image_xyz_mm']);d=im-m;d/=np.linalg.norm(d,axis=1)[:,None];fp,t=hit(m,d);out=d-2*(d@normal)[:,None]*normal;ti=((image_origin-fp)@target)/(out@target);ip=fp+ti[:,None]*out;xy=np.column_stack(((ip-image_origin)@ex,(ip-image_origin)@ey));
 # Ray coming from P1 to primary mirror is tested against fold plane/disk.
 incoming=np.column_stack((np.array(r['p1_xy_mm']),np.zeros(25)));di=np.array(r['p1_direction']);fi,tin=hit(incoming,di);dist=np.linalg.norm(fi-F,axis=1);mirror_dist=np.linalg.norm(m-incoming,axis=1);intercept=(tin>0)&(tin<mirror_dist)&(dist<20.)
 rows.append({'wavelength_nm':r['wavelength_nm'],'arm':r['arm'],'fold_points_mm':fp.tolist(),'fold_directions_out':out.tolist(),'image_xy_mm':xy.tolist(),'fold_beam_max_radius_mm':float(np.max(np.linalg.norm(fp-F,axis=1))),'input_rays_blocked_by_fold':int(intercept.sum()),'incoming_fold_distance_min_mm':float(np.min(dist))})
base=next(r for r in rows if r['wavelength_nm']==400 and r['arm']=='reflected');idx=[0,5,10,15,20];centers=np.array(base['image_xy_mm'])[idx];report={'scope':'Fixed physical plane fold and five nominal angular probes: no coating, finite wave beam, housing, correction plate, other ghosts, or diffraction. Main reflected spherical-mirror ray positions inherited from uncorrected unified_geometry_02.','fold_center_p1_mm':F.tolist(),'fold_normal_p1':normal.tolist(),'fold_radius_mm':20.,'fiber_plane_origin_p1_mm':image_origin.tolist(),'fiber_plane_basis_x':ex.tolist(),'fiber_plane_basis_y':ey.tolist(),'fiber_plane_normal':target.tolist(),'fiber_centers_xy_mm':centers.tolist(),'max_sampled_fold_radius_mm':max(r['fold_beam_max_radius_mm'] for r in rows if 200<=r['wavelength_nm']<=600),'max_blocked_incoming_sampled_rays':max(r['input_rays_blocked_by_fold'] for r in rows if 200<=r['wavelength_nm']<=600),'rows':rows}
(O/'layout.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
