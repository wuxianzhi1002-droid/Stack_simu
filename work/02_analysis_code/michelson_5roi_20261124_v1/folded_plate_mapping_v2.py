"""All saved wavelength 5-point/5-direction geometric mapping after fixed fold+plate."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'folded_plate_mapping_02';O.mkdir(parents=True,exist_ok=False)
g=json.loads((R/'folded_layout_02/layout.json').read_text(encoding='utf8'));s=json.loads((R/'folded_plate_search_02/search.json').read_text(encoding='utf8'));origin=np.array(g['fold_center_p1_mm']);B=np.column_stack([g['fiber_plane_basis_x'],g['fiber_plane_basis_y'],g['fiber_plane_normal']]);theta=np.deg2rad(s['plate_normal_deg']);normal=np.array([np.sin(theta),0,np.cos(theta)]);front=np.array([0.,0,500.]);rear=front+s['thickness_mm']*normal

def hit(p,d,o,n):return p+(((o-p)@n)/(d@n))[:,None]*d
def refract(d,n,n1,n2):
 ci=d@n;u=n1/n2*(d-ci[:,None]*n);return u+np.sqrt(1-np.sum(u*u,axis=1))[:,None]*n
rows=[]
for r in g['rows']:
 w=r['wavelength_nm'];ns=json.loads((D/f'field_{w:.6f}.json').read_text(encoding='utf8'))['medium_index'];p=(np.array(r['fold_points_mm'])-origin)@B;d=np.array(r['fold_directions_out'])@B;p=hit(p,d,front,normal);pf=p.copy();d=refract(d,normal,1,ns);p=hit(p,d,rear,normal);pr=p.copy();d=refract(d,normal,ns,1);p=hit(p,d,np.array([0,0,2000.]),np.array([0,0,1.]));rows.append({'wavelength_nm':w,'arm':r['arm'],'image_xy_mm':p[:,:2].tolist(),'plate_front_mm':pf.tolist(),'plate_rear_mm':pr.tolist(),'output_direction':d.tolist(),'fold_max_radius_mm':r['fold_beam_max_radius_mm'],'blocked_incoming':r['input_rays_blocked_by_fold']})
ref=next(r for r in rows if r['wavelength_nm']==400 and r['arm']=='reflected');idx=[0,5,10,15,20];fiber=np.array(ref['image_xy_mm'])[idx];summary=[]
for row in rows:
 p=np.array(row['image_xy_mm'])[idx];shift=(p-fiber)*1000;jac=np.column_stack(((p[2]-p[1])/.5,(p[4]-p[3])/.5));pf=np.array(row['plate_front_mm'])-front;pr=np.array(row['plate_rear_mm'])-rear
 summary.append({'wavelength_nm':row['wavelength_nm'],'arm':row['arm'],'fixed_fiber_offsets_um':shift.tolist(),'jacobian':jac.tolist(),'plate_footprint_radius_mm':float(max(np.max(np.linalg.norm(pf,axis=1)),np.max(np.linalg.norm(pr,axis=1)))),'fold_max_radius_mm':row['fold_max_radius_mm'],'blocked_incoming':row['blocked_incoming']})
valid=[r for r in summary if 200<=r['wavelength_nm']<=600];report={'scope':'Fixed spherical mirror, fold plane and single parallel plate. Five RF positions by five ray offsets per node/arm, not full beam or physical wave propagation. No absorption, coating or ghost; 400nm one-time fiber registration.','fold_frame_origin_p1_mm':origin.tolist(),'fold_frame_basis':B.tolist(),'plate_front_mm':front.tolist(),'plate_rear_mm':rear.tolist(),'plate_normal':normal.tolist(),'plate_thickness_mm':s['thickness_mm'],'fiber_plane_z_mm':2000.,'fixed_fiber_centers_mm':fiber.tolist(),'max_fiber_offset_um':float(max(np.linalg.norm(np.array(q['fixed_fiber_offsets_um']),axis=1).max() for q in valid)),'max_plate_footprint_radius_mm':max(q['plate_footprint_radius_mm'] for q in valid),'max_fold_radius_mm':max(q['fold_max_radius_mm'] for q in valid),'max_blocked_incoming':max(q['blocked_incoming'] for q in valid),'summary':summary,'rows':rows}
(O/'mapping.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k not in ('rows','summary')},indent=2))
