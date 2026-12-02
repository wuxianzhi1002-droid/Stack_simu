from pathlib import Path
import json,sys,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';E=T/'mother/executor';O=T/'review';sys.path.insert(0,str(E));import build_entrance_native_isolated_v1 as N
files=[Path(N.__file__),E/'upstream/camera_screen_native_v1.py'];hashes={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files};ctx=N.make_context()
with np.load(E/'raw/edge_guard_scene_core_ring32_pupil_ring48_v1.npz',allow_pickle=False) as z:src=z['source_position_design_mm'];xy=z['mirror_xy_projected_mm'];fid=z['fiber_id'];cid=z['core_id'];pid=z['mirror_id']
rad=xy-[25.,0.];out=[];refs={}
with threadpool_limits(limits=1):
 for eps in [0.,1e-6,1e-7]:
  qxy=np.array([25.,0.])+rad*((12.5-eps)/12.5);q=np.column_stack([qxy,np.sum(qxy*qxy,axis=1)/300]);target=ctx['vertex_design']+q@ctx['B'].T;k=N.unit(target-src);res=N.trace_front(ctx,src,k);accepted=res['accepted'];na=np.sqrt((k@ctx['source_ex_design'])**2+(k@ctx['source_ey_design'])**2);out.append({'pupil_inner_epsilon_mm':eps,'physical_aperture_radius_mm':12.5,'native_accepted':int(accepted.sum()),'total':len(src),'max_NA':float(na.max()),'max_target_hit_error_mm':float(np.max(np.linalg.norm(res['mirror_hit_design_mm']-target,axis=1)))});refs[eps]=res
u=refs[1e-7]['mirror_output_direction_design'];v=refs[1e-6]['mirror_output_direction_design'];diff=float(np.max(np.linalg.norm(u-v,axis=1)));posdiff=float(np.max(np.linalg.norm(refs[1e-7]['mirror_hit_design_mm']-refs[1e-6]['mirror_hit_design_mm'],axis=1)))
assert refs[1e-7]['accepted'].all() and refs[1e-6]['accepted'].all()
for p in files:assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes[str(p.relative_to(R))]
report={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','native_front_only_probe':out,'same_ray_ID_direction_change_epsilon_1e7_vs_1e6':diff,'same_ray_ID_mirror_hit_change_mm':posdiff,'f450_direction_scale_change_in_13p5um_pixels':450*diff/.0135,'source_count':len(src),'code_dependencies_sha256':hashes,'scope':'Actual native entrance mirror only. f450 angular scale is a sensitivity estimate, not downstream camera or CCD trace. Physical aperture unchanged; source core boundary unchanged. Does not rerun formal baseline.'}
(O/'native_front_inner_guard_probe_v1.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report),flush=True)
