"""Fixed common plate AFTER fold, optimize chief ray dispersion only."""
import json,time
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'folded_plate_search_02';O.mkdir(parents=True,exist_ok=False)
g=json.loads((R/'folded_layout_02/layout.json').read_text(encoding='utf8'));rows=[r for r in g['rows'] if r['arm']=='reflected' and 200<=r['wavelength_nm']<=600];wave=np.array([r['wavelength_nm'] for r in rows]);idx400=np.flatnonzero(wave==400)[0];ns=np.array([json.loads((D/f'field_{w:.6f}.json').read_text(encoding='utf8'))['medium_index'] for w in wave]);origin=np.array(g['fold_center_p1_mm']);B=np.column_stack([g['fiber_plane_basis_x'],g['fiber_plane_basis_y'],g['fiber_plane_normal']]);p=np.array([r['fold_points_mm'][0] for r in rows]);d=np.array([r['fold_directions_out'][0] for r in rows]);p=(p-origin)@B;d=d@B

def hit(p,d,o,n):
 t=((o-p)@n)/(d@n)
 if np.min(t)<0:raise ValueError('backward plate')
 return p+t[:,None]*d
def refract(d,n,n1,n2):
 ci=d@n;u=(n1/n2)[:,None]*(d-ci[:,None]*n);return u+np.sqrt(1-np.sum(u*u,axis=1))[:,None]*n
def predict(theta,t):
 normal=np.array([np.sin(theta),0,np.cos(theta)]);front=np.array([0.,0,500.]);rear=front+t*normal;v=hit(p,d,front,normal);dv=refract(d,normal,np.ones(len(ns)),ns);v=hit(v,dv,rear,normal);dv=refract(dv,normal,ns,np.ones(len(ns)));pos=hit(v,dv,np.array([0.,0,2000.]),np.array([0.,0.,1.]));return pos[:,:2]
def obj(q):
 pos=predict(np.deg2rad(q[0]),q[1]);return float(np.max(abs((pos-pos[idx400])[:,0])))
t0=time.perf_counter();sol=differential_evolution(obj,[(-70,70),(0,100)],seed=20261124,maxiter=30,popsize=8,tol=1e-6,polish=True);out=predict(np.deg2rad(sol.x[0]),sol.x[1]);off=(out-out[idx400])*1000;orig=np.array([r['image_xy_mm'][0] for r in rows]);orig=(orig-orig[idx400])*1000
report={'scope':'Single fixed plate after folding mirror; chief-ray geometric minimax over saved wavelengths only. No real Fresnel losses, absorption, full 5-mode geometry, ghost or wave field; not final selection.','seed':20261124,'plate_normal_deg':float(sol.x[0]),'thickness_mm':float(sol.x[1]),'plate_front_fold_frame_mm':[0,0,500],'center_400_after_xy_mm':out[idx400].tolist(),'max_shift_um':float(sol.fun*1000),'success':bool(sol.success),'message':str(sol.message),'evals':int(sol.nfev),'elapsed_s':time.perf_counter()-t0,'wavelength_nm':wave.tolist(),'uncorrected_shift_um':orig.tolist(),'corrected_shift_um':off.tolist()}
(O/'search.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k not in ('wavelength_nm','uncorrected_shift_um','corrected_shift_um')},indent=2));
for w in (200.,400.,600.):i=np.where(wave==w)[0][0];print(w,'before',orig[i].tolist(),'after',off[i].tolist())
