import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import build_entrance_native_v1 as N
def run_level(ctx,nr,na,tag):
 core=N.core_disk(4,8);q=N.direction_disk(nr,na);ncore=len(core);nang=len(q);rows=[];support=[]
 for f in range(1,6):
  t0=time.time();sp,fid,cid=N.source_points(ctx,[f],core);sp=np.repeat(sp,nang,axis=0);qq=np.tile(q,(ncore,1));dirs=np.sqrt(1-np.sum(qq*qq,axis=1))[:,None]*ctx['source_normal_design']+qq[:,0,None]*ctx['source_ex_design']+qq[:,1,None]*ctx['source_ey_design'];z=N.trace_front(ctx,sp,dirs)
  inp=np.full(len(sp),1./(ncore*nang),dtype=np.float64);accepted=z['accepted'];frac=float(np.sum(inp*accepted));u=np.repeat(np.arange(ncore,dtype=np.int16),nang);v=np.tile(np.arange(nang,dtype=np.int32),ncore)
  raw={'task_id':np.asarray('TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01'),'fiber_id':fid,'core_id':u,'direction_id':v,'wavelength_nm':np.full(len(sp),400.,dtype=np.float64),'core_uv_mm':np.repeat(core,nang,axis=0),'direction_q_sin_theta':qq,'source_position_design_mm':z['source_position_design_mm'],'source_direction_design':z['source_direction_design'],'mirror_hit_design_mm':z['mirror_hit_design_mm'],'mirror_hit_parent_xyz_mm':z['mirror_hit_parent_xyz_mm'],'mirror_output_direction_design':z['mirror_output_direction_design'],'input_weight_full_NA':inp,'native_weight_after_mirror':z['native_weight_after_mirror'],'mirror_accepted':accepted,'loss_reason':z['loss_reason']}
  path=HERE/'raw'/f'fullNA_{tag}_fiber{f}_v1.npz';np.savez_compressed(path,**raw)
  on=accepted;row={'level':tag,'fiber_id':f,'core_points':ncore,'angular_points':nang,'ray_count':len(sp),'input_weight_sum':float(inp.sum()),'native_mirror_acceptance':frac,'accepted_ray_count':int(on.sum()),'no_native_intersection':int(np.sum(z['loss_reason']=='no_native_intersection')),'outside_finite_aperture':int(np.sum(z['loss_reason']=='finite_OAP_aperture')),'invalid_native':int(np.sum(z['loss_reason']=='native_trace_invalid')),'elapsed_seconds':time.time()-t0,'raw_file':path.name}
  rows.append(row)
  if tag=='8192':
   # Exact support at source, OAP and the fixed grating reference plane.
   good=accepted;H=ctx['H'];source=z['source_position_design_mm'][good];hit=z['mirror_hit_design_mm'][good];direction=z['mirror_output_direction_design'][good];den=direction@ctx['si'];t=-(hit@ctx['si'])/den;forward=t>0;g=hit+direction*t[:,None]
   qsrc=(ctx['B'].T@(source-ctx['vertex_design']).T).T;qhit=z['mirror_hit_parent_xyz_mm'][good];qgr=(ctx['B'].T@(g-ctx['vertex_design']).T).T
   support.extend([qsrc,qhit,qgr])
 print(json.dumps({'event':'acceptance_level_fiber_complete','level':tag,'completed_fibers':len(rows),'per_fiber':rows},indent=2),flush=True)
 return rows,support
def main():
 ctx=N.make_context()
 with threadpool_limits(limits=4):
  coarse,s0=run_level(ctx,16,128,'2048');fine,s1=run_level(ctx,32,256,'8192')
 reference=ctx['preflight']['selected']['acceptance_per_fiber'];diff=[fine[i]['native_mirror_acceptance']-reference[i] for i in range(5)]
 report={'task_id':'TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01','full_NA_levels':{'2048':coarse,'8192':fine},'fine_minus_coarse':[fine[i]['native_mirror_acceptance']-coarse[i]['native_mirror_acceptance'] for i in range(5)],'fine_minus_independent_preflight':diff,'independent_preflight_five_fiber_acceptance':reference,'full_NA_each_fiber_over_40_percent':all(x['native_mirror_acceptance']>.4 for x in fine),'native_histories':sum(x['ray_count'] for x in coarse+fine),'normalization':'Each fiber sum(input_weight_full_NA)=1. Weights equal because q=sin(theta) disk and cos(theta)dOmega=dq_x dq_y. No post-mirror renormalization.'}
 # sample-bounded true geometric envelope in parent-local coordinates relative to OAP vertex
 qs=np.concatenate(s1,axis=0);labels=['source','mirror','grating_reference_plane'];rows=[]
 lengths=np.concatenate([x for x in s1],axis=0)
 # Support values are grouped source/hit/grating for each accepted fiber.
 n=len(lengths)//3
 for i,label in enumerate(labels):
  a=lengths[i*n:(i+1)*n];lo=a.min(axis=0);hi=a.max(axis=0);rows.append({'segment':label,'lo_parent_xyz_mm':lo.tolist(),'hi_parent_xyz_mm':hi.tolist(),'span_parent_xyz_mm':(hi-lo).tolist()})
 report['accepted_ray_sampled_front_envelope']=rows
 report['reserved_box_candidate_parent_local_mm']={'lo':[-20.,-30.,-10.],'hi':[55.,30.,110.],'span':[75.,60.,120.],'status':'design allocation only; no mount/connector CAD validation'}
 report['limits']=['Finite angular/core quadrature only; no strict continuous angular bound.','The 40% criterion applies to geometric full-NA rays accepted by the entrance OAP, not full-system CCD efficiency.','Fiber/cladding interface, mount, ferrule and external connector CAD are not modeled.']
 N.dump(HERE/'results_fullNA_acceptance_v1.json',report);print(json.dumps({'event':'full_na_complete','acceptance':[x['native_mirror_acceptance'] for x in fine],'coarse':[x['native_mirror_acceptance'] for x in coarse],'independent_delta':diff,'histories':report['native_histories']},indent=2),flush=True)
if __name__=='__main__':main()
