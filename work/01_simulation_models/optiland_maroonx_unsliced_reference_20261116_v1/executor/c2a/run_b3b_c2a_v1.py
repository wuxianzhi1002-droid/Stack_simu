from __future__ import annotations
from pathlib import Path
import json, math, hashlib, importlib.metadata, traceback, time, sys
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
from optiland import optic
from optiland.rays import RealRays
from optiland.materials import IdealMaterial
from optiland.phase import LinearGratingPhaseProfile
from optiland.physical_apertures import RectangularAperture
ROOT=Path(__file__).resolve().parents[5]; TASK=ROOT/"work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1"; EX=TASK/"executor"; B3=EX/"c2a"; RAW=B3/"raw"; RES=B3/"results"; LOG=B3/"logs"; MODELS=B3/"models"
for q in (RAW,RES,LOG,MODELS): q.mkdir(parents=True,exist_ok=True)
GEOM=json.loads((TASK/"dispatch/stage_B3_fixed_routing_candidate_v1.json").read_text(encoding="utf-8")); MAT=json.loads((EX/"caf2_source_reference.json").read_text(encoding="utf-8-sig")); CASES=json.loads((EX/"b2/case_list_v1.json").read_text(encoding="utf-8"))["cases"]
J=np.asarray(GEOM["joint_reference_plane"],dtype=np.float64); SPL=GEOM["splitter"]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def unit(x):
 x=np.asarray(x,dtype=np.float64); return x/np.linalg.norm(x,axis=-1,keepdims=True)
def state(r): return np.column_stack([np.asarray(r.x),np.asarray(r.y),np.asarray(r.z)]),np.column_stack([np.asarray(r.L),np.asarray(r.M),np.asarray(r.N)])
def frame(axis,U):
 axis=unit(axis); U=unit(np.asarray(U)-np.dot(U,axis)*axis); return np.column_stack([U,np.cross(axis,U),axis])
def ca_index(lam):
 w=(float(lam)/1000.)**2; return math.sqrt(1+sum(a*w/(w-b) for a,b in zip(MAT["A"],MAT["B_um2"])))
def add(o,i,C,F,material,ap,**kw):
 e=Rotation.from_matrix(F).as_euler("xyz"); o.surfaces.add(index=i,surface_type="standard",x=float(C[0]),y=float(C[1]),z=float(C[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),material=material,aperture=ap,**kw)
def splitter_frame():
 n=unit(SPL["normal_global"]);u=unit(np.array([1.,0.,0.])-np.dot([1.,0.,0.],n)*n);return n,np.column_stack([u,np.cross(n,u),n])
def build_splitter(mode):
 n,F=splitter_frame(); o=optic.Optic(name="B3 ideal thin wavelength splitter "+mode)
 o.surfaces.add(index=0,surface_type="standard",z=-10000,material="air")
 mat="mirror" if mode=="blue_reflection" else "air"
 add(o,1,J,F,mat,RectangularAperture(-250,250,-150,150))
 return o.surfaces[1],F,n
def arm_geom(arm):
 A=unit(arm["axis_global"]);U=unit(arm["u_global"]);N1=unit(arm["entry_normal_global"]);N2=unit(arm["exit_normal_global"]);C1=np.asarray(arm["entry_center_mm"],dtype=np.float64);lam=float(arm["exit_center_reference_lambda_nm"]);nref=ca_index(lam);t=A-np.dot(A,N1)*N1;d1=unit(t/nref+math.sqrt(1-float(np.dot(t,t))/(nref*nref))*N1);C2=C1+float(arm["fixed_internal_reference_length_mm"])*d1;F1=frame(N1,U);F2=frame(N2,U)
 return dict(A=A,U=U,N1=N1,N2=N2,C1=C1,C2=C2,F1=F1,F2=F2,nref=nref,dref=d1)
def build_grism(arm,lam,q):
 g=arm_geom(arm);n=ca_index(lam);o=optic.Optic(name=f"B3 {arm['name']} CaF2 grism q={q} lambda={lam:.9f}nm")
 o.surfaces.add(index=0,surface_type="standard",z=-10000,material="air")
 ap1=RectangularAperture(-180,180,-180,180);ap2=RectangularAperture(-180,180,-180,180)
 add(o,1,g["C1"],g["F1"],IdealMaterial(n),ap1,comment="fixed CaF2 entry")
 prof=LinearGratingPhaseProfile(period=1/float(arm["cross_density_per_mm"]),angle=float(arm["phase_angle_in_exit_frame_rad"]),order=int(q),efficiency=1.0)
 add(o,2,g["C2"],g["F2"],"air",ap2,interaction_type="phase",phase_profile=prof,comment="fixed exit phase grating")
 assert o.surfaces[2].material_pre is o.surfaces[1].material_post
 return o.surfaces[1],o.surfaces[2],g,n

def trace_surface(surf,rays,active,weight,control,p_before,d_before,center,fr,half=180.,finite=True):
 # Preserve native surface interaction; external active mask remains authoritative and is never revived.
 rays.i=np.where(active,np.where(control,1.0,weight),0.0)
 surf.trace(rays); p,d=state(rays); native=np.asarray(rays.i)>0
 t=np.sum((p-p_before)*d_before,axis=1); line=np.linalg.norm((p-p_before)-t[:,None]*d_before,axis=1); dn=np.linalg.norm(d,axis=1)
 loc=(p-np.asarray(center))@np.asarray(fr); apok=(np.abs(loc[:,0])<=half+1e-8)&(np.abs(loc[:,1])<=half+1e-8) if finite else np.ones(len(p),bool)
 # Geometry validity uses forward first-hit, finite unit directions, aperture and native positive ray status.
 ok=active&native&np.isfinite(p).all(1)&np.isfinite(d).all(1)&(dn>0)&(np.abs(dn-1)<1e-8)&np.isfinite(t)&(t>0)&(line<1e-6)&apok
 detail={"native_alive":int(native.sum()),"input_active":int(active.sum()),"output_active":int(ok.sum()),"nonpositive_t":int(np.sum(active&(~np.isfinite(t)|(t<=0)))),"line_residual_max_mm":float(np.nanmax(line[active])) if active.any() else None,"t_min_mm":float(np.min(t[active])) if active.any() else None,"t_max_mm":float(np.max(t[active])) if active.any() else None,"aperture_rejected":int(np.sum(active&~apok)),"local_bbox_active_uv_mm":[np.min(loc[active,:2],axis=0).tolist(),np.max(loc[active,:2],axis=0).tolist()] if active.any() else None,"local_absmax_uv_mm":np.max(np.abs(loc[active,:2]),axis=0).tolist() if active.any() else None,"max_direction_norm_error":float(np.max(np.abs(dn[active]-1))) if active.any() else None}
 rays.i=np.where(ok,np.where(control,1.0,weight),0.0)
 return p,d,ok,loc,t,detail

def body_interval(p,d,eq):
 v=p@eq[:,:3].T+eq[:,3];dd=d@eq[:,:3].T;lo=np.full(len(p),-np.inf);hi=np.full(len(p),np.inf);ok=np.ones(len(p),bool)
 for j in range(len(eq)):
  par=np.abs(dd[:,j])<1e-13;ok&=(~par)|(v[:,j]<=1e-8);b=-v[:,j]/np.where(par,1.,dd[:,j]);lo=np.maximum(lo,np.where(dd[:,j]<-1e-13,b,-np.inf));hi=np.minimum(hi,np.where(dd[:,j]>1e-13,b,np.inf))
 return lo,hi,ok&(hi>=lo-1e-8)
def prism_body(arm):
 g=arm_geom(arm);verts=[]
 for C,F in ((g["C1"],g["F1"]),(g["C2"],g["F2"])):
  for x in (-180.,180.):
   for y in (-180.,180.): verts.append(C+F@np.array([x,y,0.]))
 verts=np.asarray(verts); hull=ConvexHull(verts);eq=hull.equations
 c1,c2=g["C1"],g["C2"];v1=verts[:4];v2=verts[4:]
 capvalid=bool(np.all((v1-c2)@g["N2"]<1e-8) and np.all((v2-c1)@g["N1"]> -1e-8))
 return {"vertices_global_mm":verts,"hull_equations":eq,"hull_simplices":hull.simplices,"hull_volume_mm3":float(hull.volume),"cap_halfspace_valid":capvalid,"entry_vertices_global_mm":v1,"exit_vertices_global_mm":v2}

def locate_input(case):
 patt=f"B2_{case['case_id']}_m{int(case['order']):03d}_l{float(case['wavelength_nm']):.9f}nm_v5.npz";p=EX/"c1a/raw"/patt
 if not p.exists(): raise FileNotFoundError(p)
 return p

def run_exit_increment(case,arm,branch_q,master_raw):
 # Incremental parasitic-q native trace: reuse B2 identity, splitter and q-independent grism-entry state.
 t0=time.time(); master_path=Path(master_raw); master_path=master_path if master_path.is_absolute() else ROOT/master_path; lam=float(case["wavelength_nm"]); armname=arm["name"]
 with np.load(master_path) as a:
  ids={k:np.asarray(a[k]).copy() for k in ("ray_id","source_row_id","fiber_id","core_id","angle_id","sampling_config_id","source_weight","is_geometry_control","accepted_branch","source_lambda_nm","echelle_order")}
  upos=np.asarray(a["upstream_position"]).copy();udir=np.asarray(a["upstream_direction"]).copy();uvalid=np.asarray(a["upstream_valid"],bool).copy()
  p0=np.asarray(a["positions"][:,0,:]).copy();p1=np.asarray(a["positions"][:,1,:]).copy();p2=np.asarray(a["positions"][:,2,:]).copy()
  d0=np.asarray(a["directions"][:,0,:]).copy();d1=np.asarray(a["directions"][:,1,:]).copy();d2=np.asarray(a["directions"][:,2,:]).copy()
  v0=np.asarray(a["valid"][:,0],bool).copy();v1=np.asarray(a["valid"][:,1],bool).copy();v2=np.asarray(a["valid"][:,2],bool).copy()
  reasons=np.asarray(a["loss_reason"]).astype("U128").copy();splituv=np.asarray(a["splitter_local_uv_mm"]).copy();splitt=np.asarray(a["splitter_t_mm"]).copy();entryuv=np.asarray(a["grism_entry_local_uv_mm"]).copy();entryt=np.asarray(a["grism_entry_t_mm"]).copy()
  bodylo=np.asarray(a["body_entry_interval_lo_mm"]).copy();bodyhi=np.asarray(a["body_entry_interval_hi_mm"]).copy();bodyiv=np.asarray(a["body_entry_interval_valid"]).copy();bodybad=np.asarray(a["body_entry_bad"]).copy()
 master_hash=sha(master_path)
 # Create a fresh phase profile/native grism exit. The entry glass material assignment is preserved through the one-optic two-face constructor.
 g1,g2,geo,nidx=build_grism(arm,lam,branch_q); n=len(ids["ray_id"]); weight=ids["source_weight"].astype(np.float64); ctrl=ids["is_geometry_control"].astype(bool); active=v2.copy()
 rays=RealRays(x=p2[:,0],y=p2[:,1],z=p2[:,2],L=d2[:,0],M=d2[:,1],N=d2[:,2],intensity=np.where(active,np.where(ctrl,1.,weight),0.),wavelength=np.full(n,lam/1000.))
 p3,d3,v3,loc3,t3,det3=trace_surface(g2,rays,active,weight,ctrl,p2,d2,geo["C2"],geo["F2"],180.,True)
 body=prism_body(arm);lo,hi,iv=body_interval(p2,d2,body["hull_equations"]);exit_first=np.isfinite(hi)&(hi>1e-7)&(hi<t3-1e-7);bad=active&(~iv|exit_first)
 out_reasons=reasons.copy();new=active&~v3;out_reasons[new]="grism_exit_q"+str(branch_q)+"_native_or_evanescent_or_aperture"
 per=[]
 for f in range(1,6):
  fm=(ids["fiber_id"]==f)&(~ctrl);per.append({'fiber_id':f,'source_weight_full':float(weight[fm].sum()),'upstream_weight':float(weight[fm&v0].sum()),'splitter_weight':float(weight[fm&v1].sum()),'entry_weight':float(weight[fm&v2].sum()),'exit_weight':float(weight[fm&v3].sum()),'evanescent_or_native_invalid_from_entry':float(weight[fm&v2].sum()-weight[fm&v3].sum()),'controls_entry':int(np.sum((ids["fiber_id"]==f)&ctrl&v2)),'controls_exit':int(np.sum((ids["fiber_id"]==f)&ctrl&v3))})
 positions=np.stack([p0,p1,p2,p3],axis=1);directions=np.stack([d0,d1,d2,d3],axis=1);valid=np.stack([v0,v1,v2,v3],axis=1)
 raw=RAW/f"B3b_qdiag_{armname}_q{branch_q:+d}_{case['case_id']}_v1.npz";js=RES/f"B3b_qdiag_{armname}_q{branch_q:+d}_{case['case_id']}_v1.json"
 # Native q branch keeps all upstream rows; evanescent/non-native branch rows are not revived.
 with np.load(master_path) as a: body_entry_interval_valid=np.asarray(a['body_entry_interval_valid']).copy()
 np.savez_compressed(raw,**ids,upstream_position=upos,upstream_direction=udir,upstream_valid=uvalid,positions=positions,directions=directions,valid=valid,loss_reason=out_reasons,splitter_local_uv_mm=splituv,splitter_t_mm=splitt,grism_entry_local_uv_mm=entryuv,grism_exit_local_uv_mm=loc3[:,:2],grism_entry_t_mm=entryt,grism_exit_t_mm=t3,body_entry_interval_valid=body_entry_interval_valid,body_exit_interval_lo_mm=lo,body_exit_interval_hi_mm=hi,body_exit_interval_valid=iv,body_exit_bad=bad,cross_order_q=np.full(n,int(branch_q),dtype=np.int16),propagating_from_entry=active)
 summary={'task_id':GEOM['task_id'],'stage':'B3b incremental native exit-order diagnostic','case_id':case['case_id'],'arm':armname,'lambda_nm':lam,'order':int(case['order']),'q':int(branch_q),'master_q_minus1_raw':master_path.relative_to(ROOT).as_posix(),'master_raw_sha256':master_hash,'source_records':n,'independent_ray_histories':n,'native_surface_interactions':n,'reused_surfaces':['B2 upstream relay endpoint','native splitter','native grism entry'], 'new_native_surface':'fresh Optiland phase interaction at fixed grism exit; CaF2 material_pre retained', 'entry_active_records':int(active.sum()),'native_exit_positive_records':int(v3.sum()),'propagation_status':'native direction finite/unit and intensity-positive; nonpropagating/evanescent rays remain invalid', 'direction_bbox':{'min':np.min(d3[v3],0).tolist() if v3.any() else None,'max':np.max(d3[v3],0).tolist() if v3.any() else None},'exit_detail':det3,'body_exit_bad':int(bad.sum()),'per_fiber':per,'physical_efficiency':'unknown; q branches are geometry diagnostics only. Branch weights must not be summed as actual power.','new_interactions_per_ray':1,'optiland_version':importlib.metadata.version('optiland'),'elapsed_s':time.time()-t0,'raw_sha256':None}
 js.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');summary['raw_sha256']=sha(raw);js.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');return raw,js,summary

def run(case,arm,branch_q,label):
 t0=time.time(); inp=locate_input(case);lam=float(case["wavelength_nm"]);armname=arm["name"]
 with np.load(inp) as a:
  ids={k:np.asarray(a[k]).copy() for k in ("ray_id","source_row_id","fiber_id","core_id","angle_id","sampling_config_id","source_weight","is_geometry_control","accepted_branch","source_lambda_nm","echelle_order")}
  p0=np.asarray(a["positions"][:,-1,:]).copy();d0=np.asarray(a["directions"][:,-1,:]).copy();up=np.asarray(a["valid"][:,-1],bool).copy()
 n=len(up);weight=ids["source_weight"].astype(np.float64);ctrl=ids["is_geometry_control"].astype(bool);science=~ctrl;active0=up.copy();assert ids["source_row_id"].shape==(n,) and len(np.unique(ids["ray_id"]))==n and len(np.unique(ids["source_row_id"]))==n
 assert np.allclose(ids["source_lambda_nm"],lam) and np.all(ids["echelle_order"]==int(case["order"]))
 for k in range(1,6): assert abs(weight[ids["fiber_id"]==k].sum()-1.)<1e-12
 # Use the existing B2 relay endpoint, not an upstream retrace. B2-invalid rays remain dead.
 nsp,Fsp=splitter_frame();sps,_,_=build_splitter("blue_reflection" if armname=="blue" else "red_air_transmission")
 rays=RealRays(x=p0[:,0],y=p0[:,1],z=p0[:,2],L=d0[:,0],M=d0[:,1],N=d0[:,2],intensity=np.where(active0,np.where(ctrl,1.,weight),0.),wavelength=np.full(n,lam/1000.))
 p1,d1,alive1,uvsp,tsp,detsp=trace_surface(sps,rays,active0,weight,ctrl,p0,d0,J,Fsp,250.,True)
 g1,g2,geo,nglass=build_grism(arm,lam,branch_q); stages=[p0,p1];dirs=[d0,d1];valids=[active0,alive1];reasons=np.asarray(np.load(inp)["loss_reason"]).astype('U96');reasons[~active0 & (reasons=='')]='upstream_invalid'
 # Include arm ray directions and positions through entry/exit. No revival on geometry failures.
 for surf,name,C,F in ((g1,"grism_entry",geo["C1"],geo["F1"]),(g2,"grism_exit",geo["C2"],geo["F2"])):
  before=stages[-1];db=dirs[-1];active=valids[-1]
  pp,dd,ok,loc,tt,det=trace_surface(surf,rays,active,weight,ctrl,before,db,C,F,180.,True)
  newly=active&~ok;reasons[newly]=name+"_native_or_forward_or_aperture"
  stages.append(pp);dirs.append(dd);valids.append(ok)
  if name=="grism_entry":det1=det;entryuv=loc[:,:2];entryt=tt
  else:det2=det;exituv=loc[:,:2];exitt=tt
 # Exact convex hull segment checks: splitter-to-grism entry and interior segment to exit must have the cap as first body surface.
 body=prism_body(arm);eq=body["hull_equations"];lo0,hi0,iv0=body_interval(stages[1],dirs[1],eq);lo1,hi1,iv1=body_interval(stages[2],dirs[2],eq)
 prehit=np.isfinite(lo0)&(lo0>1e-7)&(lo0<entryt-1e-7); exit_first=np.isfinite(hi1)&(hi1>1e-7)&(hi1<exitt-1e-7)
 body_bad=valids[1] & (~iv0 | prehit); inside_bad=valids[2] & (~iv1 | exit_first)
 # Keep native ray masks, while audit flags record opaque body failures without silently deleting branch geometry.
 segment_inside=np.linalg.norm(stages[3]-stages[2],axis=1)
 # Per-fiber source denominator stays the full unit weight. Branch tracing is geometric, not efficiency weighted.
 per=[]
 for k in range(1,6):
  fm=(ids["fiber_id"]==k)&science; acc=fm&up; e=fm&valids[1]; x=fm&valids[3];per.append({"fiber_id":k,"source_weight_full":float(weight[fm].sum()),"upstream_accepted_weight":float(weight[acc].sum()),"splitter_weight":float(weight[e].sum()),"grism_entry_weight":float(weight[e&valids[1]].sum()),"grism_exit_weight":float(weight[fm&valids[3]].sum()),"splitter_loss_from_accepted":float(weight[acc].sum()-weight[e].sum()),"entry_loss_from_splitter":float(weight[e].sum()-weight[e&valids[1]].sum()),"exit_loss_from_entry":float(weight[fm&valids[2]].sum()-weight[x].sum()),"records_total":int(fm.sum()),"accepted_records":int(acc.sum()),"exit_records":int(np.sum(fm&valids[3])),"controls_total":int(np.sum((ids["fiber_id"]==k)&ctrl)),"controls_exit_alive":int(np.sum((ids["fiber_id"]==k)&ctrl&valids[3]))})
 body_summary={"cap_halfspace_valid":body["cap_halfspace_valid"],"hull_volume_mm3":body["hull_volume_mm3"],"entry_preintersection_count":int(prehit.sum()),"entry_unbounded_or_bad_count":int((valids[1]&~iv0).sum()),"exit_preintersection_count":int(exit_first.sum()),"exit_unbounded_or_bad_count":int((valids[2]&~iv1).sum()),"entry_body_bad_rays":int(body_bad.sum()),"interior_body_bad_rays":int(inside_bad.sum()),"segment_length_inside_mm_minmax":[float(np.min(segment_inside[valids[2]])),float(np.max(segment_inside[valids[2]]))] if valids[2].any() else None,"hull_vertices_global_mm":body["vertices_global_mm"].tolist(),"hull_equations_normal_offset":body["hull_equations"].tolist(),"hull_simplices":body["hull_simplices"].tolist()}
 raw=RAW/f"B3b_{label}_{armname}_q{branch_q:+d}_{case['case_id']}_v1.npz";js=RES/f"B3b_{label}_{armname}_q{branch_q:+d}_{case['case_id']}_v1.json"
 np.savez_compressed(raw,**ids,upstream_position=p0,upstream_direction=d0,upstream_valid=up,positions=np.stack(stages,axis=1),directions=np.stack(dirs,axis=1),valid=np.stack(valids,axis=1),loss_reason=reasons,splitter_local_uv_mm=uvsp[:,:2],splitter_t_mm=tsp,grism_entry_local_uv_mm=entryuv,grism_exit_local_uv_mm=exituv,grism_entry_t_mm=entryt,grism_exit_t_mm=exitt,body_entry_interval_lo_mm=lo0,body_entry_interval_hi_mm=hi0,body_entry_interval_valid=iv0,body_exit_interval_lo_mm=lo1,body_exit_interval_hi_mm=hi1,body_exit_interval_valid=iv1,body_entry_bad=body_bad,body_interior_bad=inside_bad)
 summary={"task_id":GEOM["task_id"],"stage":"B3b native case-arm branch","case_id":case["case_id"],"arm":armname,"lambda_nm":lam,"echelle_order":int(case["order"]),"q":int(branch_q),"branch_label":label,"arm_diagnostic_band_nm":arm["diagnostic_band_nm"],"exclusive_science_selector":arm["exclusive_science_selector"],"source_records":n,"upstream_accepted_records":int(up.sum()),"independent_ray_histories":n,"surface_interaction_attempts":3*n,"active_records_by_stage":[int(v.sum()) for v in valids],"geometry_control_records":int(ctrl.sum()),"sampling_config_id":str(np.unique(ids["sampling_config_id"]).item()),"source_row_id_preserved":True,"source_weight_full_per_fiber":{str(k):float(weight[(ids["fiber_id"]==k)&science].sum()) for k in range(1,6)},"stage_names":["b2_relay_exit","splitter","grism_entry","grism_exit"],"splitter_native_interaction":"mirror reflection for blue; air-air transmission for red; ideal thin selective routing plane, unknown physical efficiency","splitter_detail":detsp,"grism_entry_detail":det1,"grism_exit_detail":det2,"glass_index":nglass,"fixed_arm_geometry":{"entry_center_mm":geo["C1"].tolist(),"entry_normal_global":geo["N1"].tolist(),"exit_center_mm":geo["C2"].tolist(),"exit_normal_global":geo["N2"].tolist(),"reference_ray_internal_direction":geo["dref"].tolist(),"reference_lambda_nm":float(arm["exit_center_reference_lambda_nm"]),"fixed_internal_reference_length_mm":350.,"face_clear_mm":[360.,360.],"q":int(branch_q),"grating_density_per_mm":float(arm["cross_density_per_mm"])},"convex_solid_audit":body_summary,"per_fiber":per,"native_upstream_input_sha256":sha(inp),"raw_sha256_after_save":None,"optiland_version":importlib.metadata.version("optiland"),"elapsed_s":time.time()-t0,"physical_efficiency":"unknown; native q branch traces are geometric only. Do not treat phase efficiency=1 as real throughput.","overlap_rule":"348-352 nm two-arm geometrical diagnostic; exclusive science routing counted only once, blue below350 and red >=350.","scope":"B3b fixed splitter/grism branch only; no camera/CCD or B4."}
 js.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");summary["raw_sha256_after_save"]=sha(raw);js.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 return raw,js,summary

def main():
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument("--case-id",required=True);ap.add_argument("--arm",choices=["blue","red"],required=True);ap.add_argument("--q",type=int,required=True);ap.add_argument("--label",default="branch");args=ap.parse_args()
 case=next(c for c in CASES if c["case_id"]==args.case_id);arm=next(a for a in GEOM["arms"] if a["name"]==args.arm)
 raw,js,summary=run(case,arm,args.q,args.label)
 result={"arm":args.arm,"case_id":case["case_id"],"lambda_nm":case["wavelength_nm"],"order":case["order"],"q":args.q,"raw":raw.relative_to(ROOT).as_posix(),"summary":js.relative_to(ROOT).as_posix(),"stage_counts":[int(x.sum()) for x in np.load(raw)["valid"].T],"per_fiber":summary["per_fiber"],"body":summary["convex_solid_audit"],"native_input_sha256":sha(locate_input(case))}
 print(json.dumps(result,ensure_ascii=False),flush=True)
if __name__=="__main__":
 try: main()
 except Exception as e:
  (LOG/"B3b_failure_v1.json").write_text(json.dumps({"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()},ensure_ascii=False,indent=2)+"\n",encoding="utf-8");raise
