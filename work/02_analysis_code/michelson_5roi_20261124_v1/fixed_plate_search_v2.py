"""One physically fixed parallel plate search in common P1-to-mirror space.
Geometrical design study; no field, Fresnel loss, aperture or ghosts.
"""
import json,time
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution
from optiland import optic
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'fixed_plate_search_02';O.mkdir(parents=True,exist_ok=False)
g=json.loads((R/'unified_geometry_01/geometry.json').read_text(encoding='utf8'));rows=[v for v in g['results'] if v['arm']=='reflected' and 200<=v['wavelength_nm']<=600];w=np.array([v['wavelength_nm'] for v in rows]);indices=np.array([json.loads((D/f'field_{t:.6f}.json').read_text(encoding='utf8'))['medium_index'] for t in w]);pos=np.array([v['p1_xy_mm'][0]+[0.] for v in rows]);dire=np.array([v['p1_direction'][0] for v in rows]);mirror_z=g['mirror_z_from_p1_mm'];mirror=optic.Optic('fixed mirror');mirror.surfaces.add(index=0,z=0);mirror.surfaces.add(index=1,z=mirror_z,ry=np.deg2rad(.25),radius=-4000.,material='mirror',aperture=100.);mirror.surfaces.add(index=2,z=mirror_z-4000.)
def hit(p,d,o,n):
 t=((o-p)@n)/(d@n)
 if np.any(t<0):raise ValueError('backward slab')
 return p+t[:,None]*d
def refract(d,n,n1,n2):
 ci=d@n;n1=np.asarray(n1);n2=np.asarray(n2);tt=(n1/n2)[:,None]*(d-ci[:,None]*n);return tt+np.sqrt(1-np.sum(tt*tt,axis=1))[:,None]*n
def predict(theta,t):
 nr=np.array([np.sin(theta),0,np.cos(theta)]);front=np.array([0.,0.,500.]);rear=front+t*nr;p=hit(pos,dire,front,nr);d=refract(dire,nr,np.ones(len(w)),indices);p=hit(p,d,rear,nr);d=refract(d,nr,indices,np.ones(len(w)))
 ray=RealRays(x=p[:,0],y=p[:,1],z=p[:,2],L=d[:,0],M=d[:,1],N=d[:,2],intensity=np.ones(len(w)),wavelength=w/1000.)
 mirror.surfaces[1].trace(ray);mi=np.array(ray.i).copy()
 if np.any(mi<=0):raise ValueError('Candidate vignettes mirror')
 mirror.surfaces[2].trace(ray)
 return np.column_stack((ray.x,ray.y)),mi
index400=np.where(w==400)[0][0]
def objective(v):
 try:
  p,_=predict(np.deg2rad(v[0]),v[1]);shift=(p-p[index400])[:,0];return float(np.max(abs(shift)))
 except ValueError:return 10000.
start=time.perf_counter();sol=differential_evolution(objective,[(-70,70),(0,100)],seed=20261124,maxiter=20,popsize=8,tol=1e-5,polish=True);p,_=predict(np.deg2rad(sol.x[0]),sol.x[1]);delta=(p-p[index400])*1000.;baseline=np.array([v['image_xyz_mm'][0][:2] for v in rows]);before=(baseline-baseline[index400])*1000.
report={'scope':'Fixed parallel nominal C79-80 plate in common P1-mirror path, RF central rays and one common 400nm image registration. Scalar geometric minimax; no wave optics, loss, thickness tolerance, birefringence, ghosts or all 5 source mode coupling. Finite-search, not globally optimal.','seed':20261124,'front_center_P1_frame_mm':[0,0,500],'plate_normal_y_deg':float(sol.x[0]),'plate_normal_thickness_mm':float(sol.x[1]),'objective_max_chief_shift_mm':float(sol.fun),'optimizer_success':bool(sol.success),'optimizer_message':str(sol.message),'evaluations':int(sol.nfev),'seconds':time.perf_counter()-start,'wavelength_nm':w.tolist(),'uncorrected_relative_400_um':before.tolist(),'corrected_relative_400_um':delta.tolist(),'400nm_center_after_mm':p[index400].tolist(),'n_model':'saved engineering C79-80 index; no absorption'}
(O/'search.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k not in ('wavelength_nm','uncorrected_relative_400_um','corrected_relative_400_um')},indent=2))
for t in (200.,400.,600.):i=np.where(w==t)[0][0];print(t,'before',before[i].tolist(),'after',delta[i].tolist())
