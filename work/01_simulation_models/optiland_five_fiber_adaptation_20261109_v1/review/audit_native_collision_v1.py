"""Trace two independent native rays that witness an actual shared detector pixel."""
from pathlib import Path
import os,sys,json
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='4'
sys.dont_write_bytecode=True
import numpy as np
P=Path(__file__).resolve().parent;D=P.parent;ROOT=P.parents[3];sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'));import build_camera_model as cm
raw={};pixels={}
for m in [45,46]:
 with np.load(D/f'direct_worst_order_{m}.npz') as z:raw[m]={k:z[k] for k in ['ccd_ix','ccd_iy','wavelength_nm']}
 pixels[m]=raw[m]['ccd_ix'].astype(np.int64)+2048*raw[m]['ccd_iy'].astype(np.int64)
shared=np.intersect1d(pixels[45],pixels[46]);target=int(shared[len(shared)//2]);pars,dp,mat,mapping,iv=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,dp);c1,c2,n400,_=cm.upstream.prism_pose(pars,F,mat);det=cm.candidate_detector();cam=cm.camera_design(dp,F,c2,det);rows=[]
for m in [45,46]:
 rid=int(np.flatnonzero(pixels[m]==target)[0])
 with np.load(D/f'source_index_v3/direct_worst_order_{m}_source_index_v3.npz') as z:co=z['core_xy_unique_duv_mm'][int(z['core_index'][rid])];pu=z['pupil_xy_unique_mm'][int(z['pupil_index'][rid])]
 wl=float(raw[m]['wavelength_nm']);r=cm.make_rays(F,det,pars,wl,pu[None,:],co[None,:]);model=cm.upstream.build_system(pars,F,mat,m,'dispersive_CaF2',c1,c2,n400);cm.add_camera_detector(model,F,cam)
 for surf in model.surfaces:surf.trace(r)
 pos=(np.asarray(F['H'])@np.column_stack([r.x,r.y,r.z]).T).T;delta=pos-np.asarray(det['center_design_mm']);u=float(delta@np.asarray(det['main_axis_design']));v=float(delta@np.asarray(det['cross_axis_design']));ix=int(np.floor(u/.0135+1024));iy=int(np.floor(v/.0135+1024));rows.append({'order':m,'lambda_nm':wl,'original_ray_id':rid,'core_duv_mm':co.tolist(),'pupil_xy_mm':pu.tolist(),'native_CCD_u_mm':u,'native_CCD_v_mm':v,'native_ix':ix,'native_iy':iy,'native_pixel_id':ix+2048*iy,'alive':bool(r.i[0]>0)})
ok=all(r['alive'] and r['native_pixel_id']==target for r in rows);out={'status':'PASS_TWO_NATIVE_RAYS_SAME_PHYSICAL_PIXEL' if ok else 'FAIL_NATIVE_PIXEL_WITNESS','target_ix':target%2048,'target_iy':target//2048,'target_pixel_id':target,'native_cases':rows,'scope':'Two newly traced native rays, one from each different wavelength/order, directly arrive at the same square pixel of the unchanged CCD. This is a constructive failure of the spatial-disjointness criterion, not a crosstalk power estimate.'};f=P/'native_collision_audit_v1.json';assert not f.exists();f.write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2));raise SystemExit(0 if ok else 1)
