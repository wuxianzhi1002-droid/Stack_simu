"""Independent18-ray replay of decisive original geometry, no full-scan rerun."""
from pathlib import Path
import os,sys,json,hashlib
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='4'
sys.dont_write_bytecode=True
import numpy as np
P=Path(__file__).resolve().parent;D=P.parent;ROOT=P.parents[3];sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'));import build_camera_model as cm
checks={};rows=[]
def nodes(nr,na,R):
 return np.array([(R*np.sqrt((r+.5)/nr)*np.cos(2*np.pi*a/na),R*np.sqrt((r+.5)/nr)*np.sin(2*np.pi*a/na)) for r in range(nr) for a in range(na)])
pars,dp,mat,mapping,intervals=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,dp);c1,c2,n400,_=cm.upstream.prism_pose(pars,F,mat);det=cm.candidate_detector();cam=cm.camera_design(dp,F,c2,det);core=nodes(8,64,.1);pupil=nodes(8,64,12.5);ci=np.array([0,127,511]);pi=np.array([0,95,511]);ids=(ci[:,None]*512+pi[None,:]).ravel()
for m in [45,46]:
 f=D/f'direct_worst_order_{m}.npz'
 with np.load(f) as z:wl=float(z['wavelength_nm']);expected=np.column_stack([z['ccd_u_mm'][ids],z['ccd_v_mm'][ids]]);src=z['source_lmn'][ids]
 model=cm.upstream.build_system(pars,F,mat,m,'dispersive_CaF2',c1,c2,n400);cm.add_camera_detector(model,F,cam);r=cm.make_rays(F,det,pars,wl,pupil[pi],core[ci]);initial=np.column_stack([r.L,r.M,r.N]).copy()
 for surface in model.surfaces:surface.trace(r)
 pos=(np.asarray(F['H'])@np.column_stack([r.x,r.y,r.z]).T).T;uv=np.column_stack([(pos-np.asarray(det['center_design_mm']))@np.asarray(det['main_axis_design']),(pos-np.asarray(det['center_design_mm']))@np.asarray(det['cross_axis_design'])]);de=float(np.max(abs(uv-expected)));ds=float(np.max(abs(initial-src)));checks[f'm{m}:native_9_endpoints']=de<2e-6;checks[f'm{m}:source_9_directions']=ds<1e-7;checks[f'm{m}:alive']=np.all(r.i>0);rows.append({'order':m,'lambda_nm':wl,'original_ray_ids':ids.tolist(),'rays':9,'max_CCD_coordinate_error_mm':de,'max_source_direction_error':ds})
checks={k:bool(v) for k,v in checks.items()};out={'status':'PASS_INDEPENDENT_NATIVE18_REPLAY' if all(checks.values()) else 'FAIL_NATIVE_REPLAY','checks':checks,'failed':[k for k,v in checks.items() if not v],'cases':rows,'scope':'18 new native rays sampled across finite circular core/pupil; validates original decisive geometry and source ordering. Not repeat of full scans, not diffraction validation.'};f=P/'native_subset_audit_v1.json';assert not f.exists();f.write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2));raise SystemExit(0 if all(checks.values()) else 1)
