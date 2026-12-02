"""Trace all stored unified geometric rays through one fixed correction slab."""
import json
from pathlib import Path
import numpy as np
from optiland import optic
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'fixed_plate_mapping_01';O.mkdir(parents=True,exist_ok=False)
g=json.loads((R/'unified_geometry_01/geometry.json').read_text(encoding='utf8'));s=json.loads((R/'fixed_plate_search_02/search.json').read_text(encoding='utf8'));theta=np.deg2rad(s['plate_normal_y_deg']);normal=np.array([np.sin(theta),0,np.cos(theta)]);front=np.array([0.,0.,500.]);rear=front+s['plate_normal_thickness_mm']*normal;mirror_z=g['mirror_z_from_p1_mm'];mirror=optic.Optic('fixed mirror');mirror.surfaces.add(index=0,z=0);mirror.surfaces.add(index=1,z=mirror_z,ry=np.deg2rad(.25),radius=-4000.,material='mirror',aperture=100.);mirror.surfaces.add(index=2,z=mirror_z-4000.)
def hit(p,d,o):
 t=((o-p)@normal)/(d@normal)
 if np.min(t)<0:raise ValueError('backward ray')
 return p+t[:,None]*d
def refract(d,n1,n2):
 ci=d@normal;tang=(n1/n2)*(d-ci[:,None]*normal);return tang+np.sqrt(1-np.sum(tang*tang,axis=1))[:,None]*normal
rows=[]
for r in g['results']:
 w=r['wavelength_nm'];n=json.loads((D/f'field_{w:.6f}.json').read_text(encoding='utf8'))['medium_index'];p=np.column_stack([np.array(r['p1_xy_mm']),np.zeros(25)]);d=np.array(r['p1_direction']);p=hit(p,d,front);pfront=p.copy();d=refract(d,1.,n);p=hit(p,d,rear);pback=p.copy();d=refract(d,n,1.)
 ray=RealRays(x=p[:,0],y=p[:,1],z=p[:,2],L=d[:,0],M=d[:,1],N=d[:,2],intensity=np.ones(25),wavelength=np.full(25,w/1000));mirror.surfaces[1].trace(ray);mp=np.column_stack([ray.x,ray.y,ray.z]);mi=np.array(ray.i);mirror.surfaces[2].trace(ray);image=np.column_stack([ray.x,ray.y,ray.z]);
 rows.append({'wavelength_nm':w,'arm':r['arm'],'image_xyz_mm':image.tolist(),'mirror_xyz_mm':mp.tolist(),'plate_front_xyz_mm':pfront.tolist(),'plate_rear_xyz_mm':pback.tolist(),'rays_transmitted':int(np.count_nonzero(mi))})
ref=next(x for x in rows if x['wavelength_nm']==400 and x['arm']=='reflected');idx=[0,5,10,15,20];fiber=np.array(ref['image_xyz_mm'])[idx,:2];summary=[]
for row in rows:
 pp=np.array(row['image_xyz_mm'])[idx,:2];shift=(pp-fiber)*1000;jac=np.column_stack(((pp[2]-pp[1])/.5,(pp[4]-pp[3])/.5));frontp=np.array(row['plate_front_xyz_mm'])-front;backp=np.array(row['plate_rear_xyz_mm'])-rear
 summary.append({'wavelength_nm':row['wavelength_nm'],'arm':row['arm'],'fixed_fiber_offsets_um':shift.tolist(),'jacobian':jac.tolist(),'max_plate_footprint_radius_mm':float(max(np.max(np.linalg.norm(frontp,axis=1)),np.max(np.linalg.norm(backp,axis=1)))),'rays_transmitted':row['rays_transmitted']})
valid=[q for q in summary if 200<=q['wavelength_nm']<=600];report={'scope':'One fixed glass plate across all saved nodes and both arms; 5 RF positions x 5 directions. Geometric rays only; finite aperture of plate, coating, absorption, ghosts, wave effects and wider source-mode angles not validated. Plate normal and thickness same for all wavelengths. Fibers once aligned at 400nm.','plate':{'front_center_mm':front.tolist(),'back_center_mm':rear.tolist(),'normal':normal.tolist(),'normal_thickness_mm':s['plate_normal_thickness_mm']},'fixed_fiber_centers_mm':fiber.tolist(),'max_fixed_fiber_offset_um':float(max(np.linalg.norm(v,axis=1).max() for v in [np.array(q['fixed_fiber_offsets_um']) for q in valid])),'max_plate_footprint_radius_mm':max(q['max_plate_footprint_radius_mm'] for q in valid),'all_mirror_rays_transmitted':all(q['rays_transmitted']==25 for q in valid),'summary':summary,'rows':rows}
(O/'mapping.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k not in ('rows','summary')},indent=2))
for w in (200.,400.,600.):q=next(a for a in summary if a['wavelength_nm']==w and a['arm']=='reflected');print(w,q['fixed_fiber_offsets_um'],q['jacobian'])
