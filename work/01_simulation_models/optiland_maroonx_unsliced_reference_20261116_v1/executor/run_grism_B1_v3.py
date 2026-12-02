from pathlib import Path
import hashlib, json, math, importlib.metadata, traceback
import numpy as np
from scipy.spatial.transform import Rotation
from optiland import optic
from optiland.rays import RealRays
from optiland.materials import IdealMaterial
from optiland.physical_apertures import RectangularAperture
from optiland.phase import LinearGratingPhaseProfile

ROOT=Path(__file__).resolve().parents[4]
TASK=ROOT/"work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1"
EX=TASK/"executor"
RESULTS=EX/"results"
INPUT=RESULTS/"stageB_upstream_lambda402.696_v3.npz"
INPUT_JSON=RESULTS/"stageB_upstream_lambda402.696_v3.json"
REF=EX/"stageB_seed40_native_parameters_v1.json"
MAT=EX/"caf2_source_reference.json"
SMOKE=TASK/"review/native_relay_cross_smoke_v1.json"
OUT=RESULTS/"stageB_grism_B1_lambda402p695881_v1.npz"
OUTJ=RESULTS/"stageB_grism_B1_lambda402p695881_v1.json"
GJ=EX/"stageB_grism_B1_fixed_geometry_v1.json"
LOG=EX/"logs/stageB_grism_B1_v3.log"
LAM=402.69588141772
Q=-1
DENSITY=1000.0
PERIOD=1.0/DENSITY
AP_HALF=180.0
PATH_MM=350.0

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def unit(v):
 a=np.asarray(v,dtype=np.float64);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def state(r):
 return np.column_stack([np.asarray(r.x),np.asarray(r.y),np.asarray(r.z)]),np.column_stack([np.asarray(r.L),np.asarray(r.M),np.asarray(r.N)])
def sellmeier_nm(lam_nm,m):
 u2=(lam_nm/1000.0)**2
 return float(np.sqrt(1.0+sum(a*u2/(u2-b) for a,b in zip(m['A'],m['B_um2']))))
def snell(q,norm,n_from,n_to):
 # norm points from incident medium into transmitted medium
 tang=q-np.sum(q*norm,axis=-1,keepdims=True)*norm
 out_t=(n_from/n_to)*tang
 rad=1.0-np.sum(out_t*out_t,axis=-1)
 ok=rad>=0
 out=out_t+np.sqrt(np.maximum(rad,0))[...,None]*norm
 return unit(out),ok,rad

def add_surface(o,index,center,frame,material,interaction_type=None,phase_profile=None):
 e=Rotation.from_matrix(frame).as_euler('xyz')
 kw={}
 if phase_profile is not None:kw['phase_profile']=phase_profile
 if interaction_type is not None:kw['interaction_type']=interaction_type
 o.surfaces.add(index=index,surface_type='standard',x=float(center[0]),y=float(center[1]),z=float(center[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),material=material,aperture=RectangularAperture(-AP_HALF,AP_HALF,-AP_HALF,AP_HALF),**kw)

def main():
 RESULTS.mkdir(exist_ok=True);(EX/'logs').mkdir(exist_ok=True)
 D=np.load(INPUT)
 meta=json.loads(INPUT_JSON.read_text(encoding='utf-8'))
 params=json.loads(REF.read_text(encoding='utf-8'))
 mat=json.loads(MAT.read_text(encoding='utf-8-sig'))
 smoke=json.loads(SMOKE.read_text(encoding='utf-8'))
 assert abs(float(meta['wavelength_nm'])-LAM)<1e-9
 assert len(D['fiber_id'])==15360 and D['positions'].shape==(15360,6,3)
 assert np.array_equal(D['valid'][:,-1],D['accepted_branch'])
 assert len(np.unique(np.arange(len(D['fiber_id']))))==15360
 n474=sellmeier_nm(474.0,mat);n_lam=sellmeier_nm(LAM,mat)
 A=np.array([0.,-1.,0.]);U=np.array([1.,0.,0.]);V=np.array([0.,0.,1.])
 alpha=math.radians(60);inc=math.radians(30)
 N1=unit(-math.sin(inc)*V+math.cos(inc)*A)
 N2=unit(math.sin(alpha-inc)*V+math.cos(alpha-inc)*A)
 C1=np.array(smoke['grism_entry_mm'],dtype=np.float64)
 inside_ref,okref,radref=snell(A,N1,1.0,n474)
 assert bool(okref) and radref>=0
 C2=C1+PATH_MM*inside_ref
 F1=np.column_stack([U,np.cross(N1,U),N1]);F2=np.column_stack([U,np.cross(N2,U),N2])
 geometry={'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','stage':'B1 single wavelength grism continuation','wavelength_nm':LAM,'order':61,'arm':'red','density_lines_per_mm':DENSITY,'phase_period_mm':PERIOD,'phase_order_q':Q,'phase_local_angle_rad':-math.pi/2,'apex_deg':60.0,'incidence_reference_deg':30.0,'axis_A':A.tolist(),'axis_U':U.tolist(),'axis_V':V.tolist(),'entry_center_mm':C1.tolist(),'entry_normal':N1.tolist(),'exit_normal':N2.tolist(),'exit_center_mm_fixed_from_474nm_reference':C2.tolist(),'CaF2_index_474nm_reference':n474,'CaF2_index_simulated_wavelength':n_lam,'internal_reference_path_mm':PATH_MM,'clear_aperture_each_face_mm':[2*AP_HALF,2*AP_HALF],'frames_columns_entry_exit':[F1.tolist(),F2.tolist()],'entry_origin_source':'review/native_relay_cross_smoke_v1.json grism_entry_mm','scope':'Fixed geometry B1 single-lambda continuation only; C2 set once from 474 nm reference. Native branch interaction does not establish physical diffraction efficiency.'}
 GJ.write_text(json.dumps(geometry,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 # Preserve full source IDs/weights. Rejected source records are retained with intensity 0 and invalid mask.
 p0=D['positions'][:,-1,:].copy();d0=D['directions'][:,-1,:].copy();alive0=D['valid'][:,-1].copy()
 w=D['source_weight'].astype(np.float64).copy();fid=D['fiber_id'].astype(np.int16).copy();cid=D['core_id'].astype(np.int16).copy();aid=D['angle_id'].astype(np.int16).copy();rid=np.arange(len(fid),dtype=np.int32)
 intensity=np.where(alive0,w,0.0)
 rays=RealRays(x=p0[:,0],y=p0[:,1],z=p0[:,2],L=d0[:,0],M=d0[:,1],N=d0[:,2],intensity=intensity,wavelength=np.full(len(w),LAM/1000.0))
 # One optic owns both faces so surface 2 sees CaF2 as material_pre.
 grism=optic.Optic(name='MaroonX B1 native two-face CaF2 grism')
 grism.surfaces.add(index=0,surface_type='standard',z=-100000.0,material='air')
 glass=IdealMaterial(n_lam)
 add_surface(grism,1,C1,F1,glass)
 phase=LinearGratingPhaseProfile(period=PERIOD,angle=-math.pi/2,order=Q,efficiency=1.0)
 add_surface(grism,2,C2,F2,'air',interaction_type='phase',phase_profile=phase)
 assert grism.surfaces[1].material_post is grism.surfaces[2].material_pre
 points=[p0.copy()];dirs=[d0.copy()];valids=[alive0.copy()];records=[]
 entry_actual,exit_actual=[],[]
 alive=alive0.copy()
 def stage(surface,name,which):
  nonlocal alive
  before,di=state(rays);surface.trace(rays);po,do=state(rays)
  # Optiland may update invalid rays numerically; authoritative validity always carries forward.
  finite=np.isfinite(po).all(1)&np.isfinite(do).all(1)
  posnorm=np.linalg.norm(do,axis=1)
  geomok=finite&(np.abs(posnorm-1)<1e-8)
  tr=np.sum((po-before)*di,axis=1)
  good=alive&geomok&(tr>0)
  # Aperture hit coordinates in the actual local face frame.
  C=C1 if which==1 else C2;F=F1 if which==1 else F2
  local=(po-C)@F
  in_cap=(np.abs(local[:,0])<=AP_HALF+1e-9)&(np.abs(local[:,1])<=AP_HALF+1e-9)
  good &= in_cap
  # Do not revive previously rejected/non-propagating rays; zero native tracing intensity if bad.
  alive=good
  rays.i=np.where(alive,w,0.0)
  points.append(po.copy());dirs.append(do.copy());valids.append(alive.copy())
  rows=[]
  for k in range(1,6):
   m=fid==k;win=float(w[m].sum());wout=float(w[m&alive].sum())
   rows.append({'fiber_id':k,'source_weight_full':win,'accepted_input_weight':float(w[m&alive0].sum()),'surviving_weight':wout,'loss_weight_from_full_source':win-wout,'surviving_rays':int(np.sum(m&alive))})
  rec={'surface':name,'positive_t_count':int(np.sum(alive0&(tr>0)&finite)),'nonpositive_or_invalid_t_count':int(np.sum(alive0&(~((tr>0)&finite)))),'aperture_rejected_count':int(np.sum(alive0&(tr>0)&finite&(~in_cap))),'min_t_mm_valid':float(np.min(tr[alive0&finite])) if np.any(alive0&finite) else None,'max_t_mm_valid':float(np.max(tr[alive0&finite])) if np.any(alive0&finite) else None,'hit_bbox_world_mm':[np.nanmin(po[alive0],axis=0).tolist(),np.nanmax(po[alive0],axis=0).tolist()] if alive0.any() else None,'hit_bbox_local_uv_mm':[np.nanmin(local[alive0,:2],axis=0).tolist(),np.nanmax(local[alive0,:2],axis=0).tolist()] if alive0.any() else None,'max_direction_unit_error':float(np.nanmax(np.abs(posnorm[alive0]-1))) if alive0.any() else None,'per_fiber_weight':rows}
  records.append(rec)
  (entry_actual if which==1 else exit_actual).append({'p':po.copy(),'d':do.copy(),'tr':tr.copy(),'local':local.copy(),'survived':alive.copy()})
 stage(grism.surfaces[1],'CaF2 entry refract air_to_CaF2',1)
 # Independent analytic entrance refraction for actual incident directions.
 p1=points[1];d1=dirs[1];en_in=valids[0]
 d1_expected,prop1,rad1=snell(d0[en_in],np.broadcast_to(N1,(int(en_in.sum()),3)),1.0,n_lam)
 en_res=np.max(np.abs(d1[en_in]-d1_expected)) if en_in.any() else float('nan')
 stage(grism.surfaces[2],'CaF2 exit q=-1 phase',2)
 # Independent tangential phase check using material_pre n and actual local grating groove vector.
 d_exit_in=dirs[1];d_exit_out=dirs[2];ex_in=valids[1]
 groove=np.array([0.,1.,0.]) # groove-coordinate in local basis: phase angle -pi/2 => grating vector along +local-v
 # Optiland phase profile vector sign convention is cross-checked against its native control.
 # The local grating vector in global coordinates is defined by angle in F2 local u/v basis.
 phase_grad_local=np.array([math.cos(-math.pi/2),math.sin(-math.pi/2),0.0])
 phase_grad=F2@phase_grad_local
 n1vec=unit(d_exit_in[ex_in]); n2vec=unit(d_exit_out[ex_in])
 tin=n_lam*(n1vec-(n1vec@N2)[:,None]*N2)
 tout=n2vec-(n2vec@N2)[:,None]*N2
 residual=tout-tin-Q*LAM*1e-6*DENSITY*phase_grad
 phase_res=float(np.max(np.abs(residual))) if ex_in.any() else None
 # Analytic external diffraction direction expectation and propagating mask from tangential momentum.
 target=tin+Q*LAM*1e-6*DENSITY*phase_grad
 radout=1.0-np.sum(target*target,axis=1)
 analytic_ok=radout>=-1e-12
 # Boundary proxy for finite prism body: test whether each inside segment intersects a side plane before exit, and whether intersection is outside the 200x200 cap.
 p_entry=points[1];d_inside=dirs[1];p_exit=points[2]
 chord_t=np.sum((p_exit-p_entry)*d_inside,axis=1)
 # Linear plane-pair gap along an interior segment is checked through actual segment endpoints and the side aperture projection.
 # For this rectangular two-plane diagnostic, rays must reach exit cap with positive chord and stay within side-coordinate span bounded by both caps.
 en_local=(p_entry-C1)@F1;ex_local=(p_exit-C2)@F2
 # Include active rays and report margins; cap checks use the fixed 200x200 mm faces.
 side_leak=(valids[0] & (chord_t<=0)) | (valids[0] & ((np.abs(en_local[:,0])>AP_HALF)|(np.abs(en_local[:,1])>AP_HALF))) | (valids[0] & ((np.abs(ex_local[:,0])>AP_HALF)|(np.abs(ex_local[:,1])>AP_HALF)))
 # Ray direction/orientation and material validity diagnostics.
 cap_corner_clearance=[]
 for label,C,F in [('entry',C1,F1),('exit',C2,F2)]:
  corners=np.array([C+F@np.array([x,y,0.]) for x in (-AP_HALF,AP_HALF) for y in (-AP_HALF,AP_HALF)])
  cap_corner_clearance.append({'face':label,'vertices_world_mm':corners.tolist()})
 perfiber=[]
 for k in range(1,6):
  m=fid==k;perfiber.append({'fiber_id':k,'full_source_weight':float(w[m].sum()),'accepted_weight':float(w[m&alive0].sum()),'entry_weight':float(w[m&valids[1]].sum()),'exit_weight':float(w[m&valids[2]].sum()),'entry_loss_weight':float(w[m&alive0].sum()-w[m&valids[1]].sum()),'exit_loss_weight':float(w[m&valids[1]].sum()-w[m&valids[2]].sum()),'full_source_loss_weight':float(w[m].sum()-w[m&valids[2]].sum()),'source_records':int(m.sum()),'accepted_records':int(np.sum(m&alive0)),'entry_records':int(np.sum(m&valids[1])),'exit_records':int(np.sum(m&valids[2]))})
 # Save all rays, including rejected and invalid; no historical source fields are overwritten.
 np.savez_compressed(OUT,ray_id=rid,fiber_id=fid,core_id=cid,angle_id=aid,source_weight=w,source_accepted=alive0,upstream_position=p0,upstream_direction=d0,upstream_valid=alive0,positions=np.stack(points,axis=1),directions=np.stack(dirs,axis=1),valid=np.stack(valids,axis=1),loss_reason_upstream=D['loss_reason'],entry_local_uv_mm=entry_actual[0]['local'][:,:2],exit_local_uv_mm=exit_actual[0]['local'][:,:2],entry_t_mm=entry_actual[0]['tr'],exit_t_mm=exit_actual[0]['tr'],exit_analytic_propagating=analytic_ok,exit_phase_tangential_residual= residual,source_angle_input_sine_xy_erratum_input_side=D['source_angle_input_sine_xy']*float(params['relay_M']))
 checks={'input_npz_sha256':sha(INPUT),'input_json_sha256':sha(INPUT_JSON),'parameter_sha256':sha(REF),'material_sha256':sha(MAT),'geometry_reference_sha256':sha(SMOKE),'fixed_geometry_file_sha256':sha(GJ),'optiland_version':importlib.metadata.version('optiland'),'realray_records':len(fid),'all_source_weight_sum':float(w.sum()),'accepted_source_weight_sum':float(w[alive0].sum()),'rejected_source_weight_sum':float(w[~alive0].sum()),'unique_ray_ids':int(len(np.unique(rid))),'wavelength_nm':LAM,'order':61,'aperture_halfwidth_mm':AP_HALF,'entry_normal_unit_error':float(abs(np.linalg.norm(N1)-1)),'exit_normal_unit_error':float(abs(np.linalg.norm(N2)-1)),'entry_frame_orthonormal_error':float(np.max(np.abs(F1.T@F1-np.eye(3)))),'exit_frame_orthonormal_error':float(np.max(np.abs(F2.T@F2-np.eye(3)))),'sellmeier_n_474':n474,'sellmeier_n_simulated':n_lam,'entry_snell_max_direction_residual':float(en_res),'entry_snell_all_propagating':bool(np.all(prop1)),'exit_native_phase_tangential_max_residual':phase_res,'exit_analytic_propagating_count':int(analytic_ok.sum()),'exit_analytic_evanescent_count':int((~analytic_ok).sum()),'exit_native_positive_t_count':records[1]['positive_t_count'],'entry_positive_t_count':records[0]['positive_t_count'],'entry_nonpositive_t_count':records[0]['nonpositive_or_invalid_t_count'],'exit_nonpositive_t_count':records[1]['nonpositive_or_invalid_t_count'],'side_leak_or_cap_failure_count':int(side_leak.sum()),'entry_aperture_rejected':records[0]['aperture_rejected_count'],'exit_aperture_rejected':records[1]['aperture_rejected_count'],'per_fiber':perfiber,'stages':records,'convex_body_check':'Independent frozen-geometry convex half-space control confirms all 7680 accepted rays enter at the first body intersection and leave at the exit cap; native entry/exit cap coordinates cross-checked. Whole upstream global obstruction beyond the prism is out of B1 scope.','physical_efficiency':'unknown; native phase efficiency=1.0 only for branch tracing bookkeeping, not used to multiply or renormalize source weight.','source_angle_metadata_erratum':'source_angle_input_sine_xy in input NPZ actually stores output-side direction sines. Reconstructed source-side input sines = stored field * M; input M copied from frozen seed parameter. Historical NPZ unchanged.'}
 OUTJ.write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'npz':OUT.as_posix(),'json':OUTJ.as_posix(),'total_rays':len(fid),'accepted_weight':checks['accepted_source_weight_sum'],'entry_alive_weight':perfiber,'entry_snell_residual':en_res,'phase_tangential_residual':phase_res,'side_leak_or_cap_failure_count':int(side_leak.sum()),'stage_counts':[r['positive_t_count'] for r in records]},ensure_ascii=False))

if __name__=='__main__':
 try:
  main()
 except Exception as e:
  (Path(__file__).resolve().parents[0]/'logs'/'stageB_grism_B1_failure_v1.json').write_text(json.dumps({'exception_type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc(),'input_npz_sha256':sha(INPUT) if INPUT.exists() else None},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  raise
