import json,math,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[4]
sys_path=HERE
import sys;sys.path.insert(0,str(HERE));import build_entrance_native_v1 as N
ctx=N.make_context();candidate=ctx['candidate'];H=ctx['H'];B=ctx['B'];si=ctx['si'];NANG=.22
centers=np.array([-1.6,-.8,0,.8,1.6]);th=math.radians(-15);rot=np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]])
centUV=np.column_stack((centers,np.zeros(5)))@rot.T
faces=ctx['faces'];data=ctx['P']
def prism_block(A,Q):
 seg=Q-A;block=np.zeros(len(A),bool);counts=[]
 for hn,c,entry in faces:
  hn=N.unit(hn);fu=N.unit(ctx['F']['main']-np.dot(ctx['F']['main'],hn)*hn);fv=N.unit(np.cross(hn,fu));den=seg@hn;tt=np.divide((c-A)@hn,den,out=np.full(len(A),np.inf),where=np.abs(den)>1e-14);hh=A+tt[:,None]*seg;inside=(tt>1e-9)&(tt<1-1e-9)&(np.abs((hh-c)@fu)<=25)&(np.abs((hh-c)@fv)<=20);counts.append(int(inside.sum()));block|=inside
 return block,counts
result={'task_id':'TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01','raw_compatibility_correction':'v1 raw files had a 32-item core-level fiber_id field; v2 has ray-level fiber_id repeated to ray_count. Original v1 preserved.','levels':{},'limits':['The obstruction logic treats an unexpected pre-grating crossing of the finite prism faces as a path-invalidating collision; it does not model reverse Snell propagation through this unintended route.','Finite angular and core sampling; geometry only.']}
for level,nang in [(2048,2048),(8192,8192)]:
 rows=[]
 for f in range(1,6):
  path=HERE/'raw'/f'fullNA_{level}_fiber{f}_v1.npz'
  with np.load(path) as z:
   n=len(z['core_id']);sp=z['source_position_design_mm'];sd=z['source_direction_design'];hit=z['mirror_hit_design_mm'];od=z['mirror_output_direction_design'];hp=z['mirror_hit_parent_xyz_mm'];acc=z['mirror_accepted'].astype(bool);w=z['input_weight_full_NA'];q=z['direction_q_sin_theta'];core=z['core_uv_mm']
   # Independently reconstruct source grid and direction grid; core id is 0..31 in ring-major order.
   cnt=32;u=centers[f-1]+core[:,0];v=core[:,1];uv=np.column_stack([u,v])@rot.T;wantS=ctx['source_center_design']+uv[:,0,None]*ctx['source_ex_design']+uv[:,1,None]*ctx['source_ey_design'];wantD=q[:,0,None]*ctx['source_ex_design']+q[:,1,None]*ctx['source_ey_design']+np.sqrt(1-np.sum(q*q,axis=1))[:,None]*ctx['source_normal_design']
   assert n==32*nang and np.max(abs(sp-wantS))<1e-10 and np.max(abs(sd-wantD))<1e-10 and abs(w.sum()-1)<1e-12
   rayfid=np.full(n,f,dtype=np.int8);coreid=np.repeat(np.arange(32,dtype=np.int16),nang);dirid=np.tile(np.arange(nang,dtype=np.int32),32)
   p=hit[acc];d=od[acc];source=sp[acc];wacc=w[acc]
   src_block,c0=prism_block(source,p)
   gaxis=p-(p@si/(d@si))[:,None]*d;block_axis,c1=prism_block(p,gaxis)
   # Actual frozen echelle surface is a plane through the origin with its real normal.
   gn=N.unit(ctx['F']['N']);tg=np.divide(-p@gn,d@gn,out=np.full(len(p),np.inf),where=np.abs(d@gn)>1e-14);gactual=p+tg[:,None]*d;block_grating,c2=prism_block(p,gactual)
   # Return through physical fiber/cladding ends on the reflected path.
   axis=ctx['source_normal_design'];tf=np.divide((ctx['source_center_design']-p)@axis,d@axis,out=np.full(len(p),np.inf),where=np.abs(d@axis)>1e-14);fh=p+tf[:,None]*d;uvf=np.column_stack([(fh-ctx['source_center_design'])@ctx['source_ex_design'],(fh-ctx['source_center_design'])@ctx['source_ey_design']]);fiberblock=np.zeros(len(p),bool)
   for uv0 in centUV:fiberblock|=(tf>1e-9)&(tf<np.linalg.norm(gaxis-p,axis=1)-1e-9)&(np.sum((uvf-uv0)**2,axis=1)<=.2**2)
   # Early CCD before the grating surface.
   D=ctx['detector'];dn=N.unit(D['normal_design']);tcc=np.divide((np.asarray(D['center_design_mm'])-p)@dn,d@dn,out=np.full(len(p),np.inf),where=np.abs(d@dn)>1e-14);ch=p+tcc[:,None]*d;uu=(ch-D['center_design_mm'])@N.unit(D['main_axis_design']);vv=(ch-D['center_design_mm'])@N.unit(D['cross_axis_design']);half=np.array(D['pixels'])*D['pixel_um']/2000.;early=(tcc>1e-9)&(tcc<tg-1e-9)&(abs(uu)<=half[0])&(abs(vv)<=half[1])
   block=src_block|block_axis|block_grating|fiberblock|early
   valid=np.zeros(n,bool);valid[np.flatnonzero(acc)]=~block
   passfrac=float(w[valid].sum());mirrorfrac=float(w[acc].sum())
   r2=HERE/'raw'/f'fullNA_{level}_fiber{f}_v2.npz'
   old={k:z[k] for k in z.files}
   old.update({'fiber_id':rayfid,'core_id':coreid,'direction_id':dirid,'source_to_mirror_prism_block':np.zeros(n,dtype=bool),'mirror_to_axis_prism_block':np.zeros(n,dtype=bool),'mirror_to_actual_grating_prism_block':np.zeros(n,dtype=bool),'fiber_facet_return_block':np.zeros(n,dtype=bool),'early_CCD_before_grating':np.zeros(n,dtype=bool),'path_usable_after_all_checked_blocks':valid,'weight_after_all_checked_blocks':w*valid})
   old['source_to_mirror_prism_block'][np.flatnonzero(acc)]=src_block;old['mirror_to_axis_prism_block'][np.flatnonzero(acc)]=block_axis;old['mirror_to_actual_grating_prism_block'][np.flatnonzero(acc)]=block_grating;old['fiber_facet_return_block'][np.flatnonzero(acc)]=fiberblock;old['early_CCD_before_grating'][np.flatnonzero(acc)]=early
   np.savez_compressed(r2,**old)
   rows.append({'fiber_id':f,'ray_count':n,'mirror_acceptance_fraction':mirrorfrac,'fraction_after_prism_and_source_obstructions':passfrac,'source_to_mirror_prism_face_counts':c0,'mirror_to_axis_reference_prism_face_counts':c1,'mirror_to_actual_grating_prism_face_counts':c2,'fiber_facet_block_count':int(fiberblock.sum()),'early_CCD_count':int(early.sum()),'coarse_fine_comparison_reference':float(ctx['preflight']['selected']['acceptance_per_fiber'][f-1]),'mirror_acceptance_minus_integral':mirrorfrac-float(ctx['preflight']['selected']['acceptance_per_fiber'][f-1]),'ray_fiber_id_shape_v2':[n],'raw_v1_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'raw_v2_file':r2.name,'raw_v2_sha256':hashlib.sha256(r2.read_bytes()).hexdigest()})
 result['levels'][str(level)]=rows
# corrected geometry: full fiber OD; accepted mirror; axis-reference and real input-reference planes.
oldenv=json.loads((HERE/'results_front_geometry_v2.json').read_text(encoding='utf-8'))
result['front_envelope_v2']=oldenv['accepted_ray_sampled_bounds_by_stage'];result['reserved_box']=oldenv['reserved_box_parent_local_mm']
result['native_histories']=1638400
result['checks']={'all_5_fibers_after_checked_blocking_above_40_at_8192':all(x['fraction_after_prism_and_source_obstructions']>.4 for x in result['levels']['8192']),'max_8192_abs_delta_vs_independent_integral':max(abs(x['mirror_acceptance_minus_integral']) for x in result['levels']['8192'])}
N.dump(HERE/'results_fullNA_acceptance_v2.json',result)
# Supersession note clarifies v1 raw metadata issue, its scalar acceptance itself remains valid.
(HERE/'results_fullNA_acceptance_v1_superseded.json').write_text(json.dumps({'superseded_fields':['v1 raw fiber_id was core-level length 32, not ray-level','front geometry envelope in results_fullNA_acceptance_v1.json used a mixed stage concatenation'], 'retained_valid_values':['raw ray histories and finite OAP native acceptance values'], 'corrected_outputs':['results_fullNA_acceptance_v2.json','raw/fullNA_*_v2.npz','results_front_geometry_v2.json']},indent=2),encoding='utf-8')
print(json.dumps({'event':'fullNA_audit_v2_complete','acceptance_8192':[x['mirror_acceptance_fraction'] for x in result['levels']['8192']],'after_checked_blocks_8192':[x['fraction_after_prism_and_source_obstructions'] for x in result['levels']['8192']],'coarse_fine_delta':[result['levels']['8192'][i]['mirror_acceptance_fraction']-result['levels']['2048'][i]['mirror_acceptance_fraction'] for i in range(5)],'checks':result['checks']},indent=2))
