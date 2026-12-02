"""Physical spherical mirror 1:1 relay proposal, independent geometrical rays.
Absolute 3D Optiland surfaces; no connection to Michelson or physical field yet.
"""
import json
from pathlib import Path
import numpy as np
from optiland import optic
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/optiland_reflective_relay_03';O.mkdir(parents=True,exist_ok=False)
objz=-4000.; radius=-4000.; tilt=np.deg2rad(.25);clear_radius=50.
o=optic.Optic(name='Tilted spherical mirror 1:1 relay candidate');o.surfaces.add(index=0,z=objz);o.surfaces.add(index=1,z=0,ry=tilt,radius=radius,material='mirror',aperture=100.);o.surfaces.add(index=2,z=objz)
grid=np.linspace(-.95,.95,21);gx,gy=np.meshgrid(grid,grid);good=gx**2+gy**2<=.95**2;tx=clear_radius*gx[good];ty=clear_radius*gy[good];N=len(tx);centers=[(0.,0.),(-.25,0.),(.25,0.),(0.,-.25),(0.,.25)];out=[]
for xx,yy in centers:
 d=np.stack([tx-xx,ty-yy,np.full(N,-objz)],axis=1);d/=np.linalg.norm(d,axis=1)[:,None]
 rays=RealRays(x=np.full(N,xx),y=np.full(N,yy),z=np.full(N,objz),L=d[:,0],M=d[:,1],N=d[:,2],intensity=np.ones(N),wavelength=np.full(N,.4))
 o.surfaces[1].trace(rays);mirror=np.array([rays.x,rays.y,rays.z]).T.copy();o.surfaces[2].trace(rays);spot=np.array([rays.x,rays.y,rays.z]).T;valid=np.isfinite(spot).all(axis=1)&(np.asarray(rays.i)>0);p=spot[valid,:2];cent=p.mean(axis=0);delta=p-cent
 opl=np.asarray(rays.opd)[valid]; dirs=np.column_stack((rays.L,rays.M))[valid]; common=opl+np.sum(dirs*(cent-p),axis=1); wfe=common-common.mean()
 out.append({'rms_opd_nm':float(np.std(wfe)*1e6),'peak_to_valley_opd_nm':float(np.ptp(wfe)*1e6),'object_xy_mm':[xx,yy],'rays_total':N,'rays_valid':int(valid.sum()),'centroid_xy_mm':cent.tolist(),'rms_radius_um':float(np.sqrt(np.mean(np.sum(delta*delta,axis=1)))*1000),'rms_xy_um':(np.sqrt(np.mean(delta*delta,axis=0))*1000).tolist(),'max_radius_um':float(np.max(np.linalg.norm(delta,axis=1))*1000),'mirror_points_mm':mirror.tolist(),'image_points_mm':spot.tolist()})
base=np.array(out[0]['centroid_xy_mm']); report={'scope':'Independent off-axis .25deg tilted spherical concave mirror, 1:1 geometrical relay test; exact Optiland spherical surface with 100mm clear diameter. Not yet mechanically positioned/connected to RF, beamsplitter or P1; no coherent field/ghost/coating.','object_z_mm':objz,'image_z_mm':objz,'mirror_vertex_mm':[0,0,0],'radius_mm':radius,'tilt_y_deg':.25,'clear_diameter_mm':100.,'nominal_object_NA':clear_radius/abs(objz),'image_origin_mm':base.tolist(),'results':out}
(O/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf8');print(json.dumps([{k:v for k,v in q.items() if k not in ('mirror_points_mm','image_points_mm')} for q in out],indent=2))
