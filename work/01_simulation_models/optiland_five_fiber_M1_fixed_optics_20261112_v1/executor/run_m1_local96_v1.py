import sys,json,math,warnings
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
OUT=HERE;ROOT=K.ROOT

def grids():
 ta=np.arange(96)*2*np.pi/96
 core_in=np.array([(.1*math.sqrt((ir+.5)/3)*math.cos(2*np.pi*ia/32),.1*math.sqrt((ir+.5)/3)*math.sin(2*np.pi*ia/32)) for ir in range(3) for ia in range(32)])
 pupil_in=np.array([(12.5*math.sqrt((ir+.5)/4)*math.cos(2*np.pi*ia/24),12.5*math.sqrt((ir+.5)/4)*math.sin(2*np.pi*ia/24)) for ir in range(4) for ia in range(24)])
 core_edge=np.c_[.1*np.cos(ta),.1*np.sin(ta)];pupil_edge=np.c_[12.5*np.cos(ta),12.5*np.sin(ta)]
 return core_in,pupil_in,core_edge,pupil_edge

def get_conditions(ctx):
 req=[('m131_200',131,200.0),('m65_400',65,400.0),('m44_599p9',44,599.9),('m45_handoff',45,588.241733770277),('m44_fsr_hi',44,600.0)]
 out=[]
 for tag,m,target in req:
  row=next(x for x in ctx[4] if int(x['m'])==m);lo=float(row['lo']);hi=float(row['hi']);actual=min(max(target,lo),np.nextafter(hi,lo))
  out.append({'tag':tag,'order':m,'requested_lambda_nm':target,'actual_lambda_nm':actual,'fsr_lo_nm':lo,'fsr_hi_nm':hi})
 return out

def one(ctx,cond,virtual,core,pupil,boundary=False):
 P,Dp,mat,F,ints,faces,cam,D=ctx;m=cond['order'];centers=np.array([-1.6,-.8,0,.8,1.6])
 fields=np.array([[c+x,y] for c in centers for x,y in core]);r=K.CM.make_rays(F,Dp,P,float(cond['actual_lambda_nm']),pupil,fields);r.w[:]=cond['actual_lambda_nm']/1000.;r.i[:]=1.
 H=np.asarray(F['H']);sp,sd=K.CM.positions_dirs(r);sp=(H@sp.T).T;sd=K.unit((H@sd.T).T);model=K.make_model(ctx,m,virtual);ps=[];ds=[];ws=[]
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  for s in model.surfaces:
   s.trace(r);p,d=K.CM.positions_dirs(r);ps.append((H@p.T).T);ds.append(K.unit((H@d.T).T));ws.append(np.asarray(r.i,float).copy())
 pos=np.stack(ps,axis=1);dire=np.stack(ds,axis=1);inten=np.stack(ws,axis=1);Ncore=len(core);Np=len(pupil);fid=np.repeat(np.arange(1,6,dtype=np.int8),Ncore*Np);cid=np.tile(np.repeat(np.arange(Ncore,dtype=np.int16),Np),5);pid=np.tile(np.arange(Np,dtype=np.int16),5*Ncore)
 if boundary: weights=np.zeros(len(fid),np.float64)
 else: weights=np.full(len(fid),1./(Ncore*Np),np.float64)
 uv=(pos[:,-1]-np.asarray(D['center_design_mm']))@np.column_stack([K.unit(D['main_axis_design']),K.unit(D['cross_axis_design'])])
 return {'source_position_design_mm':sp,'source_direction_design':sd,'position_design_mm':pos,'direction_design':dire,'trace_intensity':inten,'population_weight':weights,'fiber_id':fid,'core_id':cid,'pupil_id':pid,'ccd_uv_mm':uv,'mode':np.array(['virtual' if virtual else 'formal']),'population':np.array(['joint_edge_guard' if boundary else '96x96_interior'])}
with threadpool_limits(limits=1):
 b,fi,ctx=K.load();ci,pi,ce,pe=grids();conds=get_conditions(ctx)
 for q in conds:
  for virtual in [False,True]:
   inside=one(ctx,q,virtual,ci,pi,False);edge=one(ctx,q,virtual,ce,pe,True);tag=q['tag']+('_virtual' if virtual else '_formal');p=OUT/'raw'/f'M1_local96_{tag}_v1.npz';np.savez_compressed(p,condition_json=np.array(json.dumps(q)),interior_source_position_design_mm=inside['source_position_design_mm'],interior_source_direction_design=inside['source_direction_design'],interior_position_design_mm=inside['position_design_mm'],interior_direction_design=inside['direction_design'],interior_trace_intensity=inside['trace_intensity'],interior_population_weight=inside['population_weight'],interior_fiber_id=inside['fiber_id'],interior_core_id=inside['core_id'],interior_pupil_id=inside['pupil_id'],interior_ccd_uv_mm=inside['ccd_uv_mm'],joint_boundary_position_design_mm=edge['position_design_mm'],joint_boundary_direction_design=edge['direction_design'],joint_boundary_trace_intensity=edge['trace_intensity'],joint_boundary_power_weight=edge['population_weight'],joint_boundary_fiber_id=edge['fiber_id'],joint_boundary_core_id=edge['core_id'],joint_boundary_pupil_id=edge['pupil_id'])
   print(json.dumps({'condition':q,'mode':'virtual' if virtual else 'formal','interior_rays':len(inside['population_weight']),'zero_weight_joint_boundary_rays':len(edge['population_weight']),'alive_final_interior':int((inside['trace_intensity'][:,-1]>0).sum()),'path':str(p.relative_to(ROOT))}),flush=True)
 (OUT/'checkpoints'/'local96_conditions_v1.json').write_text(json.dumps({'conditions':conds,'core_interior_points':96,'pupil_interior_points':96,'rays_per_fiber_interior':9216,'joint_edge_points_per_dimension':96,'rays_per_fiber_joint_edge':9216,'zero_weight_joint_edge':True,'runs_per_condition':['formal','virtual'],'total_histories':len(conds)*2*5*(96*96+96*96)},indent=2),encoding='utf-8')