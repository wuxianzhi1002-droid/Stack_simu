"""Optiland native folded relay probe, 400nm fixed final layout."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
from optiland import optic,materials
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_relay_native_probe_01';O.mkdir(parents=True,exist_ok=False)
g=json.loads((R/'unified_geometry_02/geometry.json').read_text());f=json.loads((R/'folded_layout_02/layout.json').read_text());p=json.loads((R/'folded_plate_mapping_02/mapping.json').read_text());meta=json.loads((ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/field_400.000000.json').read_text());F=np.array(f['fold_center_p1_mm']);B=np.array(p['fold_frame_basis']);front=F+B@np.array(p['plate_front_mm']);rear=F+B@np.array(p['plate_rear_mm']);fiber=F+B@np.array([0.,0.,2000.]);glass=materials.IdealMaterial(n=meta['medium_index']);theta=np.arctan2(p['plate_normal'][2],p['plate_normal'][0]);o=optic.Optic('Final folded relay');o.surfaces.add(index=0,z=0);o.surfaces.add(index=1,z=g['mirror_z_from_p1_mm'],ry=np.deg2rad(.5),radius=-4000.,material='mirror',aperture=100.,is_stop=True);o.surfaces.add(index=2,x=F[0],y=F[1],z=F[2],rx=-np.pi/4,ry=np.deg2rad(1),material='mirror',aperture=40.);o.surfaces.add(index=3,x=front[0],y=front[1],z=front[2],ry=np.pi/2,rz=theta,material=glass,aperture=100.);o.surfaces.add(index=4,x=rear[0],y=rear[1],z=rear[2],ry=np.pi/2,rz=theta,material='air',aperture=100.);o.surfaces.add(index=5,x=fiber[0],y=fiber[1],z=fiber[2],rx=-np.pi/2,aperture=100.);ray=RealRays(x=[0.],y=[0.],z=[0.],L=[0.],M=[0.],N=[1.],intensity=[1.],wavelength=[.4]);rows=[]
for i in range(1,6):
 o.surfaces[i].trace(ray);rows.append([float(ray.x[0]),float(ray.y[0]),float(ray.z[0]),float(ray.i[0])])
print('surfaces',rows,flush=True);o.set_aperture('EPD',10.);o.fields.set_type('object_height');o.fields.add(y=0);o.wavelengths.add(.4,is_primary=True);fig,ax=o.draw(num_rays=5,projection='YZ',figsize=(9,7),xlim=(-150,2450),ylim=(-150,2150),title='Optiland relay YZ');fig.savefig(O/'relay_yz.png',dpi=150)
(O/'trace.json').write_text(json.dumps({'surfaces':rows,'front':front.tolist(),'rear':rear.tolist(),'fiber':fiber.tolist()},indent=2))
